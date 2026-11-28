"""Inspección de los Parquet descargados, sin Spark ni Java (solo pyarrow).
Resuelve los pendientes del diseño del esquema (docs/ESQUEMA_MONGODB.md):
  - ¿DENUE trae un identificador de unidad económica para usar como _id?
  - ¿Cómo está codificada la geometría (WKB/WKT) y en qué CRS parece estar?
  - ¿Existen las columnas que pide config.yaml?

Uso: python scripts/02_inspeccionar_parquets.py
"""
import re
from pathlib import Path

import pyarrow as pa
import pyarrow.dataset as ds
import shapely
from comun import cargar_con_base
import yaml

MUESTRA = 200


def cargar_config(ruta="casos/fase1_aguascalientes/config.yaml"):
    return cargar_con_base(ruta)


def ruta_parquet(cfg, fuente, nombre):
    base = Path(cfg["datos"]["directorio_raw"]) / cfg["datos"][fuente]["directorio"]
    candidatos = [p for p in base.rglob(nombre) if p.name == nombre]
    if not candidatos:
        raise SystemExit(f"No encuentro {nombre} en {base}. Corre primero 01_descargar_datos.py")
    return candidatos[0]


def parsear_geometrias(col: pa.ChunkedArray):
    """Devuelve (formato, lista de geometrías shapely) según el tipo físico."""
    vals = [v for v in col.to_pylist() if v is not None]
    if not vals:
        return "vacía", []
    if pa.types.is_binary(col.type) or pa.types.is_large_binary(col.type):
        return "WKB (binario)", [shapely.from_wkb(v) for v in vals]
    if pa.types.is_string(col.type) or pa.types.is_large_string(col.type):
        return "WKT (texto)", [shapely.from_wkt(v) for v in vals]
    return f"desconocido ({col.type})", []


def resumen_geometria(col):
    formato, geoms = parsear_geometrias(col)
    print(f"  geometría: formato={formato}")
    if not geoms:
        return
    tipos = sorted({g.geom_type for g in geoms})
    xmin, ymin, xmax, ymax = shapely.total_bounds(geoms)
    proyectado = max(abs(xmin), abs(xmax), abs(ymin), abs(ymax)) > 360
    print(f"  tipos de geometría en la muestra: {tipos}")
    print(f"  extensión de la muestra: x[{xmin:.1f}, {xmax:.1f}] y[{ymin:.1f}, {ymax:.1f}]")
    print("  CRS aparente: " + ("PROYECTADO en metros (consistente con LCC EPSG:6372)"
                              if proyectado else "GEOGRÁFICO en grados (revisar si ya es WGS84)"))
    invalidas = sum(1 for g in geoms if not g.is_valid)
    print(f"  geometrías inválidas en la muestra: {invalidas}/{len(geoms)}")


def inspeccionar(titulo, ruta, requeridas, buscar_id=False, col_codigo=None):
    print(f"\n=== {titulo}: {ruta} ===")
    d = ds.dataset(ruta, format="parquet")
    filas = d.count_rows()
    print(f"  filas: {filas:,}   columnas: {len(d.schema.names)}")
    for nombre, tipo in zip(d.schema.names, d.schema.types):
        print(f"    - {nombre}: {tipo}")

    faltan = [c for c in requeridas if c not in d.schema.names]
    print(f"  columnas requeridas por config.yaml: " +
          ("todas presentes" if not faltan else f"FALTAN {faltan}"))

    muestra = d.scanner().head(MUESTRA)
    if "geometry" in muestra.schema.names:
        resumen_geometria(muestra["geometry"])
    else:
        print("  ATENCIÓN: no hay columna 'geometry'")

    if buscar_id:
        cands = [c for c in d.schema.names if re.search(r"(^|_)id($|_)|clave|clee|folio", c, re.I)]
        print(f"  candidatas a _id: {cands or 'ninguna evidente'}")
        for c in cands:
            serie = d.to_table(columns=[c])[c]
            unicos = len(serie.unique())
            nulos = serie.null_count
            print(f"    {c}: únicos={unicos:,} de {filas:,}, nulos={nulos:,} "
                  + ("-> sirve como _id" if unicos == filas and nulos == 0 else "-> NO es único"))
    if col_codigo and col_codigo in d.schema.names:
        t = d.to_table(columns=[col_codigo])[col_codigo]
        ejemplo = t.slice(0, 5).to_pylist()
        print(f"  {col_codigo} (tipo {t.type}), ejemplos: {ejemplo}")


def main():
    cfg = cargar_config()
    p_scince = ruta_parquet(cfg, "scince", f'{cfg["estado"]}.parquet')
    p_denue = ruta_parquet(cfg, "denue", f'{cfg["entidad_clave"]}.parquet')
    inspeccionar("SCINCE 2020", p_scince, ["CVEGEO", "geometry", *cfg["variables"]])
    inspeccionar("DENUE 2022-05", p_denue, ["codigo_act", "geometry"],
                 buscar_id=True, col_codigo="codigo_act")
    print("\nCopia esta salida completa en el chat para fijar _id, la lectura de geometría y los tipos.")


if __name__ == "__main__":
    main()