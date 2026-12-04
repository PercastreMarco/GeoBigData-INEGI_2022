#!/usr/bin/env python3
"""Genera el dashboard (un solo HTML) a partir de los resultados de PROYECTO/analisis/.

Lee los JSON/CSV de los análisis 1 a 5 y, solo al generar, consulta MongoDB para dos cosas: los nombres de municipio y las
manzanas con mayor índice (identificador, centroide, índice, componentes) para el mapa. El HTML resultante no contiene
credenciales ni se conecta a la base: se abre con doble clic (necesita internet para cargar plotly y el mapa base).

Gráficas: Plotly. Colores: azul (serie 1) y naranja (serie 2) del palette validado; magnitud en rampa azul; sin arcoíris.

Uso (raíz del repo, con MONGODB_URI en .env):
    python PROYECTO/dashboard/generar_dashboard.py [--top 500]
Escribe PROYECTO/dashboard/dashboard.html
"""
import argparse
import gzip
import html
import json
import os
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

AQUI = Path(__file__).resolve().parent
ANALISIS = AQUI.parent / "analisis"
AZUL, NARANJA, GRIS, TEXTO, TENUE = "#257de0", "#f47230", "#8a8a8a", "#191919", "#666666"
RAMPA = [[0, "#cce3fd"], [.5, "#338ced"], [1, "#0e3d7e"]]
NOMBRES = {"EDU40_R": "Educación posbásica, 15+ (%)", "EDU43_R": "Media superior, 18+ (%)", "EDU46_R": "Educación superior, 25+ (%)",
           "EDU49_R": "Escolaridad promedio (años)", "ECO28_R": "No económicamente activa (%)", "ECO7_R": "Ocupada sin escolaridad (%)",
           "ECO25_R": "Desocupada (%)", "VIV82_R": "Bienes de la vivienda (VIV82)", "VIV83_R": "Bienes de la vivienda (VIV83)",
           "VIV84_R": "Bienes de la vivienda (VIV84)", "log_POB1": "Tamaño de la manzana (log población)"}
NIVELES = ["preescolar", "primaria", "secundaria"]


def nombre_var(v):
    if v.startswith("lejos_"):
        return "Escuela a más de 2 radios"
    if v.startswith("oferta_"):
        return "Escuelas dentro del radio"
    return NOMBRES.get(v, v)


def pct(x, d=1):
    return f"{100 * x:.{d}f}%"


def rango(a, b, f):
    """Texto 'x a y' ordenado de menor a mayor; un solo valor si coinciden al redondear."""
    lo, hi = sorted((a, b))
    return f(lo) if f(lo) == f(hi) else f"{f(lo)} a {f(hi)}"


def estilo(fig, alto=420, leyenda=True, top=30, ley_y=1.0):
    fig.update_layout(template="simple_white", height=alto, margin=dict(l=60, r=24, t=top, b=50),
                      font=dict(family="-apple-system, Segoe UI, Roboto, sans-serif", size=13, color=TEXTO),
                      paper_bgcolor="#ffffff", plot_bgcolor="#ffffff", hoverlabel=dict(font_size=13),
                      legend=dict(orientation="h", yanchor="bottom", y=ley_y, x=0, title_text="") if leyenda else dict(),
                      showlegend=leyenda)
    fig.update_xaxes(showgrid=False, linecolor="#d0d0d0", ticks="outside", tickcolor="#d0d0d0")
    fig.update_yaxes(gridcolor="#ececec", zeroline=False, linecolor="#d0d0d0")
    return fig


def cargar(analisis):
    j = lambda n: json.loads((analisis / n).read_text(encoding="utf-8"))
    d = {"conc": j("concentracion.json"), "mun": j("entre_municipios.json"), "dist": j("distancia_escuela.json"),
         "glm": j("glm_binomial.json"), "cl": j("clusters_kmeans.json")}
    ruta = analisis / "entre_municipios_tabla.csv"
    col0 = pd.read_csv(ruta, nrows=0).columns[0]
    d["mun_tabla"] = pd.read_csv(ruta, index_col=col0, converters={col0: str})
    d["mun_tabla"].index = d["mun_tabla"].index.astype(str).str.zfill(3)
    return d


