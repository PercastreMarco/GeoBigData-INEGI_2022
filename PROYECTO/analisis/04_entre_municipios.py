#!/usr/bin/env python3
"""Análisis 2: diferencias entre municipios y dentro de ellos (Kruskal–Wallis y tamaño de efecto ε²).

Pregunta: ¿la inasistencia (tasa por manzana) y el índice de riesgo varían más entre municipios o dentro de ellos?
ε² = (H − g + 1) / (N − g) (g municipios, N manzanas): proporción aproximada de la variabilidad de rangos explicada por el municipio.
Se usan manzanas con exposición ≥ 10 niños (tasas menos ruidosas) y municipios con ≥ 30 de ellas; se reporta k = 1 y k = 2.

Uso (raíz del repo):  python PROYECTO/analisis/04_entre_municipios.py
"""
import json
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from comun import cargar_escenarios  # noqa: E402

MIN_EXPO, MIN_MANZANAS = 10, 30


def kw(valores, grupos):
    g = [v.to_numpy() for _, v in valores.groupby(grupos) if len(v) > 0]
    H, p = stats.kruskal(*g)
    N, gg = len(valores), len(g)
    return {"H": float(H), "p": float(p), "g": gg, "N": int(N), "epsilon2": float(max((H - gg + 1) / (N - gg), 0.0))}


def main():
    df, esc = cargar_escenarios()
    res, tabla = {}, None
    for k, e in esc.items():
        d = pd.DataFrame({"mun": df.municipio, "n": e["n"], "c": e["casos"], "indice": e["indice"]})
        d["tasa"] = d.c / d.n.where(d.n > 0)
        d = d[d.n >= MIN_EXPO]
        cuenta = d.mun.value_counts()
        d = d[d.mun.isin(cuenta[cuenta >= MIN_MANZANAS].index)]
        r = {"manzanas": int(len(d)), "municipios": int(d.mun.nunique()),
             "tasa": kw(d.tasa, d.mun), "indice": kw(d.indice, d.mun)}
        # dispersión: tasa mediana por municipio (entre) frente a rango intercuartil dentro (mediana de IQR municipales)
        por = d.groupby("mun").tasa
        med = por.median()
        iqr = por.quantile(.75) - por.quantile(.25)
        r["entre_rango_medianas_p10_p90"] = [float(med.quantile(.1)), float(med.quantile(.9))]
        r["dentro_iqr_mediano"] = float(iqr.median())
        r["entre_iqr_medianas"] = float(med.quantile(.75) - med.quantile(.25))
        res[k] = r
        if k == 1:
            tabla = pd.DataFrame({"manzanas": por.size(), "tasa_mediana": med, "indice_mediano": d.groupby("mun").indice.median(),
                                  "tasa_ponderada": d.groupby("mun").c.sum() / d.groupby("mun").n.sum()})
            tabla = tabla.sort_values("tasa_ponderada", ascending=False)

    L = ["# Análisis 2: diferencias entre municipios y dentro de ellos\n",
         f"Calculado el {datetime.now():%Y-%m-%d %H:%M}. Manzanas con exposición ≥ {MIN_EXPO} niños; municipios con ≥ {MIN_MANZANAS} de ellas.\n",
         "## Método\n",
         "Prueba de **Kruskal–Wallis** (no paramétrica: la tasa por manzana es asimétrica y con muchos ceros) y tamaño de efecto "
         "**ε² = (H − g + 1)/(N − g)**; valores cercanos a 0 indican que el municipio explica poco; cercanos a 1, mucho. "
         "Con miles de manzanas el valor p casi siempre es chico, por eso se interpreta ε², no p.\n",
         "## Resultados\n", "| Variable | k | Manzanas | Municipios | H | p | ε² |", "|---|---|---|---|---|---|---|"]
    for k, r in res.items():
        for v in ("tasa", "indice"):
            t = r[v]
            L.append(f"| {v} | {k} | {t['N']:,} | {t['g']} | {t['H']:,.1f} | {t['p']:.2e} | {t['epsilon2']:.3f} |")
    r = res[1]
    L += [f"\nTasa mediana entre municipios (percentiles 10–90): {100*r['entre_rango_medianas_p10_p90'][0]:.1f}% a {100*r['entre_rango_medianas_p10_p90'][1]:.1f}%; "
          f"rango intercuartil de las medianas: {100*r['entre_iqr_medianas']:.1f} puntos; "
          f"rango intercuartil **dentro** de un municipio (mediana): {100*r['dentro_iqr_mediano']:.1f} puntos (k = 1).\n",
          "## Los 10 municipios con mayor tasa ponderada (k = 1)\n", "| Municipio | Manzanas | Tasa ponderada | Tasa mediana | Índice mediano |", "|---|---|---|---|---|"]
    for mun, f in tabla.head(10).iterrows():
        L.append(f"| {mun} | {int(f.manzanas):,} | {100*f.tasa_ponderada:.2f}% | {100*f.tasa_mediana:.2f}% | {f.indice_mediano:.3f} |")
    L += ["\n## Cómo leerlo\n",
          "- Si ε² es bajo, la desigualdad está **dentro** de los municipios: focalizar por manzana aporta más que por municipio.",
          "- Si es alto, el municipio ya resume buena parte del riesgo y conviene combinar ambos niveles.",
          "- Se excluyen manzanas con poca exposición para que la tasa no sea puro ruido; esto es un supuesto que cambia el universo analizado.",
          "- Diferencias entre municipios no implican causalidad ni que el municipio sea el factor operativo (puede ser composición urbana)."]
    (AQUI / "entre_municipios.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    (AQUI / "entre_municipios.json").write_text(json.dumps({"resultados": res, "min_expo": MIN_EXPO, "min_manzanas": MIN_MANZANAS},
                                                           ensure_ascii=False, indent=2, default=float), encoding="utf-8")
    tabla.round(5).to_csv(AQUI / "entre_municipios_tabla.csv", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
