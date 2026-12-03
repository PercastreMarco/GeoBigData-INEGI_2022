#!/usr/bin/env python3
"""Consultas espaciales G1 a G3, con casos de control y contraste contra un cálculo local independiente.

G1  $near sobre escuelas (progresivo: solo espacial, + nivel, + sostenimiento).
G2  $geoNear + $group por sostenimiento (la distancia continúa dentro del pipeline).
G3  $geoWithin ($centerSphere y polígono) sobre manzanas.centroide + $group con tasa agrupada y sensibilidad
    a la supresión; con y sin el índice 2dsphere (hint $natural).
Casos de control: punto sobre una escuela, punto lejano, exclusión por filtro temático, borde del círculo y
vértice del polígono, y regiones inválidas (constructor local y respuesta del servidor).

Uso (desde la raíz del repo, con MONGODB_URI en .env):
    python PROYECTO/geoespacial/04_consultas_espaciales.py

Solo lee. Escribe PROYECTO/geoespacial/consultas_espaciales.md y .json.
"""
import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path

import numpy as np

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from region import R_TIERRA_M, cuadrado, haversine_m, poligono  # noqa: E402

RADIO_G1 = 1500
RADIO_G3 = 1000
MUN_REF = "020"          # León
DIST_REF_M = 500         # el punto de referencia es la manzana de León cuya primaria más cercana está más cerca de 500 m


def punto(lon, lat):
    return {"type": "Point", "coordinates": [lon, lat]}


def estadisticas(explain):
    """Extrae etapas, índices y conteos de un explain (find o aggregate)."""
    etapas, indices, es = [], [], {}

    def rec(x):
        if isinstance(x, dict):
            if "stage" in x:
                etapas.append(x["stage"])
            if "indexName" in x:
                indices.append(x["indexName"])
            if "executionStats" in x and not es:
                es.update(x["executionStats"])
            for v in x.values():
                rec(v)
        elif isinstance(x, list):
            for v in x:
                rec(v)
    rec(explain)
    orden = list(dict.fromkeys(etapas))
    return {"etapas": orden, "indices": sorted(set(indices)), "claves": es.get("totalKeysExamined"),
            "docs": es.get("totalDocsExamined"), "devueltos": es.get("nReturned"),
            "ms": es.get("executionTimeMillis")}


def explain_find(db, col, filtro, hint=None):
    cmd = {"find": col, "filter": filtro}
    if hint:
        cmd["hint"] = hint
    return estadisticas(db.command({"explain": cmd, "verbosity": "executionStats"}))


def explain_agg(db, col, pipeline):
    return estadisticas(db.command({"explain": {"aggregate": col, "pipeline": pipeline, "cursor": {}},
                                    "verbosity": "executionStats"}))