# ---------------------------------------------------------------- gráficas
def fig_curva(d):
    f = go.Figure()
    f.add_trace(go.Scatter(x=[0, 100], y=[0, 100], mode="lines", line=dict(color=GRIS, dash="dash", width=1.5), name="Sin información (diagonal)", hoverinfo="skip"))
    for k, col in (("1", AZUL), ("2", NARANJA)):
        c = d["conc"]["curva_indice"][k]
        g = d["conc"]["resultados"][k]["indice de riesgo"]["gini"]
        f.add_trace(go.Scatter(x=np.array(c["x"]) * 100, y=np.array(c["y"]) * 100, mode="lines", line=dict(color=col, width=2.5),
                               name=f"Índice de riesgo, suprimido = {k} (Gini {g:.2f})",
                               hovertemplate="%{x:.0f}% de la exposición<br>%{y:.1f}% de los casos<extra></extra>"))
    f.update_xaxes(title="% acumulado de niños de 3 a 14 años", ticksuffix="%", range=[0, 100])
    f.update_yaxes(title="% acumulado de niños que no asisten", ticksuffix="%", range=[0, 100])
    return estilo(f, 430)


def fig_gini(d):
    orden = ["indice de riesgo", "frecuencia suavizada", "tasa observada (techo)"]
    etiquetas = {"indice de riesgo": "Índice de riesgo", "frecuencia suavizada": "Frecuencia suavizada", "tasa observada (techo)": "Tasa observada (techo)"}
    f = go.Figure()
    for k, col in (("1", AZUL), ("2", NARANJA)):
        v = [d["conc"]["resultados"][k][o]["gini"] for o in orden]
        f.add_trace(go.Bar(y=[etiquetas[o] for o in orden], x=v, orientation="h", name=f"Suprimido = {k}", marker=dict(color=col, line=dict(width=0)),
                           text=[f"{x:.2f}" for x in v], textposition="outside", cliponaxis=False,
                           hovertemplate="%{y}<br>Gini %{x:.3f}<extra>k=" + k + "</extra>"))
    f.update_layout(barmode="group", bargap=.35, bargroupgap=.08)
    f.update_xaxes(title="Gini (0 = sin información)", range=[0, max(.5, 0.5)])
    f.update_yaxes(autorange="reversed", showgrid=False)
    return estilo(f, 430)


def fig_municipios(d, nombres):
    t = d["mun_tabla"].sort_values("tasa_ponderada", ascending=False).head(15).iloc[::-1]
    etq = [f"{nombres.get(m, m)}" for m in t.index]
    f = go.Figure()
    f.add_trace(go.Bar(y=etq, x=t.tasa_ponderada * 100, orientation="h", marker=dict(color=AZUL), name="Tasa ponderada",
                       text=[f"{x:.1f}%" for x in t.tasa_ponderada * 100], textposition="outside", cliponaxis=False,
                       customdata=np.c_[t.manzanas, t.tasa_mediana * 100, t.indice_mediano],
                       hovertemplate="<b>%{y}</b><br>Tasa ponderada %{x:.1f}%<br>Tasa mediana de manzana %{customdata[1]:.1f}%"
                                     "<br>Índice mediano %{customdata[2]:.2f}<br>%{customdata[0]:,.0f} manzanas<extra></extra>"))
    f.add_trace(go.Scatter(y=etq, x=t.tasa_mediana * 100, mode="markers", name="Tasa mediana de manzana",
                           marker=dict(symbol="diamond", size=10, color="#ffffff", line=dict(width=2, color=TEXTO)), hoverinfo="skip"))
    f.update_xaxes(title="Inasistencia de niños de 3 a 14 años (%)", ticksuffix="%")
    f.update_yaxes(showgrid=False)
    return estilo(f, 520)


def fig_mun_dispersion(d, nombres):
    t = d["mun_tabla"]
    f = go.Figure(go.Scatter(x=t.indice_mediano, y=t.tasa_ponderada * 100, mode="markers", showlegend=False,
                             marker=dict(size=np.clip(np.sqrt(t.manzanas) / 2.2, 7, 40), color=AZUL, opacity=.8, line=dict(width=2, color="#ffffff")),
                             text=[nombres.get(m, m) for m in t.index], customdata=t.manzanas,
                             hovertemplate="<b>%{text}</b><br>Índice mediano %{x:.2f}<br>Tasa ponderada %{y:.1f}%<br>%{customdata:,.0f} manzanas<extra></extra>"))
    grandes = t.sort_values("manzanas", ascending=False).head(3).index
    for m in grandes:
        f.add_annotation(x=t.at[m, "indice_mediano"], y=t.at[m, "tasa_ponderada"] * 100, text=nombres.get(m, m), showarrow=False, yshift=18, font=dict(size=12, color=TENUE))
    f.update_xaxes(title="Índice de riesgo mediano del municipio")
    f.update_yaxes(title="Tasa ponderada de inasistencia (%)", ticksuffix="%")
    return estilo(f, 520, leyenda=False)


