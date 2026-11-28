"""Fase 1 - Análisis: réplica del notebook (KMeans + farmacias a 1500 m).

Ejecuta el mismo análisis que el notebook (celdas 24-30 y 44) y lo compara con los valores
del notebook (casos/fase1_aguascalientes/referencia_notebook.yaml). Dos entradas:

  --entrada parquet (por defecto): lee los Parquet locales (metros, LCC) y guarda la corrida
      en MongoDB Atlas (corridas, resultados_manzanas, resultados_clusters), verificándola
      con el $group del documento de esquema (sección 6.1).
  --entrada mongo: lee manzanas y farmacias DESDE Atlas (GeoJSON en WGS84), las reproyecta
      de vuelta a metros (LCC), repite el análisis y lo compara contra el notebook Y contra la
      corrida guardada desde Parquet. Solo lee; no escribe nada en Atlas.

Uso (raíz del repo, .venv activo, clúster de Atlas activo):
    python scripts/04_analisis.py                       # Parquet: analiza, compara y guarda
    python scripts/04_analisis.py --sin-mongo           # Parquet: solo analiza y compara
    python scripts/04_analisis.py --entrada mongo       # MongoDB: lee de Atlas y compara
    python scripts/04_analisis.py --nucleos 4           # núcleos de Spark (por defecto 2)

Si existe MONGODB_URI_LECTURA en .env, la lectura usa ese usuario (solo lectura).

Nota: KMeans depende del particionado de los datos; el notebook corrió en Colab. Si los conteos
no coinciden con el notebook, prueba otro --nucleos antes de sospechar de la lógica.
"""
import argparse
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

from comun import cargar_con_base
import yaml

TOLERANCIA = 1e-6


def cargar_yaml(ruta):
    with open(ruta, encoding="utf-8") as f:
        return yaml.safe_load(f)


VARIABLES_NOTEBOOK = ["ECO1_R", "EDU46_R", "VIV82_R", "VIV83_R", "VIV84_R"]
METODOS_BUFFER = ("poligono", "distancia_exacta")
# Qué hacer con los valores suprimidos de SCINCE (nulos o negativos):
#   cero              -> como el notebook (celda 26): se reemplazan por 0 y la manzana entra al KMeans
#   excluir_sin_dato  -> las manzanas con TODAS las variables suprimidas no entran al KMeans (cluster -1)
#   excluir_alguna    -> las manzanas con ALGUNA variable suprimida no entran al KMeans (cluster -1)
TRATAMIENTOS = ("cero", "excluir_sin_dato", "excluir_alguna")
SUFIJO_TRATAMIENTO = {"cero": "", "excluir_sin_dato": "_sd", "excluir_alguna": "_xa"}
LONGITUDES_SCIAN = {2: "sector", 3: "rama", 6: "clase"}     # dígitos -> campo de denue_negocios.actividad


def cargar_config(ruta):
    """Lee el YAML, aplica valores por defecto y valida lo que cambia entre corridas."""
    cfg = cargar_con_base(ruta)            # admite `base:` (herencia, varios niveles)
    cfg.setdefault("metodo_buffer", "poligono")
    cfg.setdefault("tratamiento_suprimidos", "cero")
    cfg.setdefault("estandarizar", False)
    if not isinstance(cfg["estandarizar"], bool):
        raise SystemExit(f"estandarizar debe ser true o false, no '{cfg['estandarizar']}'")
    if cfg["tratamiento_suprimidos"] not in TRATAMIENTOS:
        raise SystemExit(f"tratamiento_suprimidos debe ser uno de {TRATAMIENTOS}, "
                         f"no '{cfg['tratamiento_suprimidos']}'")
    if cfg["metodo_buffer"] not in METODOS_BUFFER:
        raise SystemExit(f"metodo_buffer debe ser uno de {METODOS_BUFFER}, no '{cfg['metodo_buffer']}'")
    cfg["codigo_actividad_interes"] = [str(c) for c in cfg["codigo_actividad_interes"]]
    for c in cfg["codigo_actividad_interes"]:
        if not c.isdigit() or len(c) not in LONGITUDES_SCIAN:
            raise SystemExit(f"codigo_actividad_interes: '{c}' debe tener 2 (sector), 3 (subsector) "
                             f"o 6 (clase) dígitos")
    # Municipio opcional (clave de 3 dígitos, dígitos 3 a 5 del CVEGEO). Escribirlo SIEMPRE entre
    # comillas en el YAML: sin comillas, "010" se lee como número octal.
    mun = cfg.get("municipio")
    if mun is not None:
        mun = str(mun).zfill(3)
        if not (mun.isdigit() and len(mun) == 3):
            raise SystemExit(f"municipio debe ser una clave de 3 dígitos, no '{cfg['municipio']}'")
    cfg["municipio"] = mun
    return cfg


