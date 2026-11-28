"""Elección de k para un caso: silueta, costo (suma de distancias al cuadrado) y tamaño del cluster
menor, para k = kmin..kmax, con la misma preparación que 04_analisis.py (tratamiento de suprimidos y
estandarización del config). No escribe en Atlas ni en disco.

    python scripts/08_elegir_k.py --config casos/fase2_aguascalientes_mun/config_estandarizado.yaml

La silueta (de -1 a 1) mide qué tan separados están los clusters; el costo siempre baja al subir k,
así que se busca el "codo". Conviene un k con buena silueta y sin clusters diminutos."""
import argparse
import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("analisis", Path(__file__).with_name("04_analisis.py"))
an = importlib.util.module_from_spec(spec)
spec.loader.exec_module(an)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="casos/fase1_aguascalientes/config.yaml")
    ap.add_argument("--kmin", type=int, default=2)
    ap.add_argument("--kmax", type=int, default=8)
    ap.add_argument("--nucleos", default="2")
    a = ap.parse_args()
    cfg = an.cargar_config(a.config)
    print(f"Caso: {a.config}\n  variables: {cfg['variables']}   estandarizar: {cfg['estandarizar']}   "
          f"suprimidos: {cfg['tratamiento_suprimidos']}   semilla: {cfg['semilla']}")
    from pyspark.ml.clustering import KMeans
    from pyspark.ml.evaluation import ClusteringEvaluator
    spark = an.crear_spark(a.nucleos)
    manzanas, _ = an.leer_entrada_parquet(spark, cfg)
    _, vec = an.preparar_entrada(cfg, manzanas)
    caract = vec.select("features").cache()
    n = caract.count()
    print(f"  manzanas en el KMeans: {n:,}\n")
    evaluador = ClusteringEvaluator(featuresCol="features", predictionCol="prediction",
                                    metricName="silhouette", distanceMeasure="squaredEuclidean")
    print(f"{'k':>3} {'silueta':>8} {'costo':>12} {'cluster menor':>14} {'% menor':>8}")
    filas = []
    for k in range(a.kmin, a.kmax + 1):
        modelo = KMeans(k=k, seed=cfg["semilla"], maxIter=cfg["max_iter"]).fit(caract)
        pred = modelo.transform(caract)
        sil = evaluador.evaluate(pred)
        tam = sorted(r["count"] for r in pred.groupBy("prediction").count().collect())
        filas.append((k, sil))
        print(f"{k:>3} {sil:8.3f} {modelo.summary.trainingCost:12.1f} {tam[0]:>14,} {100 * tam[0] / n:7.1f}%")
    mejor = max(filas, key=lambda f: f[1])
    print(f"\nMejor silueta: k={mejor[0]} ({mejor[1]:.3f}). Revisa también el codo del costo y que "
          f"ningún cluster sea diminuto antes de elegir.")
    spark.stop()


if __name__ == "__main__":
    main()
