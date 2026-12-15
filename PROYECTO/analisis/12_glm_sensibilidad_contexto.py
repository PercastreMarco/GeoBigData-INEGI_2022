#!/usr/bin/env python3
"""Sensibilidad del análisis 4: ¿cambia el modelo binomial al agregar variables de contexto por AGEB?

NO reemplaza al modelo oficial (`07_glm_binomial.py`). Repite el mismo procedimiento (un GLM binomial logit por nivel y por
escenario k, predictoras estandarizadas, `lejos_*`, `oferta_*`, errores robustos por conglomerado) y agrega indicadores no
educativos de la AGEB de cada manzana:
  - Marginación urbana 2020 (CONAPO): PSDSS, OVSDE, OVSEE, OVSAE, OVPT, OVSREF, OVSINT, OVSCEL, OVHAC.
  - Rezago social 2020 (CONEVAL): i_nolav, i_notelefono_fijo, i_nocomputadora, i_nosan.
Se excluyen los indicadores con contenido educativo (analfabetismo, sin educación básica, asistencia escolar, y los índices
completos IM_2020/GM_2020/grs), porque contienen la variable de resultado.

Selección: se parte de todos los candidatos y se quitan, de uno en uno, los de mayor VIF mientras el máximo supere VIF_MAX
(las predictoras oficiales nunca se quitan). Variantes ajustadas:
  oficial          el modelo de 07 sobre todas sus manzanas
  oficial_muestra  el mismo modelo sobre las manzanas que tienen todas las variables nuevas (comparación en igualdad de condiciones)
  ampliado         oficial + candidatos que sobreviven al VIF, errores por municipio
  ampliado_ageb    igual, errores robustos por AGEB (las variables nuevas son iguales dentro de cada AGEB)

Uso (raíz del repo):  python PROYECTO/analisis/12_glm_sensibilidad_contexto.py
Salidas: glm_sensibilidad_contexto.md/.json/.png. No escribe en MongoDB.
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
LEJOS = 2.0
VIF_MAX = 5.0
IMU_CAND = ["PSDSS", "OVSDE", "OVSEE", "OVSAE", "OVPT", "OVSREF", "OVSINT", "OVSCEL", "OVHAC"]
GRS_CAND = ["i_nolav", "i_notelefono_fijo", "i_nocomputadora", "i_nosan"]
ETIQ = {"PSDSS": "sin derechohabiencia", "OVSDE": "sin drenaje/excusado", "OVSEE": "sin electricidad", "OVSAE": "sin agua entubada",
        "OVPT": "piso de tierra", "OVSREF": "sin refrigerador", "OVSINT": "sin internet", "OVSCEL": "sin celular", "OVHAC": "hacinamiento",
        "i_nolav": "sin lavadora", "i_notelefono_fijo": "sin teléfono fijo", "i_nocomputadora": "sin computadora", "i_nosan": "sin sanitario"}


def modulo_eda():
    spec = importlib.util.spec_from_file_location("eda", AQUI / "06_eda_variables.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def cargar_ctx(imu_csv, grs_csv):
    imu = pd.read_csv(imu_csv, dtype={"CVE_AGEB": str})
    imu = imu[imu.ENT == 11].set_index("CVE_AGEB")[IMU_CAND]
    grs = pd.read_csv(grs_csv, dtype={"folio_ageb": str}, low_memory=False)
    grs = grs[grs.clave_entidad == 11].set_index("folio_ageb")[GRS_CAND].apply(pd.to_numeric, errors="coerce")
    return imu.join(grs, how="outer")


def poda_vif(X, base, cand):
    """Quita, de uno en uno, el candidato de mayor VIF mientras el máximo supere VIF_MAX. Devuelve (sobrevivientes, bitácora)."""
    import statsmodels.api as sm
    from statsmodels.stats.outliers_influence import variance_inflation_factor
    cols = [c for c in base if X[c].nunique() > 1] + cand
    Z = X[cols].dropna()
    Z = (Z - Z.mean()) / Z.std()
    vivos, bit = list(cand), []
    while True:
        M = sm.add_constant(Z[[c for c in cols if c in base or c in vivos]])
        v = pd.Series({c: variance_inflation_factor(M.values, i) for i, c in enumerate(M.columns) if c != "const"})
        peor = v[[c for c in vivos]].sort_values(ascending=False) if vivos else pd.Series(dtype=float)
        if peor.empty or v.max() <= VIF_MAX or peor.iloc[0] <= VIF_MAX:
            return vivos, bit, v.round(2).to_dict()
        bit.append({"variable": peor.index[0], "vif": round(float(peor.iloc[0]), 2)})
        vivos.remove(peor.index[0])


def ajustar(df, df_grupo, r, resp, X, propuesta, base, extra, grupo):
    import statsmodels.api as sm
    from statsmodels.stats.multitest import multipletests
    res = {}
    for k in (1, 2):
        for nivel, *_ in r.NIVELES:
            n, c = resp[k][nivel]
            D = X[base + extra].copy()
            D["oferta_" + nivel] = X["oferta_" + nivel]
            D["lejos_" + nivel] = (X["lejania_" + nivel] > LEJOS).astype(float).where(X["lejania_" + nivel].notna())
            D["_n"], D["_c"], D["_g"] = n, c, grupo
            D = D[D._n >= MIN_N_NIVEL].dropna()
            pred = [x for x in D.columns if not x.startswith("_") and D[x].nunique() > 1]
            Z = D[pred].copy()
            cont = [x for x in pred if not x.startswith("lejos_")]
            Z[cont] = (Z[cont] - Z[cont].mean()) / Z[cont].std()
            exog = sm.add_constant(Z)
            endog = np.c_[D._c.clip(upper=D._n), D._n - D._c.clip(upper=D._n)]
            fit = sm.GLM(endog, exog, family=sm.families.Binomial()).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(D._g)[0]})
            ci = fit.conf_int()
            p = fit.pvalues.drop("const")
            q = pd.Series(multipletests(p.clip(lower=1e-300), method="fdr_bh")[1], index=p.index)
            res[(k, nivel)] = {"N": int(len(D)), "reduccion_devianza": float(1 - fit.deviance / fit.null_deviance), "aic": float(fit.aic),
                               "ninos": float(D._n.sum()), "n_conglomerados": int(D._g.nunique()),
                               "coefs": {v: {"or": float(np.exp(fit.params[v])), "lo": float(np.exp(ci.at[v, 0])), "hi": float(np.exp(ci.at[v, 1])),
                                             "p": float(p[v]), "q": float(q[v])} for v in pred}}
    return res


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--imu", default="data/raw/imu_2020.csv")
    ap.add_argument("--grs", default="data/raw/grs_ageb_2020.csv")
    a = ap.parse_args()
    from dotenv import load_dotenv
    from pymongo import MongoClient
    load_dotenv(".env")
    e = modulo_eda()
    db = MongoClient(os.environ["MONGODB_URI"], serverSelectionTimeoutMS=20000)[os.environ.get("DB", "proyecto_gto")]
    df = e.cargar_todo(db)
    r = modulo_riesgo()
    propuesta = json.loads((AQUI / "eda_predictoras.json").read_text(encoding="utf-8"))["propuesta"]
    base = [v for v in propuesta if not v.startswith(("lejania_", "oferta_"))]
    resp, X = e.preparar(df, r)
    ageb = pd.Series(X.index.astype(str).str[:13], index=X.index)
    ctx = cargar_ctx(a.imu, a.grs)
    cand = IMU_CAND + GRS_CAND
    for c in cand:
        X[c] = ageb.map(ctx[c])
    # 1. poda por VIF (sobre manzanas con datos completos)
    vivos, bit, vif_final = poda_vif(X, base, cand)
    X["_ctx_ok"] = X[vivos].notna().all(axis=1).astype(float).where(X[vivos].notna().all(axis=1))
    mun = df.municipio
    out = {}
    out["oficial"] = ajustar(df, None, r, resp, X, propuesta, base, [], mun)
    out["oficial_muestra"] = ajustar(df, None, r, resp, X, propuesta, base, ["_ctx_ok"], mun)
    out["ampliado"] = ajustar(df, None, r, resp, X, propuesta, base, vivos, mun)
    out["ampliado_ageb"] = ajustar(df, None, r, resp, X, propuesta, base, vivos, ageb)
    niveles = [n for n, *_ in r.NIVELES]
    meta = {"fecha": datetime.now().strftime("%Y-%m-%d %H:%M"), "vif_max": VIF_MAX, "candidatos": cand, "sobrevivientes": vivos,
            "descartados_por_vif": bit, "vif_final": vif_final, "base": base,
            "cobertura_manzanas_con_ctx": float(X["_ctx_ok"].notna().mean())}
    ser = {v: {f"k{k}_{n}": m for (k, n), m in d.items()} for v, d in out.items()}
    (AQUI / "glm_sensibilidad_contexto.json").write_text(json.dumps({"meta": meta, "modelos": ser}, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    informe(out, meta, niveles, base, vivos)
    figura(out, niveles, base, vivos)


def informe(out, meta, niveles, base, vivos):
    nom = lambda v: f"`{v}` ({ETIQ[v]})" if v in ETIQ else f"`{v}`"
    L = ["# Análisis 4 (sensibilidad): modelo binomial con variables de contexto por AGEB\n",
         f"Calculado el {meta['fecha']}. **El modelo oficial no cambia** (`glm_binomial.md`); esto prueba si agregar indicadores no educativos de la AGEB altera sus conclusiones.\n",
         "## Selección de variables\n",
         f"Candidatos ({len(meta['candidatos'])}): marginación urbana CONAPO 2020 y rezago social CONEVAL 2020, solo indicadores **sin contenido educativo**. "
         f"Se quitó, de uno en uno, el de mayor VIF mientras el máximo superara {meta['vif_max']:.0f}; las predictoras oficiales no se quitan.\n",
         "| Descartada | VIF al descartarla |", "|---|---|"]
    L += [f"| {nom(b['variable'])} | {b['vif']} |" for b in meta["descartados_por_vif"]] or ["| ninguna | — |"]
    L += ["", f"**Se agregan ({len(vivos)}):** " + (", ".join(nom(v) for v in vivos) or "ninguna") + ".",
          f"Las manzanas con todas esas variables son {100*meta['cobertura_manzanas_con_ctx']:.1f}% de las de la base. "
          "Las variables son de la AGEB (todas las manzanas de una AGEB comparten valor): asociación **ecológica**, no efecto por hogar.\n",
          "## Variantes\n", "- **oficial**: el modelo de `07_glm_binomial.py`.", "- **oficial_muestra**: el mismo modelo sobre las manzanas con las variables nuevas (comparación justa).",
          "- **ampliado**: oficial más las variables nuevas, errores por municipio.", "- **ampliado_ageb**: igual, errores por AGEB.\n"]
    for nivel in niveles:
        for k in (1, 2):
            ofi, om, am, ag = (out[v][(k, nivel)] for v in ("oficial", "oficial_muestra", "ampliado", "ampliado_ageb"))
            L += [f"## {nivel.capitalize()}, k = {k}\n",
                  "| Variante | N manzanas | Reducción de devianza | AIC |", "|---|---|---|---|",
                  f"| oficial | {ofi['N']:,} | {100*ofi['reduccion_devianza']:.1f}% | {ofi['aic']:,.0f} |",
                  f"| oficial_muestra | {om['N']:,} | {100*om['reduccion_devianza']:.1f}% | {om['aic']:,.0f} |",
                  f"| ampliado | {am['N']:,} | {100*am['reduccion_devianza']:.1f}% | {am['aic']:,.0f} |", "",
                  f"Con la misma muestra, agregar las variables cambia el AIC en **{am['aic']-om['aic']:+,.0f}** (negativo = mejor) y la reducción de devianza en "
                  f"**{100*(am['reduccion_devianza']-om['reduccion_devianza']):+.1f} puntos**.\n",
                  "| Variable | OR oficial (misma muestra) | OR ampliado | IC 95% ampliado (municipio) | IC 95% ampliado (AGEB) | q ampliado |", "|---|---|---|---|---|---|"]
            vs = [v for v in om["coefs"] if v in am["coefs"]] + [v for v in am["coefs"] if v not in om["coefs"]]
            for v in vs:
                o = om["coefs"].get(v)
                c = am["coefs"][v]
                g = ag["coefs"].get(v)
                L.append(f"| {nom(v)}{' (nueva)' if o is None else ''} | {('%.3f' % o['or']) if o else '—'} | {c['or']:.3f} | {c['lo']:.3f}–{c['hi']:.3f} | "
                         f"{('%.3f–%.3f' % (g['lo'], g['hi'])) if g else '—'} | {c['q']:.1e} |")
            L.append("")
    L += ["## Cómo leerlo\n",
          "- Si los OR de las predictoras oficiales casi no cambian entre *oficial_muestra* y *ampliado*, las conclusiones del modelo oficial son robustas a incluir el contexto de la AGEB.",
          "- Un OR de una variable nueva con q < 0.05 indica asociación condicional con las demás; con pocas manzanas por AGEB y valores repetidos, los errores por AGEB (columna correspondiente) son la referencia más prudente.",
          "- Una mejora pequeña del AIC o de la devianza significa que las variables nuevas aportan poco información adicional sobre la inasistencia.",
          "- Son asociaciones a escala de AGEB; no son causales ni valen para un hogar."]
    (AQUI / "glm_sensibilidad_contexto.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


def figura(out, niveles, base, vivos):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(1, 3, figsize=(11, 4.2))
    azul, nar, gris = "#257de0", "#f47230", "#9aa0a8"
    for ax, nivel in zip(axs, niveles):
        om, am = out["oficial_muestra"][(1, nivel)]["coefs"], out["ampliado"][(1, nivel)]["coefs"]
        vs = list(am)
        for i, v in enumerate(vs):
            col = nar if v in vivos else azul
            if v in om:
                ax.plot(om[v]["or"], i - .17, "o", color=gris, ms=4.5)
            c = am[v]
            ax.plot([c["lo"], c["hi"]], [i + .17] * 2, color=col, lw=1.6)
            ax.plot(c["or"], i + .17, "o", color=col, ms=4.5)
        ax.axvline(1, color="#3b4048", lw=.8); ax.set_xscale("log"); ax.set_title(nivel.capitalize(), loc="left", fontsize=9)
        ax.minorticks_off()
        lo_, hi_ = ax.get_xlim(); marcas = [t for t in (0.4, 0.5, 0.6, 0.75, 1, 1.25, 1.5, 2, 2.5) if lo_ <= t <= hi_]
        ax.set_xticks(marcas); ax.set_xticklabels([f"{t:g}" for t in marcas], fontsize=7)
        ax.set_yticks(range(len(vs))); ax.set_yticklabels([ETIQ.get(v, v) for v in vs], fontsize=6.5); ax.invert_yaxis()
        ax.set_xlabel("Razón de momios (log)", fontsize=8)
        for s_ in ("top", "right"):
            ax.spines[s_].set_visible(False)
    fig.suptitle("k = 1. Gris: modelo oficial en la misma muestra · Azul: ampliado, predictoras oficiales · Naranja: variables nuevas", fontsize=8, x=0.01, ha="left")
    fig.tight_layout(); fig.savefig(AQUI / "glm_sensibilidad_contexto.png", dpi=180)


if __name__ == "__main__":
    main()
