#!/usr/bin/env python3
"""Análisis 4: modelo binomial (GLM) de la inasistencia escolar por manzana, un modelo por nivel y por escenario k.

Respuesta: (no asisten, asisten) por manzana en el nivel (preescolar, primaria, secundaria), con enlace logit.
Predictoras: las propuestas por el EDA (`eda_predictoras.json`), estandarizadas (OR por 1 desviación estándar), más
`lejos_<nivel>` (1 si la escuela del nivel está a más de 2 radios; el análisis 3 mostró efecto de umbral, no lineal),
`oferta_<nivel>` (escuelas en el radio) y `log_POB1` (tamaño). Errores estándar **robustos por conglomerado de municipio**
(las manzanas de un municipio comparten contexto y política). Se corrige la significancia con Benjamini–Hochberg por modelo.

Salidas: glm_binomial.md, glm_binomial.json, glm_forest.html. Es un modelo de **asociación**, no causal.

Uso (raíz del repo):  python PROYECTO/analisis/07_glm_binomial.py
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

MIN_N_NIVEL = 5
LEJOS = 2.0  # radios


def eda():
    spec = importlib.util.spec_from_file_location("eda", AQUI / "06_eda_variables.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def ajustar(df, r, e, propuesta):
    import statsmodels.api as sm
    from statsmodels.stats.multitest import multipletests
    resp, X = e.preparar(df, r)
    base = [v for v in propuesta if not v.startswith(("lejania_", "oferta_"))]
    res, deciles = {}, {}
    for k in (1, 2):
        for nivel, *_ in r.NIVELES:
            n, c = resp[k][nivel]
            D = X[base].copy()
            D["oferta_" + nivel] = X["oferta_" + nivel]
            D["lejos_" + nivel] = (X["lejania_" + nivel] > LEJOS).astype(float).where(X["lejania_" + nivel].notna())
            D["_n"], D["_c"], D["_mun"] = n, c, df.municipio
            universo = int((n >= MIN_N_NIVEL).sum())
            D = D[D._n >= MIN_N_NIVEL].dropna()
            pred = [x for x in D.columns if not x.startswith("_") and D[x].nunique() > 1]  # sin columnas constantes
            Z = D[pred].copy()
            cont = [x for x in pred if not x.startswith("lejos_")]
            sd = Z[cont].std()
            Z[cont] = (Z[cont] - Z[cont].mean()) / sd
            exog = sm.add_constant(Z)
            endog = np.c_[D._c.clip(upper=D._n), D._n - D._c.clip(upper=D._n)]
            mod = sm.GLM(endog, exog, family=sm.families.Binomial())
            fit = mod.fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(D._mun)[0]})
            ci = fit.conf_int()
            p = fit.pvalues.drop("const")
            q = pd.Series(multipletests(p.clip(lower=1e-300), method="fdr_bh")[1], index=p.index)
            coefs = []
            for v in pred:
                coefs.append({"variable": v, "or": float(np.exp(fit.params[v])), "or_lo": float(np.exp(ci.at[v, 0])),
                              "or_hi": float(np.exp(ci.at[v, 1])), "p": float(p[v]), "q": float(q[v]),
                              "binaria": v.startswith("lejos_")})
            mu = fit.predict(exog)
            dev_nulo = fit.null_deviance
            res[(k, nivel)] = {"N": int(len(D)), "universo": universo, "pct_universo": len(D) / max(universo, 1),
                               "pseudo_R2_dev": float(1 - fit.deviance / dev_nulo),
                               "dispersion_pearson": float(fit.pearson_chi2 / fit.df_resid),
                               "tasa_observada": float(D._c.sum() / D._n.sum()), "coefs": coefs,
                               "omitidas": [x for x in D.columns if not x.startswith("_") and x not in pred]}
            if k == 1:
                d = pd.DataFrame({"mu": mu.values, "n": D._n.values, "c": D._c.values})
                d["dec"] = pd.qcut(d.mu.rank(method="first"), 10, labels=False) + 1
                g = d.groupby("dec").apply(lambda x: pd.Series({"pred": (x.mu * x.n).sum() / x.n.sum(), "obs": x.c.sum() / x.n.sum(), "n": x.n.sum()}))
                deciles[nivel] = g.round(5).reset_index().to_dict("records")
    return res, deciles


def forest(res, propuesta):
    from plotly.subplots import make_subplots
    import plotly.graph_objects as go
    niveles = [n for n, *_ in modulo_riesgo().NIVELES]
    fig = make_subplots(rows=1, cols=3, shared_yaxes=True, subplot_titles=[n.capitalize() for n in niveles], horizontal_spacing=0.03)
    orden = list(dict.fromkeys(c["variable"] for c in res[(1, niveles[0])]["coefs"]))
    nombre = lambda v: v.replace("lejos_", "lejos (>2 radios): ").replace("oferta_", "oferta: ")
    colores = {1: "#257de0", 2: "#f18a59"}
    for j, nivel in enumerate(niveles, 1):
        for k in (1, 2):
            cs = {c["variable"]: c for c in res[(k, nivel)]["coefs"]}
            vs = [v for v in orden if v in cs] if True else orden
            vs = [v for v in vs if v in cs]
            ys = [nombre(v) for v in vs]
            fig.add_trace(go.Scatter(
                x=[cs[v]["or"] for v in vs], y=ys, mode="markers", name=f"k = {k}", legendgroup=str(k), showlegend=(j == 1),
                marker=dict(size=9, color=colores[k], line=dict(width=2, color="#ffffff")),
                error_x=dict(type="data", symmetric=False, array=[cs[v]["or_hi"] - cs[v]["or"] for v in vs],
                             arrayminus=[cs[v]["or"] - cs[v]["or_lo"] for v in vs], color=colores[k], thickness=2, width=0),
                customdata=[[cs[v]["or_lo"], cs[v]["or_hi"], cs[v]["q"]] for v in vs],
                hovertemplate="<b>%{y}</b><br>OR %{x:.3f} (IC95 %{customdata[0]:.3f}–%{customdata[1]:.3f})<br>q %{customdata[2]:.1e}<extra>k=" + str(k) + "</extra>"),
                row=1, col=j)
        fig.add_vline(x=1, line_dash="dash", line_color="#8a8a8a", row=1, col=j)
    fig.update_xaxes(type="log", title_text="Razón de momios (log)")
    fig.update_yaxes(autorange="reversed")
    fig.update_layout(title="Asociación con la inasistencia escolar: OR por 1 DE (o presencia de escuela a más de 2 radios), IC 95% con errores por municipio",
                      template="simple_white", height=520, legend_title_text="Dato suprimido")
    fig.write_html(AQUI / "glm_forest.html", include_plotlyjs="cdn")


def reportar(res, deciles, propuesta, df):
    niveles = [n for n, *_ in modulo_riesgo().NIVELES]
    L = ["# Análisis 4: modelo binomial de la inasistencia escolar\n",
         f"Calculado el {datetime.now():%Y-%m-%d %H:%M} · {len(df):,} manzanas en la base · predictoras elegidas en `eda_variables.md`.\n",
         "## Método\n",
         "GLM **binomial con enlace logit** sobre (no asisten, asisten) de cada manzana, un modelo por nivel y por escenario de supresión (k = 1, 2). "
         "Las predictoras continuas se estandarizan: el **OR** es el cambio en los momios de no asistir por **+1 desviación estándar**. "
         "`lejos_*` es binaria (escuela del nivel a más de 2 radios) porque el análisis 3 mostró un umbral y no una relación lineal. "
         f"Errores estándar **robustos por conglomerado de municipio**. Solo manzanas con al menos {MIN_N_NIVEL} niños del nivel y datos completos en las predictoras; "
         "por eso el modelo pierde manzanas con variables suprimidas (columna «% del universo»). Q = valor p corregido con Benjamini–Hochberg dentro de cada modelo.\n"]
    for nivel in niveles:
        for k in (1, 2):
            m = res[(k, nivel)]
            L += [f"## {nivel.capitalize()}, k = {k}\n",
                  f"N = {m['N']:,} manzanas ({100*m['pct_universo']:.0f}% del universo con ≥ {MIN_N_NIVEL} niños) · tasa observada {100*m['tasa_observada']:.2f}% · "
                  f"reducción de devianza {100*m['pseudo_R2_dev']:.1f}% · dispersión de Pearson {m['dispersion_pearson']:.2f}\n",
                  *([f"Variables omitidas por no variar en la muestra: {', '.join(m['omitidas'])}.\n"] if m["omitidas"] else []),
                  "| Variable | OR | IC 95% | q |", "|---|---|---|---|"]
            for c in sorted(m["coefs"], key=lambda c: c["p"]):
                L.append(f"| `{c['variable']}`{' (binaria)' if c['binaria'] else ''} | {c['or']:.3f} | {c['or_lo']:.3f}–{c['or_hi']:.3f} | {c['q']:.1e} |")
            L.append("")
    L += ["## Calibración (k = 1): tasa predicha contra observada por decil de predicción\n"]
    for nivel in niveles:
        L += [f"**{nivel.capitalize()}**\n", "| Decil | Predicha | Observada | Niños |", "|---|---|---|---|"]
        for d in deciles[nivel]:
            L.append(f"| {int(d['dec'])} | {100*d['pred']:.2f}% | {100*d['obs']:.2f}% | {d['n']:,.0f} |")
        L.append("")
    L += ["## Cómo leerlo\n",
          "- OR < 1: a más de la variable, menores momios de no asistir; OR > 1, mayores. Es el efecto **condicional**: el de la variable con las demás fijas.",
          "- La **dispersión de Pearson** mayor que 1 indica más variabilidad que la binomial pura (esperable: niños de una manzana se parecen); por eso los errores son robustos por municipio.",
          "- La **reducción de devianza** es modesta por naturaleza: la inasistencia depende de factores del hogar que el censo por manzana no observa.",
          "- La calibración compara tasas medias por decil; si predicha y observada se separan en los extremos, el modelo no captura la cola de mayor riesgo.",
          "- **Asociación, no causa.** La falacia ecológica aplica: lo que vale entre manzanas no tiene por qué valer para un hogar concreto.",
          "- Comparar k = 1 con k = 2 muestra cuánto depende cada coeficiente de lo que se supone sobre los datos suprimidos."]
    (AQUI / "glm_binomial.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    ser = {f"k{k}_{n}": v for (k, n), v in res.items()}
    (AQUI / "glm_binomial.json").write_text(json.dumps({"modelos": ser, "calibracion_k1": deciles, "propuesta": propuesta, "lejos_radios": LEJOS},
                                                       ensure_ascii=False, indent=2, default=float), encoding="utf-8")
    print("\n".join(L))


def main():
    from dotenv import load_dotenv
    from pymongo import MongoClient
    load_dotenv(".env")
    e = eda()
    db = MongoClient(os.environ["MONGODB_URI"], serverSelectionTimeoutMS=20000)[os.environ.get("DB", "proyecto_gto")]
    df = e.cargar_todo(db)
    correr(df, e)


def correr(df, e):
    r = modulo_riesgo()
    propuesta = json.loads((AQUI / "eda_predictoras.json").read_text(encoding="utf-8"))["propuesta"]
    res, deciles = ajustar(df, r, e, propuesta)
    forest(res, propuesta)
    reportar(res, deciles, propuesta, df)


if __name__ == "__main__":
    main()
