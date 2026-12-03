"""Normalización de nombres para búsqueda de texto (campo derivado `escuelas.nombre_busqueda`).

El nombre original no se modifica. El campo derivado va en minúsculas, sin acentos, con signos reemplazados por
espacios y con espacio entre letras y dígitos pegados (p. ej. `TELESECUNDARIA162` -> `telesecundaria 162`).
Se usa en la carga, en la actualización de documentos existentes y en las consultas de búsqueda.
"""
import re
import unicodedata


def normalizar_nombre(texto: str) -> str:
    s = unicodedata.normalize("NFKD", str(texto))
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    s = re.sub(r"[^a-z0-9]+", " ", s)
    s = re.sub(r"(?<=[a-z])(?=[0-9])|(?<=[0-9])(?=[a-z])", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def normalizar_consulta(consulta: str) -> str:
    """Normaliza una búsqueda de `$text` conservando sus operadores: `"frase"` y `-exclusión`."""
    salida = []
    for p in re.findall(r'-?"[^"]*"|-?\S+', consulta):
        neg = p.startswith("-")
        p = p[1:] if neg else p
        t = normalizar_nombre(p.strip('"'))
        if not t:
            continue
        salida.append(("-" if neg else "") + (f'"{t}"' if p.startswith('"') else t))
    return " ".join(salida)
