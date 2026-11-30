#!/usr/bin/env python3
"""Ejecuta las tres consultas de consultas/patrones_de_consulta.md con explain("executionStats")
y guarda las métricas. Misma forma de consulta antes y después de indexar.

Uso (desde la raíz del repo, con MONGODB_URI en .env):
    python PROYECTO/consultas/ejecutar_consultas.py --etapa antes      # sin índices secundarios
    python PROYECTO/consultas/ejecutar_consultas.py --etapa despues    # con los índices creados

Escribe PROYECTO/indices/medicion_<etapa>.json. La etapa "antes" se niega a correr si ya hay
índices secundarios, para que la medición parta de un estado conocido (--forzar la omite).
Métricas: etapa principal del plan, índice usado, etapa SORT independiente, nReturned,
totalKeysExamined, totalDocsExamined, y el hash del conjunto de resultados para comprobar que
no cambia entre etapas. El tiempo (mediana de 5 ejecuciones) se anota solo como dato complementario.
"""
import argparse
import hashlib
import json
import os
import statistics
import time
from datetime import datetime
from pathlib import Path

RADIO_TIERRA_M = 6378100.0

# ---- Las consultas: NO modificar su forma entre etapas ----------------------------------
CONSULTAS = [
    {"id": "A", "nombre": "Ranking de manzanas con mayor inasistencia preescolar (León)",
     "coleccion": "manzanas",
     "filtro": {"municipio": "020", "variables.EDU4_R": {"$gte": 0}, "variables.POB1": {"$gte": 50}},
     "orden": [("variables.EDU4_R", -1), ("_id", 1)], "limite": 50, "ordenado": True},
    {"id": "B1", "nombre": "Escuelas primarias a 1 km de un punto (León)", "coleccion": "escuelas",
     "filtro": {"nivel": "primaria", "ubicacion": {"$geoWithin": {"$centerSphere": [[-101.6827, 21.1221], 1000 / RADIO_TIERRA_M]}}},
     "orden": None, "limite": 0, "ordenado": False},
    {"id": "B2", "nombre": "Escuelas primarias a 1 km de un punto (Celaya)", "coleccion": "escuelas",
     "filtro": {"nivel": "primaria", "ubicacion": {"$geoWithin": {"$centerSphere": [[-100.8157, 20.5235], 1000 / RADIO_TIERRA_M]}}},
     "orden": None, "limite": 0, "ordenado": False},
    {"id": "B3", "nombre": "Escuelas primarias a 1 km de un punto (Irapuato)", "coleccion": "escuelas",
     "filtro": {"nivel": "primaria", "ubicacion": {"$geoWithin": {"$centerSphere": [[-101.3563, 20.6767], 1000 / RADIO_TIERRA_M]}}},
     "orden": None, "limite": 0, "ordenado": False},
    {"id": "C", "nombre": "Manzanas de León con EDU10 suprimida", "coleccion": "manzanas",
     "filtro": {"municipio": "020", "variables_suprimidas": "EDU10"},
     "orden": [("_id", 1)], "limite": 0, "ordenado": True},
]
# -----------------------------------------------------------------------------------------


def etapas_del_plan(plan, acumulado=None):
    """Lista (en orden de aparición) las etapas de un plan de ejecución, clásico o SBE."""
    acumulado = [] if acumulado is None else acumulado
    if not isinstance(plan, dict):
        return acumulado
    if "queryPlan" in plan:
        return etapas_del_plan(plan["queryPlan"], acumulado)
    if "stage" in plan:
        acumulado.append({"stage": plan["stage"], "indexName": plan.get("indexName")})
    for clave in ("inputStage", "thenStage", "elseStage"):
        if clave in plan:
            etapas_del_plan(plan[clave], acumulado)
    for sub in plan.get("inputStages", []):
        etapas_del_plan(sub, acumulado)
    return acumulado


