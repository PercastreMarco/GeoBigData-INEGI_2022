#!/usr/bin/env python3
"""Mide el volumen de Guanajuato (SCINCE + DENUE) para planear la carga al M0 y documentar
la cobertura de las variables del proyecto. Solo lee; no escribe en MongoDB.

Uso (desde la raíz del repo):
    python PROYECTO/scripts/00_medir_volumen.py
Escribe también PROYECTO/datos/volumen_guanajuato.md
"""
import argparse
import re
from pathlib import Path

from pyspark.sql import SparkSession
from pyspark.sql import functions as F

ap = argparse.ArgumentParser()
ap.add_argument("--raw", default="data/raw")
ap.add_argument("--estado", default="11_GTO")
ap.add_argument("--entidad", default="11")
ap.add_argument("--salida", default="PROYECTO/datos/volumen_guanajuato.md")
a = ap.parse_args()

VARIABLES = ["POB1", "EDU1", "EDU4", "EDU7", "EDU10", "EDU13", "EDU16",
             "EDU1_R", "EDU4_R", "EDU7_R", "EDU10_R", "EDU13_R", "EDU16_R",
             "EDU40_R", "EDU49_R", "ECO1_R", "ECO7_R", "ECO25_R", "ECO28_R", "VIV82_R"]
# Bytes por documento: supuestos para estimar el tamaño en MongoDB (se declaran en el reporte).
BYTES_MANZANA = 1200
BYTES_ESCUELA = 450
M0_MB = 512

lineas = []


def p(texto=""):
    print(texto)
    lineas.append(texto)


def du_mb(ruta: Path) -> float:
    if ruta.is_file():
        return ruta.stat().st_size / 1e6
    return sum(f.stat().st_size for f in ruta.rglob("*") if f.is_file()) / 1e6


spark = (SparkSession.builder.master("local[2]").appName("volumen_gto")
         .config("spark.ui.enabled", "false").config("spark.driver.memory", "3g")
         .config("spark.sql.shuffle.partitions", "8").getOrCreate())
spark.sparkContext.setLogLevel("ERROR")

raw = Path(a.raw)
ruta_s = next((raw / "SCINCE_Parquets").glob(f"{a.estado}.parquet"))
ruta_d = next((raw / "DENUE_Parquets").glob(f"{a.entidad}.parquet"))

p(f"# Volumen de Guanajuato ({a.estado})\n")
p(f"Generado por `PROYECTO/scripts/00_medir_volumen.py`. Parquet SCINCE: {du_mb(ruta_s):.0f} MB; "
  f"Parquet DENUE: {du_mb(ruta_d):.0f} MB (en disco, comprimido).\n")

# ---------------- SCINCE ----------------
s = spark.read.parquet(str(ruta_s))
n = s.count()
patron_var = re.compile(r"^[A-Za-z]+\d+(_R)?$")
no_var = [c for c in s.columns if not patron_var.match(c)]
p("## SCINCE 2020 (manzanas)\n")
p(f"- Manzanas: **{n:,}**; columnas: {len(s.columns)}")
p(f"- Columnas que no son variables (identificadores, geometría, nombres): `{', '.join(no_var)}`")

habitadas = s.filter(F.col("POB1") > 0) if "POB1" in s.columns else s
nh = habitadas.count()
if "POB1" in s.columns:
    pob = s.agg(F.sum("POB1")).first()[0]
    p(f"- Población total (suma de `POB1`): **{int(pob):,}**; manzanas con `POB1` > 0: **{nh:,}**")

p("\nCobertura de las variables del proyecto, solo en manzanas con `POB1` > 0 "
  "(con dato = valor ≥ 0; suprimido = valor negativo; nulo = sin valor):\n")
