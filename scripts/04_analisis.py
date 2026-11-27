"""Fase 1 - Análisis: réplica del notebook (KMeans + farmacias a 1500 m).

Lee los Parquet locales (entrada original en metros, LCC), ejecuta el mismo análisis que el
notebook (celdas 24-30 y 44), compara con los valores del notebook
(config/referencia_notebook_ags.yaml) y guarda la corrida en MongoDB Atlas
(corridas, resultados_manzanas, resultados_clusters), verificándola con el $group del
documento de esquema (sección 6.1).

Uso (raíz del repo, .venv activo, clúster de Atlas activo):
    python scripts/04_analisis.py                # analiza, compara y guarda en Mongo
    python scripts/04_analisis.py --sin-mongo    # solo analiza y compara
    python scripts/04_analisis.py --nucleos 4    # núcleos de Spark (por defecto 2)

Nota: KMeans depende del particionado de los datos; el notebook corrió en Colab. Si los conteos
no coinciden con el notebook, prueba otro --nucleos antes de sospechar de la lógica.
"""
import argparse
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import yaml

TOLERANCIA = 1e-6


def cargar_yaml(ruta):
    with open(ruta, encoding="utf-8") as f:
        return yaml.safe_load(f)


def corrida_id(cfg):
    codigos = "-".join(cfg["codigo_actividad_interes"])
    return f'{cfg["entidad_clave"]}_k{cfg["k_clusters"]}_{codigos}_r{cfg["radio_buffer_metros"]}'


# ---------------------------------------------------------------------- Spark
def crear_spark(nucleos, memoria="2g"):
    os.environ.setdefault("JAVA_HOME", "/usr/lib/jvm/java-11-openjdk-amd64")
    from pyspark.sql import SparkSession
    from sedona.register import SedonaRegistrator
    from sedona.utils import KryoSerializer, SedonaKryoRegistrator
    spark = (SparkSession.builder.master(f"local[{nucleos}]").appName("GeoBigData-Analisis")
             .config("spark.serializer", KryoSerializer.getName)
             .config("spark.kryo.registrator", SedonaKryoRegistrator.getName)
             .config("spark.jars.packages",
                     "org.apache.sedona:sedona-python-adapter-3.0_2.12:1.2.0-incubating,"
                     "org.datasyslab:geotools-wrapper:1.1.0-25.2")
             .config("spark.driver.memory", memoria).getOrCreate())
    spark.sparkContext.setLogLevel("ERROR")
    SedonaRegistrator.registerAll(spark)
    return spark


def _ruta(cfg, fuente, nombre):
    return str(Path(cfg["datos"]["directorio_raw"]) / cfg["datos"][fuente]["directorio"] / nombre)


def analizar(spark, cfg):
    from pyspark.ml.clustering import KMeans
    from pyspark.ml.feature import VectorAssembler
    variables = cfg["variables"]
    # Celdas 24-26: selección y limpieza (nulo o negativo -> 0)
    limpias = [f"if(isnull({v}) or {v} < 0, 0, {v}) as {v}" for v in variables]
    manzanas = (spark.read.parquet(_ruta(cfg, "scince", f'{cfg["estado"]}.parquet'))
                .selectExpr("CVEGEO", *limpias, "geometry"))
    # Celdas 28-29: KMeans
    vec = VectorAssembler(inputCols=variables, outputCol="features").transform(manzanas).cache()
    modelo = KMeans(k=cfg["k_clusters"], seed=cfg["semilla"], maxIter=cfg["max_iter"]).fit(
        vec.select("features"))
    resultado = modelo.transform(vec)
    resultado.createOrReplaceTempView("result_kmeans")
    # Celda 30: resumen por cluster, ordenado por la media de la primera variable
    medias = ", ".join(f"mean({v}) as m_{v}" for v in variables)
    clusters = [r.asDict() for r in spark.sql(
        f"select prediction, {medias}, count(*) as conteo from result_kmeans "
        f"group by prediction order by m_{variables[0]}").collect()]
    # Celda 44: manzanas que intersectan el buffer de cada negocio de interés
    denue = (spark.read.parquet(_ruta(cfg, "denue", f'{cfg["entidad_clave"]}.parquet'))
             .select("codigo_act", "geometry"))
    denue.createOrReplaceTempView("denue")
    codigos = ",".join(f"'{c}'" for c in cfg["codigo_actividad_interes"])
    radio = cfg["radio_buffer_metros"]
    farmacias = spark.sql(
        f"select CVEGEO, count(*) as n_farma from result_kmeans, denue "
        f"where denue.codigo_act in ({codigos}) "
        f"and ST_Intersects(result_kmeans.geometry, ST_Buffer(denue.geometry, {radio})) "
        f"group by CVEGEO")
    filas = [r.asDict() for r in resultado.select("CVEGEO", *variables, "prediction")
             .join(farmacias, "CVEGEO", "left").collect()]
    for f in filas:
        f["n_farma"] = int(f["n_farma"] or 0)
    return filas, clusters


