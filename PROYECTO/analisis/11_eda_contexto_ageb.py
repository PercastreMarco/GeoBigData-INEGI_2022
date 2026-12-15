"""EDA de las variables de contexto por AGEB: marginación urbana (CONAPO 2020) y rezago social (CONEVAL 2020).

Responde, sin modificar MongoDB ni el índice v1:
  1. ¿Qué cobertura tienen y cómo se reparten los grados entre los niños?
  2. ¿Qué indicadores se asocian con la tasa de inasistencia por AGEB (Spearman con corrección de Benjamini–Hochberg)?
  3. ¿Se solapan con las predictoras que ya usa el modelo binomial (escolaridad, actividad económica, bienes)?
  4. Circularidad: el índice completo y P6A14NAE contienen la variable de resultado; ¿qué tanto pesa eso?
  5. Validación externa: ¿coincide nuestra tasa por AGEB con P6A14NAE (6 a 14 años que no asisten) del CONAPO?
  6. ¿El índice de prioridad v1 sube con el grado de marginación?

Las manzanas se agregan por AGEB (clave de 13 caracteres = primeros 13 del _id). Solo se usan AGEB con al menos MIN_NINOS niños.

Uso (raíz del repositorio, .venv activo, MONGODB_URI en .env):
    python PROYECTO/analisis/11_eda_contexto_ageb.py
Salidas: eda_contexto_ageb.md, eda_contexto_ageb.json, eda_contexto_ageb_tabla.csv, eda_contexto_ageb.png
"""
import argparse, json, os, sys
from datetime import datetime
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from comun import modulo_riesgo  # noqa: E402

MIN_NINOS = 30
PREDICTORAS = ["EDU40_R", "EDU43_R", "ECO28_R", "VIV82_R", "VIV83_R"]
# Componentes del IMU sin contenido educativo (nombres de CONAPO; confirmar en el diccionario)
IMU_NO_EDU = ["PSDSS", "OVSDE", "OVSEE", "OVSAE", "OVPT", "OVSREF", "OVSINT", "OVSCEL", "OVHAC"]
IMU_EDU = ["P6A14NAE", "SBASC"]
GRS_EXTRA = ["i_analf", "i_asistesc_015a24", "i_nosan", "i_nolav", "i_notelefono_fijo", "i_nocomputadora"]
GRADOS = ["Muy bajo", "Bajo", "Medio", "Alto", "Muy alto"]


def bh(p):
    p = np.asarray(p, float)
    o = np.argsort(p)
    q = np.empty_like(p)
    n = len(p)
    q[o] = np.minimum.accumulate((p[o] * n / (np.arange(n) + 1))[::-1])[::-1]
    return np.minimum(q, 1)