def resumir(explicacion):
    plan = explicacion["queryPlanner"]["winningPlan"]
    etapas = etapas_del_plan(plan)
    nombres = [e["stage"] for e in etapas]
    acceso = next((n for n in nombres if n in ("COLLSCAN", "IXSCAN", "GEO_NEAR_2DSPHERE", "EXPRESS_IXSCAN")), "?")
    indice = next((e["indexName"] for e in etapas if e.get("indexName")), None)
    st = explicacion["executionStats"]
    return {"etapa_principal": acceso, "indice_usado": indice,
            "sort_independiente": any(n.startswith("SORT") for n in nombres),
            "etapas": nombres, "nReturned": st["nReturned"],
            "totalKeysExamined": st["totalKeysExamined"], "totalDocsExamined": st["totalDocsExamined"],
            "executionTimeMillis": st.get("executionTimeMillis")}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--etapa", required=True, choices=["antes", "despues"])
    ap.add_argument("--db", default="proyecto_gto")
    ap.add_argument("--forzar", action="store_true")
    ap.add_argument("--repeticiones", type=int, default=5)
    a = ap.parse_args()

    from dotenv import load_dotenv
    from pymongo import MongoClient
    load_dotenv(".env")
    db = MongoClient(os.environ["MONGODB_URI"], serverSelectionTimeoutMS=20000)[a.db]
    version = db.client.server_info()["version"]

    indices = {c: [dict(i) for i in db[c].list_indexes()] for c in ("manzanas", "escuelas")}
    secundarios = {c: [i["name"] for i in lst if i["name"] != "_id_"] for c, lst in indices.items()}
    if a.etapa == "antes" and any(secundarios.values()) and not a.forzar:
        raise SystemExit(f"Hay índices secundarios {secundarios}: la medición 'antes' exige un estado sin ellos. "
                         "Bórralos (indices/crear_indices.py --borrar) o usa --forzar.")
    if a.etapa == "despues" and not any(secundarios.values()):
        raise SystemExit("No hay índices secundarios: crea los índices antes de medir 'despues'.")

    salida = {"etapa": a.etapa, "fecha": datetime.now().isoformat(timespec="seconds"),
              "mongodb": version, "db": a.db,
              "documentos": {c: db[c].estimated_document_count() for c in ("manzanas", "escuelas")},
              "indices": {c: [{"name": i["name"], "key": dict(i["key"])} for i in lst]
                          for c, lst in indices.items()},
              "consultas": []}

    for q in CONSULTAS:
        cmd = {"find": q["coleccion"], "filter": q["filtro"]}
        if q["orden"]:
            cmd["sort"] = dict(q["orden"])
        if q["limite"]:
            cmd["limit"] = q["limite"]
        explicacion = db.command({"explain": cmd, "verbosity": "executionStats"})
        metricas = resumir(explicacion)

        def ejecutar():
            cur = db[q["coleccion"]].find(q["filtro"], {"_id": 1})
            if q["orden"]:
                cur = cur.sort(q["orden"])
            if q["limite"]:
                cur = cur.limit(q["limite"])
            return [d["_id"] for d in cur]

        tiempos, ids = [], None
        for _ in range(a.repeticiones):
            t0 = time.perf_counter()
            ids = ejecutar()
            tiempos.append((time.perf_counter() - t0) * 1000)
        ids_cmp = ids if q["ordenado"] else sorted(ids)
        metricas.update({
            "resultados": len(ids),
            "hash_resultados": hashlib.sha256("|".join(ids_cmp).encode()).hexdigest()[:16],
            "primeros_ids": ids_cmp[:3],
            "tiempo_mediano_ms": round(statistics.median(tiempos), 1)})
        salida["consultas"].append({"id": q["id"], "nombre": q["nombre"], "coleccion": q["coleccion"],
                                    "metricas": metricas})
        print(f"{q['id']:>3} {metricas['etapa_principal']:<9} idx={metricas['indice_usado'] or '-':<32} "
              f"sort={'sí' if metricas['sort_independiente'] else 'no':<3} ret={metricas['nReturned']:>5} "
              f"claves={metricas['totalKeysExamined']:>6} docs={metricas['totalDocsExamined']:>6} "
              f"{metricas['tiempo_mediano_ms']:>7} ms")

    ruta = Path(f"PROYECTO/indices/medicion_{a.etapa}.json")
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(salida, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nGuardado en {ruta}")


if __name__ == "__main__":
    main()
