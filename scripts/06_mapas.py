"""Mapas interactivos (Folium) leyendo de MongoDB Atlas.

Genera dos HTML en salidas/<id de la corrida>/ (usa --config para elegir la corrida):
  - mapa_clusters.html : manzanas coloreadas por cluster (celdas 37-40 del notebook).
  - mapa_<amenidad>.html: manzanas coloreadas por número de negocios de la amenidad a
    radio_buffer_metros (celdas 44-47; ej. mapa_farmacias.html, mapa_bancos.html).
    mapa_clusters.html no depende de la amenidad: es el KMeans de las variables.

Lee la corrida guardada (resultados_manzanas / resultados_clusters) y la geometría de
manzanas_scince (GeoJSON WGS84, sin reproyectar). Solo lee; usa MONGODB_URI_LECTURA si existe.

Corrige el bug del notebook en rank_colormap (usaba `is` con enteros y `is 3 or 0`, que no
significa "3 o 0"). El color se asigna por posición del cluster ordenado por la media de la
primera variable: los 2 más bajos rojo, los 2 intermedios amarillo, el más alto verde
(equivale a la intención del notebook: 4 verde; 3 y 0 amarillo; 1 y 2 rojo).

Uso (raíz del repo, .venv activo):
    python scripts/06_mapas.py
    python scripts/06_mapas.py --incluir-ceros   # el mapa de farmacias incluye n=0
"""
import argparse
import os
from pathlib import Path

import folium
import yaml


def cargar_yaml(ruta):
    with open(ruta, encoding="utf-8") as f:
        return yaml.safe_load(f)


ESRI_GRIS = ("https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/"
             "World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}")
ESRI_ATTR = "Tiles &copy; Esri &mdash; Esri, DeLorme, NAVTEQ"


def mapa_base(centro_mapa, zoom, tiles):
    """Mapa Folium. Una URL http(s) se usa como plantilla de mosaicos; si no, un nombre de folium."""
    if tiles.startswith("http"):
        return folium.Map(location=centro_mapa, zoom_start=zoom, tiles=tiles, attr=ESRI_ATTR)
    return folium.Map(location=centro_mapa, zoom_start=zoom, tiles=tiles)


def nombre_archivo(texto):
    """'Farmacias' -> 'farmacias'; 'Escuelas de educación' -> 'escuelas_de_educacion'."""
    import re
    import unicodedata
    t = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "_", t).strip("_") or "amenidad"


