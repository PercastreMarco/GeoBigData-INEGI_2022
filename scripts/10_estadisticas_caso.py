"""Estadísticas que respaldan la interpretación de un caso. Lee de Atlas (solo lectura) y NO escribe nada.

    python scripts/10_estadisticas_caso.py --config casos/fase2_aguascalientes_mun/config_estandarizado.yaml

Calcula, sobre la corrida del config:
  1. Gradiente centro-periferia del conteo de la amenidad: correlación de Spearman con la distancia a dos
     centros (centroide geométrico de las manzanas y manzana con más unidades) y medianas por banda de distancia.
  2. Conteo por cluster: mediana, cuartiles y % de manzanas sin ninguna unidad (con intervalo de Wilson al 95 %).
  3. ¿Cuánto separa el cluster y cuánto la distancia? Kruskal-Wallis (H, p y tamaño de efecto epsilon^2 = H/(n-1))
     del conteo contra el cluster y contra la banda de distancia, sobre las mismas manzanas.
  4. Correlación de Spearman entre la primera variable del config y el conteo.
Requiere scipy (pip install scipy). Son medidas descriptivas: n grande hace significativo casi todo, por eso
importa el tamaño del efecto."""
import argparse
import importlib.util
import math
from pathlib import Path

import numpy as np
from scipy import stats

spec = importlib.util.spec_from_file_location("mapas", Path(__file__).with_name("06_mapas.py"))
mapas = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mapas)


def centroide(geom):
    """Promedio de los vértices del primer anillo (suficiente para manzanas)."""
    c = geom["coordinates"]
    while isinstance(c[0][0], list):
        c = c[0]
    return sum(p[0] for p in c) / len(c), sum(p[1] for p in c) / len(c)


def km_desde(lon, lat, lon0, lat0):
    dx = (lon - lon0) * math.cos(math.radians(lat0)) * 111.32
    dy = (lat - lat0) * 110.57
    return np.hypot(dx, dy)


def wilson(k, n, z=1.96):
    p = k / n
    den = 1 + z * z / n
    centro = (p + z * z / (2 * n)) / den
    mitad = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return 100 * (centro - mitad), 100 * (centro + mitad)


def kruskal(grupos):
    grupos = [g for g in grupos if len(g) > 0]
    n = sum(len(g) for g in grupos)
    h, p = stats.kruskal(*grupos)
    return h, p, h / (n - 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="casos/fase1_aguascalientes/config.yaml")
    ap.add_argument("--bandas", default="1,2,3,5", help="límites de las bandas de distancia en km")
    a = ap.parse_args()
    cfg, cid = mapas.cargar_config_y_corrida(a.config)
    db = mapas.db_lectura()
    res = list(db["resultados_manzanas"].find({"corrida_id": cid}))
    if not res:
        raise SystemExit(f"No hay corrida '{cid}' en Atlas. Ejecuta primero scripts/04_analisis.py")
    geo = {d["_id"]: d["geometria"] for d in
           db["manzanas_scince"].find({"_id": {"$in": [r["cvegeo"] for r in res]}}, {"geometria": 1})}
    n_am = np.array([r["n_amenidad"] for r in res], float)
    cl = np.array([r["cluster"] for r in res])
    v0 = cfg["variables"][0]
    alias0 = (cfg.get("alias_variables") or {}).get(v0, v0)
    x0 = np.array([r["features"][v0] for r in res], float)
    cen = np.array([centroide(geo[r["cvegeo"]]) for r in res])
    lon, lat = cen[:, 0], cen[:, 1]
    print(f"Corrida {cid}\n  {len(res):,} manzanas; amenidad: {cfg['nombre_amenidad']} a {cfg['radio_buffer_metros']} m")

    # centros
    c_a = (lon.mean(), lat.mean())
    i_b = int(np.argmax(n_am))
    c_b = (lon[i_b], lat[i_b])
    d_a = km_desde(lon, lat, *c_a)
    d_b = km_desde(lon, lat, *c_b)
    print("\n1. Gradiente centro-periferia")
    print(f"  centro A (centroide de las manzanas): lat {c_a[1]:.4f}, lon {c_a[0]:.4f}")
    print(f"  centro B (manzana con más unidades, {n_am[i_b]:.0f}): lat {c_b[1]:.4f}, lon {c_b[0]:.4f}")
    for nombre, d in (("A", d_a), ("B", d_b)):
        rho, p = stats.spearmanr(d, n_am)
        print(f"  Spearman(distancia al centro {nombre}, conteo): rho = {rho:.3f}  (p = {p:.1e}, n = {len(d):,})")
    lim = [0.0] + [float(x) for x in a.bandas.split(",")] + [math.inf]
    banda = np.digitize(d_a, lim[1:-1])
    print(f"\n  Conteo por banda de distancia al centro A:")
    print(f"  {'banda':>10} {'manzanas':>9} {'mediana':>8} {'p25':>6} {'p75':>6} {'sin ninguna':>12}")
    for b in range(len(lim) - 1):
        v = n_am[banda == b]
        if len(v) == 0:
            continue
        et = f"{lim[b]:g}-{lim[b + 1]:g} km" if math.isfinite(lim[b + 1]) else f">{lim[b]:g} km"
        print(f"  {et:>10} {len(v):>9,} {np.median(v):>8.0f} {np.percentile(v, 25):>6.0f} {np.percentile(v, 75):>6.0f} "
              f"{100 * np.mean(v == 0):>11.1f}%")

    print("\n2. Conteo por cluster (mediana, cuartiles y % sin ninguna unidad, con IC de Wilson al 95 %)")
    print(f"  {'cluster':>8} {'manzanas':>9} {'mediana':>8} {'p25':>6} {'p75':>6} {'sin ninguna':>12} {'IC 95 %':>16}")
    ids = sorted({int(c) for c in cl if c != -1}, key=lambda c: x0[cl == c].mean()) + ([-1] if (cl == -1).any() else [])
    for c in ids:
        v = n_am[cl == c]
        k = int((v == 0).sum())
        lo, hi = wilson(k, len(v))
        print(f"  {c:>8} {len(v):>9,} {np.median(v):>8.0f} {np.percentile(v, 25):>6.0f} {np.percentile(v, 75):>6.0f} "
              f"{100 * k / len(v):>11.1f}% {f'[{lo:.1f}, {hi:.1f}]':>16}")

    dentro = cl != -1
    print(f"\n3. ¿Cuánto separa el cluster y cuánto la distancia? ({dentro.sum():,} manzanas dentro del KMeans)")
    h, p, e = kruskal([n_am[dentro & (cl == c)] for c in ids if c != -1])
    print(f"  Kruskal-Wallis del conteo por cluster:          H = {h:9.1f}  p = {p:.1e}  epsilon^2 = {e:.3f}")
    h, p, e = kruskal([n_am[dentro & (banda == b)] for b in range(len(lim) - 1)])
    print(f"  Kruskal-Wallis del conteo por banda de distancia: H = {h:9.1f}  p = {p:.1e}  epsilon^2 = {e:.3f}")
    print("  (epsilon^2 es la fracción de la variación de los rangos asociada al factor; 0 = nada, 1 = todo)")

    rho, p = stats.spearmanr(x0[dentro], n_am[dentro])
    print(f"\n4. Spearman('{alias0}', conteo) en las manzanas del KMeans: rho = {rho:.3f}  (p = {p:.1e})")


if __name__ == "__main__":
    main()