def fig_distancia(d):
    f = make_subplots(rows=1, cols=3, shared_yaxes=False, subplot_titles=[n.capitalize() for n in NIVELES], horizontal_spacing=.08)
    for j, nivel in enumerate(NIVELES, 1):
        for k, col in (("1", AZUL), ("2", NARANJA)):
            b = d["dist"]["resultados"][k][nivel]["bandas"]
            x = [t["banda"] for t in b]
            y = [t["tasa"] * 100 for t in b]
            f.add_trace(go.Bar(x=x, y=y, name=f"Suprimido = {k}", legendgroup=k, showlegend=(j == 1), marker=dict(
                color=col, pattern_shape=["/" if t["exposicion"] < 1000 else "" for t in b], pattern_fgcolor="#ffffff"),
                error_y=dict(type="data", symmetric=False, array=[(t["bootstrap"][1] - t["tasa"]) * 100 for t in b],
                             arrayminus=[(t["tasa"] - t["bootstrap"][0]) * 100 for t in b], color=TEXTO, thickness=1.5, width=3),
                customdata=[[t["exposicion"], t["manzanas"], t["bootstrap"][0] * 100, t["bootstrap"][1] * 100] for t in b],
                hovertemplate="Banda %{x} radios<br>Tasa %{y:.2f}% (IC95 %{customdata[2]:.2f}–%{customdata[3]:.2f}%)"
                              "<br>%{customdata[0]:,.0f} niños · %{customdata[1]:,.0f} manzanas<extra>k=" + k + "</extra>"), row=1, col=j)
        f.update_yaxes(ticksuffix="%", row=1, col=j, rangemode="tozero")
    f.update_xaxes(title_text="Distancia a la escuela más cercana (radios)", row=1, col=2)
    f.update_yaxes(title_text="Inasistencia (%)", row=1, col=1)
    f.update_layout(barmode="group", bargap=.3, bargroupgap=.05)
    f.update_annotations(yshift=6)
    return estilo(f, 460, top=95, ley_y=1.16)


def fig_forest(d):
    f = make_subplots(rows=1, cols=3, shared_yaxes=True, subplot_titles=[n.capitalize() for n in NIVELES], horizontal_spacing=.03)
    orden = [c["variable"] for c in d["glm"]["modelos"]["k1_primaria"]["coefs"]]
    orden = sorted(orden, key=lambda v: (v.startswith("lejos_"), v.startswith("oferta_"), v == "log_POB1", v))
    etiquetas = [nombre_var(v) for v in orden]
    for j, nivel in enumerate(NIVELES, 1):
        for k, col, off in (("1", AZUL, -.17), ("2", NARANJA, .17)):
            cs = {c["variable"]: c for c in d["glm"]["modelos"][f"k{k}_{nivel}"]["coefs"]}
            vv = []
            for pos, v in enumerate(orden):
                w = v.replace("primaria", nivel)
                c = cs.get(w) or cs.get(v)
                if c:
                    vv.append((pos + off, c))
            f.add_trace(go.Scatter(
                x=[c["or"] for _, c in vv], y=[p for p, _ in vv], mode="markers", name=f"Suprimido = {k}", legendgroup=k, showlegend=(j == 1),
                marker=dict(size=9, color=col, line=dict(width=2, color="#ffffff")),
                error_x=dict(type="data", symmetric=False, array=[c["or_hi"] - c["or"] for _, c in vv], arrayminus=[c["or"] - c["or_lo"] for _, c in vv],
                             color=col, thickness=2, width=0),
                customdata=[[c["variable"], c["or_lo"], c["or_hi"], c["q"]] for _, c in vv],
                hovertemplate="<b>%{customdata[0]}</b><br>OR %{x:.2f} (IC95 %{customdata[1]:.2f}–%{customdata[2]:.2f})<br>q %{customdata[3]:.1e}<extra>k=" + k + "</extra>"), row=1, col=j)
        f.add_vline(x=1, line_dash="dash", line_color=GRIS, row=1, col=j)
    f.update_xaxes(type="log", title_text="Razón de momios (escala log)", tickvals=[.5, .75, 1, 1.5, 2], ticktext=["0.5", "0.75", "1", "1.5", "2"])
    f.update_yaxes(tickvals=list(range(len(orden))), ticktext=etiquetas, autorange="reversed", showgrid=True)
    f.update_annotations(yshift=6)
    lo = min(c["or_lo"] for n in NIVELES for k in ("1", "2") for c in d["glm"]["modelos"][f"k{k}_{n}"]["coefs"])
    hi = max(c["or_hi"] for n in NIVELES for k in ("1", "2") for c in d["glm"]["modelos"][f"k{k}_{n}"]["coefs"])
    marcas = [t for t in (.4, .5, .6, .75, 1, 1.25, 1.5, 2, 2.5) if lo * .93 <= t <= hi * 1.07]
    f.update_xaxes(range=[float(np.log10(lo * .93)), float(np.log10(hi * 1.07))], tickvals=marcas, ticktext=[f"{t:g}" for t in marcas])
    return estilo(f, 500, top=95, ley_y=1.16)


