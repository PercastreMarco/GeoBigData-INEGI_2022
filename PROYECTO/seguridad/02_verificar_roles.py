#!/usr/bin/env python3
"""Comprueba la matriz de roles con usuarios reales de Atlas: qué operaciones se permiten y cuáles se deniegan.

Variables de entorno (en .env, nunca en el código ni en la salida): MONGODB_URI_CONSULTA, MONGODB_URI_ANALISTA,
MONGODB_URI_CARGA. Si falta una, ese rol queda como "diseñado, no comprobado".

Las operaciones de escritura y de administración son inofensivas aun si se permitieran: los documentos de prueba son
inválidos (el validador los rechazaría con el código 121) y los filtros o colecciones no existen. Un rechazo del
validador (121) significa que el usuario SÍ tenía permiso de escribir; una denegación de autorización es el código 13 (MongoDB) o 8000 (Atlas).

Uso (desde la raíz del repo):
    python PROYECTO/seguridad/02_verificar_roles.py

Escribe seguridad/verificacion_roles.md.
"""
import os
import re
from datetime import datetime
from pathlib import Path

AQUI = Path(__file__).resolve().parent
DB = "proyecto_gto"
DOC_INVALIDO = {"_id": "PRUEBA_SEGURIDAD_NO_VALIDA"}


def op_find(col):
    return lambda db: db[col].find_one({}, {"_id": 1})


def op_agg(col):
    return lambda db: list(db[col].aggregate([{"$limit": 1}]))


def op_insert(col):
    return lambda db: db[col].insert_one(dict(DOC_INVALIDO))


def op_update(col):
    return lambda db: db[col].update_one({"_id": "NO_EXISTE_PRUEBA_SEGURIDAD"}, {"$set": {"meta.fuente": "x"}})


def op_indice(db):
    return db.escuelas.create_index([("nivel", 1), ("ubicacion", "2dsphere")], name="esc_nivel_ubic_2dsphere")


def op_drop(db):
    return db.drop_collection("coleccion_inexistente_prueba_seguridad")


def op_collmod(db):
    return db.command("collMod", "escuelas", validationLevel="strict")


OPS = [
    ("find en v_prioridades", op_find("v_prioridades")), ("find en v_escuelas", op_find("v_escuelas")),
    ("find en manzanas", op_find("manzanas")), ("find en escuelas", op_find("escuelas")),
    ("aggregate en municipios", op_agg("municipios")),
    ("insert en manzanas", op_insert("manzanas")), ("update en manzanas", op_update("manzanas")),
    ("crear índice en escuelas", op_indice), ("eliminar una colección", op_drop),
    ("cambiar el validador (collMod)", op_collmod),
]
# esperado: "P" permitido (incluye rechazo del validador, código 121), "D" denegado (código 13)
ESPERADO = {
    "consulta": dict(zip([o[0] for o in OPS], "PPDDDDDDDD")),
    "analista": dict(zip([o[0] for o in OPS], "PPPPPDDDDD")),
    "carga":    dict(zip([o[0] for o in OPS], "PPPPPPPDDD")),
}
DISENO = {"consulta": "`find` solo en las vistas", "analista": "`read` en la base", "carga": "`find`, `insert`, `update`"}


def limpiar(texto):
    texto = re.sub(r"mongodb(\+srv)?://\S+", "<uri>", str(texto))
    return texto.replace("\n", " ")[:90]


def ejecutar(db, op):
    from pymongo.errors import OperationFailure, WriteError, BulkWriteError
    try:
        op(db)
        return "P", "ok"
    except (OperationFailure, WriteError, BulkWriteError) as e:
        code = getattr(e, "code", None)
        if code is None and getattr(e, "details", None):
            code = e.details.get("code")
        texto = str(e)
        if code in (13, 8000) or "not allowed to do action" in texto or "not authorized" in texto:
            m = re.search(r"action \[(\w+)\] on \[([^\]]+)\]", texto)
            return "D", (f"denegado ({code}): acción {m.group(1)} sobre {m.group(2)}" if m else f"denegado ({code})")
        if code == 121:
            return "P", "autorizado; el validador rechazó el documento de prueba (121)"
        return "?", f"código {code}: {limpiar(e)}"


def main():
    from dotenv import load_dotenv
    from pymongo import MongoClient
    load_dotenv(".env")
    L = ["# Verificación de roles\n", f"{datetime.now():%Y-%m-%d %H:%M}. P = permitido, D = denegado.\n",
         "| Rol | Diseño de privilegios | Estado |", "|---|---|---|"]
    detalle = []
    for rol in ("consulta", "analista", "carga"):
        uri = os.environ.get(f"MONGODB_URI_{rol.upper()}")
        if not uri:
            L.append(f"| {rol} | {DISENO[rol]} | **diseñado, no comprobado** (falta `MONGODB_URI_{rol.upper()}`) |")
            continue
        db = MongoClient(uri, serverSelectionTimeoutMS=15000)[DB]
        filas, fallas = [], 0
        for nombre, op in OPS:
            obs, nota = ejecutar(db, op)
            esp = ESPERADO[rol][nombre]
            fallas += obs != esp
            filas.append(f"| {nombre} | {esp} | {obs} | {nota} | {'sí' if obs == esp else '**NO**'} |")
        L.append(f"| {rol} | {DISENO[rol]} | **comprobado**: {len(OPS) - fallas} de {len(OPS)} coinciden con lo esperado |")
        detalle += [f"\n## Rol `{rol}`\n", "| Operación | Esperado | Observado | Detalle | Coincide |", "|---|---|---|---|---|"] + filas
        if rol == "consulta":
            ej = db.v_prioridades.find_one()
            detalle += ["", f"Salida protegida: un documento de `v_prioridades` solo trae los campos {list(ej)} "
                        f"(riesgo: {list(ej['riesgo'])}); en la vista hay {db.v_prioridades.count_documents({}):,} manzanas."]
    texto = "\n".join(L + detalle) + "\n"
    (AQUI / "verificacion_roles.md").write_text(texto, encoding="utf-8")
    print(texto)


if __name__ == "__main__":
    main()
