#!/usr/bin/env python3
"""Pregunta 5: buscar escuelas por palabras del nombre con un índice de texto, y ver qué zonas atienden.

Crea el índice `esc_nombre_texto` ({nombre: "text"}, idioma español) y prueba coincidencias y exclusiones:
término presente, siglas, diacríticos y mayúsculas, semántica OR / AND / frase, exclusión con "-", términos ausentes
y palabras vacías. Compara cada resultado con un cálculo local independiente y con una expresión regular, y mide con
explain. Termina uniendo la búsqueda con una consulta espacial (manzanas a 3 km de las primeras coincidencias).

Uso (desde la raíz del repo, con MONGODB_URI en .env):
    python PROYECTO/busqueda/01_busqueda_texto.py            # crea el índice, prueba y reporta
    python PROYECTO/busqueda/01_busqueda_texto.py --borrar   # elimina el índice

Escribe busqueda/busqueda_texto.md y .json.
"""
import argparse
import json
import os
import re
import sys
import unicodedata
from datetime import datetime
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "esquema"))
from normalizar import normalizar_consulta  # noqa: E402

NOMBRE = "esc_nombre_busq_texto"   # sobre nombre_busqueda (campo derivado)
VIEJO = "esc_nombre_texto"         # sobre nombre (solo para la comparación "antes")
R_TIERRA_M = 6_378_100.0


def norm(s):
    s = unicodedata.normalize("NFKD", s)
    return "".join(c for c in s if not unicodedata.combining(c)).lower()


def estadisticas(explain):
    etapas, indices, es = [], [], {}

    def rec(x):
        if isinstance(x, dict):
            if "stage" in x:
                etapas.append(x["stage"])
            if "indexName" in x:
                indices.append(x["indexName"])
            if "executionStats" in x and not es:
                es.update(x["executionStats"])
            for v in x.values():
                rec(v)
        elif isinstance(x, list):
            for v in x:
                rec(v)
    rec(explain)
    return {"etapas": list(dict.fromkeys(etapas)), "indices": sorted(set(indices)),
            "claves": es.get("totalKeysExamined") or 0, "docs": es.get("totalDocsExamined") or 0,
            "devueltos": es.get("nReturned") or 0}


