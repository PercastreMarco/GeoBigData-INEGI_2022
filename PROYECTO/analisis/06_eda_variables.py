#!/usr/bin/env python3
"""EDA de predictores: ¿qué variables se relacionan con la inasistencia escolar por manzana y cuáles entran al modelo?

1. Descubre todas las variables publicadas en `manzanas.variables` más la oferta y lejanía escolar (`cobertura_escolar`).
2. Cobertura (% de manzanas del universo con valor publicado) y Spearman con la tasa de inasistencia, con k = 1 y k = 2,
   valor p corregido por Benjamini–Hochberg (q) y estabilidad del signo entre escenarios.
3. Colinealidad: pares con |ρ| ≥ 0.70 y VIF del conjunto propuesto.
4. Propone el conjunto de predictores del GLM (análisis 4) con una regla explícita y lo guarda en JSON.

Universo: manzanas con exposición ≥ 10 niños de 3 a 14 años (como el análisis 2). Se excluyen como predictoras las
variables que definen la respuesta (`EDU1, 4, 7, 10, 13, 16` y sus `_R`). Las variables absolutas (sin `_R`) dependen del
tamaño de la manzana: se muestran aparte y no entran a la propuesta salvo el tamaño (`POB1`) como control.

Uso (raíz del repo):  python PROYECTO/analisis/06_eda_variables.py
"""
import json
import re
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from comun import modulo_riesgo  # noqa: E402

MIN_EXPO = 10
MIN_COBERTURA = 0.70     # mínimo de manzanas con dato publicado para proponer una variable
CORTE_COLINEAL = 0.80    # |ρ| máximo permitido con una variable ya elegida
MAX_PREDICTORAS = 10
Q_MAX = 0.05
DEFINEN_RESPUESTA = {f"EDU{i}{s}" for i in (1, 4, 7, 10, 13, 16) for s in ("", "_R")}
DICC = {"EDU40_R": "% educación posbásica (15+)", "EDU43_R": "% media superior (18+)", "EDU46_R": "% superior (25+)",
        "EDU49_R": "grado promedio de escolaridad (15+)", "ECO1_R": "% económicamente activa", "ECO4_R": "% ocupada",
        "ECO25_R": "% desocupada", "ECO28_R": "% no económicamente activa", "ECO7_R": "% ocupada sin escolaridad",
        "POB1": "población total", "VIV0": "viviendas (total)", "VIV1": "viviendas habitadas"}


def cargar_todo(db):
    """Variables publicadas + lejanía y oferta escolar por nivel. Suprimido = NaN."""
    r = modulo_riesgo()
    filas = []
    for m in db.manzanas.find({}, {"municipio": 1, "variables": 1, "cobertura_escolar": 1}):
        f = {"_id": m["_id"], "municipio": m["municipio"]}
        f.update(m.get("variables", {}))
        c = m.get("cobertura_escolar", {})
        for nivel, *_ in r.NIVELES:
            cn = c.get(nivel, {})
            f["d_" + nivel] = cn.get("mas_cercana", {}).get("dist_m", np.nan)
            f["oferta_" + nivel] = cn.get("n_en_radio", np.nan)
        filas.append(f)
    return pd.DataFrame(filas).set_index("_id")


def preparar(df, r):
    """Respuestas por k y matriz de candidatas (ratios, lejanía en radios, oferta, tamaño en log)."""
    resp = {}
    for k in (1, 2):
        n, _, n_nivel, hay = r.exposicion_y_casos(df, k)
        d = {"total": (n, sum(df[b].fillna(k) * hay for _, _, b, _ in r.NIVELES))}
        for nivel, a, b, _ in r.NIVELES:
            d[nivel] = (n_nivel[nivel], df[b].fillna(k) * hay)
        resp[k] = d
    X = pd.DataFrame(index=df.index)
    for col in df.columns:
        if col in ("municipio",) or col.startswith(("d_", "oferta_")) or col in DEFINEN_RESPUESTA:
            continue
        if re.fullmatch(r"[A-Z]+\d+(_R)?", col):
            X[col] = pd.to_numeric(df[col], errors="coerce")
    for nivel, _, _, radio in r.NIVELES:
        X["lejania_" + nivel] = (df["d_" + nivel] / radio).clip(upper=r.TOPE_LEJANIA)
        X["oferta_" + nivel] = df["oferta_" + nivel]
    if "POB1" in X:
        X["log_POB1"] = np.log1p(X["POB1"])
    return resp, X


def es_ratio(c):
    return c.endswith("_R") or c.startswith(("lejania_", "oferta_", "log_"))


def spearman_tabla(X, y, mascara, min_pares=200):
    filas = []
    for c in X.columns:
        d = pd.concat([X[c], y], axis=1)[mascara].dropna()
        if len(d) < min_pares or d.iloc[:, 0].nunique() < 3:
            continue
        rho, p = stats.spearmanr(d.iloc[:, 0], d.iloc[:, 1])
        filas.append({"variable": c, "rho": rho, "p": p, "n": len(d), "cobertura": len(d) / int(mascara.sum())})
    t = pd.DataFrame(filas).set_index("variable")
    from statsmodels.stats.multitest import multipletests
    t["q"] = multipletests(t.p.clip(lower=1e-300), method="fdr_bh")[1]
    return t


