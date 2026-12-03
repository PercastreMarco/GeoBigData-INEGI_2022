#!/usr/bin/env python3
"""Revisa el manejo de credenciales y el cifrado en tránsito.

1. `.env` y `data/` figuran en .gitignore y `.env` no está versionado.
2. Búsqueda de patrones de secretos en los archivos versionados (y, con --historial, en el historial de git).
   Solo se informan archivo, línea y tipo; nunca el valor.
3. Cifrado en tránsito: una conexión con TLS deshabilitado debe ser rechazada por Atlas.

Uso (desde la raíz del repo):
    python PROYECTO/seguridad/03_revisar_credenciales.py [--historial]

Escribe seguridad/revision_credenciales.md.
"""
import argparse
import os
import re
import stat
import subprocess
from datetime import datetime
from pathlib import Path

AQUI = Path(__file__).resolve().parent
PATRONES = {
    "URI de MongoDB con usuario y contraseña": r"mongodb(\+srv)?://[^\s'\"<>:/@]+:[^\s'\"<>@]{3,}@",
    "contraseña asignada en texto": r"(?i)(password|passwd|pwd|secret|api[_-]?key|token)\s*[:=]\s*['\"][^'\"\s]{6,}['\"]",
}
MARCADORES = ("<", "tu_", "usuario", "password>", "xxxx", "ejemplo")


def git(*args, timeout=120):
    return subprocess.run(["git", *args], capture_output=True, text=True, timeout=timeout)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--historial", action="store_true")
    a = ap.parse_args()
    raiz = Path(git("rev-parse", "--show-toplevel").stdout.strip())
    L = ["# Revisión de credenciales y cifrado en tránsito\n", f"{datetime.now():%Y-%m-%d %H:%M}.\n"]

    gi = (raiz / ".gitignore").read_text(encoding="utf-8").splitlines()
    ign = {p: any(l.strip().rstrip("/") == p for l in gi) for p in (".env", "data")}
    track = git("ls-files", "--error-unmatch", ".env")
    env = raiz / ".env"
    modo = oct(stat.S_IMODE(env.stat().st_mode)) if env.exists() else "no existe"
    L += ["## 1. Archivos de secretos\n", "| Comprobación | Resultado |", "|---|---|",
          f"| `.env` en .gitignore | {'sí' if ign['.env'] else '**NO**'} |", f"| `data/` en .gitignore | {'sí' if ign['data'] else '**NO**'} |",
          f"| `.env` versionado | {'**SÍ**' if track.returncode == 0 else 'no'} |", f"| Permisos de `.env` | {modo} (recomendado 0o600) |", ""]

    archivos = git("ls-files").stdout.splitlines()
    hallazgos = []
    for f in archivos:
        p = raiz / f
        if not p.is_file():
            continue
        try:
            txt = p.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for nombre, pat in PATRONES.items():
            for m in re.finditer(pat, txt):
                frag = m.group(0)
                if any(k in frag.lower() for k in MARCADORES):
                    continue
                hallazgos.append((f, txt[:m.start()].count("\n") + 1, nombre))
    L += ["## 2. Patrones de secretos en archivos versionados\n", f"Archivos revisados: {len(archivos):,}. Hallazgos (sin valores): **{len(hallazgos)}**.\n"]
    if hallazgos:
        L += ["| Archivo | Línea | Tipo |", "|---|---|---|"] + [f"| `{f}` | {n} | {t} |" for f, n, t in hallazgos[:40]]
    if a.historial:
        res = []
        for nombre, pat in PATRONES.items():
            r = git("log", "--all", "--oneline", "-G", pat, timeout=300)
            res.append((nombre, len([x for x in r.stdout.splitlines() if x])))
        L += ["", "Historial de git (confirmaciones cuyo cambio coincide con el patrón; puede incluir marcadores de ejemplo):", ""] + \
             [f"- {n}: {c}" for n, c in res]

    from dotenv import load_dotenv
    from pymongo import MongoClient
    load_dotenv(raiz / ".env")
    uri = os.environ["MONGODB_URI"]
    ok = MongoClient(uri, serverSelectionTimeoutMS=15000).admin.command("ping").get("ok") == 1
    try:
        MongoClient(uri, tls=False, serverSelectionTimeoutMS=6000).admin.command("ping")
        sin_tls = "**aceptada** (revisar)"
    except Exception as e:
        sin_tls = f"rechazada ({type(e).__name__})"
    L += ["", "## 3. Cifrado en tránsito\n", "| Comprobación | Resultado |", "|---|---|",
          f"| Conexión con el URI normal (TLS) | {'correcta' if ok else 'falló'} |", f"| Conexión con TLS deshabilitado | {sin_tls} |", "",
          "El cifrado en reposo lo aplica el proveedor del clúster; no se puede comprobar desde el cliente."]
    texto = "\n".join(L) + "\n"
    (AQUI / "revision_credenciales.md").write_text(texto, encoding="utf-8")
    print(texto)


if __name__ == "__main__":
    main()
