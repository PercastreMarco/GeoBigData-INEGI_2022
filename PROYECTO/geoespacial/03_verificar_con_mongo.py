#!/usr/bin/env python3
"""G4: contrasta la `cobertura_escolar` guardada con `$geoNear` de MongoDB en una muestra de manzanas.

Para cada manzana de la muestra y cada nivel compara contra el servidor:
  - distancia a la escuela más cercana (tolerancia 1 m) y su id (un empate de distancia no cuenta como error);
  - número de escuelas dentro del radio (`$geoNear` con maxDistance);
  - distancia a la escuela de nivel `mixta` más cercana.

Uso (desde la raíz del repo, con MONGODB_URI en .env):
    python PROYECTO/geoespacial/03_verificar_con_mongo.py [--n 200] [--semilla 2026]

Solo lee. Escribe PROYECTO/geoespacial/cobertura_verificacion.md.
"""
import argparse
import os
import random
from datetime import datetime
from pathlib import Path

NIVELES = ("preescolar", "primaria", "secundaria")
TOL_M = 1.0


def geonear(db, punto, nivel, radio=None):
    et = {"near": {"type": "Point", "coordinates": punto}, "distanceField": "d", "spherical": True,
          "query": {"nivel": nivel}}
    if radio:
        et["maxDistance"] = radio
    return et


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default="proyecto_gto")
    ap.add_argument("--n", type=int, default=200)
    ap.add_argument("--semilla", type=int, default=2026)
    a = ap.parse_args()

    from dotenv import load_dotenv
    from pymongo import MongoClient
    load_dotenv(".env")
    db = MongoClient(os.environ["MONGODB_URI"], serverSelectionTimeoutMS=20000)[a.db]

    ids = db.manzanas.distinct("_id")
    rng = random.Random(a.semilla)
    muestra = set(rng.sample(ids, a.n))
    # los casos extremos también se verifican: la manzana más lejana de cada nivel y la más cercana
    for nivel in NIVELES:
        for orden in (-1, 1):
            d = db.manzanas.find_one({f"cobertura_escolar.{nivel}.mas_cercana": {"$exists": True}}, {"_id": 1},
                                     sort=[(f"cobertura_escolar.{nivel}.mas_cercana.dist_m", orden)])
            muestra.add(d["_id"])

    comparaciones = {"distancia": 0, "id": 0, "conteo": 0, "mixta": 0}
    fallas = {k: [] for k in comparaciones}
    empates = 0
    for k, mid in enumerate(sorted(muestra), 1):
        m = db.manzanas.find_one({"_id": mid}, {"centroide": 1, "cobertura_escolar": 1})
        p = m["centroide"]["coordinates"]
        for nivel in NIVELES:
            c = m["cobertura_escolar"][nivel]
            r = list(db.escuelas.aggregate([{"$geoNear": geonear(db, p, nivel)}, {"$limit": 1}]))
            comparaciones["distancia"] += 1
            if abs(r[0]["d"] - c["mas_cercana"]["dist_m"]) > TOL_M:
                fallas["distancia"].append((mid, nivel, c["mas_cercana"]["dist_m"], round(r[0]["d"], 1)))
            comparaciones["id"] += 1
            if r[0]["_id"] != c["mas_cercana"]["escuela_id"]:
                if abs(r[0]["d"] - c["mas_cercana"]["dist_m"]) <= 0.1:
                    empates += 1  # dos escuelas a la misma distancia
                else:
                    fallas["id"].append((mid, nivel, c["mas_cercana"]["escuela_id"], r[0]["_id"]))
            n = list(db.escuelas.aggregate([{"$geoNear": geonear(db, p, nivel, c["radio_m"])}, {"$count": "n"}]))
            n = n[0]["n"] if n else 0
            comparaciones["conteo"] += 1
            if n != c["n_en_radio"]:
                fallas["conteo"].append((mid, nivel, c["n_en_radio"], n))
            if "mixta" in c:
                rm = list(db.escuelas.aggregate([{"$geoNear": geonear(db, p, "mixta")}, {"$limit": 1}]))
                comparaciones["mixta"] += 1
                if abs(rm[0]["d"] - c["mixta"]["dist_m"]) > TOL_M:
                    fallas["mixta"].append((mid, nivel, c["mixta"]["dist_m"], round(rm[0]["d"], 1)))
        if k % 50 == 0:
            print(f"  {k}/{len(muestra)} manzanas verificadas")

    L = ["# Verificación de la cobertura escolar contra `$geoNear` (G4)\n",
         f"{datetime.now():%Y-%m-%d %H:%M} · MongoDB {db.client.server_info()['version']} · "
         f"{len(muestra)} manzanas ({a.n} al azar con semilla {a.semilla} más las más cercanas y más lejanas de cada nivel) × 3 niveles.\n",
         f"Consulta por nivel: `[{{$geoNear: {{near: centroide, distanceField: 'd', spherical: true, query: {{nivel}}}}}}, {{$limit: 1}}]`; "
         "para el conteo se añade `maxDistance` igual al radio y `$count`. Índice usado: `esc_nivel_ubic_2dsphere`.\n",
         "| Comparación | Hechas | Discrepancias | Criterio |", "|---|---|---|---|",
         f"| Distancia a la más cercana | {comparaciones['distancia']} | {len(fallas['distancia'])} | diferencia mayor de {TOL_M} m |",
         f"| Id de la más cercana | {comparaciones['id']} | {len(fallas['id'])} | distinto id con distancia distinta (empates de distancia aparte: {empates}) |",
         f"| Escuelas dentro del radio | {comparaciones['conteo']} | {len(fallas['conteo'])} | conteo distinto |",
         f"| Distancia a la mixta más cercana | {comparaciones['mixta']} | {len(fallas['mixta'])} | diferencia mayor de {TOL_M} m |"]
    for k, v in fallas.items():
        if v:
            L += [f"\n**Discrepancias de {k}** (manzana, nivel, guardado, servidor):\n"] + [f"- {x}" for x in v[:20]]
    total = sum(len(v) for v in fallas.values())
    L.append(f"\n**Resultado:** {'sin discrepancias.' if total == 0 else f'{total} discrepancias: revisar antes de usar la cobertura.'}")
    texto = "\n".join(L) + "\n"
    (Path(__file__).resolve().parent / "cobertura_verificacion.md").write_text(texto, encoding="utf-8")
    print("\n" + texto)


if __name__ == "__main__":
    main()