def fig_perfiles(d):
    P = pd.DataFrame(d["cl"]["perfiles"]).set_index("grupo")
    comp = ["exposicion", "frecuencia", "lejania", "vulnerabilidad"]
    nom = {"exposicion": "Exposición", "frecuencia": "Frecuencia", "lejania": "Lejanía", "vulnerabilidad": "Vulnera-<br>bilidad"}
    f = go.Figure(go.Heatmap(z=P[comp].values, x=[nom[c] for c in comp], y=[f"Grupo {g} · {pct(r.pct_manzanas, 0)} manzanas" for g, r in P.iterrows()],
                             zmin=0, zmax=1, colorscale=RAMPA, colorbar=dict(title="Percentil", thickness=12),
                             text=np.round(P[comp].values, 2), texttemplate="%{text}", textfont=dict(size=13),
                             hovertemplate="%{y}<br>%{x}: %{z:.2f}<extra></extra>"))
    f.update_yaxes(autorange="reversed", showgrid=False)
    f.update_xaxes(side="top", tickangle=0, tickfont=dict(size=11))
    return estilo(f, 400, leyenda=False, top=60)


def fig_perfiles_pesos(d):
    P = pd.DataFrame(d["cl"]["perfiles"]).set_index("grupo")
    x = [f"Grupo {g}<br>tasa {pct(r.tasa)}" for g, r in P.iterrows()]
    f = go.Figure()
    f.add_trace(go.Bar(x=x, y=P.pct_ninos * 100, name="% de los niños", marker=dict(color=AZUL), text=[f"{v:.0f}%" for v in P.pct_ninos * 100], textposition="outside", cliponaxis=False))
    f.add_trace(go.Bar(x=x, y=P.pct_casos * 100, name="% de los casos", marker=dict(color=NARANJA), text=[f"{v:.0f}%" for v in P.pct_casos * 100], textposition="outside", cliponaxis=False))
    f.update_layout(barmode="group", bargap=.3, bargroupgap=.06)
    f.update_yaxes(title="% del total de las manzanas agrupadas", ticksuffix="%", rangemode="tozero")
    return estilo(f, 400)


