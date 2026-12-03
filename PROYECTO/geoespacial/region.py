"""Construcción y comprobación de regiones de consulta (polígonos GeoJSON). Sin dependencias de MongoDB.

El modelo no guarda polígonos (decisión 24); los polígonos solo aparecen como región de `$geoWithin`.
`poligono(anillo)` rechaza, antes de consultar, lo que el motor aceptaría o interpretaría mal.
"""
import math

R_TIERRA_M = 6_378_100.0


def _posicion_valida(p):
    if not isinstance(p, (list, tuple)) or len(p) != 2:
        raise ValueError(f"posición con estructura incorrecta (se esperan 2 componentes): {p!r}")
    lon, lat = p
    for v in (lon, lat):
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
            raise ValueError(f"coordenada no numérica: {p!r}")
    if not -180 <= lon <= 180:
        raise ValueError(f"longitud fuera de [-180, 180]: {lon}")
    if not -90 <= lat <= 90:
        raise ValueError(f"latitud fuera de [-90, 90]: {lat}")


def poligono(anillo, tipo="Polygon"):
    """Devuelve {'type': 'Polygon', 'coordinates': [anillo]} tras comprobar tipo, anidamiento,
    posiciones [lon, lat], intervalos y cierre del anillo."""
    if tipo != "Polygon":
        raise ValueError(f"type debe ser 'Polygon', no {tipo!r}")
    if not isinstance(anillo, (list, tuple)) or not anillo or not isinstance(anillo[0], (list, tuple)) \
            or (anillo[0] and isinstance(anillo[0][0], (list, tuple))):
        raise ValueError("anidamiento incorrecto: se espera una lista de posiciones [lon, lat] (un anillo)")
    for p in anillo:
        _posicion_valida(p)
    if len(anillo) < 4:
        raise ValueError(f"un anillo necesita al menos 4 posiciones (con la primera repetida al final): {len(anillo)}")
    if list(anillo[0]) != list(anillo[-1]):
        raise ValueError("el anillo no está cerrado: la primera posición no coincide con la última")
    return {"type": "Polygon", "coordinates": [[list(map(float, p)) for p in anillo]]}


def cuadrado(lon, lat, lado_m, esquina=False):
    """Anillo cuadrado de `lado_m` metros de lado (sentido antihorario). Centrado en (lon, lat) o,
    con esquina=True, con (lon, lat) como vértice suroeste."""
    dlat = math.degrees(lado_m / R_TIERRA_M)
    dlon = math.degrees(lado_m / (R_TIERRA_M * math.cos(math.radians(lat))))
    x0, y0 = (lon, lat) if esquina else (lon - dlon / 2, lat - dlat / 2)
    return [[x0, y0], [x0 + dlon, y0], [x0 + dlon, y0 + dlat], [x0, y0 + dlat], [x0, y0]]


def haversine_m(lon1, lat1, lon2, lat2):
    import numpy as np
    p1, p2 = np.radians(lat1), np.radians(lat2)
    a = np.sin((p2 - p1) / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(np.radians(np.asarray(lon2) - lon1) / 2) ** 2
    return 2 * R_TIERRA_M * np.arcsin(np.sqrt(a))
