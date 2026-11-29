"""Gráfico de radar de los clusters de una corrida (equivalente al del notebook original).
Cada eje es una variable del config y cada línea un cluster (sin el -1). Los colores son los del mapa de
clusters. Lee de Atlas (solo lectura) y escribe un PNG junto al config del caso.

    python scripts/09_grafico_radar.py --config casos/fase2_aguascalientes_mun/config_estandarizado.yaml

Requiere matplotlib (pip install matplotlib). Los valores son las medias de cada variable en unidades
originales; si las variables tienen denominadores distintos, conviene indicarlo en `etiquetas_radar` del config."""
import argparse
import importlib.util
import math
import textwrap
from pathlib import Path

spec = importlib.util.spec_from_file_location("mapas", Path(__file__).with_name("06_mapas.py"))
mapas = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mapas)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="casos/fase1_aguascalientes/config.yaml")
    ap.add_argument("--salida", default=None, help="PNG de salida (por defecto junto al config: radar_<config>.png)")
    ap.add_argument("--dpi", type=int, default=150)
    a = ap.parse_args()
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    cfg, cid = mapas.cargar_config_y_corrida(a.config)
    db = mapas.db_lectura()
    clusters = [c for c in db["resultados_clusters"].find({"corrida_id": cid}) if c["cluster"] != -1]
    if not clusters:
        raise SystemExit(f"No hay corrida '{cid}' en Atlas. Ejecuta primero scripts/04_analisis.py")
    variables = cfg["variables"]
    if len(variables) < 3:
        raise SystemExit("El radar necesita al menos 3 variables.")
    etiquetas = cfg.get("etiquetas_radar") or {}
    alias = cfg.get("alias_variables") or {}
    nombres = ["\n".join(textwrap.wrap(etiquetas.get(v) or alias.get(v) or v, 26)) for v in variables]

    orden = sorted(clusters, key=lambda c: c["medias"][variables[0]])     # igual que el mapa de clusters
    angulos = [2 * math.pi * i / len(variables) for i in range(len(variables))]
    fig, ax = plt.subplots(figsize=(7.5, 7.5), subplot_kw={"polar": True})
    maximo = 0
    for i, c in enumerate(orden):
        valores = [c["medias"][v] for v in variables]
        maximo = max(maximo, max(valores))
        color = mapas.PALETA[i % len(mapas.PALETA)]
        ax.plot(angulos + angulos[:1], valores + valores[:1], color=color, linewidth=2, label=f"Cluster {c['cluster']}")
        ax.fill(angulos + angulos[:1], valores + valores[:1], color=color, alpha=0.08)
    ax.set_xticks(angulos)
    ax.set_xticklabels(nombres, fontsize=10)
    ax.set_ylim(0, 10 * math.ceil(maximo / 10))
    ax.set_title("Comparación de clusters", fontsize=16, pad=24)
    ax.legend(loc="upper right", bbox_to_anchor=(1.25, 1.1))
    fig.text(0.5, 0.01, f"Corrida {cid}", ha="center", fontsize=7, color="gray")
    salida = Path(a.salida) if a.salida else Path(a.config).with_name(f"radar_{Path(a.config).stem}.png")
    fig.savefig(salida, dpi=a.dpi, bbox_inches="tight")
    print(f"Escrito {salida}  ({salida.stat().st_size / 1e3:.0f} KB)")


if __name__ == "__main__":
    main()
