#!/usr/bin/env python3
"""Corrida integrada del proyecto: ejecuta, en orden, todos los pasos del README desde la carga hasta el dashboard.

Cada paso corre como proceso aparte; la salida completa va a ejecucion/logs/ (no se versiona). Después de los pasos que
cambian la base se comprueba el estado con consultas a MongoDB (conteos, índices, campos derivados), porque varios scripts
terminan con código 0 aunque el resultado no sea el esperado. Al final escribe `ejecucion/ejecucion_integrada.md` y `.json`
con estado y tiempo de cada paso, el entorno, las comprobaciones y la reproducibilidad: compara cifras clave de los análisis
(semillas fijas) con las de la corrida anterior.

El paso de carga usa `--reiniciar`: VACÍA las colecciones de `proyecto_gto` (y con ellas cobertura, riesgo y nombre_busqueda,
que los pasos siguientes vuelven a calcular). Pide confirmación escrita salvo que se use `--si`.

Uso (raíz del repo, con .venv activo y MONGODB_URI en .env):
    python PROYECTO/ejecutar_todo.py --listar                 # muestra el plan sin ejecutar nada
    python PROYECTO/ejecutar_todo.py                          # corrida completa (sin descarga de datos)
    python PROYECTO/ejecutar_todo.py --con-descarga           # incluye la descarga de SCINCE y DENUE
    python PROYECTO/ejecutar_todo.py --con-contexto           # agrega, al final, los pasos 10 a 12 (marginación y rezago por AGEB; requieren data/raw/imu_2020.csv y grs_ageb_2020.csv)
    python PROYECTO/ejecutar_todo.py --desde riesgo --hasta a5_clusters   # solo un tramo (no vacía nada si no incluye la carga)
    python PROYECTO/ejecutar_todo.py --sin-roles --si         # sin los usuarios de Atlas; sin confirmación
"""
import argparse
import json
import os
import platform
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
EJEC = AQUI / "ejecucion"
LOGS = EJEC / "logs"
DB = "proyecto_gto"
ESPERADO = {"manzanas": 58549, "escuelas": 6119, "municipios": 46}
P = "PROYECTO/"

