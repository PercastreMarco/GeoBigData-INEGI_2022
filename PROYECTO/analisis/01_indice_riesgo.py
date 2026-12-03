#!/usr/bin/env python3
"""Índice de riesgo educativo por manzana (versión v1) y escritura de `riesgo` en MongoDB.

Enfoque actuarial: exposición (niños de 3 a 14 años), frecuencia de inasistencia suavizada por credibilidad
(tipo Bühlmann), lejanía a la escuela del nivel y vulnerabilidad económica y educativa del entorno.
Cada componente es un percentil entre todas las manzanas (0 a 1); el índice es su promedio ponderado
(pesos explícitos, iguales en v1). La supresión del SCINCE (valores 1 o 2 ocultos) se trata como rango:
todo cálculo se hace con cada dato suprimido valiendo 1 (k = 1) y valiendo 2 (k = 2).

Guarda en cada manzana: riesgo.indice (promedio de ambos escenarios), indice_min, indice_max, version,
corrida_id y componentes. Escribe analisis/riesgo_v1_reporte.md y riesgo_v1_parametros.json.

Uso (desde la raíz del repo, con MONGODB_URI en .env):
    python PROYECTO/analisis/01_indice_riesgo.py                 # calcula, escribe y reporta
    python PROYECTO/analisis/01_indice_riesgo.py --sin-escribir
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
sys.path.insert(0, str(AQUI.parent / "esquema"))

VERSION = "v1"
PESOS = {"exposicion": 0.25, "frecuencia": 0.25, "lejania": 0.25, "vulnerabilidad": 0.25}
NIVELES = [("preescolar", "EDU1", "EDU4", 1000), ("primaria", "EDU7", "EDU10", 1000),
           ("secundaria", "EDU13", "EDU16", 3000)]
# (variable, mayor valor = más vulnerable?)
VULNERABILIDAD = [("ECO25_R", True), ("ECO7_R", True), ("EDU49_R", False), ("EDU40_R", False),
                  ("VIV82_R", False), ("VIV83_R", False)]
MIN_VARIABLES_VULNERABILIDAD = 3
TOPE_LEJANIA = 3.0  # la distancia se mide en múltiplos del radio del nivel, con tope


def cargar(db):
    filas = []
    cols = [a for _, a, b, _ in NIVELES for a in (a, b)] + [v for v, _ in VULNERABILIDAD]
    for m in db.manzanas.find({}, {"municipio": 1, "variables": 1, "cobertura_escolar": 1}):
        v, c = m.get("variables", {}), m.get("cobertura_escolar", {})
        f = {"_id": m["_id"], "municipio": m["municipio"]}
        for col in cols:
            f[col] = v.get(col, np.nan)
        for nivel, *_ in NIVELES:
            f["d_" + nivel] = c.get(nivel, {}).get("mas_cercana", {}).get("dist_m", np.nan)
        filas.append(f)
    return pd.DataFrame(filas).set_index("_id")


def exposicion_y_casos(df, k):
    """Por nivel: exposición = asiste + no asiste y casos = no asiste, con cada dato suprimido valiendo k.
    Si la manzana no publica ninguna de las seis variables (p. ej. 1 o 2 viviendas) la exposición queda en 0:
    no se inventa población."""
    cols = [x for _, a, b, _ in NIVELES for x in (a, b)]
    hay = df[cols].notna().any(axis=1).astype(float)
    n_nivel, casos = {}, 0.0
    for nivel, a, b, _ in NIVELES:
        A, N = df[a].fillna(k), df[b].fillna(k)
        n_nivel[nivel] = (A + N) * hay
        casos = casos + N * hay
    n = sum(n_nivel.values())
    return n, casos, n_nivel, hay.astype(bool)


def buhlmann(n, c):
    """Parámetro de credibilidad K = EPV / VHM por momentos (Bühlmann–Straub con una observación por manzana
    y varianza de proceso binomial). Devuelve (K, mu, EPV, VHM)."""
    ok = n > 0
    n, c = n[ok], c[ok]
    mu = c.sum() / n.sum()
    x = c / n
    epv = mu * (1 - mu)
    r, N = len(n), n.sum()
    vhm = (float((n * (x - mu) ** 2).sum()) - (r - 1) * epv) / (N - float((n ** 2).sum()) / N)
    k = epv / vhm if vhm > 0 else np.inf
    return float(k), float(mu), float(epv), float(vhm)


def percentil(s):
    return s.rank(pct=True, method="average")


def calcular(df, k, pesos=PESOS):
    n, c, n_nivel, hay = exposicion_y_casos(df, k)
    K, mu_estado, epv, vhm = buhlmann(n, c)
    con = n > 0
    mu_mun = (c[con].groupby(df.municipio[con]).sum() / n[con].groupby(df.municipio[con]).sum())
    mu_i = df.municipio.map(mu_mun).fillna(mu_estado)
    x = (c / n.where(con)).fillna(0.0)
    Z = (n / (n + K)) if np.isfinite(K) else n * 0.0
    f_suav = Z * x + (1 - Z) * mu_i
    # lejanía: múltiplos del radio, ponderados por la exposición de cada nivel (iguales si no hay exposición)
    ponder, lej = 0.0, 0.0
    for nivel, _, _, radio in NIVELES:
        w = (n_nivel[nivel] / n.where(con)).fillna(1 / len(NIVELES))
        lej = lej + w * (df["d_" + nivel] / radio).clip(upper=TOPE_LEJANIA)
    # vulnerabilidad: promedio de percentiles (invertidos donde mayor valor = menos vulnerable)
    rangos = []
    for var, mayor_peor in VULNERABILIDAD:
        p = percentil(df[var])
        rangos.append(p if mayor_peor else 1 - p + 1 / max(df[var].notna().sum(), 1))
    R = pd.concat(rangos, axis=1)
    vul = R.mean(axis=1).where(R.notna().sum(axis=1) >= MIN_VARIABLES_VULNERABILIDAD)
    comp = pd.DataFrame({"exposicion": percentil(n), "frecuencia": percentil(f_suav), "lejania": percentil(lej),
                         "vulnerabilidad": percentil(vul)}, index=df.index)
    w = pd.Series(pesos)
    disp = comp.notna() * w
    indice = (comp.fillna(0) * w).sum(axis=1) / disp.sum(axis=1)
    info = {"k": k, "K": K, "mu_estado": mu_estado, "epv": epv, "vhm": vhm,
            "manzanas_con_exposicion": int(con.sum()), "sin_datos_educativos": int((~hay).sum()),
            "peso_medio_Z": float(Z[con].mean())}
    return indice.clip(0, 1), comp, {"n": n, "casos": c, "f_suav": f_suav}, info


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default="proyecto_gto")
    ap.add_argument("--sin-escribir", action="store_true")
    a = ap.parse_args()

    from dotenv import load_dotenv
    from pymongo import MongoClient, UpdateOne
    from validadores import aplicar
    load_dotenv(".env")
    db = MongoClient(os.environ["MONGODB_URI"], serverSelectionTimeoutMS=20000)[a.db]

    df = cargar(db)
    print(f"leídas {len(df):,} manzanas")
    I1, C1, E1, info1 = calcular(df, 1)
    I2, C2, E2, info2 = calcular(df, 2)
    indice = (I1 + I2) / 2
    imin, imax = np.minimum(I1, I2), np.maximum(I1, I2)
    comp = (C1 + C2) / 2
    corrida = f"11_gto_{VERSION}_{datetime.now():%Y%m%d}"

    # ---------- sensibilidad ----------
    base = indice
    alternos = {"frecuencia 0.40, resto 0.20": {"exposicion": .2, "frecuencia": .4, "lejania": .2, "vulnerabilidad": .2},
                "exposición 0.40, resto 0.20": {"exposicion": .4, "frecuencia": .2, "lejania": .2, "vulnerabilidad": .2},
                "sin vulnerabilidad (1/3 cada uno)": {"exposicion": 1 / 3, "frecuencia": 1 / 3, "lejania": 1 / 3, "vulnerabilidad": 0.0}}
    top500 = set(base.nlargest(500).index)
    sens = {}
    for nombre, pw in alternos.items():
        Ia = (calcular(df, 1, pw)[0] + calcular(df, 2, pw)[0]) / 2
        sens[nombre] = {"spearman": float(base.corr(Ia, method="spearman")),
                        "solape_top500": len(top500 & set(Ia.nlargest(500).index)) / 500}
    sens_k = {"spearman_k1_k2": float(I1.corr(I2, method="spearman")),
              "solape_top500_k1_k2": len(set(I1.nlargest(500).index) & set(I2.nlargest(500).index)) / 500}
    solapes = []
    for mun, g in df.groupby("municipio"):
        if len(g) >= 100:
            s1, s2 = set(I1[g.index].nlargest(50).index), set(I2[g.index].nlargest(50).index)
            solapes.append(len(s1 & s2) / 50)
    sens_k["mediana_solape_top50_municipal"] = float(np.median(solapes))

    # ---------- reporte ----------
    n_mid = (E1["n"] + E2["n"]) / 2
    cas_mid = (E1["casos"] + E2["casos"]) / 2
    L = [f"# Índice de riesgo educativo por manzana, versión {VERSION}\n",
         f"Calculado el {datetime.now():%Y-%m-%d %H:%M} · corrida `{corrida}` · {len(df):,} manzanas.\n",
         "## Definición\n",
         "Cada componente es el **percentil** de la manzana entre las 58,549 (0 a 1); el índice es el promedio ponderado con pesos "
         f"{PESOS}. Se calcula con cada dato suprimido valiendo 1 (k = 1) y valiendo 2 (k = 2); `indice` es el promedio de ambos y "
         "`indice_min` e `indice_max` el mínimo y el máximo.\n",
         "| Componente | Cómo se calcula |", "|---|---|",
         "| exposición | niños de 3 a 14 años: `EDU1 + EDU4 + EDU7 + EDU10 + EDU13 + EDU16` (suprimidos = k). Si la manzana no publica ninguna de las seis, exposición 0. |",
         "| frecuencia | casos (`EDU4 + EDU10 + EDU16`) sobre exposición, **suavizada por credibilidad**: Z·tasa + (1 − Z)·tasa municipal, con Z = n / (n + K). |",
         f"| lejanía | distancia a la escuela más cercana de cada nivel en múltiplos del radio (1 km, 1 km, 3 km; tope {TOPE_LEJANIA:g}), ponderada por la exposición de cada nivel. |",
         "| vulnerabilidad | promedio de percentiles de `ECO25_R`, `ECO7_R` (mayor = más vulnerable) y `EDU49_R`, `EDU40_R`, `VIV82_R`, `VIV83_R` (mayor = menos); requiere al menos 3 de las 6. |\n",
         "## Parámetros estimados\n", "| Escenario | K (credibilidad) | Tasa estatal | Manzanas con exposición | Sin datos educativos | Z medio |", "|---|---|---|---|---|---|"]
    for i in (info1, info2):
        L.append(f"| k = {i['k']} | {i['K']:,.1f} | {100 * i['mu_estado']:.2f}% | {i['manzanas_con_exposicion']:,} | "
                 f"{i['sin_datos_educativos']:,} | {i['peso_medio_Z']:.2f} |")
    L += ["\nK se estima por momentos (Bühlmann–Straub con una observación por manzana y varianza de proceso binomial): una manzana "
          "con exposición igual a K da el mismo peso a su tasa y a la municipal. **Supuestos:** que lo suprimido sea 1 o 2 (decisión 18) y "
          "que dentro de un nivel el riesgo de no asistir sea homogéneo entre niños de una manzana.\n",
          "## Distribución del índice\n", "| Estadístico | `indice_min` | `indice` | `indice_max` |", "|---|---|---|---|"]
    for q in (0.1, 0.25, 0.5, 0.75, 0.9, 0.99):
        L.append(f"| p{int(q * 100)} | {imin.quantile(q):.3f} | {indice.quantile(q):.3f} | {imax.quantile(q):.3f} |")
    L += [f"\nManzanas con componente de vulnerabilidad calculado: {int(comp.vulnerabilidad.notna().sum()):,} de {len(df):,}; "
          f"las demás usan los otros tres con pesos renormalizados.\n",
          "## Sensibilidad\n", "| Variación | Spearman con el índice base | Solape del top 500 estatal |", "|---|---|---|",
          f"| k = 1 contra k = 2 | {sens_k['spearman_k1_k2']:.3f} | {sens_k['solape_top500_k1_k2']:.2f} |"]
    for nombre, s in sens.items():
        L.append(f"| Pesos: {nombre} | {s['spearman']:.3f} | {s['solape_top500']:.2f} |")
    L += [f"\nSolape mediano del top 50 de cada municipio (con al menos 100 manzanas) entre k = 1 y k = 2: {sens_k['mediana_solape_top50_municipal']:.2f}.\n",
          "## Las 10 manzanas con mayor índice (identificadores públicos del marco geoestadístico)\n",
          "| Manzana | Municipio | Índice (mín–máx) | Exposición | Frecuencia | Lejanía | Vulnerabilidad | Niños (k medio) |", "|---|---|---|---|---|---|---|---|"]
    for mid in indice.nlargest(10).index:
        c = comp.loc[mid]
        L.append(f"| `{mid}` | {df.at[mid, 'municipio']} | {indice[mid]:.3f} ({imin[mid]:.3f}–{imax[mid]:.3f}) | {c.exposicion:.2f} | "
                 f"{c.frecuencia:.2f} | {c.lejania:.2f} | {c.vulnerabilidad if pd.notna(c.vulnerabilidad) else float('nan'):.2f} | {n_mid[mid]:.0f} |")
    L += ["\n## Interpretación y límites\n",
          "- Es un **índice de prioridad relativa**, no una probabilidad ni una pérdida esperada: ordena manzanas dentro de Guanajuato urbano.",
          "- La asociación entre componentes no implica causalidad; la lejanía es en línea recta, no tiempo de viaje.",
          "- Los pesos iguales son una decisión de transparencia, no un resultado estadístico; la sensibilidad muestra cuánto cambia el orden con otros pesos.",
          "- La exposición incluye datos suprimidos imputados con 1 o 2; el rango entre `indice_min` e `indice_max` recoge esa incertidumbre, no la del censo.",
          "- Las manzanas sin datos educativos publicados (1 o 2 viviendas) quedan con exposición 0 y frecuencia igual a la municipal."]
    texto = "\n".join(L) + "\n"
    (AQUI / "riesgo_v1_reporte.md").write_text(texto, encoding="utf-8")
    (AQUI / "riesgo_v1_parametros.json").write_text(json.dumps(
        {"version": VERSION, "corrida_id": corrida, "pesos": PESOS, "escenarios": [info1, info2],
         "sensibilidad_pesos": sens, "sensibilidad_k": sens_k, "vulnerabilidad": VULNERABILIDAD,
         "tope_lejania": TOPE_LEJANIA}, ensure_ascii=False, indent=2, default=str), encoding="utf-8")

    if not a.sin_escribir:
        aplicar(db)
        ids = list(df.index)
        for i in range(0, len(ids), 1000):
            ops = []
            for mid in ids[i:i + 1000]:
                c = comp.loc[mid]
                comps = {k: round(float(c[k]), 4) for k in ("exposicion", "frecuencia", "lejania", "vulnerabilidad") if pd.notna(c[k])}
                ops.append(UpdateOne({"_id": mid}, {"$set": {"riesgo": {
                    "indice": round(float(indice[mid]), 4), "indice_min": round(float(imin[mid]), 4),
                    "indice_max": round(float(imax[mid]), 4), "version": VERSION, "corrida_id": corrida,
                    "componentes": comps}}}))
            db.manzanas.bulk_write(ops, ordered=False)
        print(f"escritas {db.manzanas.count_documents({'riesgo.version': VERSION}):,} manzanas con riesgo {VERSION}")
    print("\n" + texto)


if __name__ == "__main__":
    main()