def rho(x, y):
    d = pd.concat([x, y], axis=1).dropna()
    if len(d) < 10 or d.iloc[:, 0].nunique() < 3 or d.iloc[:, 1].nunique() < 3:
        return np.nan, np.nan, len(d)
    r, p = stats.spearmanr(d.iloc[:, 0], d.iloc[:, 1])
    return float(r), float(p), len(d)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--imu", default="data/raw/imu_2020.csv")
    ap.add_argument("--grs", default="data/raw/grs_ageb_2020.csv")
    ap.add_argument("--db", default=os.environ.get("DB", "proyecto_gto"))
    a = ap.parse_args()
    from dotenv import load_dotenv
    from pymongo import MongoClient
    load_dotenv(".env")
    cli = MongoClient(os.environ["MONGODB_URI"], serverSelectionTimeoutMS=20000)
    db = cli[a.db]
    r = modulo_riesgo()
    df = r.cargar(db)
    m = pd.DataFrame(index=df.index.astype(str))
    for k in (1, 2):
        I, comp, E, _ = r.calcular(df, k)
        m[f"n{k}"] = pd.Series(E["n"]).rename(index=str)
        m[f"casos{k}"] = pd.Series(E["casos"]).rename(index=str)
        m[f"indice{k}"] = pd.Series(I).rename(index=str)
        if k == 1:
            m["vulnerabilidad"] = comp["vulnerabilidad"].rename(index=str)
    proy = {"_id": 1}
    proy.update({f"variables.{v}": 1 for v in PREDICTORAS})
    pred = pd.DataFrame([{"id": d["_id"], **{v: (d.get("variables") or {}).get(v) for v in PREDICTORAS}} for d in db["manzanas"].find({}, proy)]).set_index("id")
    m = m.join(pred)
    m["ageb"] = m.index.str[:13]

    imu = pd.read_csv(a.imu, dtype={"CVE_AGEB": str}); imu = imu[imu.ENT == 11].set_index("CVE_AGEB")
    grs = pd.read_csv(a.grs, dtype={"folio_ageb": str}, low_memory=False); grs = grs[grs.clave_entidad == 11].set_index("folio_ageb")
    for c in grs.columns:
        if c.startswith("i_") and not c.startswith("fn_"):
            grs[c] = pd.to_numeric(grs[c], errors="coerce")

    # --- Agregación por AGEB (la tasa se pondera por niños: suma de casos / suma de niños)
    w = m[m.n1 > 0].copy()
    ag = w.groupby("ageb").agg(manzanas=("n1", "size"), ninos1=("n1", "sum"), casos1=("casos1", "sum"), ninos2=("n2", "sum"), casos2=("casos2", "sum"))
    ag["tasa1"] = ag.casos1 / ag.ninos1
    ag["tasa2"] = ag.casos2 / ag.ninos2
    pesos = w.n1.where(w.n1 > 0)
    for c in ["indice1", "indice2", "vulnerabilidad"] + PREDICTORAS:
        ok = w[c].notna()
        ag[c] = (w[c].where(ok) * pesos.where(ok)).groupby(w.ageb).sum() / pesos.where(ok).groupby(w.ageb).sum()
    ag = ag.join(imu[["GM_2020", "IM_2020", "POB_TOTAL"] + IMU_EDU + IMU_NO_EDU], how="left")
    ag = ag.join(grs[["grs"] + GRS_EXTRA], how="left")
    uso = ag[ag.ninos1 >= MIN_NINOS]
    res = {"min_ninos": MIN_NINOS, "agebs_con_ninos": int(len(ag)), "agebs_analizadas": int(len(uso)),
           "agebs_analizadas_con_imu": int(uso.IM_2020.notna().sum()), "agebs_analizadas_con_grs": int(uso.grs.notna().sum())}

    # 1. Grados entre los niños
    cob = {}
    for nom, col in (("marginacion", "GM_2020"), ("rezago", "grs")):
        t = ag.groupby(col).ninos1.sum()
        cob[nom] = {g: {"agebs": int((ag[col] == g).sum()), "pct_ninos": float(100 * t.get(g, 0) / ag.ninos1.sum())} for g in GRADOS}
        cob[nom]["sin_dato"] = {"agebs": int(ag[col].isna().sum()), "pct_ninos": float(100 * ag.loc[ag[col].isna(), "ninos1"].sum() / ag.ninos1.sum())}
    res["grados"] = cob

    # 2. Asociación con la tasa por AGEB (signo: positivo = más inasistencia con más valor del indicador)
    filas = []
    for fuente, cols in (("IMU (CONAPO)", ["IM_2020"] + IMU_EDU + IMU_NO_EDU), ("GRS (CONEVAL)", GRS_EXTRA)):
        for c in cols:
            x = uso[c]
            r1, p1, n1 = rho(x, uso.tasa1); r2, p2, _ = rho(x, uso.tasa2)
            filas.append({"fuente": fuente, "variable": c, "contenido_educativo": c in ("IM_2020", "P6A14NAE", "SBASC", "i_analf", "i_asistesc_015a24"),
                          "n_agebs": n1, "rho_k1": r1, "p_k1": p1, "rho_k2": r2, "p_k2": p2})
    t = pd.DataFrame(filas)
    t["q_k1"] = bh(t.p_k1.fillna(1)); t["q_k2"] = bh(t.p_k2.fillna(1))
    t.to_csv(AQUI / "eda_contexto_ageb_tabla.csv", index=False)
    res["asociacion"] = t.round(4).to_dict("records")

    # 3. Solapamiento con las predictoras actuales
    sol = {}
    for c in ["IM_2020"] + IMU_NO_EDU:
        sol[c] = {p: rho(uso[c], uso[p])[0] for p in PREDICTORAS}
    res["solapamiento"] = sol

    # 4. Circularidad: ¿qué tanto es solo escolaridad?
    circ = {"rho_IM_vs_tasa": rho(uso.IM_2020, uso.tasa1)[0], "rho_IM_vs_SBASC": rho(uso.IM_2020, uso.SBASC)[0],
            "rho_IM_vs_P6A14NAE": rho(uso.IM_2020, uso.P6A14NAE)[0]}
    nec = uso[IMU_NO_EDU].rank(pct=True).mean(axis=1)
    circ["rho_compuesto_no_educativo_vs_tasa"] = rho(nec, uso.tasa1)[0]
    circ["rho_compuesto_no_educativo_vs_IM"] = rho(nec, uso.IM_2020)[0]
    res["circularidad"] = circ

    # 5. Validación externa de nuestra tasa
    val = {}
    for k in (1, 2):
        rr, pp, nn = rho(uso[f"tasa{k}"], uso.P6A14NAE)
        val[f"k{k}"] = {"rho": rr, "n_agebs": nn}
    val["tasa_media_k1_pct"] = float(100 * uso.casos1.sum() / uso.ninos1.sum())
    val["tasa_media_k2_pct"] = float(100 * uso.casos2.sum() / uso.ninos2.sum())
    val["P6A14NAE_media_ponderada_pct"] = float(np.average(uso.P6A14NAE.dropna(), weights=uso.loc[uso.P6A14NAE.notna(), "ninos1"]))
    res["validacion_tasa"] = val

    # 6. Índice de prioridad v1 por grado
    gi = uso.groupby("GM_2020").indice1.agg(["median", "count"]).reindex(GRADOS)
    grupos = [uso.loc[uso.GM_2020 == g, "indice1"].dropna() for g in GRADOS if (uso.GM_2020 == g).sum() > 1]
    kw = stats.kruskal(*grupos) if len(grupos) > 1 else None
    res["indice_por_grado"] = {"mediana_indice_v1": gi["median"].round(4).to_dict(), "agebs": gi["count"].fillna(0).astype(int).to_dict(),
                               "kruskal_p": float(kw.pvalue) if kw else None,
                               "rho_indice_vs_IM": rho(uso.indice1, uso.IM_2020)[0]}
    res["fecha"] = datetime.now().strftime("%Y-%m-%d %H:%M")
    (AQUI / "eda_contexto_ageb.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=float), encoding="utf-8")

    # --- Informe en Markdown
    f2 = lambda v: "—" if v is None or (isinstance(v, float) and np.isnan(v)) else f"{v:.2f}"
    L = [f"# EDA de contexto por AGEB: marginación (CONAPO) y rezago social (CONEVAL)\n",
         f"Calculado el {res['fecha']}. Unidad: AGEB urbana con al menos {MIN_NINOS} niños de 3 a 14 años ({res['agebs_analizadas']:,} de {res['agebs_con_ninos']:,}; "
         f"{res['agebs_analizadas_con_imu']:,} con IMU y {res['agebs_analizadas_con_grs']:,} con GRS). Tasa = casos / niños de la AGEB (valor suprimido = 1; con 2 en la columna k=2).\n",
         "Asociaciones a escala de AGEB: **no son efectos causales ni valen para un hogar** (falacia ecológica).\n",
         "## 1. Grados entre los niños\n", "| Grado | AGEB (IMU) | % niños (IMU) | AGEB (GRS) | % niños (GRS) |", "|---|---|---|---|---|"]
    for g in GRADOS + ["sin_dato"]:
        a1, a2 = cob["marginacion"][g], cob["rezago"][g]
        L.append(f"| {g.replace('_', ' ')} | {a1['agebs']:,} | {a1['pct_ninos']:.1f}% | {a2['agebs']:,} | {a2['pct_ninos']:.1f}% |")
    L += ["", "## 2. Asociación con la tasa de inasistencia por AGEB (Spearman, q de Benjamini–Hochberg)\n",
          "Marginación: un `IM_2020` **mayor** significa **menor** marginación; por eso su correlación con la inasistencia es negativa. ★ = contiene contenido educativo (no usar como predictora).\n",
          "| Fuente | Variable | ρ (k=1) | q (k=1) | ρ (k=2) | q (k=2) | n |", "|---|---|---|---|---|---|---|"]
    for _, x in t.sort_values("rho_k1", key=lambda s: -s.abs()).iterrows():
        L.append(f"| {x.fuente} | {x.variable}{' ★' if x.contenido_educativo else ''} | {f2(x.rho_k1)} | {x.q_k1:.3g} | {f2(x.rho_k2)} | {x.q_k2:.3g} | {int(x.n_agebs):,} |")
    L += ["", "## 3. Solapamiento con las predictoras actuales (ρ de Spearman entre AGEB)\n",
          "| Indicador | " + " | ".join(PREDICTORAS) + " |", "|---|" + "---|" * len(PREDICTORAS)]
    for c, v in sol.items():
        L.append(f"| {c} | " + " | ".join(f2(v[p]) for p in PREDICTORAS) + " |")
    L += ["", "Un |ρ| mayor que 0.8 con una predictora ya presente sugiere que la variable nueva repite información; confirmar con VIF antes de agregarla al modelo.\n",
          "## 4. Circularidad\n",
          f"- `IM_2020` vs tasa: ρ = {f2(circ['rho_IM_vs_tasa'])}; `IM_2020` vs `SBASC` (sin educación básica): {f2(circ['rho_IM_vs_SBASC'])}; vs `P6A14NAE`: {f2(circ['rho_IM_vs_P6A14NAE'])}.",
          f"- Compuesto de los componentes **no educativos** (promedio de percentiles) vs tasa: ρ = {f2(circ['rho_compuesto_no_educativo_vs_tasa'])}; vs `IM_2020`: {f2(circ['rho_compuesto_no_educativo_vs_IM'])}.",
          "- Lectura: si el índice completo se asocia mucho más con la tasa que el compuesto no educativo, la diferencia viene del contenido educativo del índice.\n",
          "## 5. Validación externa de nuestra tasa\n",
          f"- Spearman entre nuestra tasa por AGEB y `P6A14NAE` (6 a 14 años que no asisten, CONAPO): ρ = {f2(val['k1']['rho'])} (k=1) y {f2(val['k2']['rho'])} (k=2), n = {val['k1']['n_agebs']:,}.",
          f"- Niveles: nuestra tasa media {val['tasa_media_k1_pct']:.1f}% (k=1) y {val['tasa_media_k2_pct']:.1f}% (k=2), de 3 a 14 años; `P6A14NAE` ponderado {val['P6A14NAE_media_ponderada_pct']:.1f}%, de 6 a 14 años. No son directamente comparables en nivel.\n",
          "## 6. Índice de prioridad v1 por grado de marginación\n", "| Grado | AGEB | Mediana del índice v1 |", "|---|---|---|"]
    for g in GRADOS:
        L.append(f"| {g} | {res['indice_por_grado']['agebs'].get(g, 0):,} | {f2(res['indice_por_grado']['mediana_indice_v1'].get(g))} |")
    L += [f"\nρ (índice v1, IM_2020) = {f2(res['indice_por_grado']['rho_indice_vs_IM'])}; Kruskal–Wallis entre grados: p = {res['indice_por_grado']['kruskal_p']}.\n",
          "## Decisiones que salen de este EDA\n",
          "- Predictoras candidatas: los componentes **sin ★** con q < 0.05 y |ρ| < 0.8 respecto de las predictoras actuales.",
          "- `IM_2020`, `GM_2020`, `grs`, `P6A14NAE` y `SBASC`: solo validación o descripción de perfiles, nunca predictoras.",
          "- Si se agregan al modelo binomial, agrupar los errores estándar por AGEB (además de municipio) y reportar la cobertura de la unión."]
    (AQUI / "eda_contexto_ageb.md").write_text("\n".join(L) + "\n", encoding="utf-8")

    # --- Figura
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 2, figsize=(9, 3.6))
    top = t.dropna(subset=["rho_k1"]).assign(a=lambda d: d.rho_k1.abs()).sort_values("a").tail(14)
    ax[0].barh(top.variable, top.rho_k1, color=["#f47230" if e else "#257de0" for e in top.contenido_educativo])
    ax[0].axvline(0, color="#3b4048", lw=.8); ax[0].set_xlabel("ρ de Spearman con la tasa (k=1)")
    ax[0].set_title("Asociación por AGEB (naranja: contenido educativo)", fontsize=9, loc="left")
    d = uso[["tasa1", "P6A14NAE"]].dropna()
    ax[1].hexbin(100 * d.tasa1, d.P6A14NAE, gridsize=30, cmap="Blues", mincnt=1)
    ax[1].set_xlabel("Nuestra tasa por AGEB, 3 a 14 años (%)"); ax[1].set_ylabel("P6A14NAE, CONAPO (%)")
    ax[1].set_title("Validación externa de la tasa", fontsize=9, loc="left")
    for x in ax: x.spines[["top", "right"]].set_visible(False)
    fig.tight_layout(); fig.savefig(AQUI / "eda_contexto_ageb.png", dpi=180)
    print("\n".join(L))


if __name__ == "__main__":
    main()