def plan(db, filtro):
    st = estadisticas(db.command({"explain": {"find": "escuelas", "filter": filtro}, "verbosity": "executionStats"}))
    return f"{' › '.join(st['etapas'][:4])} ({', '.join(st['indices']) or 'sin índice'}) | {st['claves']:,} / {st['docs']:,}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default="proyecto_gto")
    ap.add_argument("--borrar", action="store_true")
    a = ap.parse_args()

    from dotenv import load_dotenv
    from pymongo import MongoClient
    load_dotenv(".env")
    db = MongoClient(os.environ["MONGODB_URI"], serverSelectionTimeoutMS=20000)[a.db]
    idx = {i["name"] for i in db.escuelas.list_indexes()}
    if a.borrar:
        for n in (NOMBRE, VIEJO):
            if n in idx:
                db.escuelas.drop_index(n)
        print("índices de texto borrados")
        return
    if db.escuelas.count_documents({"nombre_busqueda": {"$exists": False}}):
        raise SystemExit("Faltan `nombre_busqueda` en algunas escuelas: ejecuta antes 00_agregar_nombre_busqueda.py")

    docs = list(db.escuelas.find({}, {"nombre": 1, "nombre_busqueda": 1, "nivel": 1, "sostenimiento": 1, "ubicacion": 1}))
    nombres = {d["_id"]: d["nombre_busqueda"] for d in docs}

    def local_sub(*terminos, sin=()):
        return {i for i, n in nombres.items() if all(t in n for t in terminos) and not any(s in n for s in sin)}

    def con_texto(busqueda, normalizar=True):
        q = normalizar_consulta(busqueda) if normalizar else busqueda
        return {d["_id"] for d in db.escuelas.find({"$text": {"$search": q}}, {"_id": 1})}

    casos = [
        ("T1", "término presente", "telesecundaria", local_sub("telesecundaria"), "subcadena `telesecundaria`"),
        ("T2a", "con acento", "técnica", None, None),
        ("T2b", "sin acento", "tecnica", None, None),
        ("T2c", "mayúsculas", "TÉCNICA", None, None),
        ("T3", "siglas", "conalep", local_sub("conalep"), "subcadena `conalep`"),
        ("T4a", "varias palabras (semántica OR)", "escuela primaria", local_sub("escuela") | local_sub("primaria"), "contiene `escuela` O `primaria`"),
        ("T4b", "frase exacta", "\"escuela primaria\"", local_sub("escuela primaria"), "subcadena `escuela primaria`"),
        ("T4c", "dos frases (AND)", "\"escuela\" \"primaria\"", local_sub("escuela", "primaria"), "contiene `escuela` Y `primaria`"),
        ("T5a", "sin exclusión", "primaria", local_sub("primaria"), "subcadena `primaria`"),
        ("T5b", "con exclusión de `vespertino`", "primaria -vespertino", local_sub("primaria", sin=("vespertino",)), "`primaria` sin `vespertino`"),
        ("T6a", "término ausente", "zzzxyz", set(), "ninguno"),
        ("T6b", "solo palabras vacías", "de la", set(), "ninguno (palabras vacías)"),
    ]
    # fase "antes": índice de texto sobre el nombre original (solo puede haber un índice de texto por colección)
    for n in (NOMBRE, VIEJO):
        if n in idx:
            db.escuelas.drop_index(n)
    db.escuelas.create_index([("nombre", "text")], name=VIEJO, default_language="spanish")
    antes = {cid: con_texto(busq, normalizar=False) for cid, _, busq, _, _ in casos}
    db.escuelas.drop_index(VIEJO)
    db.escuelas.create_index([("nombre_busqueda", "text")], name=NOMBRE, default_language="spanish")
    tam = db.command("collStats", "escuelas")["indexSizes"][NOMBRE] / 1e6

    L = ["# Búsqueda de escuelas por nombre (pregunta 5)\n",
         f"{datetime.now():%Y-%m-%d %H:%M} · MongoDB {db.client.server_info()['version']} · índice `{NOMBRE}` "
         f"(`{{nombre_busqueda: \"text\"}}`, idioma español, {tam:.2f} MB) sobre {len(docs):,} escuelas.\n",
         "El índice se construye sobre `nombre_busqueda`, un campo **derivado** (minúsculas, sin acentos, con espacio entre letras y dígitos; "
         "el nombre original no cambia), y las búsquedas se normalizan igual: la primera versión, con índice sobre `nombre`, no encontraba "
         "nombres con letras mayúsculas acentuadas (`PRIMARÍA`) ni palabras pegadas a números (`TELESECUNDARIA162`); la columna \"Antes\" lo muestra. "
         "`$text` reduce las palabras a su raíz (español) e ignora palabras vacías; "
         "una búsqueda de varias palabras es **OR**; las frases entre comillas se exigen completas (varias frases son **AND**); "
         "`-palabra` excluye.\n",
         "| Id | Caso | Búsqueda `$text` | Antes (sobre `nombre`) | Coincidencias | Referencia local | Contraste |", "|---|---|---|---|---|---|---|"]
    out = {"indice": NOMBRE, "tamano_mb": tam, "casos": []}
    resultados = {}
    for cid, desc, busq, ref, desc_ref in casos:
        got = con_texto(busq)
        resultados[cid] = got
        if ref is None:
            contraste = "(se compara abajo)"
            ref_txt = "-"
        else:
            sol_ids = got & ref
            contraste = (f"mismo conjunto" if got == ref else
                         f"en común {len(sol_ids):,}; solo `$text`: {len(got - ref):,}; solo local: {len(ref - got):,}")
            ref_txt = f"{len(ref):,} ({desc_ref})"
        L.append(f"| {cid} | {desc} | `{busq}` | {len(antes[cid]):,} | {len(got):,} | {ref_txt} | {contraste} |")
        out["casos"].append({"id": cid, "busqueda": busq, "n": len(got), "n_antes": len(antes[cid]), "n_local": None if ref is None else len(ref)})
    same = resultados["T2a"] == resultados["T2b"] == resultados["T2c"]
    L.append(f"\nDiacríticos y mayúsculas: `técnica`, `tecnica` y `TÉCNICA` devuelven **{'el mismo conjunto' if same else 'conjuntos distintos'}** "
             f"({len(resultados['T2a']):,}). La raíz común hace que también coincidan variantes (por ejemplo `TECNICO`), por eso `$text` devuelve "
             "más que la subcadena exacta.")
    out["T2_mismo_conjunto"] = same
    excl = resultados["T5a"] - resultados["T5b"]
    sin_raiz = [i for i in excl if "vespertin" not in nombres[i]]
    L.append(f"Exclusión: `primaria -vespertino` quita {len(excl):,} de las {len(resultados['T5a']):,} coincidencias de `primaria`; "
             f"todas contienen la raíz `vespertin` (VESPERTINO, VESPERTINA) en el nombre: {'sí' if not sin_raiz else '**NO** (' + str(len(sin_raiz)) + ' no la contienen)'}; "
             f"contienen exactamente `vespertino`: {sum('vespertino' in nombres[i] for i in excl):,}.\n")
    nom = {d["_id"]: d["nombre"] for d in docs}

    def ejemplos(ids, n=6):
        return "; ".join(f"`{nom[i]}`" for i in sorted(ids)[:n]) or "(ninguno)"
    L += ["## Diferencias entre `$text` y la referencia local (nombres de establecimientos públicos del DENUE)\n",
          f"- T1, solo `$text` ({len(resultados['T1'] - local_sub('telesecundaria'))}): {ejemplos(resultados['T1'] - local_sub('telesecundaria'))}",
          f"- T1, solo la subcadena local ({len(local_sub('telesecundaria') - resultados['T1'])}): {ejemplos(local_sub('telesecundaria') - resultados['T1'])}",
          f"- T5a, solo la subcadena `primaria` ({len(local_sub('primaria') - resultados['T5a'])}): {ejemplos(local_sub('primaria') - resultados['T5a'])}",
          f"- T5b, excluidas por `-vespertino` sin contener la subcadena `vespertino` ({len(excl) - sum('vespertino' in nombres[i] for i in excl)}): "
          f"{ejemplos([i for i in excl if 'vespertino' not in nombres[i]])}", ""]

    # ---- caso de control: la escuela conocida es la primera por puntuación ----
    S = db.escuelas.find_one({"_id": "1134129"}) or docs[0]
    cur = list(db.escuelas.find({"$text": {"$search": f"\"{S['nombre']}\""}}, {"score": {"$meta": "textScore"}, "nombre": 1}).sort(
        [("score", {"$meta": "textScore"})]).limit(3))
    L += ["## Caso de control", "",
          f"Frase exacta con el nombre de la escuela `{S['_id']}`: devuelve {len(cur)} resultado(s); la primera es la escuela buscada: "
          f"**{'sí' if cur and cur[0]['_id'] == S['_id'] else 'NO'}**.\n"]
    out["control_primera_es_la_escuela"] = bool(cur and cur[0]["_id"] == S["_id"])

    # ---- texto frente a expresión regular ----
    L += ["## `$text` frente a expresión regular (patrón estructurado)\n",
          "| Consulta | Resultado | Plan (índice) | Claves / documentos examinados |", "|---|---|---|---|"]
    filtros = [("`$text: telesecundaria`", {"$text": {"$search": "telesecundaria"}}),
               ("`$regex: /telesecundaria/i`", {"nombre": {"$regex": "telesecundaria", "$options": "i"}}),
               ("`$regex: ^ESCUELA PRIMARIA` (anclada)", {"nombre": {"$regex": "^ESCUELA PRIMARIA"}}),
               ("`$regex: /t[eé]cnica/i` (acento explícito)", {"nombre": {"$regex": "t[eé]cnica", "$options": "i"}})]
    for etiqueta, f in filtros:
        n = db.escuelas.count_documents(f)
        L.append(f"| {etiqueta} | {n:,} | {plan(db, f)} |")
        out.setdefault("regex", []).append({"consulta": etiqueta, "n": n, "plan": plan(db, f)})
    L += ["\nLa expresión regular sin índice recorre toda la colección (6,119 documentos); la búsqueda de texto usa el índice. "
          "Para patrones estructurados (siglas, prefijos fijos) la regular es suficiente y exacta; para lenguaje libre "
          "(variantes, acentos, exclusiones) conviene `$text`.\n"]

    # ---- texto + espacio: qué zonas atienden las primeras coincidencias ----
    L += ["## Búsqueda de texto y zona de influencia (preguntas 2 y 5)\n",
          "Las tres telesecundarias con mayor puntuación y las manzanas urbanas a 3 km (`$geoWithin`), con la población (`POB1`). "
          "`$text` no se combina con `$near` en una misma consulta, por eso son dos pasos. El orden por puntuación favorece los nombres más cortos "
          "y los empates se resuelven por `_id`: las tres primeras ilustran la unión de texto y espacio, no son las más relevantes para una persona.\n",
          "| Escuela | Nivel | Municipio | Manzanas a 3 km | Población (`POB1`) |", "|---|---|---|---|---|"]
    top = list(db.escuelas.find({"$text": {"$search": "telesecundaria"}}, {"score": {"$meta": "textScore"}, "nombre": 1, "nivel": 1,
                                                                        "municipio": 1, "ubicacion": 1}).sort([("score", {"$meta": "textScore"}), ("_id", 1)]).limit(3))
    zonas = []
    for e in top:
        circ = {"centroide": {"$geoWithin": {"$centerSphere": [e["ubicacion"]["coordinates"], 3000 / R_TIERRA_M]}}}
        r = list(db.manzanas.aggregate([{"$match": circ}, {"$group": {"_id": None, "n": {"$sum": 1}, "pob": {"$sum": "$variables.POB1"}}}]))
        n, pob = (r[0]["n"], r[0]["pob"]) if r else (0, 0)
        L.append(f"| {e['nombre']} (`{e['_id']}`) | {e['nivel']} | {e['municipio']} | {n:,} | {pob:,.0f} |")
        zonas.append({"escuela": e["_id"], "manzanas": n, "poblacion": pob})
    out["zonas"] = zonas
    L += ["\nLímites: el nombre del DENUE no siempre contiene el nivel (por eso se informa también el campo `nivel`); la población a 3 km "
          "es **población total** de la zona, no la que atiende la escuela ni su matrícula, y una manzana puede estar a 3 km de varias escuelas."]
    texto = "\n".join(L) + "\n"
    (AQUI / "busqueda_texto.md").write_text(texto, encoding="utf-8")
    (AQUI / "busqueda_texto.json").write_text(json.dumps(out, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    print(texto)


if __name__ == "__main__":
    main()
