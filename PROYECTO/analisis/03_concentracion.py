#!/usr/bin/env python3
"""Análisis 1: concentración de la inasistencia escolar y poder de discriminación del índice (curva y Gini).

Curva de concentración actuarial: se ordenan las manzanas de mayor a menor índice y se acumula la proporción de
la exposición (niños de 3 a 14 años) contra la proporción de casos (niños que no asisten). Gini = 2·AUC − 1:
0 = el orden no separa casos, 1 = todos los casos en una fracción mínima de la exposición.
Referencias: orden por la frecuencia suavizada sola y orden "perfecto" por tasa observada (techo, sobreajustado).
Se reporta el rango entre k = 1 y k = 2 (dato suprimido) e IC 95% por bootstrap de manzanas (orden fijo).

Uso (raíz del repo):  python PROYECTO/analisis/03_concentracion.py
"""
import json
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from comun import cargar_escenarios  # noqa: E402

B = 300
SEMILLA = 2022


def curva(orden_score, n, casos):
    """Puntos (x = % exposición, y = % casos) ordenando por score descendente."""
    d = pd.DataFrame({"s": orden_score, "n": n, "c": casos})
    d = d[d.n > 0].sort_values("s", ascending=False, kind="mergesort")
    x = np.r_[0, d.n.cumsum().to_numpy() / d.n.sum()]
    y = np.r_[0, d.c.cumsum().to_numpy() / d.c.sum()]
    return x, y


def gini(x, y):
    return float(2 * (getattr(np, "trapezoid", None) or np.trapz)(y, x) - 1)


def gini_boot(score, n, casos, rng):
    d = pd.DataFrame({"s": score, "n": n, "c": casos})
    d = d[d.n > 0].reset_index(drop=True)
    g = []
    for _ in range(B):
        m = d.iloc[rng.integers(0, len(d), len(d))]
        g.append(gini(*curva(m.s, m.n, m.c)))
    return float(np.percentile(g, 2.5)), float(np.percentile(g, 97.5))


def compartido(x, y, p):
    """Proporción de casos acumulada cuando se alcanza la proporción p de la exposición."""
    return float(np.interp(p, x, y))


def main():
    df, esc = cargar_escenarios()
    rng = np.random.default_rng(SEMILLA)
    res, puntos = {}, {}
    for k, e in esc.items():
        tasa = e["casos"] / e["n"].where(e["n"] > 0)
        orden = {"indice de riesgo": e["indice"], "frecuencia suavizada": e["f_suav"], "tasa observada (techo)": tasa.fillna(-1)}
        res[k] = {}
        for nombre, s in orden.items():
            x, y = curva(s, e["n"], e["casos"])
            r = {"gini": gini(x, y), "casos_en_10pct_expo": compartido(x, y, .10), "casos_en_20pct_expo": compartido(x, y, .20)}
            if nombre != "tasa observada (techo)":
                r["gini_ic95"] = gini_boot(s, e["n"], e["casos"], rng)
            res[k][nombre] = r
            if nombre == "indice de riesgo":
                idx = np.linspace(0, len(x) - 1, 201).astype(int)
                puntos[k] = {"x": x[idx].round(5).tolist(), "y": y[idx].round(5).tolist()}
        # concentración de casos entre manzanas (sin ordenar por índice): orden por casos
        d = pd.DataFrame({"c": e["casos"]}).sort_values("c", ascending=False)
        top = max(int(len(d) * .10), 1)
        res[k]["casos_en_10pct_manzanas"] = float(d.c.head(top).sum() / d.c.sum())
        res[k]["manzanas_sin_casos"] = float((e["casos"] == 0).mean())
        res[k]["casos_totales"] = float(e["casos"].sum())
        res[k]["exposicion_total"] = float(e["n"].sum())

    L = [f"# Análisis 1: concentración de la inasistencia y poder de discriminación del índice\n",
         f"Calculado el {datetime.now():%Y-%m-%d %H:%M} · {len(df):,} manzanas · bootstrap de {B} remuestras (semilla {SEMILLA}).\n",
         "## Método\n",
         "Se ordenan las manzanas de mayor a menor puntaje y se acumula exposición (niños de 3 a 14 años) contra casos (no asisten). "
         "**Gini = 2·AUC − 1.** El índice no se reajusta en cada remuestra: el IC mide la variabilidad por la muestra de manzanas, "
         "no la incertidumbre de construir el índice. La tasa observada (techo) se ordena con los mismos datos que mide, por lo que sobreestima.\n",
         "## Resultados\n",
         "| Orden | Gini k=1 (IC 95%) | Gini k=2 (IC 95%) | % de casos en el 10% de la exposición (k=1 / k=2) | en el 20% (k=1 / k=2) |", "|---|---|---|---|---|"]
    for nombre in res[1]:
        if not isinstance(res[1][nombre], dict):
            continue
        a, b = res[1][nombre], res[2][nombre]
        ic = lambda r: f"{r['gini']:.3f} ({r['gini_ic95'][0]:.3f}–{r['gini_ic95'][1]:.3f})" if "gini_ic95" in r else f"{r['gini']:.3f}"
        L.append(f"| {nombre} | {ic(a)} | {ic(b)} | {100*a['casos_en_10pct_expo']:.1f}% / {100*b['casos_en_10pct_expo']:.1f}% | "
                 f"{100*a['casos_en_20pct_expo']:.1f}% / {100*b['casos_en_20pct_expo']:.1f}% |")
    L += ["", f"Casos totales (niños que no asisten, suprimidos = 1 / 2): {res[1]['casos_totales']:,.0f} / {res[2]['casos_totales']:,.0f} "
              f"sobre una exposición de {res[1]['exposicion_total']:,.0f} / {res[2]['exposicion_total']:,.0f}.",
          f"El 10% de las manzanas con más casos concentra {100*res[1]['casos_en_10pct_manzanas']:.1f}% (k=1) / {100*res[2]['casos_en_10pct_manzanas']:.1f}% (k=2) "
          f"de los casos; {100*res[1]['manzanas_sin_casos']:.1f}% / {100*res[2]['manzanas_sin_casos']:.1f}% de las manzanas no tienen casos.\n",
          "## Cómo leerlo\n",
          "- Un Gini positivo del índice indica que sus manzanas de mayor prioridad concentran más casos que su peso en la exposición; el valor de referencia es 0 (orden sin información).",
          "- El índice mezcla lejanía y vulnerabilidad además de la frecuencia, así que **no se espera que alcance el Gini de la frecuencia suavizada**: la diferencia es el costo de priorizar con criterios de acceso.",
          "- Los casos son conteos del censo 2020 con supresión; el rango k=1 a k=2 es la incertidumbre por dato oculto, no por muestreo.",
          "- Concentración no implica causalidad: la curva describe dónde están los casos, no por qué."]
    (AQUI / "concentracion.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    (AQUI / "concentracion.json").write_text(json.dumps({"resultados": res, "curva_indice": puntos, "B": B, "semilla": SEMILLA},
                                                        ensure_ascii=False, indent=2, default=float), encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
