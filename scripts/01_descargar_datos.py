"""Descarga de SCINCE 2020 y DENUE mayo 2022 desde Google Drive y extracción
SOLO del estado configurado.

Uso (desde la raíz del repositorio):
    python scripts/01_descargar_datos.py
    python scripts/01_descargar_datos.py --conservar-zip
"""
import argparse
import zipfile
from pathlib import Path

import gdown
from comun import cargar_con_base
import yaml


def cargar_config(ruta="casos/fase1_aguascalientes/config.yaml"):
    return cargar_con_base(ruta)


def extraer_parcial(ruta_zip: Path, destino: Path, nombre_parquet: str):
    """Extrae solo las entradas cuyo camino contiene `nombre_parquet`
    (sirve si el Parquet es un archivo o una carpeta de Spark)."""
    destino.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(ruta_zip) as z:
        miembros = [m for m in z.namelist() if nombre_parquet in Path(m).parts]
        if not miembros:
            raise SystemExit(f"No se encontró '{nombre_parquet}' dentro de {ruta_zip.name}")
        for m in miembros:
            z.extract(m, destino)
    print(f"  extraído: {len(miembros)} entrada(s) de '{nombre_parquet}' en {destino}")


def descargar(fuente: dict, parquet: str, raw: Path, conservar_zip: bool):
    ruta_zip = raw / fuente["zip"]
    destino = raw / fuente["directorio"]
    if destino.exists() and any(destino.rglob(parquet + "*")):
        print(f"  ya existe {parquet} en {destino}, se omite la descarga")
        return
    raw.mkdir(parents=True, exist_ok=True)
    if not ruta_zip.exists():
        gdown.download(id=fuente["drive_id"], output=str(ruta_zip), quiet=False)
    extraer_parcial(ruta_zip, destino, parquet)
    if not conservar_zip:
        ruta_zip.unlink()
        print(f"  zip eliminado: {ruta_zip.name}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="casos/fase1_aguascalientes/config.yaml")
    ap.add_argument("--conservar-zip", action="store_true")
    a = ap.parse_args()
    cfg = cargar_config(a.config)
    raw = Path(cfg["datos"]["directorio_raw"])

    print("SCINCE 2020:")
    descargar(cfg["datos"]["scince"], f'{cfg["estado"]}.parquet', raw, a.conservar_zip)
    print("DENUE mayo 2022:")
    descargar(cfg["datos"]["denue"], f'{cfg["entidad_clave"]}.parquet', raw, a.conservar_zip)
    print("Listo. Siguiente: python scripts/02_inspeccionar_parquets.py")


if __name__ == "__main__":
    main()
