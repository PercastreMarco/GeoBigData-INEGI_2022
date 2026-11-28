"""Fase 1 - ETL de datos crudos a MongoDB Atlas (manzanas SCINCE y negocios DENUE).

Lee los Parquet con Spark + Sedona (igual que el notebook), reproyecta de LCC
(EPSG:6372) a WGS84, valida cada geometría (docs/ESQUEMA_MONGODB.md, sección 5),
y carga con upsert idempotente. Los registros rechazados se guardan en
data/rechazos_*.jsonl y NO se cargan.

Uso (desde la raíz del repo, con .venv activo y JAVA_HOME definido):
    python scripts/03_cargar_mongodb.py                  # muestra de 1000 y mide capacidad
    python scripts/03_cargar_mongodb.py --muestra 2000
    python scripts/03_cargar_mongodb.py --completo       # carga de todo Aguascalientes
    python scripts/03_cargar_mongodb.py --solo-validar   # no escribe en Mongo
"""
import argparse
import json
import os
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import shapely
from comun import cargar_con_base
import yaml
from pyproj import Transformer
from shapely.geometry import mapping

TAMANO_LOTE = 1000
UMBRAL_CONTROL_GRADOS = 1e-4          # ~11 m: diferencia aceptable lat/lon vs geometría
LIMITE_M0_MB = 512


# ----------------------------------------------------------------- utilidades
def cargar_config(ruta="casos/fase1_aguascalientes/config.yaml"):
    return cargar_con_base(ruta)


def crear_transformador(cfg):
    t = Transformer.from_crs(cfg["crs_origen"], cfg["crs_destino"], always_xy=True)

    def reproyectar(geom):
        return shapely.transform(
            geom, lambda c: np.round(np.column_stack(t.transform(c[:, 0], c[:, 1])), 7),
            include_z=False)
    return reproyectar


def _listas(x):
    return [_listas(i) for i in x] if isinstance(x, (list, tuple)) else float(x)


def a_geojson(geom):
    d = mapping(geom)
    return {"type": d["type"], "coordinates": _listas(d["coordinates"])}


def _posiciones(coords):
    if coords and isinstance(coords[0], (int, float)):
        yield coords
    else:
        for c in coords:
            yield from _posiciones(c)


def _anillos(g):
    if g["type"] == "Polygon":
        return g["coordinates"]
    if g["type"] == "MultiPolygon":
        return [a for poligono in g["coordinates"] for a in poligono]
    return []


def revisar_geojson(g, bbox, tipos):
    """Lista de problemas de un GeoJSON (vacía si pasa). Ver M6-N05, lista mínima."""
    if g.get("type") not in tipos:
        return [f"tipo no permitido: {g.get('type')}"]
    problemas = []
    for p in _posiciones(g["coordinates"]):
        if len(p) != 2:
            problemas.append("posición con longitud distinta de 2")
            break
        lon, lat = p
        if not (np.isfinite(lon) and np.isfinite(lat)):
            problemas.append("coordenada no finita")
            break
        if not (-180 <= lon <= 180 and -90 <= lat <= 90):
            problemas.append(f"fuera de rango lon/lat: {p}")
            break
        if not (bbox["lon_min"] <= lon <= bbox["lon_max"]
                and bbox["lat_min"] <= lat <= bbox["lat_max"]):
            problemas.append(f"fuera del dominio esperado: {p}")
            break
    for anillo in _anillos(g):
        if len(anillo) < 4 or anillo[0] != anillo[-1]:
            problemas.append("anillo abierto o con menos de 4 posiciones")
            break
    return problemas


def construir_geometria(wkt, reproyectar, bbox, tipos):
    """WKT en LCC -> (GeoJSON en WGS84, None) o (None, motivo)."""
    try:
        geom = shapely.from_wkt(wkt)
    except Exception as e:  # noqa: BLE001
        return None, f"WKT ilegible: {e}"
    if geom.is_empty:
        return None, "geometría vacía"
    g = reproyectar(geom)
    if not shapely.is_valid(g):
        return None, f"geometría inválida: {shapely.is_valid_reason(g)}"
    gj = a_geojson(g)
    problemas = revisar_geojson(gj, bbox, tipos)
    return (gj, None) if not problemas else (None, "; ".join(problemas))