def mapa_folium(m, nombres):
    """Mapa Leaflet (Folium) con las manzanas de mayor índice. Leaflet dibuja con SVG/canvas: no depende de WebGL."""
    import folium
    from branca.colormap import LinearColormap
    cm = LinearColormap(["#6aabf1", "#1b64be", "#0e3d7e"], vmin=float(m.indice.min()), vmax=float(m.indice.max()))
    mapa = folium.Map(location=[float(m.lat.mean()), float(m.lon.mean())], zoom_start=8, tiles=None, control_scale=True)
    esri = "https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/{}/MapServer/tile/{{z}}/{{y}}/{{x}}"
    atr = "Tiles © Esri — Esri, DeLorme, NAVTEQ"
    folium.TileLayer(esri.format("World_Light_Gray_Base"), attr=atr, name="Base", max_zoom=16).add_to(mapa)
    folium.TileLayer(esri.format("World_Light_Gray_Reference"), attr=atr, name="Etiquetas", max_zoom=16).add_to(mapa)
    for mid, r in m.iterrows():
        g = "sin grupo" if pd.isna(r.grupo) else f"grupo {int(r.grupo)}"
        tip = (f"<b>Manzana {html.escape(str(mid))}</b><br>{html.escape(nombres.get(r.municipio, r.municipio))}<br>"
               f"Índice {r.indice:.3f} (rango {r.indice_min:.3f}–{r.indice_max:.3f})<br>Perfil: {g}")
        folium.CircleMarker([float(r.lat), float(r.lon)], radius=6, color="#ffffff", weight=1.2, fill=True, fill_color=cm(r.indice),
                            fill_opacity=.9, tooltip=folium.Tooltip(tip)).add_to(mapa)
    cm.add_to(mapa)
    mapa.fit_bounds([[float(m.lat.min()), float(m.lon.min())], [float(m.lat.max()), float(m.lon.max())]], padding=(30, 30))
    return mapa.get_root().render()


def mapa_iframe(m, nombres):
    doc = html.escape(mapa_folium(m, nombres), quote=True)
    return f'<iframe title="Mapa de las manzanas con mayor índice" srcdoc="{doc}" style="width:100%;height:560px;border:1px solid #e3e5e8;border-radius:8px"></iframe>'


def tabla_top(m, nombres, n=15):
    filas = []
    for mid, r in m.head(n).iterrows():
        g = "" if pd.isna(r.grupo) else int(r.grupo)
        filas.append(f"<tr><td><code>{html.escape(str(mid))}</code></td><td>{html.escape(nombres.get(r.municipio, r.municipio))}</td>"
                     f"<td class='num'>{r.indice:.3f}</td><td class='num'>{r.indice_min:.3f}–{r.indice_max:.3f}</td>"
                     f"<td class='num'>{r.exposicion:.2f}</td><td class='num'>{r.frecuencia:.2f}</td><td class='num'>{r.lejania:.2f}</td>"
                     f"<td class='num'>{r.vulnerabilidad:.2f}</td><td class='num'>{g}</td></tr>")
    return ("<table><thead><tr><th>Manzana</th><th>Municipio</th><th class='num'>Índice</th><th class='num'>Rango (k=1 a 2)</th><th class='num'>Exposición</th>"
            "<th class='num'>Frecuencia</th><th class='num'>Lejanía</th><th class='num'>Vulnerab.</th><th class='num'>Grupo</th></tr></thead><tbody>"
            + "".join(filas) + "</tbody></table>")


# ---------------------------------------------------------------- página
CSS = """
:root{--surface:#fff;--page:#f6f7f9;--ink:#191919;--muted:#666;--line:#e3e5e8;--blue:#257de0;--orange:#f47230}
*{box-sizing:border-box}body{margin:0;background:var(--page);color:var(--ink);font:16px/1.55 -apple-system,Segoe UI,Roboto,sans-serif}
header{background:#0e3d7e;color:#fff;padding:34px 24px 28px}header .w,main,footer .w{max-width:1180px;margin:0 auto}
h1{margin:0 0 6px;font-size:28px;font-weight:650}header p{margin:0;color:#cce3fd;max-width:860px}
main{padding:20px 24px 40px}.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px;margin:-46px 0 22px}
.kpi{background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:14px 16px;box-shadow:0 1px 2px rgba(0,0,0,.04)}
.kpi b{display:block;font-size:26px;line-height:1.15}.kpi span{color:var(--muted);font-size:13px}
section{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:22px 24px;margin:0 0 18px}
section h2{margin:0 0 4px;font-size:21px;line-height:1.3}section .lead{color:var(--muted);margin:0 0 14px;max-width:900px}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:20px}.grid h3{font-size:14px;margin:6px 0 0;color:var(--muted);font-weight:600}
.nota{font-size:13px;color:var(--muted);margin:10px 0 0;border-left:3px solid var(--line);padding-left:10px}
table{border-collapse:collapse;width:100%;font-size:14px}th,td{padding:7px 10px;border-bottom:1px solid var(--line);text-align:left}
th{color:var(--muted);font-weight:600;font-size:13px}.num{text-align:right;font-variant-numeric:tabular-nums}code{font-size:13px}
details{margin-top:10px;font-size:14px}summary{cursor:pointer;color:var(--blue)}ul{margin:6px 0 0 18px;padding:0}li{margin:3px 0}
footer{padding:0 24px 40px;color:var(--muted);font-size:13px}
@media(max-width:900px){.grid{grid-template-columns:1fr}.kpis{margin-top:-30px}}
"""


