"""Utilidades compartidas por los análisis estadísticos (leen de MongoDB y reutilizan el índice v1)."""
import importlib.util
import os
from pathlib import Path

AQUI = Path(__file__).resolve().parent


def modulo_riesgo():
    spec = importlib.util.spec_from_file_location("riesgo_v1", AQUI / "01_indice_riesgo.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def cargar_escenarios(db_nombre="proyecto_gto"):
    """Devuelve (df, {k: dict(indice, n, casos, f_suav)}) para k = 1 y k = 2 (dato suprimido = k)."""
    from dotenv import load_dotenv
    from pymongo import MongoClient
    load_dotenv(".env")
    r = modulo_riesgo()
    db = MongoClient(os.environ["MONGODB_URI"], serverSelectionTimeoutMS=20000)[db_nombre]
    df = r.cargar(db)
    return df, escenarios(df, r)


def escenarios(df, r=None):
    r = r or modulo_riesgo()
    out = {}
    for k in (1, 2):
        indice, comp, E, info = r.calcular(df, k)
        out[k] = {"comp": comp, "indice": indice, "n": E["n"], "casos": E["casos"], "f_suav": E["f_suav"], "info": info}
    return out