def condicion_actividad(cfg, columna="codigo_act"):
    """Predicado SQL: el código SCIAN de `columna` empieza con alguno de los códigos de interés
    (2, 3 o 6 dígitos). Con solo códigos de 6 dígitos usa `in`, igual que el notebook."""
    codigos = cfg["codigo_actividad_interes"]
    if all(len(c) == 6 for c in codigos):
        return f"({columna} in ({','.join(repr(c) for c in codigos)}))"
    return "(" + " or ".join(f"substring({columna}, 1, {len(c)}) = '{c}'" for c in codigos) + ")"


def filtro_actividad_mongo(cfg):
    """Filtro de denue_negocios equivalente a condicion_actividad (sector=2, rama=3, clase=6 dígitos)."""
    from collections import defaultdict
    por_longitud = defaultdict(list)
    for c in cfg["codigo_actividad_interes"]:
        por_longitud[len(c)].append(c)
    partes = [{f"actividad.{LONGITUDES_SCIAN[n]}": {"$in": v}} for n, v in sorted(por_longitud.items())]
    return partes[0] if len(partes) == 1 else {"$or": partes}


def filtro_manzanas_mongo(cfg):
    """Manzanas de la entidad (y del municipio, si hay): el _id es el CVEGEO; prefijo anclado."""
    if cfg.get("municipio"):
        return {"_id": {"$regex": f'^{cfg["entidad_clave"]}{cfg["municipio"]}'}}
    return {}


def corrida_id(cfg):
    """Identificador estable de la corrida. Las farmacias de la Fase 1 conservan su id original;
    solo se agregan sufijos cuando algo se aparta de ese caso (método de buffer, variables)."""
    import hashlib
    codigos = "-".join(cfg["codigo_actividad_interes"])
    ambito = f'{cfg["entidad_clave"]}{cfg.get("municipio") or ""}'      # 01 = estado; 01001 = municipio
    cid = f'{ambito}_k{cfg["k_clusters"]}_{codigos}_r{cfg["radio_buffer_metros"]}'
    if cfg.get("metodo_buffer", "poligono") != "poligono":
        cid += "_dexacta"
    cid += SUFIJO_TRATAMIENTO[cfg.get("tratamiento_suprimidos", "cero")]
    if cfg.get("estandarizar"):
        cid += "_std"
    if cfg["variables"] != VARIABLES_NOTEBOOK:
        cid += "_v" + hashlib.md5(",".join(cfg["variables"]).encode()).hexdigest()[:6]
    return cid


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


def _limpias(variables):
    # Celda 26: nulo o negativo -> 0
    return [f"if(isnull({v}) or {v} < 0, 0, {v}) as {v}" for v in variables]


def leer_entrada_parquet(spark, cfg):
    """Celdas 24-26 y 43: manzanas y DENUE desde los Parquet locales (metros, LCC)."""
    manzanas = (spark.read.parquet(_ruta(cfg, "scince", f'{cfg["estado"]}.parquet'))
                .selectExpr("CVEGEO", *cfg["variables"], "geometry"))      # valores crudos
    denue = (spark.read.parquet(_ruta(cfg, "denue", f'{cfg["entidad_clave"]}.parquet'))
             .select("codigo_act", "geometry"))
    if cfg.get("municipio"):                  # el DENUE no se filtra: los negocios vecinos cuentan en el buffer
        manzanas = manzanas.filter(f"substring(CVEGEO, 3, 3) = '{cfg['municipio']}'")
    return manzanas, denue


