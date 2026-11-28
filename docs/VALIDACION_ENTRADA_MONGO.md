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

## Fase 2: parametrización y método de buffer (27/11/2026)

`config/config.yaml` admite `metodo_buffer: poligono | distancia_exacta` (por defecto `poligono`, réplica del notebook). Las corridas alternativas se definen con YAML que heredan de `config.yaml` (`base: config.yaml`), por ejemplo `config/config_bancos_ags.yaml` y `config/config_farmacias_dexacta.yaml`. El id de corrida agrega `_dexacta` o un sufijo `_v<hash>` solo cuando se aparta del caso del notebook.

### Bancos (SCIAN 522110, 1500 m)
- 797 negocios; 13,909 de 15,750 manzanas con al menos un banco; máximo 162 por manzana.
- Entrada desde Mongo vs Parquet: variables idénticas, clusters concordantes al 100 %, y `n_amenidad` distinto en 3 manzanas (±1, en ambos sentidos): ruido de milímetros de la reproyección en el borde.

### Distancia exacta vs buffer poligonal (farmacias)
- La distancia exacta no cuenta menos en ninguna manzana (0 de 15,750).
- Cuenta más en 1,182 manzanas (7.5 %), con diferencia máxima de 4 farmacias.
- Manzanas con al menos una farmacia: 14,655 (exacta) vs 14,645 (poligonal).
- Los clusters no cambian: el método solo afecta `n_amenidad`.

### Advertencia técnica
`ST_Distance(a, b) <= radio` en el `WHERE` de un join de Sedona 1.2.0 devolvió menos pares de los correctos (14,577 manzanas, menos que el método poligonal, lo cual es geométricamente imposible). La distancia exacta se calcula por eso con `shapely` (`STRtree` con `dwithin`) y se valida contra la corrida poligonal guardada.
