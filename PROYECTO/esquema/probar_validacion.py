#!/usr/bin/env python3
"""Prueba los validadores contra MongoDB: ¿aceptan los documentos correctos y rechazan las
inconsistencias relevantes?

Trabaja en colecciones paralelas con sufijo `_prueba` (no toca las reales) y las borra al
terminar, salvo con --conservar. Escribe la evidencia en PROYECTO/esquema/resultados_validacion.md.

Uso (desde la raíz del repo, con MONGODB_URI en .env):
    python PROYECTO/esquema/probar_validacion.py
    python PROYECTO/esquema/probar_validacion.py --db proyecto_gto --conservar
"""
import argparse
import os
import sys
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "esquema"))
sys.path.insert(0, str(RAIZ / "datos"))

import sinteticos  # noqa: E402
from validadores import VALIDADORES, aplicar  # noqa: E402

SUFIJO = "_prueba"
CODIGO_VALIDACION = 121  # DocumentValidationFailed


def motivo(error) -> str:
    """Resume qué regla rechazó el documento, si el servidor lo informa (MongoDB 5.0 o más)."""
    try:
        reglas = error.details["errInfo"]["details"]["schemaRulesNotSatisfied"]
        partes = []
        for r in reglas:
            props = [p.get("propertyName", "") for p in r.get("propertiesNotSatisfied", [])]
            partes.append(r.get("operatorName", "") + (f" ({', '.join(props)})" if props else ""))
        return "; ".join(partes)
    except Exception:
        return ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default="proyecto_gto")
    ap.add_argument("--conservar", action="store_true", help="no borrar las colecciones de prueba")
    ap.add_argument("--salida", default="PROYECTO/esquema/resultados_validacion.md")
    a = ap.parse_args()

    from dotenv import load_dotenv
    from pymongo import MongoClient
    from pymongo.errors import BulkWriteError, WriteError

    load_dotenv(".env")
    db = MongoClient(os.environ["MONGODB_URI"], serverSelectionTimeoutMS=20000)[a.db]

    for nombre in VALIDADORES:
        db.drop_collection(nombre + SUFIJO)
    aplicar(db, SUFIJO)

    fallas = []
    filas_validos, filas_invalidos = [], []

    # 1) Los documentos correctos deben entrar
    for nombre, docs in sinteticos.validos().items():
        col = db[nombre + SUFIJO]
        aceptados, detalle = 0, ""
        try:
            aceptados = len(col.insert_many(docs, ordered=False).inserted_ids)
        except BulkWriteError as e:
            aceptados = e.details["nInserted"]
            detalle = f"{len(e.details['writeErrors'])} rechazados; primero: " \
                      f"{e.details['writeErrors'][0].get('errmsg', '')[:120]}"
        ok = aceptados == len(docs)
        filas_validos.append((nombre, len(docs), aceptados, ok, detalle))
        if not ok:
            fallas.append(f"{nombre}: se esperaba aceptar {len(docs)} y se aceptaron {aceptados}")

    # 2) Cada inconsistencia debe ser rechazada por el validador (código 121)
    for nombre, etiqueta, doc in sinteticos.invalidos():
        col = db[nombre + SUFIJO]
        try:
            col.insert_one(doc)
            resultado, ok, porque = "ACEPTADO (error)", False, ""
        except WriteError as e:
            ok = e.code == CODIGO_VALIDACION
            resultado = "rechazado" if ok else f"error {e.code}"
            porque = motivo(e) if ok else str(e)[:100]
        filas_invalidos.append((nombre, etiqueta, resultado, ok, porque))
        if not ok:
            fallas.append(f"{nombre}: '{etiqueta}' -> {resultado}")

    # 3) Evidencia
    n_ok_v = sum(1 for f in filas_validos if f[3])
    n_ok_i = sum(1 for f in filas_invalidos if f[3])
    total_v = sum(f[1] for f in filas_validos)
    acept_v = sum(f[2] for f in filas_validos)
    L = [f"# Resultados de la prueba de validación\n",
         f"Ejecutada el {datetime.now():%Y-%m-%d %H:%M} en la base `{a.db}` (colecciones `*{SUFIJO}`).\n",
         "## Documentos correctos (deben aceptarse)\n",
         "| Colección | Enviados | Aceptados | Resultado |", "|---|---|---|---|"]
    for nombre, n, ac, ok, det in filas_validos:
        L.append(f"| {nombre} | {n} | {ac} | {'ok' if ok else 'FALLA ' + det} |")
    L += ["", "## Inconsistencias (deben rechazarse)\n",
          "| Colección | Caso | Resultado | Regla que lo rechazó | Esperado |", "|---|---|---|---|---|"]
    for nombre, etiqueta, res, ok, porque in filas_invalidos:
        L.append(f"| {nombre} | {etiqueta} | {res} | {porque} | {'ok' if ok else 'FALLA'} |")
    L += ["", f"**Resumen:** {acept_v} de {total_v} documentos correctos aceptados; "
              f"{n_ok_i} de {len(filas_invalidos)} inconsistencias rechazadas.\n"]
    Path(a.salida).parent.mkdir(parents=True, exist_ok=True)
    Path(a.salida).write_text("\n".join(L) + "\n", encoding="utf-8")

    print("\n".join(L))
    if not a.conservar:
        for nombre in VALIDADORES:
            db.drop_collection(nombre + SUFIJO)
    if fallas:
        print("FALLAS:\n- " + "\n- ".join(fallas))
        sys.exit(1)
    print(f"Guardado en {a.salida}")


if __name__ == "__main__":
    main()
