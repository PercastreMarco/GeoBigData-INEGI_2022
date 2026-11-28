"""Diagnóstico de una manzana de borde: ¿qué farmacias quedan cerca de los 1500 m?

Para una manzana (CVEGEO) lista las farmacias a <= radio+margen y compara, con entrada Parquet y con entrada MongoDB, la distancia
a cada farmacia cercana al radio y si ST_Intersects(manzana, ST_Buffer(farmacia, radio))
la cuenta. Solo lee; no escribe nada.

Uso (raíz del repo, .venv activo):
    python scripts/05_diagnostico_borde.py --cvegeo 0100500010124003
"""
import argparse
import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("analisis", Path(__file__).with_name("04_analisis.py"))
an = importlib.util.module_from_spec(spec)
spec.loader.exec_module(an)


def tabla(spark, cfg, manzanas, denue, cvegeo, margen):
    radio = cfg["radio_buffer_metros"]
    codigos = ",".join(f"'{c}'" for c in cfg["codigo_actividad_interes"])
    m = manzanas.filter(f"CVEGEO = '{cvegeo}'")
    n_m = m.count()
    m.createOrReplaceTempView("m")
    denue.filter(f"codigo_act in ({codigos})").createOrReplaceTempView("d")
    # mismo predicado que el análisis; con radio + margen para ver también los casos cercanos
    filas = spark.sql(f"""
        select round(ST_Distance(m.geometry, d.geometry), 4) as dist_m,
               ST_Intersects(m.geometry, ST_Buffer(d.geometry, {radio})) as cuenta,
               ST_AsText(d.geometry) as wkt
        from m, d
        where ST_Intersects(m.geometry, ST_Buffer(d.geometry, {radio + margen}))
        order by dist_m""").collect()
    return n_m, filas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="casos/fase1_aguascalientes/config.yaml")
    ap.add_argument("--cvegeo", required=True)
    ap.add_argument("--margen", type=float, default=5.0, help="metros extra sobre el radio")
    a = ap.parse_args()
    cfg = an.cargar_config(a.config)
    spark = an.crear_spark("2")
    for nombre in ("parquet", "mongo"):
        if nombre == "parquet":
            m, d = an.leer_entrada_parquet(spark, cfg)
        else:
            m, d = an.leer_entrada_mongo(spark, cfg, an._db_lectura())
        n_m, filas = tabla(spark, cfg, m, d, a.cvegeo, a.margen)
        print(f"\n== Entrada {nombre}: manzanas encontradas={n_m}; farmacias en buffer de "
              f"{cfg['radio_buffer_metros'] + a.margen:g} m: {len(filas)}; "
              f"cuentan en {cfg['radio_buffer_metros']} m: {sum(1 for r in filas if r.cuenta)}")
        for r in filas:
            print(f"  dist={r.dist_m}  cuenta={r.cuenta}  {r.wkt}")
    spark.stop()


if __name__ == "__main__":
    main()