def _db_lectura():
    from dotenv import load_dotenv
    from pymongo import MongoClient
    load_dotenv()
    uri = os.environ.get("MONGODB_URI_LECTURA") or os.environ["MONGODB_URI"]
    return MongoClient(uri)[os.environ["MONGODB_DB"]]


def crear_a_wkt_lcc(cfg):
    """GeoJSON (WGS84) -> WKT en metros (LCC). Inverso de la reproyección del ETL."""
    import numpy as np
    import shapely
    from pyproj import Transformer
    t = Transformer.from_crs(cfg["crs_destino"], cfg["crs_origen"], always_xy=True)

    def a_wkt(geojson):
        geom = shapely.geometry.shape(geojson)
        g = shapely.transform(
            geom, lambda c: np.column_stack(t.transform(c[:, 0], c[:, 1])), include_z=False)
        return shapely.to_wkt(g, rounding_precision=6, trim=True)
    return a_wkt


def leer_entrada_mongo(spark, cfg, db, particiones=None):
    """Manzanas y farmacias desde Atlas. Las manzanas se leen ordenadas por _id (CVEGEO)."""
    a_wkt = crear_a_wkt_lcc(cfg)
    variables = cfg["variables"]
    # Valores crudos tal como están en Atlas (ausente -> None); la limpieza va en analizar()
    filas_m = [(d["_id"], *[(float(d["variables"][v]) if d["variables"].get(v) is not None else None)
                            for v in variables], a_wkt(d["geometria"]))
               for d in db["manzanas_scince"].find(filtro_manzanas_mongo(cfg),
                                                   {"variables": 1, "geometria": 1}).sort("_id", 1)]
    # El filtro por actividad.clase usa el índice compuesto clase_geo (prefijo)
    filas_d = [(d["actividad"]["clase"], a_wkt(d["geometria"]))
               for d in db["denue_negocios"].find(
                   filtro_actividad_mongo(cfg),
                   {"actividad.clase": 1, "geometria": 1})]
    print(f"  leído de Atlas: {len(filas_m):,} manzanas, {len(filas_d):,} negocios de interés")
    sc = spark.sparkContext
    rdd = sc.parallelize(filas_m, particiones) if particiones else sc.parallelize(filas_m)
    from pyspark.sql.types import DoubleType, StringType, StructField, StructType
    esquema = StructType([StructField("CVEGEO", StringType()),
                          *[StructField(v, DoubleType()) for v in variables],
                          StructField("wkt", StringType())])
    manzanas = (spark.createDataFrame(rdd, esquema)
                .selectExpr("CVEGEO", *variables, "ST_GeomFromWKT(wkt) as geometry"))
    denue = (spark.createDataFrame(filas_d, ["codigo_act", "wkt"])
             .selectExpr("codigo_act", "ST_GeomFromWKT(wkt) as geometry"))
    return manzanas, denue


def condicion_espacial(cfg):
    """Predicado SQL del join manzana-negocio para el método 'poligono' (réplica del notebook:
    buffer poligonal de JTS). El método 'distancia_exacta' no usa SQL: ver contar_dwithin."""
    return f"ST_Intersects(manzanas_todas.geometry, ST_Buffer(denue.geometry, {cfg['radio_buffer_metros']}))"