def cargar_config_y_corrida(ruta):
    """Reutiliza cargar_config y corrida_id de 04_analisis.py para que el id sea idéntico."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("analisis", Path(__file__).with_name("04_analisis.py"))
    an = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(an)
    cfg = an.cargar_config(ruta)
    return cfg, an.corrida_id(cfg)


def db_lectura():
    from dotenv import load_dotenv
    from pymongo import MongoClient
    load_dotenv()
    uri = os.environ.get("MONGODB_URI_LECTURA") or os.environ["MONGODB_URI"]
    return MongoClient(uri)[os.environ["MONGODB_DB"]]


def colores_por_rango(clusters, variable):
    """cluster -> color, por posición ordenada por la media de `variable` (ascendente)."""
    orden = [c["cluster"] for c in sorted(clusters, key=lambda c: c["medias"][variable])]
    n = len(orden)
    verdes = max(1, n // 5)          # el quinto superior (k=5: 1 cluster)
    colores = {}
    for pos, cl in enumerate(orden):
        colores[cl] = "green" if pos >= n - verdes else ("red" if pos < n / 3 else "yellow")
    return colores


def leer_datos(db, cid):
    resultados = list(db["resultados_manzanas"].find({"corrida_id": cid}))
    if not resultados:
        raise SystemExit(f"No hay corrida '{cid}' en Atlas. Ejecuta primero scripts/04_analisis.py")
    clusters = list(db["resultados_clusters"].find({"corrida_id": cid}))
    geoms = {d["_id"]: d["geometria"]
             for d in db["manzanas_scince"].find({}, {"geometria": 1})}
    return resultados, clusters, geoms


def feature(r, geoms, extra=None):
    props = {"CVEGEO": r["cvegeo"], "cluster": r["cluster"], "n_farma": r["n_amenidad"]}
    if extra:
        props.update(extra)
    return {"type": "Feature", "properties": props, "geometry": geoms[r["cvegeo"]]}


def centro(geoms):
    xs, ys = [], []
    for g in list(geoms.values())[:2000]:
        c = g["coordinates"]
        while isinstance(c[0], list):   # Polygon / MultiPolygon: bajar hasta el primer vértice
            c = c[0]
        xs.append(c[0]); ys.append(c[1])
    return [sum(ys) / len(ys), sum(xs) / len(xs)]


def mapa_clusters(resultados, clusters, geoms, cfg, centro_mapa, tiles):
    colores = colores_por_rango(clusters, cfg["variables"][0])
    fc = {"type": "FeatureCollection",
          "features": [feature(r, geoms, {"color": colores.get(r["cluster"], "gray")}) for r in resultados]}
    m = mapa_base(centro_mapa, 14, tiles)
    folium.GeoJson(
        fc, name="Estratos",
        style_function=lambda f: {"fillColor": f["properties"]["color"],
                                  "color": f["properties"]["color"],
                                  "weight": 0.5, "fill": True, "fillOpacity": 1},
        tooltip=folium.GeoJsonTooltip(fields=["CVEGEO", "cluster"],
                                      aliases=["Manzana", "Cluster (-1 = sin dato)"]),
    ).add_to(m)
    return m


def mapa_farmacias(resultados, geoms, cfg, centro_mapa, incluir_ceros, tiles):
    import branca.colormap as cm
    filas = [r for r in resultados if incluir_ceros or r["n_amenidad"] > 0]
    maximo = max(r["n_amenidad"] for r in filas)
    escala = cm.LinearColormap(
        ["#2b83ba", "#abdda4", "#ffffbf", "#fdae61", "#d7191c"], vmin=0, vmax=maximo,
        caption=f'{cfg["nombre_amenidad"]} a {cfg["radio_buffer_metros"]} m')
    fc = {"type": "FeatureCollection", "features": [feature(r, geoms) for r in filas]}
    m = mapa_base(centro_mapa, 13, tiles)
    folium.GeoJson(
        fc, name=cfg["nombre_amenidad"],
        style_function=lambda f: {"fillColor": escala(f["properties"]["n_farma"]),
                                  "color": "gray", "weight": 0.2, "fillOpacity": 0.7},
        tooltip=folium.GeoJsonTooltip(fields=["CVEGEO", "n_farma"],
                                      aliases=["Manzana", cfg["nombre_amenidad"]]),
    ).add_to(m)
    escala.add_to(m)
    return m, len(filas)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="casos/fase1_aguascalientes/config.yaml")
    ap.add_argument("--salida", default="salidas")
    ap.add_argument("--incluir-ceros", action="store_true")
    ap.add_argument("--tiles", default=ESRI_GRIS,
                    help="mapa base (URL de mosaicos o nombre de folium). OpenStreetMap bloquea "
                         "los HTML abiertos como archivo (sin Referer); CartoDB exige API key; "
                         "Esri gris claro funciona desde archivo y sin llave")
    a = ap.parse_args()
    cfg, cid = cargar_config_y_corrida(a.config)
    print(f"Corrida: {cid}   amenidad: {cfg['nombre_amenidad']}")
    resultados, clusters, geoms = leer_datos(db_lectura(), cid)
    print(f"  leídas {len(resultados):,} manzanas y {len(clusters)} clusters de Atlas")
    salida = Path(a.salida) / cid          # una carpeta por corrida: no se pisan entre sí
    salida.mkdir(parents=True, exist_ok=True)
    c = centro(geoms)
    mapa_clusters(resultados, clusters, geoms, cfg, c, a.tiles).save(salida / "mapa_clusters.html")
    m2, n = mapa_farmacias(resultados, geoms, cfg, c, a.incluir_ceros, a.tiles)
    archivo_amenidad = f"mapa_{nombre_archivo(cfg['nombre_amenidad'])}.html"
    m2.save(salida / archivo_amenidad)
    print(f"  {archivo_amenidad}: {n:,} manzanas")
    for f in ("mapa_clusters.html", archivo_amenidad):
        print(f"  {salida / f}  ({(salida / f).stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