# ----------------------------------------------------------------- comparación
def comparar(cfg, filas, clusters, ref):
    """Compara con el notebook. Devuelve True si todo coincide."""
    aplica = ref["aplica_a"]
    if any(cfg.get(k) != v for k, v in aplica.items()):
        print("Referencia del notebook no aplica a esta configuración; se omite la comparación.")
        return None
    todo_ok = True
    print("\nComparación con el notebook (clusters ordenados por la media de la 1a variable):")
    for i, (c, r) in enumerate(zip(clusters, ref["clusters"])):
        difs = [abs(c[f"m_{v}"] - m) for v, m in zip(cfg["variables"], r["medias"])]
        ok = c["conteo"] == r["conteo"] and max(difs) < TOLERANCIA
        todo_ok &= ok
        print(f"  [{i}] etiqueta={c['prediction']}  conteo={c['conteo']:>5} (notebook {r['conteo']:>5})"
              f"  máx dif. medias={max(difs):.2e}  {'OK' if ok else 'DIFERENTE'}")
    if len(clusters) != len(ref["clusters"]):
        todo_ok = False
        print(f"  número de clusters distinto: {len(clusters)} vs {len(ref['clusters'])}")
    con = sum(1 for f in filas if f["n_farma"] > 0)
    ok = con == ref["farmacias"]["manzanas_con_amenidad"]
    todo_ok &= ok
    print(f"\n  manzanas con al menos una farmacia: {con:,} (notebook "
          f"{ref['farmacias']['manzanas_con_amenidad']:,})  {'OK' if ok else 'DIFERENTE'}")
    por_cve = {f["CVEGEO"]: f["n_farma"] for f in filas}
    malos = {k: (por_cve.get(k), v) for k, v in ref["farmacias"]["muestra"].items()
             if por_cve.get(k) != v}
    todo_ok &= not malos
    print(f"  muestra de n_farma ({len(ref['farmacias']['muestra'])} manzanas): "
          + ("OK" if not malos else f"DIFERENTE {malos}"))
    print("\nRESULTADO: " + ("la réplica coincide con el notebook." if todo_ok
                            else "hay diferencias con el notebook (ver arriba)."))
    return todo_ok


