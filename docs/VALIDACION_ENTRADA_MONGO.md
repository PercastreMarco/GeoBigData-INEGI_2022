# Validación de la entrada desde MongoDB (Aguascalientes)

## Qué se hizo
`python scripts/04_analisis.py --entrada mongo` lee manzanas y farmacias desde Atlas
(GeoJSON WGS84), las reproyecta a metros (EPSG:6372), y repite KMeans y el join con buffer.
Solo lee; no escribe en Atlas.

## Decisión de arquitectura
La lectura usa PyMongo y construye los DataFrames de Spark, en lugar del Mongo Spark
Connector indicado originalmente en `ARQUITECTURA.md`. Motivos: el conector infiere mal el
esquema de la geometría GeoJSON, hay riesgo de inversión de ejes lon/lat con Sedona, y el
volumen es pequeño (15,750 manzanas, 469 farmacias). El conector queda como alternativa
a probar.

## Resultado (27/11/2026)
- Clusters: conteos idénticos al notebook (2416, 2277, 5389, 3319, 2349); medias con
  diferencias ~1e-13.
- Manzanas con al menos una farmacia: 14,645, igual que el notebook.
- Contra la corrida guardada desde Parquet (`01_k5_464111-464112_r1500`): variables
  idénticas; concordancia de clusters 100 % (correspondencia uno a uno; las etiquetas se
  permutan, lo cual es esperable en KMeans).
- `n_amenidad` difiere en 1 de 15,750 manzanas.

## Diferencia conocida: manzana 0100500010124003
| Farmacia | Distancia (m) | Parquet | Mongo |
|---|---|---|---|
| 1 | 1449.53 | cuenta | cuenta |
| 2 | 1484.29 | cuenta | cuenta |
| 3 | 1497.07 | no cuenta | cuenta |

`ST_Buffer` aproxima el círculo con un polígono inscrito (hasta ~7 m por dentro del radio
entre vértices). La farmacia 3 queda justo en uno de esos bordes y el error de ~5 mm de la
reproyección ida y vuelta (LCC -> WGS84 a 7 decimales -> LCC) cambia el resultado. Por
distancia exacta la farmacia está a menos de 1500 m, de modo que el valor de Mongo (3) es
el geométricamente correcto; el de Parquet (2) es el del método del notebook.

La Fase 1 conserva el método del notebook. Para la Fase 2 se plantea un parámetro
`metodo_buffer: poligono | distancia_exacta` en `config/config.yaml`.

Diagnóstico reproducible: `python scripts/05_diagnostico_borde.py --cvegeo 0100500010124003`.
