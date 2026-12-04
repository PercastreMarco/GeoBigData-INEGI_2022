#!/usr/bin/env python3
"""Análisis 3: inasistencia escolar según la distancia a la escuela más cercana del nivel.

Por nivel (preescolar, primaria, secundaria) se agrupan las manzanas en bandas de distancia medida en múltiplos del
radio de cobertura del nivel (≤0.5, 0.5–1, 1–2, >2 radios). En cada banda: tasa agrupada = casos / exposición con
IC 95% de Wilson (supone niños independientes) y IC por bootstrap de manzanas (respeta la agrupación por manzana,
más honesto). Además: Spearman tasa–distancia entre manzanas, Kruskal–Wallis entre bandas (ε²) y la misma tasa por
banda dentro de terciles de vulnerabilidad económica (para ver si la distancia solo refleja la periferia pobre).
Se reporta k = 1 y k = 2 (dato suprimido).

Uso (raíz del repo):  python PROYECTO/analisis/05_distancia_escuela.py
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
from comun import cargar_escenarios, modulo_riesgo  # noqa: E402

BANDAS = [(0, .5, "≤ 0.5 radio"), (.5, 1, "0.5–1"), (1, 2, "1–2"), (2, np.inf, "> 2")]
MIN_N_MANZANA = 5   # exposición mínima del nivel para usar la tasa de la manzana en Spearman/KW
B, SEMILLA = 300, 2022


def wilson(c, n, z=1.96):
    if n <= 0:
        return (np.nan, np.nan)
    p = c / n
    den = 1 + z * z / n
    cen = (p + z * z / (2 * n)) / den
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (cen - h, cen + h)


def banda(d_rel):
    out = pd.Series(pd.NA, index=d_rel.index, dtype="object")
    for lo, hi, nom in BANDAS:
        m = (d_rel > lo) & (d_rel <= hi) if lo > 0 else (d_rel <= hi)
        out[m] = nom
    return out


def boot_ic(c, n, rng):
    c, n = c.to_numpy(), n.to_numpy()
    if len(c) < 2:
        return (np.nan, np.nan)
    t = [c[i].sum() / max(n[i].sum(), 1) for i in (rng.integers(0, len(c), len(c)) for _ in range(B))]
    return float(np.percentile(t, 2.5)), float(np.percentile(t, 97.5))


def main():
    r = modulo_riesgo()
    df, esc = cargar_escenarios()
    rng = np.random.default_rng(SEMILLA)
    res, filas_md = {}, []
    for k, e in esc.items():
        n_tot, _, n_nivel, hay = r.exposicion_y_casos(df, k)
        tercil = pd.qcut(e["comp"]["vulnerabilidad"], 3, labels=["baja", "media", "alta"])
        res[k] = {}
        for nivel, a, b, radio in r.NIVELES:
            n = n_nivel[nivel]
            c = df[b].fillna(k) * hay
            rel = df["d_" + nivel] / radio
            d = pd.DataFrame({"n": n, "c": c, "rel": rel, "ter": tercil, "banda": banda(rel)})
            sin_escuela = int(d.rel.isna().sum())
            d = d[(d.n > 0) & d.rel.notna()]
            tasa = d.c / d.n
            u = d[d.n >= MIN_N_MANZANA]
            rho, p_rho = stats.spearmanr(u.rel, u.c / u.n)
            grupos = [(u.c / u.n)[u.banda == nom].to_numpy() for _, _, nom in BANDAS if (u.banda == nom).sum() > 0]
            H, p_kw = stats.kruskal(*grupos)
            eps2 = max((H - len(grupos) + 1) / (len(u) - len(grupos)), 0.0)
            tabla, estrato = [], []
            for _, _, nom in BANDAS:
                g = d[d.banda == nom]
                if g.n.sum() == 0:
                    continue
                lo, hi = wilson(g.c.sum(), g.n.sum())
                bl, bh = boot_ic(g.c, g.n, rng)
                tabla.append({"banda": nom, "manzanas": int(len(g)), "exposicion": float(g.n.sum()), "casos": float(g.c.sum()),
                              "tasa": float(g.c.sum() / g.n.sum()), "wilson": [float(lo), float(hi)], "bootstrap": [bl, bh]})
                for t in ("baja", "media", "alta"):
                    h = g[g.ter == t]
                    estrato.append({"banda": nom, "vulnerabilidad": t, "exposicion": float(h.n.sum()),
                                    "tasa": float(h.c.sum() / h.n.sum()) if h.n.sum() > 0 else None})
            res[k][nivel] = {"sin_distancia": sin_escuela, "manzanas_usadas": int(len(d)), "manzanas_spearman": int(len(u)),
                             "spearman_rho": float(rho), "spearman_p": float(p_rho),
                             "kw_H": float(H), "kw_p": float(p_kw), "kw_epsilon2": float(eps2),
                             "bandas": tabla, "estratos": estrato}

    L = ["# Análisis 3: inasistencia según la distancia a la escuela más cercana\n",
         f"Calculado el {datetime.now():%Y-%m-%d %H:%M} · bootstrap de {B} remuestras de manzanas (semilla {SEMILLA}).\n",
         "## Método\n",
         "Distancia en línea recta a la escuela más cercana **del mismo nivel**, expresada en múltiplos del radio de cobertura "
         "(1 km preescolar y primaria, 3 km secundaria). Tasa de cada banda = casos / exposición del nivel. "
         "**IC de Wilson** supone niños independientes, por lo que queda estrecho; el **IC bootstrap por manzana** respeta que los niños "
         f"de una misma manzana se parecen y es el que se debe citar. Spearman y Kruskal–Wallis usan manzanas con al menos {MIN_N_MANZANA} niños del nivel.\n"]
    for k in (1, 2):
        L.append(f"## Resultados con dato suprimido = {k}\n")
        L += ["| Nivel | Manzanas | Spearman ρ (tasa–distancia) | Kruskal–Wallis ε² entre bandas | Sin distancia calculable |", "|---|---|---|---|---|"]
        for nivel, v in res[k].items():
            L.append(f"| {nivel} | {v['manzanas_usadas']:,} | {v['spearman_rho']:+.3f} (p = {v['spearman_p']:.1e}) | {v['kw_epsilon2']:.3f} | {v['sin_distancia']:,} |")
        for nivel, v in res[k].items():
            L += [f"\n**{nivel.capitalize()}, k = {k}**\n", "| Banda (radios) | Manzanas | Exposición | Tasa | IC95 Wilson | IC95 bootstrap |", "|---|---|---|---|---|---|"]
            for t in v["bandas"]:
                L.append(f"| {t['banda']} | {t['manzanas']:,} | {t['exposicion']:,.0f} | {100*t['tasa']:.2f}% | "
                         f"{100*t['wilson'][0]:.2f}–{100*t['wilson'][1]:.2f}% | {100*t['bootstrap'][0]:.2f}–{100*t['bootstrap'][1]:.2f}% |")
            L += ["", "Tasa por banda dentro de terciles de vulnerabilidad económica (baja / media / alta):\n", "| Banda | Baja | Media | Alta |", "|---|---|---|---|"]
            for nom in [x[2] for x in BANDAS]:
                f = {s["vulnerabilidad"]: s["tasa"] for s in v["estratos"] if s["banda"] == nom}
                if f:
                    cel = lambda x: "–" if x is None else f"{100*x:.2f}%"
                    L.append(f"| {nom} | {cel(f.get('baja'))} | {cel(f.get('media'))} | {cel(f.get('alta'))} |")
        L.append("")
    L += ["## Cómo leerlo\n",
          "- Una banda con tasa mayor y un IC bootstrap que no se traslapa con el de la banda cercana es evidencia de asociación con la lejanía; un Spearman cercano a 0 con p chico solo indica que, con decenas de miles de manzanas, cualquier asociación es detectable: se interpreta ρ y ε², no p.",
          "- **La distancia no se asigna al azar**: las manzanas lejanas suelen ser periferia con más vulnerabilidad. La tabla por terciles sirve para ver si la diferencia entre bandas se mantiene a igual vulnerabilidad; si desaparece, la lejanía era un indicador de pobreza.",
          "- Es distancia en línea recta, no tiempo de viaje, y no distingue escuela pública de privada ni la capacidad de la escuela.",
          "- Es descriptivo y transversal (censo 2020, DENUE 2022): no se afirma que acercar una escuela reduzca la inasistencia."]
    (AQUI / "distancia_escuela.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    (AQUI / "distancia_escuela.json").write_text(json.dumps({"resultados": res, "B": B, "semilla": SEMILLA, "min_n_manzana": MIN_N_MANZANA},
                                                            ensure_ascii=False, indent=2, default=float), encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
