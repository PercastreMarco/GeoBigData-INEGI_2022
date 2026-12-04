#!/usr/bin/env python3
"""Comparación del índice de riesgo v1 con una v2 que cambia solo el componente de vulnerabilidad.

v1: ECO25_R, ECO7_R (mayor = más vulnerable) y EDU49_R, EDU40_R, VIV82_R, VIV83_R (mayor = menos).
v2: EDU40_R, EDU49_R, VIV82_R, VIV83_R, VIV84_R (mayor = menos). Sin ECO25_R ni ECO7_R: cobertura de 63–65% y asociación débil
o inestable entre k = 1 y k = 2 (EDA, `eda_variables.md`). Pesos, credibilidad, lejanía y exposición no cambian.

Compara: orden (Spearman, solape del top 500 estatal y del top 50 municipal), cobertura del componente y poder de
discriminación (Gini de la curva de concentración, como en el análisis 1) para k = 1 y k = 2.
NO escribe en MongoDB: adoptar la v2 como oficial es una decisión aparte (reescribiría `riesgo`).

Uso (raíz del repo):  python PROYECTO/analisis/08_comparar_v2.py
"""
import importlib.util
import json
import os
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from comun import modulo_riesgo  # noqa: E402

V2 = [("EDU40_R", False), ("EDU49_R", False), ("VIV82_R", False), ("VIV83_R", False), ("VIV84_R", False)]


def conc():
    spec = importlib.util.spec_from_file_location("conc", AQUI / "03_concentracion.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def correr_version(r, df, vul):
    r.VULNERABILIDAD = vul
    out = {}
    for k in (1, 2):
        I, comp, E, info = r.calcular(df, k)
        out[k] = {"indice": I, "comp": comp, "n": E["n"], "casos": E["casos"]}
    return out


def main():
    from dotenv import load_dotenv
    from pymongo import MongoClient
    load_dotenv(".env")
    r = modulo_riesgo()
    v1 = list(r.VULNERABILIDAD)
    r.VULNERABILIDAD = v1 + [x for x in V2 if x not in v1]  # para cargar todas las columnas
    db = MongoClient(os.environ["MONGODB_URI"], serverSelectionTimeoutMS=20000)[os.environ.get("DB", "proyecto_gto")]
    df = r.cargar(db)
    comparar(df, r, v1)


def comparar(df, r, v1):
    c = conc()
    res1, res2 = correr_version(r, df, v1), correr_version(r, df, V2)
    I1 = (res1[1]["indice"] + res1[2]["indice"]) / 2
    I2 = (res2[1]["indice"] + res2[2]["indice"]) / 2
    out = {"orden": {}, "gini": {}, "cobertura_componente": {}}
    out["orden"]["spearman_indice"] = float(I1.corr(I2, method="spearman"))
    for top in (500, 5000):
        out["orden"][f"solape_top{top}"] = len(set(I1.nlargest(top).index) & set(I2.nlargest(top).index)) / top
    sol = []
    for _, g in df.groupby("municipio"):
        if len(g) >= 100:
            sol.append(len(set(I1[g.index].nlargest(50).index) & set(I2[g.index].nlargest(50).index)) / 50)
    out["orden"]["mediana_solape_top50_municipal"] = float(np.median(sol))
    for nom, res in (("v1", res1), ("v2", res2)):
        out["cobertura_componente"][nom] = float(res[1]["comp"].vulnerabilidad.notna().mean())
        out["gini"][nom] = {}
        for k in (1, 2):
            e = res[k]
            x, y = c.curva(e["indice"], e["n"], e["casos"])
            xv, yv = c.curva(e["comp"].vulnerabilidad.fillna(e["comp"].vulnerabilidad.median()), e["n"], e["casos"])
            out["gini"][nom][k] = {"indice": c.gini(x, y), "solo_vulnerabilidad": c.gini(xv, yv),
                                   "casos_en_10pct_expo": float(np.interp(.10, x, y))}
    cambios = len(set(I2.nlargest(500).index) - set(I1.nlargest(500).index))

    L = [f"# Comparación del índice v1 con la variante v2 (vulnerabilidad)\n",
         f"Calculado el {datetime.now():%Y-%m-%d %H:%M} · {len(df):,} manzanas · no se modificó MongoDB.\n",
         "## Qué cambia\n",
         "| Versión | Variables de vulnerabilidad |", "|---|---|",
         "| v1 | `ECO25_R`, `ECO7_R` (mayor = más vulnerable); `EDU49_R`, `EDU40_R`, `VIV82_R`, `VIV83_R` (mayor = menos) |",
         "| v2 | `EDU40_R`, `EDU49_R`, `VIV82_R`, `VIV83_R`, `VIV84_R` (mayor = menos) |\n",
         "Exposición, frecuencia suavizada, lejanía, pesos (0.25 cada uno) y tratamiento de la supresión son idénticos.\n",
         "## ¿Cambia el orden?\n", "| Medida | Valor |", "|---|---|",
         f"| Spearman entre el índice v1 y v2 | {out['orden']['spearman_indice']:.3f} |",
         f"| Solape del top 500 estatal | {100*out['orden']['solape_top500']:.1f}% ({cambios} manzanas entran al top 500) |",
         f"| Solape del top 5,000 estatal | {100*out['orden']['solape_top5000']:.1f}% |",
         f"| Mediana del solape del top 50 de cada municipio (≥ 100 manzanas) | {100*out['orden']['mediana_solape_top50_municipal']:.1f}% |",
         f"| Manzanas con componente de vulnerabilidad calculado | v1 {100*out['cobertura_componente']['v1']:.1f}% · v2 {100*out['cobertura_componente']['v2']:.1f}% |\n",
         "## ¿Discrimina mejor? (Gini de la curva de concentración, como en el análisis 1)\n",
         "| Versión | k | Gini del índice | Gini solo del componente de vulnerabilidad | % de casos en el 10% de la exposición |", "|---|---|---|---|---|"]
    for nom in ("v1", "v2"):
        for k in (1, 2):
            g = out["gini"][nom][k]
            L.append(f"| {nom} | {k} | {g['indice']:.3f} | {g['solo_vulnerabilidad']:.3f} | {100*g['casos_en_10pct_expo']:.1f}% |")
    d1 = np.mean([out["gini"]["v2"][k]["indice"] - out["gini"]["v1"][k]["indice"] for k in (1, 2)])
    L += ["", f"Diferencia media de Gini del índice (v2 − v1): {d1:+.3f}.\n",
          "## Cómo decidir\n",
          "- Si el Spearman es alto (≥ 0.95) y el solape del top 500 también, la v1 era robusta a esta elección y se documenta como análisis de sensibilidad, sin cambiar `riesgo`.",
          "- Si la v2 discrimina claramente mejor (Gini mayor en k = 1 **y** k = 2) y cubre más manzanas, hay motivo para adoptarla; hacerlo exige volver a correr `01_indice_riesgo.py` con las nuevas variables, el análisis 2 y el dashboard.",
          "- Mejor Gini no implica mejor medida de riesgo: el Gini mide separación de **casos observados en el mismo censo**, y la v2 usa variables del mismo censo (escolaridad adulta) más cercanas a la respuesta.",
          "- Los componentes de la v2 están correlacionados entre sí (escolaridad adulta y bienes de la vivienda), de modo que el componente pesa más a la dimensión socioeconómica general; es una decisión de contenido, no un resultado estadístico."]
    (AQUI / "comparacion_v1_v2.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    (AQUI / "comparacion_v1_v2.json").write_text(json.dumps(out, ensure_ascii=False, indent=2, default=float), encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