# ----------------------------------------------------------------------- Mongo
def guardar_en_mongo(cfg, cid, filas, clusters):
    from dotenv import load_dotenv
    from pymongo import MongoClient, ReplaceOne
    sys.path.insert(0, str(Path(__file__).parent))
    import esquema_mongodb as esq
    load_dotenv()
    db = MongoClient(os.environ["MONGODB_URI"])[os.environ["MONGODB_DB"]]
    esq.crear_colecciones(db)
    esq.crear_indices(db, ["resultados_manzanas", "resultados_clusters"])
    variables = cfg["variables"]

    db["corridas"].replace_one({"_id": cid}, {
        "_id": cid, "creada_en": datetime.now(timezone.utc),
        "config": {"estado": cfg["estado"], "variables": variables,
                   "k_clusters": int(cfg["k_clusters"]), "semilla": int(cfg["semilla"]),
                   "max_iter": int(cfg["max_iter"]),
                   "codigo_actividad_interes": cfg["codigo_actividad_interes"],
                   "nombre_amenidad": cfg["nombre_amenidad"],
                   "radio_buffer_metros": cfg["radio_buffer_metros"]}}, upsert=True)

    # Idempotente: se reemplazan los resultados de esta corrida
    db["resultados_manzanas"].delete_many({"corrida_id": cid})
    db["resultados_clusters"].delete_many({"corrida_id": cid})
    docs = [{"_id": f"{cid}|{f['CVEGEO']}", "corrida_id": cid, "cvegeo": f["CVEGEO"],
             "features": {v: float(f[v]) for v in variables},
             "cluster": int(f["prediction"]), "n_amenidad": int(f["n_farma"])} for f in filas]
    for i in range(0, len(docs), 1000):
        db["resultados_manzanas"].insert_many(docs[i:i + 1000], ordered=False)
    db["resultados_clusters"].insert_many([
        {"_id": f"{cid}|{c['prediction']}", "corrida_id": cid, "cluster": int(c["prediction"]),
         "conteo": int(c["conteo"]), "medias": {v: float(c[f"m_{v}"]) for v in variables}}
        for c in clusters])
    print(f"\nGuardado en Atlas: corrida '{cid}', {len(docs):,} manzanas, {len(clusters)} clusters.")
    return db


def verificar_en_mongo(db, cfg, cid, clusters, filas):
    """Sección 6.1 del diseño: el $group de Mongo debe dar lo mismo que Spark."""
    variables = cfg["variables"]
    pipeline = [{"$match": {"corrida_id": cid}},
                {"$group": {"_id": "$cluster", "conteo": {"$sum": 1},
                            **{f"m_{v}": {"$avg": f"$features.{v}"} for v in variables}}},
                {"$sort": {"_id": 1}}]
    en_mongo = {d["_id"]: d for d in db["resultados_manzanas"].aggregate(pipeline)}
    ok = len(en_mongo) == len(clusters)
    print("\nVerificación en Atlas ($group por cluster contra Spark):")
    for c in clusters:
        m = en_mongo.get(c["prediction"])
        if not m:
            ok = False
            print(f"  cluster {c['prediction']}: no está en Mongo")
            continue
        dif = max(abs(m[f"m_{v}"] - c[f"m_{v}"]) for v in variables)
        bien = m["conteo"] == c["conteo"] and dif < 1e-9
        ok &= bien
        print(f"  cluster {c['prediction']}: conteo={m['conteo']:>5} (Spark {c['conteo']:>5})"
              f"  máx dif. medias={dif:.1e}  {'OK' if bien else 'DIFERENTE'}")
    con_mongo = db["resultados_manzanas"].count_documents({"corrida_id": cid, "n_amenidad": {"$gt": 0}})
    con_spark = sum(1 for f in filas if f["n_farma"] > 0)
    ok &= con_mongo == con_spark
    print(f"  manzanas con n_amenidad > 0: {con_mongo:,} (Spark {con_spark:,})  "
          f"{'OK' if con_mongo == con_spark else 'DIFERENTE'}")
    print("VERIFICACIÓN EN ATLAS: " + ("OK" if ok else "CON DIFERENCIAS"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="config/config.yaml")
    ap.add_argument("--referencia", default="config/referencia_notebook_ags.yaml")
    ap.add_argument("--nucleos", default="2")
    ap.add_argument("--sin-mongo", action="store_true")
    a = ap.parse_args()
    cfg = cargar_yaml(a.config)
    cid = corrida_id(cfg)
    print(f"Corrida: {cid}")

    spark = crear_spark(a.nucleos)
    print("Ejecutando KMeans y el join de farmacias (puede tardar unos minutos)...")
    filas, clusters = analizar(spark, cfg)
    print(f"  manzanas analizadas: {len(filas):,}")
    ref = cargar_yaml(a.referencia) if Path(a.referencia).exists() else None
    if ref:
        comparar(cfg, filas, clusters, ref)
    if not a.sin_mongo:
        db = guardar_en_mongo(cfg, cid, filas, clusters)
        verificar_en_mongo(db, cfg, cid, clusters, filas)
    spark.stop()


if __name__ == "__main__":
    main()
