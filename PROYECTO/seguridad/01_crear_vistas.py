#!/usr/bin/env python3
"""Crea las vistas de solo lectura para el rol de consulta (minimización y generalización).

v_prioridades (sobre manzanas): solo manzanas con datos educativos publicados; sin `variables`, `variables_suprimidas`,
`cobertura_escolar` ni `meta`; centroide redondeado a 3 decimales (unos 110 m) y riesgo con 2 decimales.
v_escuelas (sobre escuelas): sin `manzana_id`, `scian`, `per_ocu` ni `meta`.

Uso (desde la raíz del repo, con MONGODB_URI de un usuario administrador en .env):
    python PROYECTO/seguridad/01_crear_vistas.py            # crea o recrea las vistas
    python PROYECTO/seguridad/01_crear_vistas.py --borrar

Escribe seguridad/vistas_creadas.md.
"""
import argparse
import os
from datetime import datetime
from pathlib import Path

AQUI = Path(__file__).resolve().parent
EDU6 = ["EDU1", "EDU4", "EDU7", "EDU10", "EDU13", "EDU16"]


def redondeo(campo, n=3):
    return {"$round": [campo, n]}


VISTAS = {
    "v_prioridades": ("manzanas", [
        {"$match": {"riesgo": {"$exists": True}, "$or": [{f"variables.{v}": {"$exists": True}} for v in EDU6]}},
        {"$project": {
            "municipio": 1,
            "centroide": {"type": {"$literal": "Point"},
                          "coordinates": [redondeo({"$arrayElemAt": ["$centroide.coordinates", 0]}),
                                          redondeo({"$arrayElemAt": ["$centroide.coordinates", 1]})]},
            "riesgo": {"indice": redondeo("$riesgo.indice", 2), "indice_min": redondeo("$riesgo.indice_min", 2),
                       "indice_max": redondeo("$riesgo.indice_max", 2), "version": "$riesgo.version"}}}]),
    "v_escuelas": ("escuelas", [
        {"$project": {"nombre": 1, "nivel": 1, "sostenimiento": 1, "municipio": 1, "ubicacion": 1}}]),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default="proyecto_gto")
    ap.add_argument("--borrar", action="store_true")
    a = ap.parse_args()

    from dotenv import load_dotenv
    from pymongo import MongoClient
    load_dotenv(".env")
    db = MongoClient(os.environ["MONGODB_URI"], serverSelectionTimeoutMS=20000)[a.db]
    for nombre in VISTAS:
        if nombre in db.list_collection_names():
            db.drop_collection(nombre)
    if a.borrar:
        print("vistas borradas")
        return
    L = ["# Vistas para el rol de consulta\n", f"{datetime.now():%Y-%m-%d %H:%M} · MongoDB {db.client.server_info()['version']}.\n",
         "| Vista | Sobre | Documentos | Campos que expone | Campos omitidos |", "|---|---|---|---|---|"]
    omitidos = {"v_prioridades": "`variables`, `variables_suprimidas`, `cobertura_escolar`, `riesgo.componentes`, `riesgo.corrida_id`, `meta`",
                "v_escuelas": "`manzana_id`, `scian`, `per_ocu`, `meta`"}
    for nombre, (origen, pipeline) in VISTAS.items():
        db.command({"create": nombre, "viewOn": origen, "pipeline": pipeline})
        n = db[nombre].count_documents({})
        ejemplo = db[nombre].find_one()
        campos = ", ".join(f"`{k}`" for k in ejemplo)
        L.append(f"| {nombre} | {origen} | {n:,} de {db[origen].estimated_document_count():,} | {campos} | {omitidos[nombre]} |")
        print(f"{nombre}: {n:,} documentos; campos: {list(ejemplo)}")
        if nombre == "v_prioridades":
            L_ej = ejemplo
    L += ["", "Documento de ejemplo de `v_prioridades` (el centroide original tiene 8 decimales; aquí 3):", "", "```", str(L_ej), "```", "",
          "Las vistas se leen con `find` y `aggregate`; no se pueden escribir. `$near` y `$geoNear` no funcionan sobre vistas; "
          "`$geoWithin` sí, pero sobre el centroide ya redondeado y sin usar el índice 2dsphere de la colección."]
    (AQUI / "vistas_creadas.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n" + "\n".join(L))


if __name__ == "__main__":
    main()
