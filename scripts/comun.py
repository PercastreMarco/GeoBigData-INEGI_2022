"""Utilidades compartidas por los scripts (se importan como `from comun import ...`)."""
from pathlib import Path

import yaml


def cargar_yaml(ruta):
    with open(ruta, encoding="utf-8") as f:
        return yaml.safe_load(f)


def cargar_con_base(ruta, _nivel=0):
    """Lee un YAML y, si trae `base: otra.yaml` (ruta relativa a este archivo), parte de esa
    configuración y encima aplica las claves propias. Admite varios niveles de herencia."""
    if _nivel > 5:
        raise SystemExit(f"Herencia de configuración demasiado profunda en {ruta}")
    ruta = Path(ruta)
    cfg = cargar_yaml(ruta)
    base = cfg.pop("base", None)
    if base is None:
        return cfg
    heredado = cargar_con_base(ruta.parent / base, _nivel + 1)
    heredado.update(cfg)
    return heredado
