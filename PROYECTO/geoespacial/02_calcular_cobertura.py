#!/usr/bin/env python3
"""Calcula `cobertura_escolar` de cada manzana y la escribe en MongoDB (decisiones 17, 25 y 26).

Para cada manzana y nivel (preescolar, primaria, secundaria):
  - radio_m: 1000 (preescolar y primaria) o 3000 (secundaria);
  - n_en_radio: escuelas de ese nivel a distancia <= radio;
  - mas_cercana: escuela más cercana de ese nivel y su distancia en metros;
  - mixta: escuelas de nivel "mixta" dentro del radio y distancia a la más cercana (sensibilidad).
Las distancias son en línea recta sobre una esfera de radio 6,378,100 m, igual que las consultas
espaciales de MongoDB (no son tiempo de viaje). El cálculo es local (árbol de búsqueda, haversine)
y 03_verificar_con_mongo.py lo contrasta con $geoNear en una muestra.

Uso (desde la raíz del repo, con MONGODB_URI en .env; requiere scikit-learn):
    python PROYECTO/geoespacial/02_calcular_cobertura.py              # calcula, escribe y reporta
    python PROYECTO/geoespacial/02_calcular_cobertura.py --sin-escribir

Escribe PROYECTO/geoespacial/cobertura_reporte.md y .json. Idempotente: repetirlo reemplaza el campo.
"""
import argparse
import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "esquema"))

R_TIERRA_M = 6_378_100.0
RADIOS = {"preescolar": 1000, "primaria": 1000, "secundaria": 3000}
BANDAS = [(0, 500), (500, 1000), (1000, 2000), (2000, 3000), (3000, float("inf"))]


def rad(lonlat):
    """[[lon, lat], ...] en grados -> [[lat, lon], ...] en radianes (orden que usa haversine)."""
    a = np.asarray(lonlat, dtype=float)
    return np.radians(a[:, ::-1])


def cobertura_por_nivel(manz_lonlat, esc_lonlat, radio_m):
    """Devuelve (indice de la escuela más cercana, distancia en m, conteo dentro del radio).
    Si no hay escuelas: (-1, nan, 0)."""
    from sklearn.neighbors import BallTree
    n = len(manz_lonlat)
    if len(esc_lonlat) == 0:
        return np.full(n, -1), np.full(n, np.nan), np.zeros(n, dtype=int)
    arbol = BallTree(rad(esc_lonlat), metric="haversine")
    q = rad(manz_lonlat)
    d, i = arbol.query(q, k=1)
    cuenta = arbol.query_radius(q, r=radio_m / R_TIERRA_M, count_only=True)
    return i[:, 0], d[:, 0] * R_TIERRA_M, cuenta


def construir(manz_ids, manz_lonlat, escuelas):
    """escuelas: lista de dicts con _id, nivel, lon, lat. Devuelve {manzana_id: cobertura_escolar}
    y un dict de arreglos por nivel para el reporte."""
    por_nivel = {}
    for nivel in list(RADIOS) + ["mixta"]:
        e = [x for x in escuelas if x["nivel"] == nivel]
        por_nivel[nivel] = ([x["_id"] for x in e], np.array([[x["lon"], x["lat"]] for x in e]).reshape(-1, 2))
    docs = {m: {} for m in manz_ids}
    arreglos = {}
    for nivel, radio in RADIOS.items():
        ids, xy = por_nivel[nivel]
        i, d, c = cobertura_por_nivel(manz_lonlat, xy, radio)
        i_m, d_m, c_m = cobertura_por_nivel(manz_lonlat, por_nivel["mixta"][1], radio)
        arreglos[nivel] = {"dist": d, "n": c, "n_mixta": c_m, "dist_mixta": d_m}
        for k, m in enumerate(manz_ids):
            nodo = {"radio_m": radio, "n_en_radio": int(c[k])}
            if i[k] >= 0:
                nodo["mas_cercana"] = {"escuela_id": ids[i[k]], "dist_m": round(float(d[k]), 1)}
            if i_m[k] >= 0:
                nodo["mixta"] = {"n_en_radio": int(c_m[k]), "dist_m": round(float(d_m[k]), 1)}
            docs[m][nivel] = nodo
    return docs, arreglos