# (clave, descripción, comando relativo a la raíz, comprobación posterior o None, destructivo)
PASOS = [
    ("descarga", "Descarga SCINCE y DENUE (solo con --con-descarga)", ["scripts/01_descargar_datos.py", "--config", P + "config.yaml", "--conservar-zip"], None, False),
    ("validacion", "Validadores: 33 válidos y 42 inválidos", [P + "esquema/probar_validacion.py"], None, False),
    ("carga", "Carga a proyecto_gto (VACÍA las colecciones)", [P + "scripts/01_cargar_datos.py", "--reiniciar"], "carga", True),
    ("idx_borrar", "Quita índices de S2 (línea base)", [P + "indices/crear_indices.py", "--borrar"], None, False),
    ("geo_borrar", "Quita índice 2dsphere (línea base)", [P + "geoespacial/01_crear_indice_geo.py", "--borrar"], None, False),
    ("prio_borrar", "Quita el índice de prioritarias (línea base)", [P + "analisis/02_prioritarias.py", "--borrar"], None, False),
    ("busq_borrar", "Quita los índices de texto (línea base)", [P + "busqueda/01_busqueda_texto.py", "--borrar"], None, False),
    ("consultas_antes", "Mide consultas antes de indexar", [P + "consultas/ejecutar_consultas.py", "--etapa", "antes"], None, False),
    ("idx_crear", "Crea índices de S2", [P + "indices/crear_indices.py"], None, False),
    ("consultas_despues", "Mide consultas después de indexar", [P + "consultas/ejecutar_consultas.py", "--etapa", "despues"], None, False),
    ("idx_comparar", "Compara antes y después", [P + "indices/comparar.py"], None, False),
    ("geo_estado", "Estado previo de S3", [P + "geoespacial/00_verificar_estado.py"], None, False),
    ("geo_indice", "Crea el índice 2dsphere", [P + "geoespacial/01_crear_indice_geo.py"], "indice_geo", False),
    ("geo_cobertura", "Calcula la cobertura escolar", [P + "geoespacial/02_calcular_cobertura.py"], "cobertura", False),
    ("geo_verificar", "Verifica la cobertura con $geoNear", [P + "geoespacial/03_verificar_con_mongo.py"], None, False),
    ("geo_consultas", "Consultas espaciales", [P + "geoespacial/04_consultas_espaciales.py"], None, False),
    ("riesgo", "Índice de riesgo v1 (escribe `riesgo`)", [P + "analisis/01_indice_riesgo.py"], "riesgo", False),
    ("prioritarias", "Consulta D: prioritarias por municipio", [P + "analisis/02_prioritarias.py"], "indice_prioritarias", False),
    ("a1_concentracion", "Análisis 1: concentración (Gini)", [P + "analisis/03_concentracion.py"], "archivos:concentracion.json", False),
    ("a2_municipios", "Análisis 2: entre y dentro de municipios", [P + "analisis/04_entre_municipios.py"], "archivos:entre_municipios.json", False),
    ("a3_distancia", "Análisis 3: distancia a la escuela", [P + "analisis/05_distancia_escuela.py"], "archivos:distancia_escuela.json", False),
    ("eda", "EDA de predictoras", [P + "analisis/06_eda_variables.py"], "archivos:eda_predictoras.json", False),
    ("a4_glm", "Análisis 4: GLM binomial", [P + "analisis/07_glm_binomial.py"], "archivos:glm_binomial.json", False),
    ("v2", "Sensibilidad: índice v1 contra v2", [P + "analisis/08_comparar_v2.py"], "archivos:comparacion_v1_v2.json", False),
    ("a5_clusters", "Análisis 5: perfiles KMeans", [P + "analisis/09_clusters_kmeans.py"], "archivos:clusters_kmeans.json", False),
    ("busqueda", "Búsqueda de texto", [P + "busqueda/01_busqueda_texto.py"], "busqueda", False),
    ("credenciales", "Revisión de credenciales", [P + "seguridad/03_revisar_credenciales.py"], None, False),
    ("vistas", "Vistas de seguridad", [P + "seguridad/01_crear_vistas.py"], None, False),
    ("roles", "Verificación de roles en Atlas", [P + "seguridad/02_verificar_roles.py"], None, False),
    ("dashboard", "Genera el dashboard", [P + "dashboard/generar_dashboard.py"], "dashboard", False),
    # Opcionales (solo con --con-contexto); van al final para no cambiar la numeración de los pasos anteriores
    ("ctx_union", "Contexto: une manzanas con marginación y rezago por AGEB", [P + "analisis/10_verificar_union_imu.py"], "archivos:union_imu.md", False),
    ("ctx_eda", "Contexto: EDA por AGEB y validación de la tasa", [P + "analisis/11_eda_contexto_ageb.py"], "archivos:eda_contexto_ageb.json", False),
    ("ctx_glm", "Contexto: sensibilidad del GLM binomial", [P + "analisis/12_glm_sensibilidad_contexto.py"], "archivos:glm_sensibilidad_contexto.json", False),
]

METRICAS = [  # (nombre, archivo, ruta dentro del JSON)
    ("gini_indice_k1", "concentracion.json", ["resultados", "1", "indice de riesgo", "gini"]),
    ("gini_indice_k2", "concentracion.json", ["resultados", "2", "indice de riesgo", "gini"]),
    ("epsilon2_tasa_k1", "entre_municipios.json", ["resultados", "1", "tasa", "epsilon2"]),
    ("spearman_primaria_k1", "distancia_escuela.json", ["resultados", "1", "primaria", "spearman_rho"]),
    ("glm_N_primaria_k1", "glm_binomial.json", ["modelos", "k1_primaria", "N"]),
    ("clusters_k_final", "clusters_kmeans.json", ["k_final"]),
    ("clusters_grupo1_manzanas", "clusters_kmeans.json", ["perfiles", 0, "manzanas"]),
    ("credibilidad_K_k1", "riesgo_v1_parametros.json", ["escenarios", 0, "K"]),
]


