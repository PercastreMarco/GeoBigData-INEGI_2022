#!/usr/bin/env python3
"""Semana 3, paso 3.1: comprueba que el avance de la semana 2 sigue ejecutable desde un estado conocido
y registra lo que pide la guía en 3.5 (documentos con geometría utilizable y getIndexes()).

Uso (desde la raíz del repo, con MONGODB_URI en .env):
    python PROYECTO/geoespacial/00_verificar_estado.py

Solo lee. Escribe PROYECTO/geoespacial/estado_inicial_s3.md.
"""
import argparse
import os
from datetime import datetime
from pathlib import Path

ESPERADO = {"manzanas": 58549, "escuelas": 6119, "municipios": 46}
LON, LAT = (-102.5, -99.0), (19.5, 22.2)
SALIDA = Path(__file__).resolve().parent / "estado_inicial_s3.md"


def punto_util(campo):
    """Filtro de un Point GeoJSON con dos coordenadas numéricas dentro de los intervalos globales."""
    return {f"{campo}.type": "Point", f"{campo}.coordinates": {"$type": "array"},
            f"{campo}.coordinates.0": {"$type": "number", "$gte": -180, "$lte": 180},
            f"{campo}.coordinates.1": {"$type": "number", "$gte": -90, "$lte": 90}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default="proyecto_gto")
    a = ap.parse_args()

    from dotenv import load_dotenv
    from pymongo import MongoClient
    load_dotenv(".env")
    db = MongoClient(os.environ["MONGODB_URI"], serverSelectionTimeoutMS=20000)[a.db]

    L = ["# Estado inicial de la semana 3\n",
         f"{datetime.now():%Y-%m-%d %H:%M} · MongoDB {db.client.server_info()['version']} · base `{a.db}`.\n",
         "## Colecciones y validadores\n", "| Colección | Documentos | Esperados | Validador | Nivel / acción |", "|---|---|---|---|---|"]
    ok = True
    info = {c["name"]: c for c in db.list_collections()}
    for col, esperado in ESPERADO.items():
        n = db[col].count_documents({})
        opt = info.get(col, {}).get("options", {})
        tiene = "$jsonSchema" in opt.get("validator", {})
        ok &= (n == esperado) and tiene
        L.append(f"| {col} | {n:,} | {esperado:,} | {'sí' if tiene else '**NO**'} | "
                 f"{opt.get('validationLevel', '-')} / {opt.get('validationAction', '-')} |")

    L += ["\n## Documentos con geometría utilizable\n",
          "Point con dos coordenadas numéricas, longitud en [−180, 180] y latitud en [−90, 90], además de estar dentro del rectángulo de Guanajuato.\n",
          "| Colección | Campo | Con geometría utilizable | Total | Fuera del rectángulo de Guanajuato |", "|---|---|---|---|---|"]
    for col, campo in (("manzanas", "centroide"), ("escuelas", "ubicacion")):
        util = db[col].count_documents(punto_util(campo))
        dentro = db[col].count_documents({**punto_util(campo),
                                           f"{campo}.coordinates.0": {"$gte": LON[0], "$lte": LON[1]},
                                           f"{campo}.coordinates.1": {"$gte": LAT[0], "$lte": LAT[1]}})
        total = db[col].count_documents({})
        ok &= (util == total)
        L.append(f"| {col} | {campo} | {util:,} | {total:,} | {util - dentro:,} |")

    ext = {}
    for col, campo in (("manzanas", "centroide"), ("escuelas", "ubicacion")):
        r = list(db[col].aggregate([{"$group": {"_id": None,
                "lon_min": {"$min": {"$arrayElemAt": [f"${campo}.coordinates", 0]}},
                "lon_max": {"$max": {"$arrayElemAt": [f"${campo}.coordinates", 0]}},
                "lat_min": {"$min": {"$arrayElemAt": [f"${campo}.coordinates", 1]}},
                "lat_max": {"$max": {"$arrayElemAt": [f"${campo}.coordinates", 1]}}}}]))[0]
        ext[col] = r
    L += ["\n## Extremos de coordenadas\n", "| Colección | lon mín | lon máx | lat mín | lat máx |", "|---|---|---|---|---|"]
    for col, r in ext.items():
        L.append(f"| {col} | {r['lon_min']:.5f} | {r['lon_max']:.5f} | {r['lat_min']:.5f} | {r['lat_max']:.5f} |")

    L += ["\n## getIndexes()\n"]
    for col in ("manzanas", "escuelas"):
        L += [f"**{col}**\n", "| Nombre | Claves |", "|---|---|"]
        for ix in db[col].list_indexes():
            L.append(f"| {ix['name']} | `{dict(ix['key'])}` |")
        L.append("")

    L.append(f"**Resultado:** {'el estado coincide con el esperado.' if ok else 'HAY DIFERENCIAS: revisar antes de continuar.'}")
    SALIDA.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