def contar_dwithin(manzanas_wkt, puntos_wkt, radio):
    """Negocios a distancia <= radio de cada manzana, con shapely (STRtree + dwithin).
    Evita el join por distancia de Sedona 1.2.0, que en la práctica descartó pares.
    manzanas_wkt: lista de (CVEGEO, wkt); puntos_wkt: lista de wkt. Devuelve {CVEGEO: n}."""
    import numpy as np
    import shapely
    if not puntos_wkt:
        return {}
    arbol = shapely.STRtree(shapely.from_wkt(puntos_wkt))
    geoms = shapely.from_wkt([w for _, w in manzanas_wkt])
    idx_manzana, _ = arbol.query(geoms, predicate="dwithin", distance=radio)
    conteos = np.bincount(idx_manzana, minlength=len(geoms))
    return {cve: int(n) for (cve, _), n in zip(manzanas_wkt, conteos) if n > 0}


def preparar_entrada(cfg, manzanas):
    """manzanas llega con valores CRUDOS (negativos = supresión). Limpia (celda 26), decide qué manzanas
    entran al KMeans según tratamiento_suprimidos y arma el vector de características (estandarizado
    si cfg['estandarizar']). Devuelve (todas, vec): `todas` con todas las manzanas y `vec` solo con las
    que entran, con la columna `features`. Registra la vista manzanas_todas."""
    from pyspark.ml.feature import StandardScaler, VectorAssembler
    variables = cfg["variables"]
    trat = cfg["tratamiento_suprimidos"]
    suprimidas = " + ".join(f"if(isnull({v}) or {v} < 0, 1, 0)" for v in variables)
    todas = manzanas.selectExpr("CVEGEO", *_limpias(variables), f"({suprimidas}) as suprimidas", "geometry")
    todas.createOrReplaceTempView("manzanas_todas")
    entran = todas
    if trat == "excluir_sin_dato":
        entran = todas.filter(f"suprimidas < {len(variables)}")
    elif trat == "excluir_alguna":
        entran = todas.filter("suprimidas = 0")
    if cfg.get("estandarizar"):
        # z-score (media 0, desviación 1) para que ninguna variable pese más por su escala
        ens = VectorAssembler(inputCols=variables, outputCol="features_raw").transform(entran)
        ens = (StandardScaler(inputCol="features_raw", outputCol="features", withMean=True, withStd=True)
               .fit(ens).transform(ens))
    else:
        ens = VectorAssembler(inputCols=variables, outputCol="features").transform(entran)
    return todas, ens.cache()


def analizar(spark, cfg, manzanas, denue):
    """manzanas llega con valores CRUDOS (negativos = supresión). Aquí se limpian (celda 26),
    se decide qué manzanas entran al KMeans según tratamiento_suprimidos, y el conteo de
    negocios se calcula sobre TODAS las manzanas (también las excluidas del KMeans)."""
    from pyspark.ml.clustering import KMeans
    variables = cfg["variables"]
    todas, vec = preparar_entrada(cfg, manzanas)
    # Celdas 28-29: KMeans
    print(f"  particiones de la entrada: {vec.rdd.getNumPartitions()}")
    modelo = KMeans(k=cfg["k_clusters"], seed=cfg["semilla"], maxIter=cfg["max_iter"]).fit(
        vec.select("features"))
    resultado = modelo.transform(vec)
    resultado.createOrReplaceTempView("result_kmeans")
    # Celda 30: resumen por cluster, ordenado por la media de la primera variable
    medias = ", ".join(f"mean({v}) as m_{v}" for v in variables)
    clusters = [r.asDict() for r in spark.sql(
        f"select prediction, {medias}, count(*) as conteo from result_kmeans "
        f"group by prediction order by m_{variables[0]}").collect()]
    # Celda 44: negocios de interés por manzana (sobre todas las manzanas)
    denue.createOrReplaceTempView("denue")
    if cfg.get("metodo_buffer", "poligono") == "distancia_exacta":
        m_wkt = [(r.CVEGEO, r.wkt) for r in
                 spark.sql("select CVEGEO, ST_AsText(geometry) as wkt from manzanas_todas").collect()]
        d_wkt = [r.wkt for r in spark.sql(
            f"select ST_AsText(geometry) as wkt from denue where {condicion_actividad(cfg)}").collect()]
        cuentas = contar_dwithin(m_wkt, d_wkt, cfg["radio_buffer_metros"])
        conteos = lambda f: cuentas.get(f["CVEGEO"], 0)           # noqa: E731
        base = (todas.select("CVEGEO", *variables, "suprimidas")
                .join(resultado.select("CVEGEO", "prediction"), "CVEGEO", "left"))
        filas = [r.asDict() for r in base.collect()]
        for f in filas:
            f["n_farma"] = conteos(f)
    else:
        farmacias = spark.sql(
            f"select CVEGEO, count(*) as n_farma from manzanas_todas, denue "
            f"where {condicion_actividad(cfg, 'denue.codigo_act')} "
            f"and {condicion_espacial(cfg)} "
            f"group by CVEGEO")
        filas = [r.asDict() for r in
                 todas.select("CVEGEO", *variables, "suprimidas")
                 .join(resultado.select("CVEGEO", "prediction"), "CVEGEO", "left")
                 .join(farmacias, "CVEGEO", "left").collect()]
        for f in filas:
            f["n_farma"] = int(f["n_farma"] or 0)
    for f in filas:
        f["prediction"] = -1 if f["prediction"] is None else int(f["prediction"])   # -1 = fuera del KMeans
        f["suprimidas"] = int(f["suprimidas"])
    return filas, clusters