def mongo():
    from dotenv import load_dotenv
    from pymongo import MongoClient
    load_dotenv(RAIZ / ".env")
    return MongoClient(os.environ["MONGODB_URI"], serverSelectionTimeoutMS=20000)[DB]


def comprobar(clave):
    """Devuelve lista de (nombre, ok, detalle). Las comprobaciones 'duras' son las de conteo exacto."""
    r = []
    if clave is None:
        return r
    if clave.startswith("archivos:"):
        for nombre in clave.split(":", 1)[1].split(","):
            p = AQUI / "analisis" / nombre
            r.append((f"existe {nombre}", p.exists() and p.stat().st_size > 0, f"{p.stat().st_size:,} bytes" if p.exists() else "falta"))
        return r
    if clave == "dashboard":
        p = AQUI / "dashboard" / "dashboard.html"
        return [("dashboard.html generado", p.exists() and p.stat().st_size > 100_000, f"{p.stat().st_size / 1e6:.2f} MB" if p.exists() else "falta")]
    db = mongo()
    idx = lambda col: {i["name"] for i in db[col].list_indexes()}
    if clave == "carga":
        for col, esp in (("manzanas", ESPERADO["manzanas"]), ("escuelas", ESPERADO["escuelas"]), ("municipios", ESPERADO["municipios"])):
            n = db[col].count_documents({})
            r.append((f"{col} = {esp:,}", n == esp, f"{n:,}"))
        n = db.escuelas.count_documents({"nombre_busqueda": {"$exists": True}})
        r.append(("escuelas con nombre_busqueda", n == ESPERADO["escuelas"], f"{n:,}"))
    elif clave == "indice_geo":
        r.append(("índice manz_centroide_2dsphere", "manz_centroide_2dsphere" in idx("manzanas"), ""))
    elif clave == "cobertura":
        n = db.manzanas.count_documents({"cobertura_escolar": {"$exists": True}})
        r.append(("manzanas con cobertura_escolar", n == ESPERADO["manzanas"], f"{n:,} de {ESPERADO['manzanas']:,}"))
    elif clave == "riesgo":
        n = db.manzanas.count_documents({"riesgo.version": "v1"})
        r.append(("manzanas con riesgo v1", n == ESPERADO["manzanas"], f"{n:,}"))
    elif clave == "indice_prioritarias":
        r.append(("índice manz_mun_riesgo_desc_id", "manz_mun_riesgo_desc_id" in idx("manzanas"), ""))
    elif clave == "busqueda":
        r.append(("índice esc_nombre_busq_texto", "esc_nombre_busq_texto" in idx("escuelas"), ""))
    return r


def valor(d, ruta):
    for k in ruta:
        d = d[k]
    return d


def leer_metricas():
    out = {}
    for nombre, archivo, ruta in METRICAS:
        p = AQUI / "analisis" / archivo
        try:
            out[nombre] = valor(json.loads(p.read_text(encoding="utf-8")), ruta)
        except Exception:
            out[nombre] = None
    return out


def iguales(a, b):
    if a is None or b is None:
        return None
    return abs(a - b) <= 1e-9 * max(1.0, abs(a), abs(b))


