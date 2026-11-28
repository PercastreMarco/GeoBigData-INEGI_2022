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
`metodo_buffer: poligono | distancia_exacta` en `casos/fase1_aguascalientes/config.yaml`.

Diagnóstico reproducible: `python scripts/05_diagnostico_borde.py --cvegeo 0100500010124003`.

## Fase 2: parametrización y método de buffer (27/11/2026)

`casos/fase1_aguascalientes/config.yaml` admite `metodo_buffer: poligono | distancia_exacta` (por defecto `poligono`, réplica del notebook). Las corridas alternativas se definen con YAML que heredan de `config.yaml` (`base: config.yaml`), por ejemplo `casos/fase1_aguascalientes/config_bancos.yaml` y `casos/fase1_aguascalientes/config_farmacias_dexacta.yaml`. El id de corrida agrega `_dexacta` o un sufijo `_v<hash>` solo cuando se aparta del caso del notebook.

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

## Hallazgo: el cluster de menor media agrupa datos suprimidos (27/11/2026)

En los Parquet de SCINCE 2020 los datos suprimidos o no aplicables se codifican como números negativos (-6, -8 y -9; ver `docs/CATALOGO_VARIABLES.md`, sección 1.3). El notebook convierte nulos y negativos en 0 antes del KMeans (celda 26), y nuestro ETL aplica la misma limpieza al cargar a Atlas, por lo que Atlas ya no conserva esos códigos.

Para las 5 variables del análisis, el porcentaje de manzanas con código negativo es: `ECO1_R` 15.2 %, `EDU46_R` 26.6 %, `VIV82_R` 23.7 %, `VIV83_R` 32.6 %, `VIV84_R` 36.9 %.

Comprobación contra el Parquet original: el cluster de menor `ECO1_R` (2,416 manzanas) contiene 2,365 manzanas con las 5 variables negativas a la vez (97.9 %), y esas 2,365 son todas las que existen en Aguascalientes con esa condición. Es decir, ese cluster agrupa manzanas con datos suprimidos, no manzanas con baja actividad económica. El significado de cada código negativo está pendiente de confirmarse con la fuente oficial.

Consecuencias: la réplica reproduce el notebook, incluido este artefacto; la interpretación del cluster debe tener en cuenta que mezcla "sin dato" con valores cero. Propuesta para la siguiente etapa: guardar los valores crudos en Atlas (negativo como nulo o conservando el código), aplicar la limpieza al analizar y ofrecer una opción en `config.yaml` para tratar las manzanas suprimidas (0, como el notebook, o excluirlas del KMeans y etiquetarlas como "sin dato").

## Tratamiento de valores suprimidos: tres corridas comparadas (27/11/2026)

`tratamiento_suprimidos` en `config.yaml`: `cero` (réplica del notebook), `excluir_sin_dato` (sufijo `_sd`) y `excluir_alguna` (sufijo `_xa`). Las manzanas excluidas quedan en el cluster -1. El ETL guarda los valores crudos en Atlas y la limpieza se aplica al analizar. El conteo de farmacias no cambia con el tratamiento (14,645 manzanas, máximo 76).

| Corrida | Manzanas en el KMeans | Tamaños de cluster (orden por `ECO1_R`) |
|---|---:|---|
| `cero` (notebook) | 15,750 | 2,416 / 2,277 / 5,389 / 3,319 / 2,349 |
| `excluir_sin_dato` | 13,385 | 2,231 / 5,223 / 3,259 / 1,907 / 765 |
| `excluir_alguna` | 7,599 | 1,595 / 1,832 / 908 / 2,404 / 860 |

Manzanas con las 5 variables suprimidas: 2,365; con alguna: 8,151 (51.8 %).

Cruce de la corrida `_sd`: el cluster de valores muy bajos (`VIV82_R` media 7.1, 2,231 manzanas) tiene 88.1 % de sus manzanas con al menos una variable suprimida (266 con las 5 completas). El cluster de valores altos (`VIV82_R` 69.8) tiene 7.9 %. Con `excluir_alguna` no queda ningún cluster con valores casi nulos (`VIV82_R` entre 35 y 76 en los cinco clusters).

Interpretación y límites: el cluster de valores bajos del notebook está compuesto en buena parte por manzanas con supresión rellenada con 0, pero no solo (266 manzanas con datos completos). `excluir_alguna` deja fuera la mitad de las manzanas; si la supresión depende del tamaño de la manzana (a confirmar con la fuente oficial), sus clusters representan manzanas más pobladas y no toda la ciudad. El significado de los códigos negativos (-6, -8, -9) sigue pendiente de confirmarse.