# ----------------------------------------------------------------- comparación
def resumen(cfg, filas, clusters):
    """Resumen de una corrida que no tiene referencia en el notebook."""
    nombre = cfg["nombre_amenidad"]
    con = [f["n_farma"] for f in filas if f["n_farma"] > 0]
    print(f"\nResumen ({nombre}, {cfg['radio_buffer_metros']} m, método {cfg['metodo_buffer']}):")
    print(f"  clusters (k={cfg['k_clusters']}): conteos "
          + ", ".join(str(c["conteo"]) for c in clusters) + " (orden por la 1a variable)")
    n_vars = len(cfg["variables"])
    sin_dato = sum(1 for f in filas if f["suprimidas"] == n_vars)
    alguna = sum(1 for f in filas if f["suprimidas"] > 0)
    fuera = sum(1 for f in filas if f["prediction"] == -1)
    print(f"  suprimidas (nulo o negativo): {sin_dato:,} manzanas con las {n_vars} variables, "
          f"{alguna:,} con alguna.  Tratamiento: {cfg['tratamiento_suprimidos']}"
          f"  -> fuera del KMeans: {fuera:,}")
    print(f"  manzanas con al menos un negocio de interés: {len(con):,} de {len(filas):,}"
          + (f"; máximo por manzana: {max(con)}" if con else ""))


def comparar_metodos(db, cfg, filas):
    """Sanidad: la distancia exacta debe contar al menos lo que cuenta el buffer poligonal."""
    import copy
    cfg_pol = copy.deepcopy(cfg)
    cfg_pol["metodo_buffer"] = "poligono"
    cid_pol = corrida_id(cfg_pol)
    pol = {d["cvegeo"]: d["n_amenidad"] for d in
           db["resultados_manzanas"].find({"corrida_id": cid_pol}, {"cvegeo": 1, "n_amenidad": 1})}
    if not pol:
        print(f"\nNo hay corrida poligonal '{cid_pol}' en Atlas para comparar los métodos.")
        return
    menos = [(f["CVEGEO"], f["n_farma"], pol[f["CVEGEO"]]) for f in filas
             if f["CVEGEO"] in pol and f["n_farma"] < pol[f["CVEGEO"]]]
    mas = [(f["n_farma"] - pol[f["CVEGEO"]]) for f in filas
           if f["CVEGEO"] in pol and f["n_farma"] > pol[f["CVEGEO"]]]
    con_ex = sum(1 for f in filas if f["n_farma"] > 0)
    con_pol = sum(1 for v in pol.values() if v > 0)
    print(f"\nComparación de métodos contra la corrida poligonal ('{cid_pol}'):")
    print(f"  manzanas con negocio: exacta {con_ex:,} vs poligonal {con_pol:,}")
    print(f"  manzanas donde la exacta cuenta MENOS que la poligonal: {len(menos)}"
          f"  {'OK' if not menos else 'REVISAR: imposible geométricamente'}")
    for cve, ex, po in menos[:10]:
        print(f"    {cve}: exacta={ex}  poligonal={po}")
    print(f"  manzanas donde la exacta cuenta MÁS: {len(mas):,}"
          + (f" (diferencia máxima {max(mas)})" if mas else ""))