def vif(Z):
    from statsmodels.stats.outliers_influence import variance_inflation_factor
    Z = ((Z - Z.mean()) / Z.std()).assign(_c=1.0)
    return {c: float(variance_inflation_factor(Z.values, i)) for i, c in enumerate(Z.columns) if c != "_c"}


def main():
    import os
    from dotenv import load_dotenv
    from pymongo import MongoClient
    load_dotenv(".env")
    db = MongoClient(os.environ["MONGODB_URI"], serverSelectionTimeoutMS=20000)[os.environ.get("DB", "proyecto_gto")]
    df = cargar_todo(db)
    correr(df)


def correr(df):
    r = modulo_riesgo()
    resp, X = preparar(df, r)
    tablas, universo = {}, {}
    for k in (1, 2):
        n, c = resp[k]["total"]
        m = n >= MIN_EXPO
        universo[k] = int(m.sum())
        y = c / n.where(n > 0)
        t = spearman_tabla(X, y, m)
        for nivel, *_ in r.NIVELES:
            nn, cc = resp[k][nivel]
            mm = nn >= 5
            t["rho_" + nivel] = spearman_tabla(X, cc / nn.where(nn > 0), mm).rho
        tablas[k] = t
    t1, t2 = tablas[1], tablas[2]
    T = pd.DataFrame({"rho_k1": t1.rho, "rho_k2": t2.rho, "q_k1": t1.q, "q_k2": t2.q, "cobertura": t1.cobertura})
    for nivel, *_ in r.NIVELES:
        T["rho_" + nivel] = t1["rho_" + nivel]
    T["rho_medio"] = T[["rho_k1", "rho_k2"]].mean(axis=1)
    T["signo_estable"] = np.sign(T.rho_k1) == np.sign(T.rho_k2)
    T["tipo"] = ["razón/índice" if es_ratio(v) else "absoluta (depende del tamaño)" for v in T.index]
    T = T.reindex(T.rho_medio.abs().sort_values(ascending=False).index)

    # colinealidad y propuesta
    cand = T[(T.tipo == "razón/índice") & (T.cobertura >= MIN_COBERTURA) & T.signo_estable & (T[["q_k1", "q_k2"]].max(axis=1) < Q_MAX)]
    m1 = resp[1]["total"][0] >= MIN_EXPO
    Xu = X[m1]
    elegidas = []
    for v in cand.index:
        if len(elegidas) >= MAX_PREDICTORAS:
            break
        if all(abs(Xu[v].corr(Xu[e], method="spearman")) < CORTE_COLINEAL for e in elegidas):
            elegidas.append(v)
    interes = [v for v in X.columns if v.startswith("lejania_") and v not in elegidas]  # tema del proyecto: se incluyen siempre
    elegidas += interes
    control = ["log_POB1"] if "log_POB1" in X and "log_POB1" not in elegidas else []
    propuesta = elegidas + control
    vifs = vif(Xu[propuesta].dropna()) if len(propuesta) > 1 else {}
    ratios = [v for v in T.index if es_ratio(v) and T.at[v, "cobertura"] >= MIN_COBERTURA]
    C = Xu[ratios].corr(method="spearman")
    pares = [(a, b, float(C.at[a, b])) for i, a in enumerate(ratios) for b in ratios[i + 1:] if abs(C.at[a, b]) >= 0.70]
    pares.sort(key=lambda x: -abs(x[2]))

    # reporte
    nombre = lambda v: DICC.get(v, "")
    L = ["# EDA de predictores de la inasistencia escolar\n",
         f"Calculado el {datetime.now():%Y-%m-%d %H:%M} · universo: manzanas con exposición ≥ {MIN_EXPO} niños "
         f"({universo[1]:,} con k = 1; {universo[2]:,} con k = 2).\n",
         "## Método\n",
         "Respuesta: tasa de inasistencia = no asisten / (asisten + no asisten), de 3 a 14 años. Cada variable se compara con ella con **Spearman** "
         "(robusto a asimetría y a valores atípicos). q es el valor p corregido por **Benjamini–Hochberg** sobre todas las variables probadas. "
         "Cobertura = % de manzanas del universo con la variable publicada (la supresión deja huecos). "
         "Se excluyen las variables que definen la respuesta. **Un ρ alto es asociación, no causa**, y variables muy correlacionadas entre sí cuentan la misma historia.\n",
         "## Variables ordenadas por |ρ| (razones e índices primero)\n",
         "| Variable | Qué es | ρ k=1 | ρ k=2 | ρ preesc. | ρ primaria | ρ secund. | q máx. | Cobertura |", "|---|---|---|---|---|---|---|---|---|"]
    for v, f in T[T.tipo == "razón/índice"].head(30).iterrows():
        L.append(f"| `{v}` | {nombre(v)} | {f.rho_k1:+.3f} | {f.rho_k2:+.3f} | {f.rho_preescolar:+.3f} | {f.rho_primaria:+.3f} | "
                 f"{f.rho_secundaria:+.3f} | {max(f.q_k1, f.q_k2):.1e} | {100*f.cobertura:.0f}% |")
    ab = T[T.tipo != "razón/índice"].head(10)
    L += ["", "### Variables absolutas (referencia; dependen del tamaño de la manzana)\n", "| Variable | ρ k=1 | ρ k=2 | Cobertura |", "|---|---|---|---|"]
    for v, f in ab.iterrows():
        L.append(f"| `{v}` | {f.rho_k1:+.3f} | {f.rho_k2:+.3f} | {100*f.cobertura:.0f}% |")
    L += ["", "## Colinealidad entre predictoras (|ρ| ≥ 0.70)\n"]
    L += ["| Par | ρ |", "|---|---|"] + [f"| `{a}` – `{b}` | {x:+.2f} |" for a, b, x in pares[:20]] if pares else ["Ningún par supera 0.70."]
    L += ["", "## Propuesta de predictoras para el GLM (análisis 4)\n",
          f"**Regla:** razón o índice, cobertura ≥ {int(100*MIN_COBERTURA)}%, mismo signo en k = 1 y k = 2, q < {Q_MAX} en ambos, y |ρ| < {CORTE_COLINEAL} con las ya elegidas "
          f"(se recorre por |ρ| decreciente, máximo {MAX_PREDICTORAS}). Se incluyen siempre las tres lejanías (`lejania_*`, variable de interés del proyecto, sin importar su significancia) y `log_POB1` como control de tamaño.\n",
          "| Variable | Qué es | ρ medio | VIF |", "|---|---|---|---|"]
    for v in propuesta:
        L.append(f"| `{v}` | {nombre(v)} | {T.at[v, 'rho_medio']:+.3f} | {vifs.get(v, float('nan')):.2f} |")
    L += ["", "VIF > 5 sugiere colinealidad que infla la incertidumbre de los coeficientes; > 10, problema serio.\n",
          "## Cómo leerlo\n",
          "- El ranking responde a «qué se asocia más con la inasistencia», no a «qué la causa». La propuesta busca un conjunto poco redundante para el modelo.",
          "- Una variable con ρ alto en un nivel y bajo en otro (columnas por nivel) puede ser relevante solo para ese nivel; el GLM puede ajustarse por nivel.",
          "- Cobertura baja significa que el modelo perdería manzanas al exigir esa variable; se decide en el análisis 4 si se imputa o se excluye.",
          "- Todo se calcula con k = 1 y k = 2; si el signo cambia entre ambos, la variable no se propone."]
    (AQUI / "eda_variables.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    T.round(5).to_csv(AQUI / "eda_variables_tabla.csv", encoding="utf-8")
    (AQUI / "eda_predictoras.json").write_text(json.dumps(
        {"propuesta": propuesta, "controles": control, "vif": vifs, "universo": universo, "min_expo": MIN_EXPO,
         "regla": {"cobertura": MIN_COBERTURA, "colineal": CORTE_COLINEAL, "q": Q_MAX, "max": MAX_PREDICTORAS}},
        ensure_ascii=False, indent=2), encoding="utf-8")
    figuras(T, C)
    print("\n".join(L))


def figuras(T, C):
    import plotly.graph_objects as go
    AZUL, ROJO, MEDIO = "#257de0", "#dc3c3d", "#efefef"
    top = T[T.tipo == "razón/índice"].head(20).iloc[::-1]
    f1 = go.Figure(go.Bar(x=top.rho_medio, y=top.index, orientation="h",
                          marker_color=[AZUL if x > 0 else ROJO for x in top.rho_medio],
                          customdata=np.c_[top.rho_k1, top.rho_k2, top.cobertura * 100],
                          hovertemplate="<b>%{y}</b><br>ρ medio %{x:+.3f}<br>k=1 %{customdata[0]:+.3f} · k=2 %{customdata[1]:+.3f}"
                                        "<br>cobertura %{customdata[2]:.0f}%<extra></extra>"))
    f1.update_layout(title="Asociación con la tasa de inasistencia (Spearman, promedio de k = 1 y 2)", xaxis_title="ρ de Spearman (azul +, rojo −)",
                     template="simple_white", height=560, margin=dict(l=140))
    f1.write_html(AQUI / "eda_correlaciones.html", include_plotlyjs="cdn")
    f2 = go.Figure(go.Heatmap(z=C.values, x=C.columns, y=C.index, zmin=-1, zmax=1,
                              colorscale=[[0, ROJO], [.5, MEDIO], [1, AZUL]], colorbar_title="ρ",
                              hovertemplate="%{y} – %{x}<br>ρ %{z:+.2f}<extra></extra>"))
    f2.update_layout(title="Colinealidad entre predictoras candidatas (Spearman)", template="simple_white", height=700,
                     yaxis_autorange="reversed")
    f2.write_html(AQUI / "eda_colinealidad.html", include_plotlyjs="cdn")


if __name__ == "__main__":
    main()
