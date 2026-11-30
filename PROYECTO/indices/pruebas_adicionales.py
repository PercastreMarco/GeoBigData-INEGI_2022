#!/usr/bin/env python3
"""Pruebas adicionales de índices (decisión 22 del documento de trabajo):

1. Índice 1 con y sin `variables.POB1` al final (¿el filtro dentro del índice evita lecturas?).
2. Municipios de distinto tamaño (el más pequeño, el mediano y el más grande, además de León).
3. Costo de escritura: insertar la colección sin índices, con índices ya creados, y crear los índices después.

Uso (desde la raíz del repo, con MONGODB_URI en .env y los índices ya creados):
    python PROYECTO/indices/pruebas_adicionales.py [--repeticiones 3]

No modifica las colecciones reales: la variante del índice 1 se crea y se borra, y las pruebas de escritura
usan colecciones temporales `*_prueba_escritura`. Escribe indices/pruebas_adicionales.md y .json.

Las consultas A y C conservan su forma (consultas/ejecutar_consultas.py); solo cambia el municipio. La línea base
se obtiene forzando con `hint` el mismo plan que se midió sin índices: {$natural: 1} (COLLSCAN) para A y el índice
_id para C. Así no hay que borrar los índices, y el control compara contra medicion_antes.json.
"""
import argparse
import hashlib
import json
import os
import statistics
import sys
import time
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "consultas"))
sys.path.insert(0, str(RAIZ / "esquema"))
sys.path.insert(0, str(RAIZ / "indices"))

from ejecutar_consultas import CONSULTAS, resumir  # noqa: E402
from validadores import VALIDADORES  # noqa: E402
from crear_indices import INDICES  # noqa: E402

CONSULTA = {q["id"]: q for q in CONSULTAS}
NOMBRE_I1 = "manz_mun_edu4R_desc_id_pob1"
NOMBRE_VARIANTE = "manz_mun_edu4R_desc_id_VARIANTE_sin_pob1"
CLAVES_VARIANTE = [("municipio", 1), ("variables.EDU4_R", -1), ("_id", 1)]


def con_municipio(q, mun):
    """Misma consulta, con otro municipio (único parámetro que cambia)."""
    filtro = dict(q["filtro"])
    filtro["municipio"] = mun
    return filtro


def medir(db, q, filtro, hint=None):
    cmd = {"find": q["coleccion"], "filter": filtro}
    if q["orden"]:
        cmd["sort"] = dict(q["orden"])
    if q["limite"]:
        cmd["limit"] = q["limite"]
    if hint is not None:
        cmd["hint"] = hint
    m = resumir(db.command({"explain": cmd, "verbosity": "executionStats"}))
    cur = db[q["coleccion"]].find(filtro, {"_id": 1})
    if hint is not None:
        cur = cur.hint(list(hint.items()) if isinstance(hint, dict) else hint)
    if q["orden"]:
        cur = cur.sort(q["orden"])
    if q["limite"]:
        cur = cur.limit(q["limite"])
    ids = [d["_id"] for d in cur]
    m["resultados"] = len(ids)
    m["hash"] = hashlib.sha256("|".join(ids).encode()).hexdigest()[:12]
    return m


def lote(col, docs, n=2000):
    for i in range(0, len(docs), n):
        col.insert_many(docs[i:i + n], ordered=False)