def tabla_html(df):
    cab = "".join(f"<th>{html.escape(str(c))}</th>" for c in df.columns)
    filas = "".join("<tr>" + "".join(f"<td>{html.escape(str(v))}</td>" for v in r) + "</tr>" for r in df.itertuples(index=False))
    return f"<table><thead><tr>{cab}</tr></thead><tbody>{filas}</tbody></table>"


def construir(analisis, nombres, mapa_df, total_manzanas, salida):
    d = cargar(analisis)
    c = d["conc"]["resultados"]
    fr = lambda fig: fig.to_html(full_html=False, include_plotlyjs=False, config={"displaylogo": False, "responsive": True})
    kp = d["mun"]["resultados"]
    P = pd.DataFrame(d["cl"]["perfiles"]).set_index("grupo")
    gmax = P.pct_casos.idxmax()
    prim = {k: d["dist"]["resultados"][k]["primaria"]["bandas"] for k in ("1", "2")}
    lejos_prim = {k: prim[k][-1]["tasa"] / prim[k][0]["tasa"] for k in prim}
    e40 = {k: next(x for x in d["glm"]["modelos"][f"k{k}_secundaria"]["coefs"] if x["variable"] == "EDU40_R") for k in ("1", "2")}
    # manzanas del mapa: unir grupo y componentes
    gr = pd.read_csv(analisis / "clusters_v1.csv.gz", index_col="manzana", dtype={"manzana": str})["grupo"]
    mapa_df = mapa_df.join(gr, how="left")

    sec = []
    sec.append(f"""<section><h2>Los casos se concentran: el 10% de los niños en las manzanas de mayor índice reúne {rango(c['2']['indice de riesgo']['casos_en_10pct_expo'], c['1']['indice de riesgo']['casos_en_10pct_expo'], pct)} de los que no asisten</h2>
<p class="lead">Sin información, el 10% de la exposición reuniría el 10% de los casos. El índice separa mejor que el azar, aunque menos que la frecuencia suavizada sola, porque también pondera lejanía y vulnerabilidad.</p>
<div class="grid"><div><h3>Curva de concentración del índice</h3>{fr(fig_curva(d))}</div><div><h3>Poder de discriminación (Gini)</h3>{fr(fig_gini(d))}</div></div>
<p class="nota">«Suprimido = 1 o 2» es el valor supuesto para los datos que el INEGI oculta por confidencialidad; el rango entre ambos escenarios es la incertidumbre por supresión, no por muestreo. «Techo»: tasa observada ordenada con los mismos datos que mide, por lo que sobreestima.</p></section>""")
    sec.append(f"""<section><h2>El municipio explica poco: la desigualdad está sobre todo dentro de los municipios (ε² = {rango(kp['1']['tasa']['epsilon2'], kp['2']['tasa']['epsilon2'], lambda x: f'{x:.2f}')} para la tasa)</h2>
<p class="lead">Kruskal–Wallis sobre manzanas con al menos 10 niños: el municipio explica {rango(kp['2']['tasa']['epsilon2'], kp['1']['tasa']['epsilon2'], lambda x: pct(x, 0))} de la variación de la tasa y {rango(kp['2']['indice']['epsilon2'], kp['1']['indice']['epsilon2'], lambda x: pct(x, 0))} de la del índice. Focalizar por manzana aporta más que por municipio.</p>
<div class="grid"><div><h3>15 municipios con mayor tasa ponderada (suprimido = 1)</h3>{fr(fig_municipios(d, nombres))}</div><div><h3>Índice mediano frente a tasa (tamaño = número de manzanas)</h3>{fr(fig_mun_dispersion(d, nombres))}</div></div>
<p class="nota">Municipios con al menos 30 manzanas de 10 o más niños. El rombo es la tasa de la manzana mediana; la barra, la tasa agrupada (casos entre exposición).</p></section>""")
    sec.append(f"""<section><h2>La lejanía importa como umbral, no como gradiente: en primaria, a más de 2 radios la tasa es {rango(lejos_prim['1'], lejos_prim['2'], lambda x: f'{x:.1f}')} veces la de las manzanas más cercanas</h2>
<p class="lead">Entre 0 y 2 radios de la escuela del nivel la inasistencia es parecida; por encima de 2 sube. La correlación lineal manzana a manzana es casi nula (|ρ| ≤ 0.05), por eso conviene modelar el umbral.</p>
{fr(fig_distancia(d))}
<p class="nota">Radio de cobertura: 1 km en preescolar y primaria, 3 km en secundaria. Barras de error: IC 95% por remuestreo de manzanas. Las barras con rayas representan menos de 1,000 niños y deben leerse con cautela. Distancia en línea recta, no tiempo de viaje.</p></section>""")
    sec.append(f"""<section><h2>La escolaridad de los adultos es el predictor más fuerte: en secundaria, +1 DE multiplica los momios de no asistir por {rango(e40['1']['or'], e40['2']['or'], lambda x: f'{x:.2f}')}</h2>
<p class="lead">Modelo binomial por nivel con errores robustos por municipio. Los coeficientes son asociaciones condicionales, no causas. La escuela a más de 2 radios eleva los momios en primaria y preescolar; en secundaria no es concluyente por pocas manzanas.</p>
{fr(fig_forest(d))}
<p class="nota">OR por +1 desviación estándar (o presencia de escuela a más de 2 radios). Una razón menor que 1 indica menores momios de no asistir. Variables muy correlacionadas (escolaridad adulta) pueden mostrar signos contrarios al efecto simple; interpretar con cautela. «Tamaño de la manzana» cambia de signo entre escenarios y es solo un control.</p></section>""")
    sec.append(f"""<section><h2>Cinco perfiles de manzana: el grupo {gmax} reúne {pct(P.at[gmax, 'pct_casos'], 0)} de los casos con {pct(P.at[gmax, 'pct_ninos'], 0)} de los niños</h2>
<p class="lead">KMeans sobre los cuatro componentes del índice. Los perfiles describen tipos de manzana; la estructura es débil (silhouette cercano a 0.22), así que son una forma de leer un continuo, no clases naturales.</p>
<div class="grid"><div><h3>Perfil medio de cada grupo (percentil de cada componente)</h3>{fr(fig_perfiles(d))}</div><div><h3>Peso de cada grupo en niños y en casos</h3>{fr(fig_perfiles_pesos(d))}</div></div>
<details><summary>Ver tabla de perfiles</summary>{tabla_html(P.reset_index()[['grupo', 'manzanas', 'indice_medio', 'exposicion', 'frecuencia', 'lejania', 'vulnerabilidad', 'tasa', 'etiqueta']].round(3))}</details>
<p class="nota">Grupo 1 = mayor índice medio. Con «suprimido = 1» frente a «= 2» muchas manzanas cambian de grupo (ARI ≈ 0.57); los perfiles son más estables que la asignación de cada manzana.</p></section>""")
    sec.append(f"""<section><h2>Las {len(mapa_df)} manzanas con mayor índice en Guanajuato</h2>
<p class="lead">Prioridad relativa dentro del estado (zonas urbanas), no probabilidad de inasistencia. Más oscuro = mayor índice. Pasa el cursor sobre un punto para ver su municipio, rango del índice y perfil.</p>
{mapa_iframe(mapa_df, nombres)}
<h3 style="margin-top:16px">Las 15 primeras</h3>{tabla_top(mapa_df, nombres)}
<p class="nota">El rango del índice recoge la incertidumbre por supresión (suprimido = 1 o 2); la lista fina es sensible a esa elección y a las variables de vulnerabilidad: sirve para priorizar zonas, no para afirmar que una manzana es peor que la contigua.</p></section>""")

    kpis = [(f"{total_manzanas:,}", "manzanas urbanas analizadas"),
            (rango(c['1']['exposicion_total'], c['2']['exposicion_total'], lambda x: f"{x / 1e3:,.0f}") + " mil", "niños de 3 a 14 años (suprimido = 1 a 2)"),
            (rango(c['1']['casos_totales'], c['2']['casos_totales'], lambda x: f"{x / 1e3:,.0f}") + " mil", "niños que no asisten"),
            (rango(c['1']['indice de riesgo']['gini'], c['2']['indice de riesgo']['gini'], lambda x: f"{x:.2f}"), "Gini del índice de riesgo"),
            (rango(c['1']['casos_en_10pct_manzanas'], c['2']['casos_en_10pct_manzanas'], lambda x: pct(x, 0)), "de los casos en el 10% de las manzanas")]
    kp_html = "".join(f"<div class='kpi'><b>{v}</b><span>{t}</span></div>" for v, t in kpis)
    from plotly.offline import get_plotlyjs_version
    PLOTLYJS = get_plotlyjs_version()
    pagina = f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Inasistencia escolar y riesgo educativo por manzana · Guanajuato</title><style>{CSS}</style>