def entorno():
    e = {"python": platform.python_version(), "so": platform.platform(), "fecha": datetime.now().isoformat(timespec="seconds")}
    for m in ("numpy", "pandas", "scipy", "statsmodels", "sklearn", "plotly", "folium", "shapely", "pymongo"):
        try:
            e[m] = __import__(m).__version__
        except Exception:
            e[m] = "no instalado"
    try:
        e["mongodb"] = mongo().client.server_info()["version"]
    except Exception as ex:
        e["mongodb"] = f"sin conexión ({type(ex).__name__})"
    return e


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--listar", action="store_true")
    ap.add_argument("--con-descarga", action="store_true")
    ap.add_argument("--con-contexto", action="store_true", help="agrega los pasos opcionales de marginación y rezago por AGEB")
    ap.add_argument("--desde", default="1", help="número o clave del paso (p. ej. 15 o riesgo)")
    ap.add_argument("--hasta", default=str(len(PASOS)), help="número o clave del paso")
    ap.add_argument("--sin-roles", action="store_true")
    ap.add_argument("--si", action="store_true", help="no pedir confirmación antes de vaciar las colecciones")
    ap.add_argument("--seguir", action="store_true", help="no detenerse en el primer paso que falle")
    a = ap.parse_args()
    claves = [p[0] for p in PASOS]

    def numero(x):
        if x in claves:
            return claves.index(x) + 1
        if x.isdigit() and 1 <= int(x) <= len(PASOS):
            return int(x)
        sys.exit(f"paso desconocido: {x} (usa un número de 1 a {len(PASOS)} o una clave: {', '.join(claves)})")
    a.desde, a.hasta = numero(a.desde), numero(a.hasta)

    plan = []
    for n, (clave, desc, cmd, chk, destr) in enumerate(PASOS, 1):
        if not (a.desde <= n <= a.hasta):
            continue
        if clave == "descarga" and not a.con_descarga:
            continue
        if clave == "roles" and a.sin_roles:
            continue
        if clave.startswith("ctx_"):
            faltan = [x for x in ("imu_2020.csv", "grs_ageb_2020.csv") if not (RAIZ / "data" / "raw" / x).exists()]
            if not a.con_contexto or faltan:
                if a.con_contexto and n == claves.index("ctx_union") + 1:
                    print(f"AVISO: se omiten los pasos de contexto; faltan en data/raw/: {', '.join(faltan)}")
                continue
        plan.append((n, clave, desc, cmd, chk, destr))
    if a.listar:
        for n, clave, desc, cmd, chk, destr in plan:
            print(f"{n:>2}. {desc}{'  [DESTRUCTIVO]' if destr else ''}\n      python {' '.join(cmd)}")
        return
    if not plan:
        sys.exit("el plan está vacío")
    os.chdir(RAIZ)
    if not (RAIZ / ".env").exists():
        sys.exit("falta .env en la raíz del repositorio")
    if any(p[5] for p in plan) and not a.si:
        print("El paso de carga VACÍA las colecciones de la base 'proyecto_gto' y las vuelve a crear.")
        if input("Escribe REINICIAR para continuar: ").strip() != "REINICIAR":
            sys.exit("cancelado")
    LOGS.mkdir(parents=True, exist_ok=True)
    previas = leer_metricas()
    resultados, fallo = [], False
    t_ini = time.time()
    print(f"Corrida integrada: {len(plan)} pasos · {datetime.now():%Y-%m-%d %H:%M}")
    for n, clave, desc, cmd, chk, destr in plan:
        log = LOGS / f"{n:02d}_{clave}.log"
        t0 = time.time()
        with open(log, "w", encoding="utf-8") as f:
            proc = subprocess.run([sys.executable, *cmd], stdout=f, stderr=subprocess.STDOUT, text=True)
        dur = time.time() - t0
        cheques = []
        if proc.returncode == 0:
            try:
                cheques = comprobar(chk)
            except Exception as ex:
                cheques = [("comprobación", False, f"{type(ex).__name__}: {ex}")]
        ok = proc.returncode == 0 and all(c[1] for c in cheques)
        resultados.append({"n": n, "clave": clave, "descripcion": desc, "comando": "python " + " ".join(cmd), "ok": ok,
                           "codigo": proc.returncode, "segundos": round(dur, 1), "log": str(log.relative_to(AQUI)),
                           "comprobaciones": [{"nombre": c[0], "ok": c[1], "detalle": c[2]} for c in cheques]})
        mal = [c for c in cheques if not c[1]]
        print(f"[{n:02d}/{len(PASOS)}] {'OK ' if ok else 'FALLA'} {dur:7.1f} s  {desc}" + (f"  -> {'; '.join(f'{c[0]}: {c[2]}' for c in mal)}" if mal else ""))
        if not ok:
            fallo = True
            print("      últimas líneas del log:")
            print("      " + "\n      ".join(log.read_text(encoding="utf-8").strip().splitlines()[-8:]))
            if not a.seguir:
                break
    nuevas = leer_metricas()
    repro = {k: {"antes": previas[k], "ahora": nuevas[k], "igual": iguales(previas[k], nuevas[k])} for k in nuevas}
    total = time.time() - t_ini
    env = entorno()
    informe(resultados, repro, env, total, fallo, a)
    print(f"\nTiempo total {total / 60:.1f} min · informe: {EJEC / 'ejecucion_integrada.md'}")
    sys.exit(1 if fallo else 0)