def prueba_escritura(db, nombre, docs, reps):
    tmp = f"{nombre}_prueba_escritura"
    defs = [ix for ix in INDICES if ix["coleccion"] == nombre]
    r = {"sin_indices": [], "con_indices": [], "crear_despues": []}
    for k in range(reps):
        db.drop_collection(tmp)
        db.create_collection(tmp, validator=VALIDADORES[nombre], validationLevel="strict",
                             validationAction="error")
        t = time.perf_counter()
        lote(db[tmp], docs)
        r["sin_indices"].append(time.perf_counter() - t)
        t = time.perf_counter()
        for ix in defs:
            db[tmp].create_index(ix["claves"], name=ix["nombre"])
        r["crear_despues"].append(time.perf_counter() - t)
        db.drop_collection(tmp)
        db.create_collection(tmp, validator=VALIDADORES[nombre], validationLevel="strict",
                             validationAction="error")
        for ix in defs:
            db[tmp].create_index(ix["claves"], name=ix["nombre"])
        t = time.perf_counter()
        lote(db[tmp], docs)
        r["con_indices"].append(time.perf_counter() - t)
        db.drop_collection(tmp)
        print(f"  {nombre} repetición {k + 1}/{reps}: sin índices {r['sin_indices'][-1]:.1f} s · "
              f"con índices {r['con_indices'][-1]:.1f} s · crear después {r['crear_despues'][-1]:.1f} s")
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default="proyecto_gto")
    ap.add_argument("--repeticiones", type=int, default=3)
    a = ap.parse_args()

    from dotenv import load_dotenv
    from pymongo import MongoClient
    load_dotenv(".env")
    db = MongoClient(os.environ["MONGODB_URI"], serverSelectionTimeoutMS=20000)[a.db]
    nombres_idx = {i["name"] for i in db.manzanas.list_indexes()}
    if NOMBRE_I1 not in nombres_idx:
        sys.exit("Faltan los índices: ejecuta primero crear_indices.py")

    L = [f"# Pruebas adicionales de índices (decisión 22)\n",
         f"Ejecutadas el {datetime.now():%Y-%m-%d %H:%M} · MongoDB {db.client.server_info()['version']}.\n"]
    out = {"fecha": datetime.now().isoformat(timespec="seconds")}

    # ---- municipios: más pequeño, mediano, más grande y León -------------------------------
    cat = sorted(({"_id": m["_id"], "nombre": m["nombre"], "n": m["agregados"]["n_manzanas"]}
                  for m in db.municipios.find({"agregados.n_manzanas": {"$gt": 0}})), key=lambda m: m["n"])
    elegidos = {"más pequeño": cat[0], "mediano": cat[len(cat) // 2], "más grande": cat[-1]}
    if "020" not in {m["_id"] for m in elegidos.values()}:
        elegidos["León (020)"] = next(m for m in cat if m["_id"] == "020")
    L.append("Municipios usados: " + "; ".join(
        f"{k}: {m['nombre']} ({m['_id']}, {m['n']:,} manzanas)" for k, m in elegidos.items()) + ".\n")

    # ---- control: la línea base por hint reproduce la medición inicial -----------------------
    antes = json.loads((RAIZ / "indices" / "medicion_antes.json").read_text(encoding="utf-8"))
    ref = {c["id"]: c["metricas"] for c in antes["consultas"]}
    ctrl_a = medir(db, CONSULTA["A"], con_municipio(CONSULTA["A"], "020"), {"$natural": 1})
    ctrl_c = medir(db, CONSULTA["C"], con_municipio(CONSULTA["C"], "020"), {"_id": 1})
    ok_ctrl = (ctrl_a["totalDocsExamined"] == ref["A"]["totalDocsExamined"]
               and ctrl_c["totalDocsExamined"] == ref["C"]["totalDocsExamined"]
               and ctrl_a["hash"][:12] == ref["A"]["hash_resultados"][:12])
    L.append(f"**Control:** la línea base forzada con `hint` en León da {ctrl_a['totalDocsExamined']:,} documentos "
             f"(A) y {ctrl_c['totalDocsExamined']:,} (C); medición inicial: {ref['A']['totalDocsExamined']:,} y "
             f"{ref['C']['totalDocsExamined']:,}. {'Coinciden.' if ok_ctrl else '**NO coinciden: revisar antes de interpretar.**'}\n")
    out["control"] = {"ok": ok_ctrl}

    # ---- 2. municipios de distinto tamaño ----------------------------------------------------
    L += ["## 1. Municipios de distinto tamaño\n",
          "Línea base forzada (A: COLLSCAN con SORT; C: índice `_id`) frente al plan que elige el planificador con los índices.\n",
          "| Municipio | Manzanas | Consulta | Base: claves / docs | Con índices: plan | claves / docs | Devueltos | Resultados |",
          "|---|---|---|---|---|---|---|---|"]
    filas2 = []
    for etiqueta, m in elegidos.items():
        for qid, hint_base in (("A", {"$natural": 1}), ("C", {"_id": 1})):
            q = CONSULTA[qid]
            f = con_municipio(q, m["_id"])
            b = medir(db, q, f, hint_base)
            i = medir(db, q, f)
            igual = b["hash"] == i["hash"]
            filas2.append({"municipio": m["_id"], "n": m["n"], "q": qid, "base": b, "indice": i})
            L.append(f"| {m['nombre']} ({etiqueta}) | {m['n']:,} | {qid} | {b['totalKeysExamined']:,} / "
                     f"{b['totalDocsExamined']:,} | {i['etapa_principal']} ({i['indice_usado']})"
                     f"{' + SORT' if i['sort_independiente'] else ''} | {i['totalKeysExamined']:,} / "
                     f"{i['totalDocsExamined']:,} | {b['nReturned']:,} → {i['nReturned']:,} | "
                     f"{'idénticos' if igual else '**DIFIEREN**'} |")
    out["municipios"] = filas2

    # ---- 1. índice 1 con y sin POB1 -----------------------------------------------------------
    L += ["\n## 2. Índice 1 con y sin `variables.POB1` al final\n",
          "Misma consulta A; se fuerza cada índice con `hint`. La variante se crea y se borra al terminar.\n",
          "| Municipio | Índice | Claves | Documentos | Devueltos | Resultados |", "|---|---|---|---|---|---|"]
    filas1 = []
    db.manzanas.create_index(CLAVES_VARIANTE, name=NOMBRE_VARIANTE)
    try:
        for etiqueta, m in elegidos.items():
            f = con_municipio(CONSULTA["A"], m["_id"])
            r_full = medir(db, CONSULTA["A"], f, NOMBRE_I1)
            r_var = medir(db, CONSULTA["A"], f, NOMBRE_VARIANTE)
            igual = r_full["hash"] == r_var["hash"]
            filas1.append({"municipio": m["_id"], "completo": r_full, "sin_pob1": r_var})
            for nombre_ix, r in (("con POB1", r_full), ("sin POB1", r_var)):
                L.append(f"| {m['nombre']} ({etiqueta}) | {nombre_ix} | {r['totalKeysExamined']:,} | "
                         f"{r['totalDocsExamined']:,} | {r['nReturned']:,} | "
                         f"{'idénticos' if igual else '**DIFIEREN**'} |")
        tam = db.command("collStats", "manzanas")["indexSizes"]
        L.append(f"\nTamaño: con `POB1` {tam[NOMBRE_I1] / 1e6:.2f} MB; sin `POB1` {tam[NOMBRE_VARIANTE] / 1e6:.2f} MB.")
        out["indice1"] = {"filas": filas1, "tamano_mb": {"con_pob1": tam[NOMBRE_I1] / 1e6,
                                                          "sin_pob1": tam[NOMBRE_VARIANTE] / 1e6}}
    finally:
        db.manzanas.drop_index(NOMBRE_VARIANTE)
        print("variante sin POB1 borrada")

    # ---- 3. costo de escritura ----------------------------------------------------------------
    L += [f"\n## 3. Costo de escritura ({a.repeticiones} repeticiones)\n",
          "Inserción por lotes de 2,000 de los documentos reales en una colección temporal con el mismo validador. "
          "Incluye la latencia de red hacia Atlas, que no se separó.\n",
          "| Colección | Documentos | Sin índices (s) | Con índices ya creados (s) | Crear índices después (s) | Sin + crear después (s) |",
          "|---|---|---|---|---|---|"]
    out["escritura"] = {}
    for nombre in ("manzanas", "escuelas"):
        docs = list(db[nombre].find())
        r = prueba_escritura(db, nombre, docs, a.repeticiones)
        out["escritura"][nombre] = r
        mediana = {k: statistics.median(v) for k, v in r.items()}

        def rango(v):
            return f"{statistics.median(v):.1f} ({min(v):.1f}–{max(v):.1f})"
        L.append(f"| {nombre} | {len(docs):,} | {rango(r['sin_indices'])} | {rango(r['con_indices'])} | "
                 f"{rango(r['crear_despues'])} | {mediana['sin_indices'] + mediana['crear_despues']:.1f} |")
    L.append("\nCada celda: mediana (mínimo–máximo).")

    (RAIZ / "indices" / "pruebas_adicionales.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    (RAIZ / "indices" / "pruebas_adicionales.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    print("\n" + "\n".join(L))
    print("\nGuardado en PROYECTO/indices/pruebas_adicionales.md")


if __name__ == "__main__":
    main()
