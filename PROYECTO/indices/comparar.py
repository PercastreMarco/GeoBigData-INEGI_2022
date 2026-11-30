#!/usr/bin/env python3
"""Compara medicion_antes.json con medicion_despues.json y escribe comparacion_antes_despues.md.

Uso (desde la raíz del repo): python PROYECTO/indices/comparar.py
Comprueba por consulta que el conjunto (y el orden, cuando la consulta lo define) de resultados no cambió.
La interpretación narrativa vive en indices/interpretacion.md, escrita con estas cifras.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from crear_indices import INDICES  # noqa: E402

RAIZ = Path("PROYECTO/indices")
antes = json.loads((RAIZ / "medicion_antes.json").read_text(encoding="utf-8"))
despues = json.loads((RAIZ / "medicion_despues.json").read_text(encoding="utf-8"))
por_id = {c["id"]: c for c in despues["consultas"]}
indice_de = {q: ix for ix in INDICES for q in ix["consultas"]}


def clave_txt(ix):
    return "{" + ", ".join(f"{k}: {v}" for k, v in ix["claves"]) + "}"


def plan(m):
    txt = m["etapa_principal"] + (f" ({m['indice_usado']})" if m["indice_usado"] else "")
    return txt + (" + SORT" if m["sort_independiente"] else "")


def pct(a, d):
    return "n/d" if a == 0 else f"{100 * (d - a) / a:+.0f}%"


L = ["# Comparación antes y después de indexar\n",
     f"Medición antes: {antes['fecha']} · después: {despues['fecha']} · MongoDB {despues['mongodb']} · "
     f"manzanas: {despues['documentos']['manzanas']:,} · escuelas: {despues['documentos']['escuelas']:,}\n",
     "| Consulta | Patrón e índice | Plan antes → después | Claves examinadas | Documentos examinados | Devueltos | Resultados |",
     "|---|---|---|---|---|---|---|"]
todos_iguales = True
for c in antes["consultas"]:
    d = por_id[c["id"]]
    ma, md = c["metricas"], d["metricas"]
    igual = ma["hash_resultados"] == md["hash_resultados"] and ma["resultados"] == md["resultados"]
    todos_iguales &= igual
    ix = indice_de.get(c["id"])
    L.append(f"| {c['id']}: {c['nombre']} | `{ix['nombre']}` {clave_txt(ix)} | {plan(ma)} → {plan(md)} | "
             f"{ma['totalKeysExamined']:,} → {md['totalKeysExamined']:,} | "
             f"{ma['totalDocsExamined']:,} → {md['totalDocsExamined']:,} ({pct(ma['totalDocsExamined'], md['totalDocsExamined'])}) | "
             f"{ma['nReturned']:,} → {md['nReturned']:,} | {'idénticos' if igual else '**DIFIEREN**'} |")
L += ["", "Tiempo mediano de 5 ejecuciones (dato complementario; depende de la caché y de la carga del servidor):\n",
      "| Consulta | Antes (ms) | Después (ms) |", "|---|---|---|"]
for c in antes["consultas"]:
    L.append(f"| {c['id']} | {c['metricas']['tiempo_mediano_ms']} | {por_id[c['id']]['metricas']['tiempo_mediano_ms']} |")
L += ["", "Definición de los índices (getIndexes) después de crearlos:\n"]
for col, lst in despues["indices"].items():
    for i in lst:
        L.append(f"- `{col}.{i['name']}`: `{i['key']}`")
L += ["", f"**Conjunto y orden de resultados:** {'sin cambios en las cinco consultas.' if todos_iguales else 'HAY DIFERENCIAS: revisar antes de interpretar.'}"]
(RAIZ / "comparacion_antes_despues.md").write_text("\n".join(L) + "\n", encoding="utf-8")
print("\n".join(L))