def comparar(cfg, filas, clusters, ref):
    """Compara con el notebook. Devuelve True si todo coincide."""
    aplica = ref["aplica_a"]
    if (cfg.get("metodo_buffer", "poligono") != "poligono"
            or cfg.get("tratamiento_suprimidos", "cero") != "cero"
            or any(cfg.get(k) != v for k, v in aplica.items())):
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


def comparar_con_guardada(db, cid, cfg, filas):
    """Entrada Mongo vs la corrida guardada desde Parquet (fidelidad del ciclo de ida y vuelta)."""
    from collections import Counter, defaultdict
    guardadas = {d["cvegeo"]: d for d in db["resultados_manzanas"].find({"corrida_id": cid})}
    if not guardadas:
        print(f"\nNo hay corrida guardada '{cid}' en Atlas; ejecuta primero la entrada parquet.")
        return
    variables = cfg["variables"]
    dif_feat, dif_n, faltan = 0.0, [], 0
    contingencia = defaultdict(Counter)
    for f in filas:
        g = guardadas.get(f["CVEGEO"])
        if g is None:
            faltan += 1
            continue
        dif_feat = max(dif_feat, max(abs(f[v] - g["features"][v]) for v in variables))
        if f["n_farma"] != g["n_amenidad"]:
            dif_n.append((f["CVEGEO"], f["n_farma"], g["n_amenidad"]))
        contingencia[f["prediction"]][g["cluster"]] += 1
    mayoritaria = {c: cont.most_common(1)[0][0] for c, cont in contingencia.items()}
    acuerdo = sum(max(cont.values()) for cont in contingencia.values()) / max(len(filas), 1)
    inyectiva = len(set(mayoritaria.values())) == len(mayoritaria)
    print(f"\nComparación con la corrida guardada desde Parquet ('{cid}'):")
    print(f"  manzanas: {len(filas):,} leídas de Mongo vs {len(guardadas):,} guardadas"
          f" (sin pareja: {faltan})")
    print(f"  variables: diferencia máxima {dif_feat:.1e}  {'OK' if dif_feat == 0 else 'REVISAR'}")
    print(f"  n_amenidad distinto en {len(dif_n)} manzanas"
          f"  {'OK' if not dif_n else 'REVISAR (efecto de la reproyección en casos de borde)'}")
    for cve, nuevo, viejo in dif_n[:10]:
        print(f"    {cve}: Mongo={nuevo}  Parquet={viejo}")
    print(f"  clusters: concordancia {100 * acuerdo:.2f}% con correspondencia "
          f"{'uno a uno' if inyectiva else 'NO uno a uno'} {mayoritaria}")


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
        "config": {"estado": cfg["estado"], "municipio": cfg.get("municipio"),
                   "variables": variables,
                   "k_clusters": int(cfg["k_clusters"]), "semilla": int(cfg["semilla"]),
                   "max_iter": int(cfg["max_iter"]),
                   "codigo_actividad_interes": cfg["codigo_actividad_interes"],
                   "nombre_amenidad": cfg["nombre_amenidad"],
                   "radio_buffer_metros": cfg["radio_buffer_metros"],
                   "metodo_buffer": cfg["metodo_buffer"],
                   "tratamiento_suprimidos": cfg["tratamiento_suprimidos"],
                   "estandarizar": cfg["estandarizar"]}}, upsert=True)

    # Idempotente: se reemplazan los resultados de esta corrida
    db["resultados_manzanas"].delete_many({"corrida_id": cid})
    db["resultados_clusters"].delete_many({"corrida_id": cid})
    docs = [{"_id": f"{cid}|{f['CVEGEO']}", "corrida_id": cid, "cvegeo": f["CVEGEO"],
             "features": {v: float(f[v]) for v in variables},
             "cluster": int(f["prediction"]), "suprimidas": int(f["suprimidas"]),
             "n_amenidad": int(f["n_farma"])} for f in filas]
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
    fuera_mongo = en_mongo.pop(-1, {"conteo": 0})["conteo"]      # excluidas del KMeans (sin dato)
    fuera_spark = sum(1 for f in filas if f["prediction"] == -1)
    ok = len(en_mongo) == len(clusters) and fuera_mongo == fuera_spark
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
    print(f"  manzanas fuera del KMeans (cluster -1): {fuera_mongo:,} (Spark {fuera_spark:,})  "
          f"{'OK' if fuera_mongo == fuera_spark else 'DIFERENTE'}")
    con_mongo = db["resultados_manzanas"].count_documents({"corrida_id": cid, "n_amenidad": {"$gt": 0}})
    con_spark = sum(1 for f in filas if f["n_farma"] > 0)
    ok &= con_mongo == con_spark
    print(f"  manzanas con n_amenidad > 0: {con_mongo:,} (Spark {con_spark:,})  "
          f"{'OK' if con_mongo == con_spark else 'DIFERENTE'}")
    print("VERIFICACIÓN EN ATLAS: " + ("OK" if ok else "CON DIFERENCIAS"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="casos/fase1_aguascalientes/config.yaml")
    ap.add_argument("--referencia", default=None,
                    help="por defecto referencia_notebook.yaml junto al config del caso")
    ap.add_argument("--entrada", choices=["parquet", "mongo"], default="parquet")
    ap.add_argument("--nucleos", default="2")
    ap.add_argument("--particiones", type=int, default=None,
                    help="particiones de la entrada Mongo (para probar sensibilidad del KMeans)")
    ap.add_argument("--sin-mongo", action="store_true", help="con entrada parquet: no escribe en Atlas")
    a = ap.parse_args()
    cfg = cargar_config(a.config)
    cid = corrida_id(cfg)
    print(f"Corrida: {cid}   entrada: {a.entrada}   amenidad: {cfg['nombre_amenidad']}"
          f"   método de buffer: {cfg['metodo_buffer']}")

    db_lectura = _db_lectura() if a.entrada == "mongo" else None
    spark = crear_spark(a.nucleos)
    if a.entrada == "mongo":
        print("Leyendo de MongoDB Atlas y reproyectando a metros (LCC)...")
        manzanas, denue = leer_entrada_mongo(spark, cfg, db_lectura, a.particiones)
    else:
        manzanas, denue = leer_entrada_parquet(spark, cfg)
    print("Ejecutando KMeans y el join de farmacias (puede tardar unos minutos)...")
    filas, clusters = analizar(spark, cfg, manzanas, denue)
    print(f"  manzanas analizadas: {len(filas):,}")
    ruta_ref = Path(a.referencia) if a.referencia else Path(a.config).parent / "referencia_notebook.yaml"
    ref = cargar_yaml(ruta_ref) if ruta_ref.exists() else None
    if ref:
        if comparar(cfg, filas, clusters, ref) is None:
            resumen(cfg, filas, clusters)
    else:
        resumen(cfg, filas, clusters)
    if cfg["metodo_buffer"] == "distancia_exacta":
        comparar_metodos(_db_lectura(), cfg, filas)
    if a.entrada == "mongo":
        comparar_con_guardada(db_lectura, cid, cfg, filas)
    elif not a.sin_mongo:
        db = guardar_en_mongo(cfg, cid, filas, clusters)
        verificar_en_mongo(db, cfg, cid, clusters, filas)
    spark.stop()


if __name__ == "__main__":
    main()