p("| Variable | con dato | suprimido | nulo | códigos negativos (valor: manzanas) | suma publicada |")
p("|---|---|---|---|---|---|")
for v in VARIABLES:
    if v not in s.columns:
        p(f"| `{v}` | no existe en el Parquet | | | | |")
        continue
    c = F.col(v).cast("double")
    r = habitadas.agg(
        F.sum(F.when(c >= 0, 1).otherwise(0)).alias("ok"),
        F.sum(F.when(c < 0, 1).otherwise(0)).alias("neg"),
        F.sum(F.when(c.isNull(), 1).otherwise(0)).alias("nul"),
        F.sum(F.when(c >= 0, c).otherwise(0)).alias("suma")).first()
    negs = habitadas.filter(c < 0).groupBy(c.alias("v")).count().orderBy("v").collect()
    negtxt = ", ".join(f"{int(x['v'])}: {x['count']:,}" for x in negs) or "-"
    suma = "" if v.endswith("_R") else f"{r['suma']:,.0f}"
    p(f"| `{v}` | {100 * r['ok'] / nh:.1f}% | {100 * r['neg'] / nh:.1f}% | "
      f"{100 * r['nul'] / nh:.1f}% | {negtxt} | {suma} |")

# ---------------- DENUE ----------------
d = spark.read.parquet(str(ruta_d))
nd = d.count()
cols_l = {c.lower(): c for c in d.columns}


def buscar(*claves):
    for k in claves:
        for cl, orig in cols_l.items():
            if k in cl:
                return orig
    return None


c_scian = buscar("codigo_act", "scian", "codigo")
c_nombre_act = buscar("nombre_act")
c_perocu = buscar("per_ocu")
c_fechas = [c for c in d.columns if "fecha" in c.lower()]
p("\n## DENUE mayo 2022\n")
p(f"- Establecimientos: **{nd:,}**; columnas: {len(d.columns)}")
p(f"- Columnas: `{', '.join(d.columns)}`")
p(f"- Columna de clase SCIAN detectada: `{c_scian}`; de estrato de personal: `{c_perocu}`; "
  f"columnas de fecha: `{', '.join(c_fechas) or 'ninguna'}`")

if c_scian:
    cod = F.col(c_scian).cast("string")
    esc = d.filter(cod.startswith("61"))
    ne = esc.count()
    p(f"- Establecimientos del sector 61 (servicios educativos): **{ne:,}**\n")
    cols_g = [cod.alias("clase")] + ([F.col(c_nombre_act).alias("nombre_clase")] if c_nombre_act else [])
    tabla = (esc.groupBy(*cols_g).count().orderBy(F.desc("count")).limit(40).collect())
    p("Clases SCIAN del sector 61 (las 40 con más establecimientos):\n")
    p("| Clase | Nombre | Establecimientos |")
    p("|---|---|---|")
    for r in tabla:
        nom = r["nombre_clase"] if c_nombre_act else ""
        p(f"| {r['clase']} | {nom} | {r['count']:,} |")
    if c_perocu:
        p("\nEstratos de personal ocupado en el sector 61:\n")
        for r in esc.groupBy(c_perocu).count().orderBy(F.desc("count")).collect():
            p(f"- {r[c_perocu]}: {r['count']:,}")
    for cf in c_fechas:
        mm = d.agg(F.min(cf), F.max(cf), F.sum(F.when(F.col(cf).isNull(), 1).otherwise(0))).first()
        p(f"\n`{cf}`: mínimo `{mm[0]}`, máximo `{mm[1]}`, nulos {mm[2]:,} (sobre todo el DENUE).")
else:
    ne = 0
    p("- No se pudo detectar la columna SCIAN; revisar la lista de columnas.")

# ---------------- Capacidad M0 ----------------
est_m = n * BYTES_MANZANA / 1e6
est_e = ne * BYTES_ESCUELA / 1e6
p("\n## Estimación para el M0 (512 MB compartidos por todas las bases del clúster)\n")
p(f"Supuestos (a validar con una carga de prueba): {BYTES_MANZANA} bytes por documento de manzana "
  f"y {BYTES_ESCUELA} por escuela, sin contar índices.\n")
p(f"- `manzanas`: {n:,} × {BYTES_MANZANA} B ≈ **{est_m:.0f} MB**")
p(f"- `escuelas`: {ne:,} × {BYTES_ESCUELA} B ≈ **{est_e:.0f} MB**")
p(f"- Total sin índices ≈ **{est_m + est_e:.0f} MB** de {M0_MB} MB "
  f"({100 * (est_m + est_e) / M0_MB:.0f}% del cupo, antes de sumar las bases de los casos y los índices).")

Path(a.salida).parent.mkdir(parents=True, exist_ok=True)
Path(a.salida).write_text("\n".join(lineas) + "\n", encoding="utf-8")
print(f"\nGuardado en {a.salida}")
spark.stop()