# --------------------------------------------------------------------- Spark
def crear_spark(memoria="2g"):
    os.environ.setdefault("JAVA_HOME", "/usr/lib/jvm/java-11-openjdk-amd64")
    from pyspark.sql import SparkSession
    from sedona.register import SedonaRegistrator
    from sedona.utils import KryoSerializer, SedonaKryoRegistrator
    spark = (SparkSession.builder.master("local[*]").appName("GeoBigData-ETL")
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


def leer_manzanas(spark, cfg):
    # Valores CRUDOS: los negativos (-6, -8, -9) son códigos de supresión de INEGI y se conservan.
    # La limpieza del notebook (nulo o negativo -> 0, celda 26) se aplica en 04_analisis.py.
    df = spark.read.parquet(_ruta(cfg, "scince", f'{cfg["estado"]}.parquet'))
    df = df.selectExpr("CVEGEO", *cfg["variables"], "ST_AsText(geometry) as wkt")
    return [r.asDict() for r in df.collect()]


def leer_denue(spark, cfg):
    df = spark.read.parquet(_ruta(cfg, "denue", f'{cfg["entidad_clave"]}.parquet'))
    df = df.selectExpr("clee", "nom_estab", "codigo_act", "nombre_act", "cve_ent",
                       "latitud", "longitud", "ST_AsText(geometry) as wkt")
    return [r.asDict() for r in df.collect()]


# ----------------------------------------------------------- construir docs
def docs_manzanas(filas, cfg, reproyectar):
    docs, rechazos = [], []
    for f in filas:
        gj, motivo = construir_geometria(f["wkt"], reproyectar, cfg["dominio_bbox"],
                                         ["Polygon", "MultiPolygon"])
        if motivo:
            rechazos.append({"_id": f["CVEGEO"], "motivo": motivo})
            continue
        docs.append({
            "_id": f["CVEGEO"],
            "entidad": {"clave": cfg["entidad_clave"]},
            "variables": {v: float(f[v]) for v in cfg["variables"]
                          if f[v] is not None and f[v] == f[v]},   # sin nulos ni NaN
            "fuente": {"nombre": "SCINCE 2020", "anio": 2020},
            "geometria": gj})
    return docs, rechazos


def docs_denue(filas, cfg, reproyectar):
    corte = datetime(2022, 5, 1, tzinfo=timezone.utc)
    docs, rechazos, difs = [], [], []
    for f in filas:
        clase = f["codigo_act"]
        if not f["clee"] or not clase or len(clase) != 6 or f["latitud"] is None or f["longitud"] is None:
            rechazos.append({"_id": f["clee"], "motivo": "clee, codigo_act o lat/lon inválidos"})
            continue
        punto = {"type": "Point", "coordinates": [round(float(f["longitud"]), 7),
                                                  round(float(f["latitud"]), 7)]}
        problemas = revisar_geojson(punto, cfg["dominio_bbox"], ["Point"])
        if problemas:
            rechazos.append({"_id": f["clee"], "motivo": "; ".join(problemas)})
            continue
        # Control: el punto de la columna geometry (LCC) debe coincidir con lat/lon
        gj, motivo = construir_geometria(f["wkt"], reproyectar, cfg["dominio_bbox"], ["Point"])
        if gj:
            lon, lat = gj["coordinates"]
            difs.append(max(abs(lon - punto["coordinates"][0]), abs(lat - punto["coordinates"][1])))
        d = {"_id": f["clee"],
             "entidad": {"clave": f["cve_ent"] or cfg["entidad_clave"]},
             "actividad": {"sector": clase[:2], "rama": clase[:3], "clase": clase},
             "fuente": {"nombre": "DENUE", "corte": corte},
             "geometria": punto}
        if f["nom_estab"]:
            d["nombre"] = f["nom_estab"]
        if f["nombre_act"]:
            d["actividad"]["nombre"] = f["nombre_act"]
        docs.append(d)
    return docs, rechazos, difs


def guardar_rechazos(nombre, rechazos):
    if not rechazos:
        return
    Path("data").mkdir(exist_ok=True)
    ruta = Path("data") / f"rechazos_{nombre}.jsonl"
    with open(ruta, "w", encoding="utf-8") as f:
        for r in rechazos:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"  rechazos guardados en {ruta}")


# -------------------------------------------------------------------- Mongo
def cargar(coleccion, docs):
    from pymongo import ReplaceOne
    for i in range(0, len(docs), TAMANO_LOTE):
        lote = docs[i:i + TAMANO_LOTE]
        coleccion.bulk_write([ReplaceOne({"_id": d["_id"]}, d, upsert=True) for d in lote],
                             ordered=False)
    print(f"  {coleccion.name}: {len(docs):,} documentos cargados (upsert)")


def cargar_fusionando(coleccion, docs):
    """Upsert que FUSIONA: fija cada variable (variables.X) y los demás campos, sin borrar las
    variables que ya estaban (p. ej. las de otro caso). Idempotente."""
    from pymongo import UpdateOne
    for i in range(0, len(docs), TAMANO_LOTE):
        ops = []
        for d in docs[i:i + TAMANO_LOTE]:
            fijar = {k: v for k, v in d.items() if k not in ("_id", "variables")}
            fijar.update({f"variables.{k}": v for k, v in d["variables"].items()})
            cambio = {"$set": fijar}
            if not d["variables"]:       # sin variables válidas: solo se crea el objeto si el doc es nuevo
                cambio["$setOnInsert"] = {"variables": {}}
            ops.append(UpdateOne({"_id": d["_id"]}, cambio, upsert=True))
        coleccion.bulk_write(ops, ordered=False)
    print(f"  {coleccion.name}: {len(docs):,} documentos cargados (upsert fusionando variables)")


