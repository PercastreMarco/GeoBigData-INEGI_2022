"""Verifica la unión de las manzanas de MongoDB con el índice de marginación urbana por AGEB (CONAPO, 2020).

Solo lee: no escribe en MongoDB. La clave de unión es la AGEB de 13 caracteres (entidad+municipio+localidad+AGEB) = los
primeros 13 caracteres del _id de la manzana.

Uso (desde la raíz del repositorio, con .venv activo y MONGODB_URI en .env):
    python PROYECTO/analisis/10_verificar_union_imu.py [--csv data/raw/imu_2020.csv] [--grs data/raw/grs_ageb_2020.csv]
Salida: PROYECTO/analisis/union_imu.md
"""
import argparse, os, sys
from collections import Counter
from datetime import datetime
from pathlib import Path
import pandas as pd

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
ap = argparse.ArgumentParser()
ap.add_argument("--csv", default="data/raw/imu_2020.csv")
ap.add_argument("--grs", default="data/raw/grs_ageb_2020.csv", help="Grado de rezago social por AGEB (CONEVAL); opcional")
ap.add_argument("--db", default="proyecto_gto")
a = ap.parse_args()

from dotenv import load_dotenv
from pymongo import MongoClient
load_dotenv()
imu = pd.read_csv(a.csv, dtype={"CVE_AGEB": str, "AGEB": str})
imu = imu[imu.ENT == 11].copy()
claves = set(imu.CVE_AGEB)
claves_grs = None
if Path(a.grs).exists():
    grs = pd.read_csv(a.grs, dtype={"folio_ageb": str}, usecols=["clave_entidad", "folio_ageb"], low_memory=False)
    claves_grs = set(grs[grs.clave_entidad == 11].folio_ageb)

cli = MongoClient(os.environ["MONGODB_URI"], serverSelectionTimeoutMS=15000)
docs = list(cli[a.db]["manzanas"].find({}, {"_id": 1, "municipio": 1}))
n = len(docs)
mz = pd.DataFrame({"id": [d["_id"] for d in docs], "mun": [d.get("municipio") for d in docs]})
# Exposición (niños de 3 a 14 años que asisten o no asisten) con la misma función que usan los análisis
mz["expo"] = float("nan")
try:
    from comun import modulo_riesgo
    r = modulo_riesgo()
    _, _, E, _ = r.calcular(r.cargar(cli[a.db]), 1)
    mz["expo"] = mz.id.map(pd.Series(E["n"]).rename(index=str))
except Exception as ex:  # la cobertura por manzanas se reporta igual
    print(f"Aviso: no se pudo calcular la exposición ({type(ex).__name__}: {ex}); solo se reporta cobertura por manzanas.")
mz["ageb13"] = mz.id.str[:13]
mz["ok"] = mz.ageb13.isin(claves)
agebs_mz = set(mz.ageb13)

L = [f"# Unión de manzanas con el índice de marginación urbana por AGEB (CONAPO 2020)\n",
     f"Calculado el {datetime.now():%Y-%m-%d %H:%M}. Archivo: `{a.csv}`. Clave: los primeros 13 caracteres del `_id` de la manzana.\n",
     "| Medida | Valor |", "|---|---|",
     f"| AGEB de Guanajuato en el CSV | {len(claves):,} |",
     f"| AGEB distintas en las manzanas de MongoDB | {len(agebs_mz):,} |",
     f"| AGEB de las manzanas que están en el CSV | {len(agebs_mz & claves):,} ({100*len(agebs_mz & claves)/len(agebs_mz):.1f}%) |",
     f"| AGEB del CSV sin manzanas en MongoDB | {len(claves - agebs_mz):,} |",
     f"| Manzanas totales | {n:,} |",
     f"| Manzanas con AGEB en el CSV | {int(mz.ok.sum()):,} ({100*mz.ok.mean():.1f}%) |"]
e = mz[mz.expo.notna() & (mz.expo > 0)]
if len(e):
    L.append(f"| Manzanas con exposición > 0 y AGEB en el CSV | {int(e.ok.sum()):,} de {len(e):,} ({100*e.ok.mean():.1f}%) |")
    L.append(f"| Exposición (niños) cubierta | {100*e.loc[e.ok,'expo'].sum()/e.expo.sum():.1f}% |")
if claves_grs is not None:
    mz["ok_grs"] = mz.ageb13.isin(claves_grs)
    L += ["", "## Mismo cálculo con el Grado de Rezago Social por AGEB (CONEVAL)\n", "| Medida | Valor |", "|---|---|",
          f"| AGEB de Guanajuato en el CSV | {len(claves_grs):,} |",
          f"| Manzanas con AGEB en el CSV | {int(mz.ok_grs.sum()):,} ({100*mz.ok_grs.mean():.1f}%) |"]
    e = mz[mz.expo.notna() & (mz.expo > 0)]
    if len(e):
        L.append(f"| Exposición (niños) cubierta | {100*e.loc[e.ok_grs,'expo'].sum()/e.expo.sum():.1f}% |")
L += ["", "## Manzanas sin pareja (índice de marginación), por municipio\n", "| Municipio | Sin pareja | Total | % sin pareja |", "|---|---|---|---|"]
g = mz.groupby("mun").agg(total=("id", "size"), sin=("ok", lambda s: int((~s).sum())))
g["pct"] = 100 * g.sin / g.total
for m, r in g[g.sin > 0].sort_values("sin", ascending=False).head(15).iterrows():
    L.append(f"| {m} | {int(r.sin):,} | {int(r.total):,} | {r.pct:.1f}% |")
L += ["", "## Ejemplos de AGEB sin pareja (primeras 10)\n", ", ".join(sorted(agebs_mz - claves)[:10]) or "ninguna"]
(AQUI / "union_imu.md").write_text("\n".join(L) + "\n", encoding="utf-8")
print("\n".join(L))
