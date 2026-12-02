#!/usr/bin/env python3
"""Crea (o con --borrar elimina) el índice 2dsphere de manzanas.centroide, derivado de la consulta G3
(ver decision_geoespacial.md). El índice 2dsphere de escuelas ya existe desde la semana 2 y no se toca.

Uso (desde la raíz del repo, con MONGODB_URI en .env):
    python PROYECTO/geoespacial/01_crear_indice_geo.py            # crea y reporta getIndexes()
    python PROYECTO/geoespacial/01_crear_indice_geo.py --borrar   # vuelve al estado anterior

Escribe PROYECTO/geoespacial/indice_geo_creado.json.
"""
import argparse
import json
import os
from datetime import datetime
from pathlib import Path

NOMBRE = "manz_centroide_2dsphere"
CLAVES = [("centroide", "2dsphere")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default="proyecto_gto")
    ap.add_argument("--borrar", action="store_true")
    a = ap.parse_args()

    from dotenv import load_dotenv
    from pymongo import MongoClient
    load_dotenv(".env")
    db = MongoClient(os.environ["MONGODB_URI"], serverSelectionTimeoutMS=20000)[a.db]
    col = db.manzanas
    existe = NOMBRE in {i["name"] for i in col.list_indexes()}

    if a.borrar:
        if existe:
            col.drop_index(NOMBRE)
        print(f"borrado: manzanas.{NOMBRE}" if existe else "no existía")
    else:
        if not existe:
            col.create_index(CLAVES, name=NOMBRE)
        print(f"{'ya existía' if existe else 'creado'}: manzanas.{NOMBRE}  {CLAVES}")

    s = db.command("collStats", "manzanas")
    informe = {"fecha": datetime.now().isoformat(timespec="seconds"), "indice": NOMBRE,
               "coleccion": "manzanas", "campo": "centroide", "consulta": ["G3"],
               "documentos_con_centroide": col.count_documents({"centroide.type": "Point"}),
               "tamano_mb": round(s["indexSizes"].get(NOMBRE, 0) / 1e6, 2),
               "getIndexes": [{"name": i["name"], "key": dict(i["key"]),
                               "version_2dsphere": i.get("2dsphereIndexVersion")} for i in col.list_indexes()]}
    print(json.dumps(informe, ensure_ascii=False, indent=2, default=str))
    (Path(__file__).resolve().parent / "indice_geo_creado.json").write_text(
        json.dumps(informe, ensure_ascii=False, indent=2, default=str), encoding="utf-8")


if __name__ == "__main__":
    main()
