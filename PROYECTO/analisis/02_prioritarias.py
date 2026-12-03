#!/usr/bin/env python3
"""Consulta D (pregunta 4): las 50 manzanas prioritarias de un municipio por índice de riesgo.

Patrón: igualdad en `municipio`, orden descendente por `riesgo.indice` (desempate por `_id`) y límite 50.
Índice (regla igualdad–orden): {municipio: 1, riesgo.indice: -1, _id: 1}, nombre `manz_mun_riesgo_desc_id`.
Mide, en tres municipios de distinto tamaño, la línea base forzada con `hint {$natural: 1}` (recorrido completo y
ordenación en memoria) frente al plan con el índice, y comprueba que los resultados sean idénticos.

Uso (desde la raíz del repo, con MONGODB_URI en .env):
    python PROYECTO/analisis/02_prioritarias.py            # crea el índice, mide y reporta
    python PROYECTO/analisis/02_prioritarias.py --borrar   # elimina el índice (para medir S2 desde cero)

Escribe analisis/prioritarias.md y .json.
"""
import argparse
import hashlib
import json
import os
import sys
from datetime import datetime
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "consultas"))
from ejecutar_consultas import resumir  # noqa: E402

NOMBRE = "manz_mun_riesgo_desc_id"
CLAVES = [("municipio", 1), ("riesgo.indice", -1), ("_id", 1)]
ORDEN = [("riesgo.indice", -1), ("_id", 1)]
LIMITE = 50


def medir(db, mun, hint=None):
    cmd = {"find": "manzanas", "filter": {"municipio": mun}, "sort": dict(ORDEN), "limit": LIMITE}
    if hint is not None:
        cmd["hint"] = hint
    m = resumir(db.command({"explain": cmd, "verbosity": "executionStats"}))
    cur = db.manzanas.find({"municipio": mun}, {"riesgo": 1}).sort(ORDEN).limit(LIMITE)
    if hint is not None:
        cur = cur.hint(list(hint.items()))
    docs = list(cur)
    m["hash"] = hashlib.sha256("|".join(d["_id"] for d in docs).encode()).hexdigest()[:12]
    return m, docs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default="proyecto_gto")
    ap.add_argument("--borrar", action="store_true")
    a = ap.parse_args()

    from dotenv import load_dotenv
    from pymongo import MongoClient
    load_dotenv(".env")
    db = MongoClient(os.environ["MONGODB_URI"], serverSelectionTimeoutMS=20000)[a.db]
    existe = NOMBRE in {i["name"] for i in db.manzanas.list_indexes()}
    if a.borrar:
        if existe:
            db.manzanas.drop_index(NOMBRE)
        print("índice borrado" if existe else "el índice no existía")
        return
    if not existe:
        db.manzanas.create_index(CLAVES, name=NOMBRE)
    tam = db.command("collStats", "manzanas")["indexSizes"][NOMBRE] / 1e6
    con_riesgo = db.manzanas.count_documents({"riesgo.indice": {"$exists": True}})

    cat = sorted(({"_id": m["_id"], "nombre": m["nombre"], "n": m["agregados"]["n_manzanas"]}
                  for m in db.municipios.find({"agregados.n_manzanas": {"$gt": 0}})), key=lambda m: m["n"])
    elegidos = {"más pequeño": cat[0], "mediano": cat[len(cat) // 2], "más grande": cat[-1]}

    L = ["# Consulta D: manzanas prioritarias por municipio (pregunta 4)\n",
         f"{datetime.now():%Y-%m-%d %H:%M} · MongoDB {db.client.server_info()['version']} · "
         f"{con_riesgo:,} manzanas con `riesgo` · índice `{NOMBRE}` ({tam:.2f} MB).\n",
         "```\ndb.manzanas.find({municipio: <mun>}, {riesgo: 1}).sort({\"riesgo.indice\": -1, _id: 1}).limit(50)\n```\n",
         "Línea base forzada con `hint {$natural: 1}`; con índices, el plan que elige el planificador.\n",
         "| Municipio | Manzanas | Base: etapa / SORT en memoria / claves / documentos | Con índice: plan / SORT / claves / documentos | Devueltos | Resultados |",
         "|---|---|---|---|---|---|"]
    out = {"indice": NOMBRE, "tamano_mb": tam, "municipios": []}
    docs_ref = None
    for etiqueta, m in elegidos.items():
        b, _ = medir(db, m["_id"], {"$natural": 1})
        i, docs = medir(db, m["_id"])
        if etiqueta == "más grande":
            docs_ref = docs
        L.append(f"| {m['nombre']} ({etiqueta}) | {m['n']:,} | {b['etapa_principal']} / {'sí' if b['sort_independiente'] else 'no'} / "
                 f"{b['totalKeysExamined']:,} / {b['totalDocsExamined']:,} | {i['etapa_principal']} ({i['indice_usado']}) / "
                 f"{'sí' if i['sort_independiente'] else 'no'} / {i['totalKeysExamined']:,} / {i['totalDocsExamined']:,} | "
                 f"{b['nReturned']} → {i['nReturned']} | {'idénticos' if b['hash'] == i['hash'] else '**DIFIEREN**'} |")
        out["municipios"].append({"municipio": m["_id"], "n": m["n"], "base": b, "indice": i})
    L += ["", f"## Las 10 primeras de {elegidos['más grande']['nombre']}\n",
          "| Manzana | Índice | Mínimo–máximo | Exposición | Frecuencia | Lejanía | Vulnerabilidad |", "|---|---|---|---|---|---|---|"]
    for d in docs_ref[:10]:
        r = d["riesgo"]
        c = r.get("componentes", {})
        L.append(f"| `{d['_id']}` | {r['indice']:.3f} | {r['indice_min']:.3f}–{r['indice_max']:.3f} | {c.get('exposicion', float('nan')):.2f} | "
                 f"{c.get('frecuencia', float('nan')):.2f} | {c.get('lejania', float('nan')):.2f} | {c.get('vulnerabilidad', float('nan')):.2f} |")
    L += ["\nInterpretación: la lista ordena manzanas por **prioridad relativa** dentro del municipio, no por probabilidad; "
          "ver los límites en `riesgo_v1_reporte.md`. Costo del índice: cada recálculo del índice de riesgo (nueva corrida) "
          "actualiza las claves de este índice en las 58,549 manzanas; no se midió ese costo de escritura."]
    texto = "\n".join(L) + "\n"
    (AQUI / "prioritarias.md").write_text(texto, encoding="utf-8")
    (AQUI / "prioritarias.json").write_text(json.dumps(out, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    print(texto)


if __name__ == "__main__":
    main()