def reporte(arreglos, municipios_de, n_manz):
    L = ["# Cobertura escolar por manzana\n",
         f"Calculada el {datetime.now():%Y-%m-%d %H:%M} para {n_manz:,} manzanas. Distancia en línea recta sobre esfera "
         f"(R = 6,378,100 m). Radios: preescolar y primaria 1,000 m; secundaria 3,000 m (decisión 26).\n",
         "## Manzanas por banda de distancia a la escuela más cercana del nivel\n",
         "| Nivel | " + " | ".join(f"{a}–{b if b != float('inf') else '+'} m" for a, b in BANDAS) + " | Sin escuela de ese nivel en el radio | Sin escuela de nivel ni mixta en el radio |",
         "|---|" + "---|" * (len(BANDAS) + 2)]
    out = {}
    for nivel, a in arreglos.items():
        d = a["dist"]
        cont = [int(((d >= lo) & (d < hi)).sum()) for lo, hi in BANDAS]
        sin = int((a["n"] == 0).sum())
        sin_m = int(((a["n"] == 0) & (a["n_mixta"] == 0)).sum())
        out[nivel] = {"bandas": cont, "sin_cobertura": sin, "sin_cobertura_ni_mixta": sin_m,
                      "mediana_m": float(np.nanmedian(d)), "p90_m": float(np.nanpercentile(d, 90))}
        L.append(f"| {nivel} | " + " | ".join(f"{c:,} ({100 * c / n_manz:.1f}%)" for c in cont)
                 + f" | {sin:,} ({100 * sin / n_manz:.1f}%) | {sin_m:,} ({100 * sin_m / n_manz:.1f}%) |")
    L += ["\n## Distancia a la escuela más cercana (m)\n", "| Nivel | Mediana | Percentil 90 | Máxima |", "|---|---|---|---|"]
    for nivel, a in arreglos.items():
        L.append(f"| {nivel} | {out[nivel]['mediana_m']:,.0f} | {out[nivel]['p90_m']:,.0f} | {np.nanmax(a['dist']):,.0f} |")
    L.append("\nLa columna \"sin escuela de ese nivel en el radio\" es la brecha de cobertura de la pregunta 1. "
             "La siguiente muestra cuánto se reduce si las escuelas de nivel `mixta` se cuentan como cobertura "
             "(sensibilidad de la decisión 17). Estas cifras son manzanas, no población: la población expuesta "
             "se calcula en la semana 4 con sus denominadores y la supresión del SCINCE.")
    return "\n".join(L) + "\n", out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default="proyecto_gto")
    ap.add_argument("--sin-escribir", action="store_true")
    a = ap.parse_args()

    from dotenv import load_dotenv
    from pymongo import MongoClient, UpdateOne
    from validadores import aplicar
    load_dotenv(".env")
    db = MongoClient(os.environ["MONGODB_URI"], serverSelectionTimeoutMS=20000)[a.db]

    t0 = time.perf_counter()
    manz = list(db.manzanas.find({}, {"centroide.coordinates": 1, "municipio": 1}))
    esc = [{"_id": e["_id"], "nivel": e["nivel"], "lon": e["ubicacion"]["coordinates"][0],
            "lat": e["ubicacion"]["coordinates"][1]} for e in db.escuelas.find({}, {"nivel": 1, "ubicacion": 1})]
    print(f"leídas {len(manz):,} manzanas y {len(esc):,} escuelas ({time.perf_counter() - t0:.1f} s)")

    ids = [m["_id"] for m in manz]
    xy = np.array([m["centroide"]["coordinates"] for m in manz])
    t1 = time.perf_counter()
    docs, arreglos = construir(ids, xy, esc)
    print(f"cobertura calculada ({time.perf_counter() - t1:.1f} s)")

    texto, resumen = reporte(arreglos, {m["_id"]: m["municipio"] for m in manz}, len(manz))
    resumen["escuelas_por_nivel"] = {n: sum(1 for e in esc if e["nivel"] == n) for n in list(RADIOS) + ["mixta"]}
    resumen["fecha"] = datetime.now().isoformat(timespec="seconds")

    if not a.sin_escribir:
        aplicar(db)  # actualiza el validador (campo `mixta`); no revalida lo ya guardado
        t2 = time.perf_counter()
        for i in range(0, len(ids), 1000):
            db.manzanas.bulk_write([UpdateOne({"_id": m}, {"$set": {"cobertura_escolar": docs[m]}})
                                    for m in ids[i:i + 1000]], ordered=False)
        n = db.manzanas.count_documents({"cobertura_escolar": {"$exists": True}})
        print(f"escritas {n:,} manzanas ({time.perf_counter() - t2:.1f} s)")
        resumen["manzanas_con_cobertura"] = n

    (Path(__file__).resolve().parent / "cobertura_reporte.md").write_text(texto, encoding="utf-8")
    (Path(__file__).resolve().parent / "cobertura_reporte.json").write_text(
        json.dumps(resumen, ensure_ascii=False, indent=2), encoding="utf-8")
    print("\n" + texto)


if __name__ == "__main__":
    main()
