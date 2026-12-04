#!/usr/bin/env python3
"""Análisis 5: perfiles de manzanas con KMeans sobre los cuatro componentes del índice (v1).

Pregunta: ¿las manzanas de riesgo alto son todas iguales o hay perfiles distintos (p. ej. mucha población infantil y buena
cobertura frente a pocos niños pero muy lejos y vulnerables)? Se agrupan con KMeans los componentes percentil (exposición,
frecuencia suavizada, lejanía, vulnerabilidad), promediados entre k = 1 y k = 2 de la supresión.

Se excluyen las manzanas sin datos educativos publicados (exposición 0) y las sin componente de vulnerabilidad. Se prueba
K = 2..8 con inercia, silhouette (muestra de 10,000), Davies–Bouldin y estabilidad (ARI entre semillas y entre k = 1 y k = 2).
K final = el de mayor silhouette entre 3 y 6, salvo que se indique `--k`. Los grupos se numeran de mayor a menor índice medio.

Salidas: clusters_kmeans.md/.json, clusters_v1.csv.gz (manzana, grupo), clusters_kmeans.html. No escribe en MongoDB.

Uso (raíz del repo):  python PROYECTO/analisis/09_clusters_kmeans.py [--k 4]
"""
import argparse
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

COMPONENTES = ["exposicion", "frecuencia", "lejania", "vulnerabilidad"]
SEMILLA, MUESTRA_SIL, K_RANGO = 2022, 10_000, range(2, 9)


def etiqueta(medias):
    altos = [c for c in COMPONENTES if medias[c] >= 0.65]
    bajos = [c for c in COMPONENTES if medias[c] <= 0.35]
    partes = [f"{c} alta" for c in altos] + [f"{c} baja" for c in bajos]
    return ", ".join(partes) if partes else "perfil intermedio en todo"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--k", type=int, default=None)
    a = ap.parse_args()
    from dotenv import load_dotenv
    from pymongo import MongoClient
    load_dotenv(".env")
    r = modulo_riesgo()
    db = MongoClient(os.environ["MONGODB_URI"], serverSelectionTimeoutMS=20000)[os.environ.get("DB", "proyecto_gto")]
    df = r.cargar(db)
    correr(df, r, a.k)