<script src="https://cdn.plot.ly/plotly-{PLOTLYJS}.min.js" charset="utf-8"></script></head><body>
<header><div class="w"><h1>Inasistencia escolar y riesgo educativo por manzana · Guanajuato</h1>
<p>SCINCE 2020 (INEGI) y DENUE 05/2022. Enfoque actuarial: exposición, frecuencia suavizada por credibilidad, lejanía y vulnerabilidad. Datos agregados por manzana urbana; sin datos personales.</p></div></header>
<main><div class="kpis">{kp_html}</div>{''.join(sec)}
<section><h2>Cómo leer este tablero y sus límites</h2><ul>
<li><b>Supresión:</b> el INEGI oculta valores de 1 o 2; todo se calcula con cada dato oculto valiendo 1 y valiendo 2, y se reporta el rango.</li>
<li><b>Asociación, no causa:</b> los análisis son transversales (censo 2020, DENUE 2022). No se afirma que acercar una escuela reduzca la inasistencia.</li>
<li><b>Falacia ecológica:</b> lo que vale entre manzanas no vale necesariamente para un hogar concreto.</li>
<li><b>Cobertura:</b> las manzanas sin datos educativos publicados (1 o 2 viviendas) no entran a los perfiles; el modelo usa solo manzanas con datos completos en las predictoras (66–72%).</li>
<li><b>Distancia:</b> en línea recta, no tiempo de viaje; no distingue escuela pública de privada ni su capacidad.</li>
<li><b>Índice:</b> prioridad relativa (pesos iguales por transparencia); no es una probabilidad ni una pérdida esperada.</li></ul></section></main>
<footer><div class="w">Generado el {datetime.now():%Y-%m-%d %H:%M} a partir de PROYECTO/analisis. Gráficas: Plotly.</div></footer></body></html>"""
    Path(salida).write_text(pagina, encoding="utf-8")
    return Path(salida)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default="proyecto_gto")
    ap.add_argument("--top", type=int, default=500)
    a = ap.parse_args()
    from dotenv import load_dotenv
    from pymongo import MongoClient
    load_dotenv(".env")
    db = MongoClient(os.environ["MONGODB_URI"], serverSelectionTimeoutMS=20000)[a.db]
    nombres = {m["_id"]: m["nombre"] for m in db.municipios.find({}, {"nombre": 1})}
    filas = []
    for m in db.manzanas.find({"riesgo.indice": {"$exists": True}}, {"municipio": 1, "riesgo": 1, "centroide": 1}):
        r, c = m["riesgo"], m["riesgo"].get("componentes", {})
        filas.append({"_id": m["_id"], "municipio": m["municipio"], "indice": r["indice"], "indice_min": r["indice_min"], "indice_max": r["indice_max"],
                      "exposicion": c.get("exposicion", np.nan), "frecuencia": c.get("frecuencia", np.nan), "lejania": c.get("lejania", np.nan),
                      "vulnerabilidad": c.get("vulnerabilidad", np.nan), "lon": m["centroide"]["coordinates"][0], "lat": m["centroide"]["coordinates"][1]})
    todo = pd.DataFrame(filas).set_index("_id")
    top = todo.sort_values(["indice", "indice_max"], ascending=False).head(a.top)
    out = construir(ANALISIS, nombres, top, len(todo), AQUI / "dashboard.html")
    print(f"dashboard escrito: {out} ({out.stat().st_size / 1e6:.1f} MB, {len(top)} manzanas en el mapa)")


if __name__ == "__main__":
    main()