def informe(resultados, repro, env, total, fallo, a):
    L = ["# Corrida integrada\n",
         f"{env['fecha']} · {'**CON FALLAS**' if fallo else '**todos los pasos terminaron bien**'} · {len(resultados)} pasos · {total / 60:.1f} min · "
         f"comando: `python PROYECTO/ejecutar_todo.py{' --con-descarga' if a.con_descarga else ''}{' --desde ' + str(a.desde) if a.desde != 1 else ''}"
         f"{' --hasta ' + str(a.hasta) if a.hasta != len(PASOS) else ''}{' --sin-roles' if a.sin_roles else ''}`.\n",
         "## Entorno\n", "| Componente | Versión |", "|---|---|"]
    L += [f"| {k} | {v} |" for k, v in env.items() if k != "fecha"]
    L += ["", "## Pasos\n", "| # | Paso | Estado | Segundos | Comprobaciones |", "|---|---|---|---|---|"]
    for r in resultados:
        cs = "; ".join(f"{'✓' if c['ok'] else '✗'} {c['nombre']}" + (f" ({c['detalle']})" if c["detalle"] else "") for c in r["comprobaciones"]) or "—"
        L.append(f"| {r['n']} | {r['descripcion']} | {'OK' if r['ok'] else 'FALLA (código ' + str(r['codigo']) + ')'} | {r['segundos']} | {cs} |")
    L += ["", "## Reproducibilidad de los análisis\n",
          "Cifras clave leídas de los resultados **antes** y **después** de esta corrida (semillas fijas: deberían coincidir; si cambian, "
          "el cambio viene de los datos o del código, no del azar).\n",
          "| Cifra | Antes | Ahora | Coincide |", "|---|---|---|---|"]
    for k, v in repro.items():
        f = lambda x: "—" if x is None else (f"{x:.6g}" if isinstance(x, float) else str(x))
        L.append(f"| {k} | {f(v['antes'])} | {f(v['ahora'])} | {'—' if v['igual'] is None else ('sí' if v['igual'] else '**NO**')} |")
    L += ["", "## Notas\n",
          "- La salida completa de cada paso está en `ejecucion/logs/` (no se versiona).",
          "- Las comprobaciones de conteo son duras (58,549 manzanas, 6,119 escuelas, 46 municipios, riesgo v1 en todas las manzanas); un paso que termina con código 0 pero no las cumple cuenta como falla.",
          "- Si «Antes» está vacío (—) es la primera vez que existen esos resultados."]
    EJEC.mkdir(exist_ok=True)
    (EJEC / "ejecucion_integrada.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    (EJEC / "ejecucion_integrada.json").write_text(json.dumps({"entorno": env, "segundos_totales": round(total, 1), "con_fallas": fallo,
                                                                "pasos": resultados, "reproducibilidad": repro}, ensure_ascii=False, indent=2, default=str), encoding="utf-8")


if __name__ == "__main__":
    main()