def correr(df, r, k_forzado=None):
    from sklearn.cluster import KMeans
    from sklearn.metrics import adjusted_rand_score, davies_bouldin_score, silhouette_score
    res = {}
    for k in (1, 2):
        I, comp, E, info = r.calcular(df, k)
        res[k] = {"I": I, "comp": comp, "n": E["n"], "casos": E["casos"]}
    comp = (res[1]["comp"] + res[2]["comp"]) / 2
    indice = (res[1]["I"] + res[2]["I"]) / 2
    n_mid = (res[1]["n"] + res[2]["n"]) / 2
    casos_mid = (res[1]["casos"] + res[2]["casos"]) / 2
    hay = (res[1]["n"] > 0) & comp.notna().all(axis=1)
    X = comp.loc[hay, COMPONENTES]
    X1, X2 = res[1]["comp"].loc[hay, COMPONENTES], res[2]["comp"].loc[hay, COMPONENTES]
    excl = {"sin_exposicion": int((res[1]["n"] <= 0).sum()),
            "sin_vulnerabilidad": int(((res[1]["n"] > 0) & res[1]["comp"].vulnerabilidad.isna()).sum())}
    rng = np.random.default_rng(SEMILLA)
    muestra = rng.choice(len(X), min(MUESTRA_SIL, len(X)), replace=False)

    tabla = []
    for k in K_RANGO:
        km = KMeans(k, n_init=10, random_state=SEMILLA).fit(X)
        lab = km.labels_
        aris = [adjusted_rand_score(lab, KMeans(k, n_init=3, random_state=s).fit_predict(X)) for s in (1, 2, 3)]
        l1 = KMeans(k, n_init=10, random_state=SEMILLA).fit_predict(X1)
        l2 = KMeans(k, n_init=10, random_state=SEMILLA).fit_predict(X2)
        tabla.append({"k": k, "inercia": float(km.inertia_), "silhouette": float(silhouette_score(X.iloc[muestra], lab[muestra])),
                      "davies_bouldin": float(davies_bouldin_score(X, lab)), "ari_semillas_min": float(min(aris)),
                      "ari_k1_k2": float(adjusted_rand_score(l1, l2))})
    T = pd.DataFrame(tabla).set_index("k")
    k_final = k_forzado or int(T.loc[3:6, "silhouette"].idxmax())

    km = KMeans(k_final, n_init=20, random_state=SEMILLA).fit(X)
    g = pd.Series(km.labels_, index=X.index)
    orden = indice[X.index].groupby(g).mean().sort_values(ascending=False).index
    g = g.map({old: i + 1 for i, old in enumerate(orden)})
    perfil = []
    for gi in sorted(g.unique()):
        idx = g.index[g == gi]
        med = comp.loc[idx, COMPONENTES].mean()
        perfil.append({"grupo": int(gi), "manzanas": int(len(idx)), "pct_manzanas": len(idx) / len(X),
                       "indice_medio": float(indice[idx].mean()), **{c: float(med[c]) for c in COMPONENTES},
                       "ninos": float(n_mid[idx].sum()), "pct_ninos": float(n_mid[idx].sum() / n_mid[X.index].sum()),
                       "tasa": float(casos_mid[idx].sum() / n_mid[idx].sum()),
                       "pct_casos": float(casos_mid[idx].sum() / casos_mid[X.index].sum()),
                       "etiqueta": etiqueta(med)})
    P = pd.DataFrame(perfil).set_index("grupo")
    g.rename("grupo").to_csv(AQUI / "clusters_v1.csv.gz", index_label="manzana")

    L = [f"# Análisis 5: perfiles de manzanas con KMeans\n",
         f"Calculado el {datetime.now():%Y-%m-%d %H:%M} · {len(X):,} manzanas agrupadas (excluidas: {excl['sin_exposicion']:,} sin datos educativos publicados y "
         f"{excl['sin_vulnerabilidad']:,} sin componente de vulnerabilidad) · semilla {SEMILLA}.\n",
         "## Método\n",
         "KMeans sobre los cuatro componentes percentil del índice v1 (0 a 1, promedio de k = 1 y k = 2). Al ser todos percentiles tienen la misma escala; "
         "no se estandarizan. **Silhouette** (muestra de 10,000): cercanía a su grupo frente al más próximo, de −1 a 1; valores de 0.25 a 0.5 indican estructura débil a moderada, "
         "menores de 0.25 casi ninguna. **Davies–Bouldin**: menor es mejor. **ARI entre semillas**: 1 = misma partición con otra semilla. "
         "**ARI k=1 contra k=2**: cuánto cambia la partición según lo supuesto sobre los datos suprimidos.\n",
         "## Elección de K\n", "| K | Silhouette | Davies–Bouldin | Inercia | ARI mín. entre semillas | ARI k=1 vs k=2 |", "|---|---|---|---|---|---|"]
    for k, f in T.iterrows():
        L.append(f"| {k}{' ←' if k == k_final else ''} | {f.silhouette:.3f} | {f.davies_bouldin:.2f} | {f.inercia:,.0f} | {f.ari_semillas_min:.2f} | {f.ari_k1_k2:.2f} |")
    L += ["", f"K final = **{k_final}** ({'indicado con --k' if k_forzado else 'mayor silhouette entre 3 y 6'}).\n",
          "## Perfiles (grupo 1 = mayor índice medio)\n",
          "| Grupo | Manzanas | % niños | % casos | Tasa | Índice | Exposición | Frecuencia | Lejanía | Vulnerabilidad | Perfil |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for gi, f in P.iterrows():
        L.append(f"| {gi} | {f.manzanas:,} ({100*f.pct_manzanas:.0f}%) | {100*f.pct_ninos:.1f}% | {100*f.pct_casos:.1f}% | {100*f.tasa:.1f}% | {f.indice_medio:.2f} | "
                 f"{f.exposicion:.2f} | {f.frecuencia:.2f} | {f.lejania:.2f} | {f.vulnerabilidad:.2f} | {f.etiqueta} |")
    L += ["", "Componentes: promedio del percentil en el grupo. «Alta» ≥ 0.65, «baja» ≤ 0.35.\n",
          "## Cómo leerlo\n",
          "- Los grupos son una **descripción**, no una clasificación con significado propio: si el silhouette es bajo, la partición corta un continuo y el número de grupos es una conveniencia de lectura.",
          "- Un grupo es útil si tiene un perfil distinto y un peso relevante en niños o casos (columnas «% niños» y «% casos»); un grupo de pocas manzanas pero con casos desproporcionados es una pista de focalización.",
          "- Si el ARI k=1 contra k=2 es bajo, los grupos dependen de cómo se trate la supresión y deben presentarse con cautela.",
          "- Las manzanas excluidas no tienen grupo: no se infiere nada de ellas."]
    (AQUI / "clusters_kmeans.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    (AQUI / "clusters_kmeans.json").write_text(json.dumps({"seleccion_k": T.reset_index().to_dict("records"), "k_final": k_final,
                                                           "perfiles": P.reset_index().to_dict("records"), "excluidas": excl},
                                                          ensure_ascii=False, indent=2, default=float), encoding="utf-8")
    figura(T, P, k_final)
    print("\n".join(L))


def figura(T, P, k_final):
    from plotly.subplots import make_subplots
    import plotly.graph_objects as go
    fig = make_subplots(rows=1, cols=2, column_widths=[.4, .6], subplot_titles=["Silhouette por número de grupos", "Perfil medio de cada grupo (percentil)"])
    fig.add_trace(go.Scatter(x=T.index, y=T.silhouette, mode="lines+markers", marker=dict(size=9, color="#257de0", line=dict(width=2, color="#ffffff")),
                             line=dict(width=2, color="#257de0"), hovertemplate="K=%{x}<br>silhouette %{y:.3f}<extra></extra>", showlegend=False), row=1, col=1)
    fig.add_vline(x=k_final, line_dash="dash", line_color="#8a8a8a", row=1, col=1)
    azul = [[0, "#cce3fd"], [.5, "#338ced"], [1, "#0e3d7e"]]
    fig.add_trace(go.Heatmap(z=P[COMPONENTES].values, x=COMPONENTES, y=[f"Grupo {g} ({100*f.pct_manzanas:.0f}% manzanas)" for g, f in P.iterrows()],
                             zmin=0, zmax=1, colorscale=azul, colorbar_title="percentil",
                             text=np.round(P[COMPONENTES].values, 2), texttemplate="%{text}",
                             hovertemplate="%{y}<br>%{x}: %{z:.2f}<extra></extra>"), row=1, col=2)
    fig.update_yaxes(autorange="reversed", row=1, col=2)
    fig.update_xaxes(title_text="K", dtick=1, row=1, col=1)
    fig.update_yaxes(title_text="silhouette", row=1, col=1)
    fig.update_layout(template="simple_white", height=480, title="KMeans sobre los componentes del índice de riesgo v1")
    fig.write_html(AQUI / "clusters_kmeans.html", include_plotlyjs="cdn")


if __name__ == "__main__":
    main()