def medir_capacidad(db, totales):
    print("\nCapacidad (extrapolación lineal desde la muestra; Atlas M0 = 512 MB):")
    total_mb = 0.0
    for nombre, n_total in totales.items():
        try:
            s = db.command("collStats", nombre)
        except Exception as e:  # noqa: BLE001
            print(f"  {nombre}: no se pudo medir ({e})")
            continue
        n = s["count"] or 1
        # avgObjSize: storageSize de una colección recién creada no es representativo
        datos = s["avgObjSize"] * n_total / 1e6
        indices = s["totalIndexSize"] / n * n_total / 1e6
        total_mb += datos + indices
        print(f"  {nombre}: muestra={n:,} docs, avgObjSize={s['avgObjSize']:,.0f} B, "
              f"índices={ {k: v for k, v in s['indexSizes'].items()} }")
        print(f"    estimado completo ({n_total:,} docs): datos≈{datos:,.1f} MB, índices≈{indices:,.1f} MB")
    print(f"  TOTAL estimado manzanas+negocios: {total_mb:,.1f} MB de {LIMITE_M0_MB} MB "
          f"({100 * total_mb / LIMITE_M0_MB:.0f}%)")
    print("  (aún sin resultados_manzanas/resultados_clusters; dejar holgura para ellos)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="casos/fase1_aguascalientes/config.yaml")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--muestra", type=int, default=1000)
    g.add_argument("--completo", action="store_true")
    ap.add_argument("--solo-validar", action="store_true", help="no escribe en MongoDB")
    ap.add_argument("--solo", choices=["manzanas", "denue"], default=None,
                    help="carga solo una colección (requiere --completo); útil para añadir variables "
                         "nuevas sin recargar el DENUE")
    ap.add_argument("--vaciar", action="store_true",
                    help="permite vaciar manzanas_scince y denue_negocios antes de una muestra")
    a = ap.parse_args()
    cfg = cargar_config(a.config)
    if a.solo and not a.completo:
        raise SystemExit("--solo requiere --completo")
    reproyectar = crear_transformador(cfg)

    spark = crear_spark()
    print("Leyendo Parquet con Spark + Sedona...")
    filas_m = leer_manzanas(spark, cfg) if a.solo != "denue" else []
    filas_d = leer_denue(spark, cfg) if a.solo != "manzanas" else []
    total_m, total_d = len(filas_m), len(filas_d)
    print(f"  manzanas: {total_m:,}   negocios: {total_d:,}")

    if not a.completo:
        rng = np.random.default_rng(1)
        filas_m = [filas_m[i] for i in rng.choice(total_m, min(a.muestra, total_m), replace=False)]
        filas_d = [filas_d[i] for i in rng.choice(total_d, min(a.muestra, total_d), replace=False)]
        print(f"  MODO MUESTRA: {len(filas_m):,} manzanas, {len(filas_d):,} negocios")

    print("Reproyectando y validando...")
    dm, rm = docs_manzanas(filas_m, cfg, reproyectar)
    dd, rd, difs = docs_denue(filas_d, cfg, reproyectar)
    print(f"  manzanas válidas: {len(dm):,}  rechazadas: {len(rm):,}")
    print(f"  negocios válidos: {len(dd):,}  rechazados: {len(rd):,}")
    if difs:
        p99 = float(np.percentile(difs, 99))
        print(f"  control lat/lon vs geometry: máx={max(difs):.2e}°  p99={p99:.2e}° "
              + ("OK" if max(difs) < UMBRAL_CONTROL_GRADOS else "REVISAR: supera ~11 m"))
    guardar_rechazos("manzanas", rm)
    guardar_rechazos("denue", rd)
    if a.solo_validar:
        print("--solo-validar: no se escribió nada en MongoDB.")
        return

    from dotenv import load_dotenv
    from pymongo import MongoClient
    import esquema_mongodb as esq
    load_dotenv()
    db = MongoClient(os.environ["MONGODB_URI"])[os.environ["MONGODB_DB"]]
    print("Preparando colecciones y validadores...")
    esq.crear_colecciones(db)

    if not a.completo:
        for nombre in ("manzanas_scince", "denue_negocios"):
            n = db[nombre].count_documents({})
            if n and not a.vaciar:
                raise SystemExit(f"{nombre} ya tiene {n:,} documentos. Para medir la muestra "
                                 f"limpia usa --vaciar (se pueden recargar desde los Parquet).")
            if n:
                db[nombre].delete_many({})

    print("Cargando...")
    if a.solo != "denue":
        cargar_fusionando(db["manzanas_scince"], dm)
    if a.solo != "manzanas":
        cargar(db["denue_negocios"], dd)
    print("Creando índices (si hay una geometría inválida para 2dsphere, fallará aquí)...")
    esq.crear_indices(db, ["manzanas_scince", "denue_negocios"])
    if not a.completo:
        medir_capacidad(db, {"manzanas_scince": total_m, "denue_negocios": total_d})


if __name__ == "__main__":
    main()