def fila_plan(x):
    return (f"{' › '.join(x['etapas'][:4])} ({', '.join(x['indices']) or 'sin índice'}) | "
            f"{x['claves'] or 0:,} / {x['docs'] or 0:,} | {x['devueltos'] or 0:,}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default="proyecto_gto")
    a = ap.parse_args()

    from dotenv import load_dotenv
    from pymongo import MongoClient
    from pymongo.errors import OperationFailure
    load_dotenv(".env")
    db = MongoClient(os.environ["MONGODB_URI"], serverSelectionTimeoutMS=20000)[a.db]
    out = {"fecha": datetime.now().isoformat(timespec="seconds")}
    L = ["# Consultas espaciales (S3): G1 a G3\n",
         f"{datetime.now():%Y-%m-%d %H:%M} · MongoDB {db.client.server_info()['version']} · base `{a.db}`. "
         "Distancias en metros sobre esfera de 6,378,100 m (la de MongoDB).\n"]

    # ---------- datos locales para el contraste independiente ----------
    esc = list(db.escuelas.find({}, {"nivel": 1, "sostenimiento": 1, "ubicacion": 1, "nombre": 1}))
    esc_xy = np.array([e["ubicacion"]["coordinates"] for e in esc])
    man = list(db.manzanas.find({}, {"centroide": 1}))
    man_ids = [m["_id"] for m in man]
    man_xy = np.array([m["centroide"]["coordinates"] for m in man])

    # ---------- puntos de referencia ----------
    cand = list(db.manzanas.find({"municipio": MUN_REF, "cobertura_escolar.primaria.mas_cercana": {"$exists": True}},
                                 {"centroide": 1, "cobertura_escolar.primaria": 1}))
    ref = min(cand, key=lambda m: (abs(m["cobertura_escolar"]["primaria"]["mas_cercana"]["dist_m"] - DIST_REF_M), m["_id"]))
    P = ref["centroide"]["coordinates"]
    sid = ref["cobertura_escolar"]["primaria"]["mas_cercana"]["escuela_id"]
    S = db.escuelas.find_one({"_id": sid})
    Sxy = S["ubicacion"]["coordinates"]
    lejos = db.manzanas.find_one({}, {"centroide": 1, "cobertura_escolar.primaria": 1},
                                 sort=[("cobertura_escolar.primaria.mas_cercana.dist_m", -1)])
    F = lejos["centroide"]["coordinates"]
    L += ["## Puntos de referencia\n",
          f"- **Punto cercano P:** centroide de la manzana `{ref['_id']}` (León); su primaria más cercana está a "
          f"{ref['cobertura_escolar']['primaria']['mas_cercana']['dist_m']} m.",
          f"- **Escuela de referencia S:** `{sid}` ({S['nombre']}; {S['sostenimiento']}), en {Sxy}.",
          f"- **Punto lejano F:** centroide de la manzana `{lejos['_id']}`, a "
          f"{lejos['cobertura_escolar']['primaria']['mas_cercana']['dist_m']:,} m de la primaria más cercana.\n"]
    out["referencias"] = {"P": ref["_id"], "S": sid, "F": lejos["_id"]}

    def cerca_local(centro, nivel=None, radio=None, sost=None):
        m = np.array([(nivel is None or e["nivel"] == nivel) and (sost is None or e["sostenimiento"] == sost) for e in esc])
        d = haversine_m(centro[0], centro[1], esc_xy[:, 0], esc_xy[:, 1])
        idx = np.where(m & ((d <= radio) if radio else True))[0]
        idx = idx[np.argsort(d[idx], kind="stable")]
        return [esc[i]["_id"] for i in idx], d[idx]

    # ================= G1: $near =================
    def near(centro, extra=None, radio=RADIO_G1):
        f = {"ubicacion": {"$near": {"$geometry": punto(*centro), "$maxDistance": radio}}}
        f.update(extra or {})
        return f

    L += [f"## G1. `$near` sobre `escuelas` (pregunta 2), radio {RADIO_G1:,} m, referencia P\n",
          "Se construye por capas: primero solo la relación espacial, luego el filtro temático.\n",
          "| Capa | Filtro | Plan (índice) | Claves / documentos examinados | Devueltos | Contraste con el cálculo local |",
          "|---|---|---|---|---|---|"]
    capas = [("1. solo espacial", {}), ("2. + nivel", {"nivel": "primaria"}),
             ("3. + sostenimiento", {"nivel": "primaria", "sostenimiento": "publico"})]
    g1 = {}
    for nombre, extra in capas:
        f = near(P, extra)
        try:
            ids = [d["_id"] for d in db.escuelas.find(f, {"_id": 1})]
            st = explain_find(db, "escuelas", f)
        except OperationFailure as e:
            msg = str(e.details.get("errmsg", e)).split("::")[-1].strip()[:80]
            g1[nombre] = {"error": msg}
            L.append(f"| {nombre} | `{{}}` | **error del servidor: {msg}** | - | - | - |")
            continue
        local, _ = cerca_local(P, extra.get("nivel"), RADIO_G1, extra.get("sostenimiento"))
        pos = {e["_id"]: i for i, e in enumerate(esc)}
        sel = [pos[i] for i in ids]
        d_srv = haversine_m(P[0], P[1], esc_xy[sel, 0], esc_xy[sel, 1])
        orden_ok = bool(np.all(np.diff(d_srv) >= -1e-6))
        empates = int(np.sum(np.abs(np.diff(d_srv)) <= 1e-6))
        mismo = set(ids) == set(local)
        g1[nombre] = {"n": len(ids), "plan": st, "mismo_conjunto": mismo, "orden_no_decreciente": orden_ok,
                      "pares_empatados": empates, "mismo_orden_exacto": ids == local}
        L.append(f"| {nombre} | `{json.dumps(extra, ensure_ascii=False) if extra else '{}'}` | {fila_plan(st)} | "
                 f"{'sí' if mismo else '**NO**'}; orden {'no decreciente' if orden_ok else '**NO ordenado**'} "
                 f"({empates} pares con la misma distancia; mismo orden exacto que el local: {'sí' if ids == local else 'no'}) |")
    out["G1"] = g1
    sobre = [d["_id"] for d in db.escuelas.find(near(Sxy, {"nivel": S["nivel"]}, 100), {"_id": 1})]
    lej = len(list(db.escuelas.find(near(F, {"nivel": "primaria"}), {"_id": 1})))  # count_documents no admite $near
    # sin filtro temático no se puede usar $near (el índice exige nivel); se usa $geoWithin, que no requiere índice
    sin_t = {d["_id"] for d in db.escuelas.find(
        {"ubicacion": {"$geoWithin": {"$centerSphere": [P, RADIO_G1 / R_TIERRA_M]}}}, {"_id": 1})}
    con_n = {d["_id"] for d in db.escuelas.find(near(P, {"nivel": "primaria"}), {"_id": 1})}
    con_s = {d["_id"] for d in db.escuelas.find(near(P, {"nivel": "primaria", "sostenimiento": "publico"}), {"_id": 1})}
    L += ["\nLa capa 1 falla porque el índice `esc_nivel_ubic_2dsphere` tiene `nivel` como prefijo: `$near` y `$geoNear` "
          "necesitan que la consulta filtre por `nivel`. Es coherente con la pregunta 2 (\"de cada nivel\"): se consulta por nivel. "
          "No se crea un segundo índice solo sobre `ubicacion` (decisión 27).\n", "**Casos de control G1:**\n",
          f"- Punto sobre la escuela S (100 m): devuelve `{sobre[:3]}`; la primera es S: **{'sí' if sobre and sobre[0] == sid else 'NO'}**.",
          f"- Punto lejano F (1,500 m, primaria): **{lej}** resultados (esperado 0).",
          f"- Exclusión temática: {len(sin_t)} escuelas de cualquier nivel cerca de P; {len(con_n)} con nivel primaria "
          f"(se excluyen {len(sin_t) - len(con_n)} de otros niveles); {len(con_s)} si además es pública "
          f"(se excluyen {len(con_n) - len(con_s)} privadas).\n"]
    out["G1_control"] = {"sobre_escuela_primera_es_S": bool(sobre and sobre[0] == sid), "lejano": lej,
                         "cualquier_nivel": len(sin_t), "primaria": len(con_n), "primaria_publica": len(con_s)}

    # ================= G2: $geoNear + $group =================
    pipe2 = [{"$geoNear": {"near": punto(*P), "distanceField": "dist_m", "maxDistance": RADIO_G1,
                           "spherical": True, "query": {"nivel": "primaria"}}},
             {"$group": {"_id": "$sostenimiento", "n": {"$sum": 1}, "dist_media_m": {"$avg": "$dist_m"},
                         "dist_min_m": {"$min": "$dist_m"}}},
             {"$sort": {"_id": 1}}]
    r2 = list(db.escuelas.aggregate(pipe2))
    _, dloc = cerca_local(P, "primaria", RADIO_G1)
    total2 = sum(x["n"] for x in r2)
    media2 = sum(x["n"] * x["dist_media_m"] for x in r2) / total2 if total2 else float("nan")
    L += [f"## G2. `$geoNear` + `$group` por sostenimiento (pregunta 2), primarias a menos de {RADIO_G1:,} m de P\n",
          "```\n" + json.dumps(pipe2, ensure_ascii=False, default=str) + "\n```\n",
          "| Sostenimiento | Escuelas | Distancia media (m) | Distancia mínima (m) |", "|---|---|---|---|"]
    for x in r2:
        L.append(f"| {x['_id']} | {x['n']} | {x['dist_media_m']:,.0f} | {x['dist_min_m']:,.0f} |")
    st2 = explain_agg(db, "escuelas", pipe2)
    L += [f"\nControl: el total ({total2}) {'coincide' if total2 == len(con_n) else '**NO coincide**'} con G1 capa 2 ({len(con_n)}); "
          f"la distancia media global ({media2:,.1f} m) {'coincide' if len(dloc) and abs(media2 - dloc.mean()) < 0.5 else '**NO coincide**'} "
          f"con el cálculo local ({dloc.mean() if len(dloc) else float('nan'):,.1f} m). Plan: {fila_plan(st2)}.\n",
          "Interpretación: son **conteos y distancias en línea recta** de establecimientos del DENUE, no capacidad ni tiempo de viaje; "
          "dos establecimientos en el mismo domicilio (turnos) cuentan por separado.\n"]
    out["G2"] = {"grupos": r2, "total": total2, "coincide_G1": total2 == len(con_n), "plan": st2}

    # ================= G3: $geoWithin sobre manzanas =================
    circ = {"centroide": {"$geoWithin": {"$centerSphere": [Sxy, RADIO_G3 / R_TIERRA_M]}}}
    ids3 = {d["_id"] for d in db.manzanas.find(circ, {"_id": 1})}
    dloc3 = haversine_m(Sxy[0], Sxy[1], man_xy[:, 0], man_xy[:, 1])
    esp3 = {man_ids[i] for i in np.where(dloc3 <= RADIO_G3)[0]}
    st_ix = explain_find(db, "manzanas", circ)
    st_nat = explain_find(db, "manzanas", circ, hint={"$natural": 1})
    ex = lambda c: {"$ne": [{"$type": c}, "missing"]}
    t7, t10 = ex("$variables.EDU7"), ex("$variables.EDU10")
    ambas = {"$and": [t7, t10]}
    solo7 = {"$and": [t7, {"$not": [t10]}]}
    pipe3 = [{"$match": circ},
             {"$group": {"_id": None, "n_manzanas": {"$sum": 1}, "pob_total": {"$sum": "$variables.POB1"},
                         "n_completas": {"$sum": {"$cond": [ambas, 1, 0]}},
                         "s7_completas": {"$sum": {"$cond": [ambas, "$variables.EDU7", 0]}},
                         "s10_completas": {"$sum": {"$cond": [ambas, "$variables.EDU10", 0]}},
                         "n_edu10_supr": {"$sum": {"$cond": [solo7, 1, 0]}},
                         "s7_edu10_supr": {"$sum": {"$cond": [solo7, "$variables.EDU7", 0]}},
                         "n_edu7_supr": {"$sum": {"$cond": [{"$not": [t7]}, 1, 0]}}}}]
    g = (list(db.manzanas.aggregate(pipe3)) or [{}])[0]
    L += [f"## G3. `$geoWithin` sobre `manzanas.centroide` (preguntas 1, 2 y 5), círculo de {RADIO_G3:,} m alrededor de S\n",
          "Capa 1 (solo selección espacial), sin y con el índice `manz_centroide_2dsphere`:\n",
          "| Variante | Plan (índice) | Claves / documentos examinados | Devueltos |", "|---|---|---|---|",
          f"| Con índice | {fila_plan(st_ix)} |", f"| Sin índice (`hint $natural`) | {fila_plan(st_nat)} |", ""]
    L += [f"Selección: **{len(ids3):,}** manzanas. Cálculo local independiente (haversine sobre los 58,549 centroides): "
          f"**{len(esp3):,}**; incluidas por el servidor y no por el cálculo local: {len(ids3 - esp3)}; al revés: {len(esp3 - ids3)}.\n"]
    out["G3_circulo"] = {"n": len(ids3), "local": len(esp3), "solo_servidor": sorted(ids3 - esp3)[:10],
                         "solo_local": sorted(esp3 - ids3)[:10], "con_indice": st_ix, "sin_indice": st_nat}

    if g:
        n7, n10 = g["s7_completas"], g["s10_completas"]
        tasa = n10 / (n7 + n10) if (n7 + n10) else float("nan")
        L += ["Capa 2 (análisis sobre la selección): población de 6 a 11 años que no asiste (`EDU10` sobre `EDU7 + EDU10`).\n",
              "| Concepto | Valor |", "|---|---|",
              f"| Manzanas en el círculo | {g['n_manzanas']:,} |", f"| Población total (`POB1`) | {g['pob_total']:,.0f} |",
              f"| Manzanas con `EDU7` y `EDU10` publicados | {g['n_completas']:,} |",
              f"| Manzanas con `EDU10` suprimido (y `EDU7` publicado) | {g['n_edu10_supr']:,} |",
              f"| Manzanas con `EDU7` suprimido (no entran) | {g['n_edu7_supr']:,} |",
              f"| Niños de 6 a 11 en manzanas completas | {n7 + n10:,.0f} |",
              f"| De ellos, no asisten (publicados) | {n10:,.0f} |",
              f"| **Tasa agrupada de inasistencia, solo datos publicados** | **{100 * tasa:.2f}%** |"]
        sens = {}
        for k in (1, 2):
            m, s7m = g["n_edu10_supr"], g["s7_edu10_supr"]
            sens[k] = (n10 + k * m) / (n7 + n10 + s7m + k * m) if (n7 + n10 + s7m + k * m) else float("nan")
            L.append(f"| Tasa si cada `EDU10` suprimido valiera {k} | {100 * sens[k]:.2f}% |")
        L += ["", "Interpretación: es una **tasa** (hay denominador: la población del grupo de edad) pero solo sobre las manzanas "
              "con ambos datos publicados; el dato suprimido no es cero, por eso se reporta el rango con 1 y 2. Describe la zona, "
              "no demuestra que la distancia a S cause la inasistencia ni refleja tiempo de viaje.\n"]
        out["G3_tasa"] = {"agrupado": g, "tasa_publicada": tasa, "sensibilidad": sens}

    # ---- borde del círculo ----
    orden = np.argsort(np.abs(dloc3 - 600))
    objetivo = man_ids[int(orden[0])]
    d_obj = float(dloc3[int(orden[0])])
    L.append(f"- Borde: manzana `{objetivo}` a {d_obj:.3f} m de S (haversine local). `$geoWithin` con radio cada vez menor:")
    out["G3_borde"] = {}
    for delta in (0.0, -0.001, -0.01, -0.1, -1.0):
        c = {"centroide": {"$geoWithin": {"$centerSphere": [Sxy, (d_obj + delta) / R_TIERRA_M]}}}
        inc = bool(db.manzanas.count_documents({"_id": objetivo, **c}))
        L.append(f"  - radio {d_obj + delta:.3f} m ({delta:+.3f} m): **{'incluida' if inc else 'excluida'}**")
        out["G3_borde"][f"{delta:+.3f}"] = inc
    L.append("  Lo observado describe a este motor, esta manzana y esta precisión de coma flotante; no se generaliza.")
    L.append("")

    # ---- polígono ----
    L += ["### G3 con región poligonal\n"]
    anillo = cuadrado(Sxy[0], Sxy[1], 2000)
    reg = poligono(anillo)
    pf = {"centroide": {"$geoWithin": {"$geometry": reg}}}
    idp = {d["_id"] for d in db.manzanas.find(pf, {"_id": 1})}
    from shapely.geometry import Point, Polygon
    pl = Polygon(anillo)
    loc_p = {man_ids[i] for i in range(len(man_ids)) if pl.contains(Point(man_xy[i, 0], man_xy[i, 1]))}
    st_p = explain_find(db, "manzanas", pf)
    L += [f"Cuadrado de 2 km de lado centrado en S: **{len(idp):,}** manzanas; comprobación local con shapely (aristas planas): "
          f"{len(loc_p):,}; diferencias {len(idp ^ loc_p)} (las aristas del servidor son geodésicas y las de shapely planas, "
          f"así que una manzana junto al borde puede diferir). Plan: {fila_plan(st_p)}.\n"]
    anillo2 = cuadrado(Sxy[0], Sxy[1], 2000, esquina=True)
    ef = {"ubicacion": {"$geoWithin": {"$geometry": poligono(anillo2)}}}
    v_in = db.escuelas.count_documents({"_id": sid, **ef})
    L.append(f"- Vértice: con S como vértice suroeste del cuadrado, `$geoWithin` sobre `escuelas` la **{'incluye' if v_in else 'excluye'}** "
             "(observado en este caso; no se generaliza).")
    out["G3_poligono"] = {"n": len(idp), "local": len(loc_p), "dif": len(idp ^ loc_p), "plan": st_p, "vertice_incluido": bool(v_in)}

    L += ["\n### Regiones inválidas\n", "| Caso | Constructor local (`region.py`) | Respuesta del servidor al enviarla igualmente |", "|---|---|---|"]
    malos = {
        "type que no corresponde": (("LineString", anillo), {"type": "LineString", "coordinates": anillo}),
        "anidamiento incorrecto (un nivel de más)": (("Polygon", [anillo]), {"type": "Polygon", "coordinates": [[anillo]]}),
        "coordenadas como texto": (("Polygon", [["-101.7", "21.1"], ["-101.6", "21.1"], ["-101.6", "21.2"], ["-101.7", "21.1"]]), None),
        "longitud fuera de intervalo (190)": (("Polygon", [[190, 21.1], [191, 21.1], [191, 21.2], [190, 21.1]]), None),
        "latitud fuera de intervalo (95)": (("Polygon", [[-101.7, 95], [-101.6, 95], [-101.6, 96], [-101.7, 95]]), None),
        "polígono sin cierre": (("Polygon", anillo[:-1]), None),
    }
    out["regiones_invalidas"] = {}
    for nombre, ((tipo, an), geom) in malos.items():
        try:
            poligono(an, tipo)
            loc = "**no rechazado**"
        except ValueError as e:
            loc = f"rechazado: {e}"
        geom = geom or {"type": "Polygon", "coordinates": [an]}
        try:
            n = db.manzanas.count_documents({"centroide": {"$geoWithin": {"$geometry": geom}}})
            srv = f"aceptado, {n} resultados"
        except OperationFailure as e:
            srv = "error: " + str(e.details.get("errmsg", e))[:90].replace("|", "/")
        L.append(f"| {nombre} | {loc.replace('|', '/')} | {srv} |")
        out["regiones_invalidas"][nombre] = {"local": loc, "servidor": srv}
    L.append("\nEl constructor local evita enviar regiones mal formadas; la respuesta del servidor se registra solo como contraste: "
             "el índice no corrige una geometría de entrada incorrecta.")

    (AQUI / "consultas_espaciales.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    (AQUI / "consultas_espaciales.json").write_text(json.dumps(out, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
