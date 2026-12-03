#!/usr/bin/env python3
"""Agrega a las escuelas ya cargadas el campo derivado `nombre_busqueda` (sin acentos, en minúsculas, con espacio
entre letras y dígitos) y actualiza el validador. El nombre original no se modifica. Si se recarga con
scripts/01_cargar_datos.py, el cargador ya lo crea y este paso no es necesario.

Uso (desde la raíz del repo, con MONGODB_URI de un usuario administrador en .env):
    python PROYECTO/busqueda/00_agregar_nombre_busqueda.py
"""
import os
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "esquema"))
from normalizar import normalizar_nombre  # noqa: E402
from validadores import aplicar  # noqa: E402


def main():
    from dotenv import load_dotenv
    from pymongo import MongoClient, UpdateOne
    load_dotenv(".env")
    db = MongoClient(os.environ["MONGODB_URI"], serverSelectionTimeoutMS=20000)["proyecto_gto"]
    aplicar(db)
    ops = [UpdateOne({"_id": d["_id"]}, {"$set": {"nombre_busqueda": normalizar_nombre(d["nombre"])}})
           for d in db.escuelas.find({}, {"nombre": 1})]
    r = db.escuelas.bulk_write(ops, ordered=False)
    n = db.escuelas.count_documents({"nombre_busqueda": {"$exists": True}})
    print(f"actualizadas {r.modified_count:,} de {len(ops):,}; con `nombre_busqueda`: {n:,}")
    ej = db.escuelas.find_one({"nombre": {"$regex": "PRIMAR.A MOISES SAENZ GARZA"}}, {"nombre": 1, "nombre_busqueda": 1})
    print("ejemplo:", ej)


if __name__ == "__main__":
    main()
