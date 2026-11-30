#!/usr/bin/env python3
"""Crea (o con --borrar elimina) los tres índices secundarios de la estrategia de indexación
(ver indices/estrategia_de_indices.md) y deja constancia de su definición con getIndexes().

Uso (desde la raíz del repo, con MONGODB_URI en .env):
    python PROYECTO/indices/crear_indices.py            # crea y reporta
    python PROYECTO/indices/crear_indices.py --borrar   # vuelve al estado "sin índices secundarios"

Escribe PROYECTO/indices/indices_creados.json (definición y tamaño de cada índice).
"""
import argparse
import json
import os
from datetime import datetime
from pathlib import Path

INDICES = [
    {"coleccion": "manzanas", "nombre": "manz_mun_edu4R_desc_id_pob1",
     "claves": [("municipio", 1), ("variables.EDU4_R", -1), ("_id", 1), ("variables.POB1", 1)],
     "consultas": ["A"]},
    {"coleccion": "escuelas", "nombre": "esc_nivel_ubic_2dsphere",
     "claves": [("nivel", 1), ("ubicacion", "2dsphere")],
     "consultas": ["B1", "B2", "B3"]},
    {"coleccion": "manzanas", "nombre": "manz_mun_suprimidas_id",
     "claves": [("municipio", 1), ("variables_suprimidas", 1), ("_id", 1)],
     "consultas": ["C"]},
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default="proyecto_gto")
    ap.add_argument("--borrar", action="store_true")
    a = ap.parse_args()

    from dotenv import load_dotenv
    from pymongo import MongoClient
    load_dotenv(".env")
    db = MongoClient(os.environ["MONGODB_URI"], serverSelectionTimeoutMS=20000)[a.db]

    for ix in INDICES:
        existentes = {i["name"] for i in db[ix["coleccion"]].list_indexes()}
        if a.borrar:
            if ix["nombre"] in existentes:
                db[ix["coleccion"]].drop_index(ix["nombre"])
                print(f"borrado: {ix['coleccion']}.{ix['nombre']}")
        else:
            db[ix["coleccion"]].create_index(ix["claves"], name=ix["nombre"])
            print(f"creado:  {ix['coleccion']}.{ix['nombre']}  {ix['claves']}")

    informe = {"fecha": datetime.now().isoformat(timespec="seconds"), "db": a.db, "colecciones": {}}
    print("\ngetIndexes() y tamaño:")
    for col in ("manzanas", "escuelas"):
        s = db.command("collStats", col)
        lista = [{"name": i["name"], "key": dict(i["key"]),
                  "tamano_mb": round(s["indexSizes"].get(i["name"], 0) / 1e6, 2)}
                 for i in db[col].list_indexes()]
        informe["colecciones"][col] = {"indices": lista, "documentos": s["count"],
                                       "datos_mb": round(s["size"] / 1e6, 1),
                                       "indices_total_mb": round(s["totalIndexSize"] / 1e6, 2)}
        for i in lista:
            print(f"  {col:<9} {i['name']:<30} {str(i['key']):<70} {i['tamano_mb']:>6} MB")
        print(f"  {col:<9} total índices {informe['colecciones'][col]['indices_total_mb']} MB "
              f"(datos {informe['colecciones'][col]['datos_mb']} MB)")
    if not a.borrar:
        Path("PROYECTO/indices/indices_creados.json").write_text(
            json.dumps(informe, ensure_ascii=False, indent=2), encoding="utf-8")
        print("\nGuardado en PROYECTO/indices/indices_creados.json")


if __name__ == "__main__":
    main()
