# Índice de riesgo educativo por manzana, versión v1

Calculado el 2026-12-03 01:26 · corrida `11_gto_v1_20261203` · 58,549 manzanas.

## Definición

Cada componente es el **percentil** de la manzana entre las 58,549 (0 a 1); el índice es el promedio ponderado con pesos {'exposicion': 0.25, 'frecuencia': 0.25, 'lejania': 0.25, 'vulnerabilidad': 0.25}. Se calcula con cada dato suprimido valiendo 1 (k = 1) y valiendo 2 (k = 2); `indice` es el promedio de ambos y `indice_min` e `indice_max` el mínimo y el máximo.

| Componente | Cómo se calcula |
|---|---|
| exposición | niños de 3 a 14 años: `EDU1 + EDU4 + EDU7 + EDU10 + EDU13 + EDU16` (suprimidos = k). Si la manzana no publica ninguna de las seis, exposición 0. |
| frecuencia | casos (`EDU4 + EDU10 + EDU16`) sobre exposición, **suavizada por credibilidad**: Z·tasa + (1 − Z)·tasa municipal, con Z = n / (n + K). |
| lejanía | distancia a la escuela más cercana de cada nivel en múltiplos del radio (1 km, 1 km, 3 km; tope 3), ponderada por la exposición de cada nivel. |
| vulnerabilidad | promedio de percentiles de `ECO25_R`, `ECO7_R` (mayor = más vulnerable) y `EDU49_R`, `EDU40_R`, `VIV82_R`, `VIV83_R` (mayor = menos); requiere al menos 3 de las 6. |

## Parámetros estimados

| Escenario | K (credibilidad) | Tasa estatal | Manzanas con exposición | Sin datos educativos | Z medio |
|---|---|---|---|---|---|
| k = 1 | 28.5 | 13.88% | 52,395 | 5,095 | 0.31 |
| k = 2 | 26.6 | 17.20% | 52,395 | 5,095 | 0.36 |

K se estima por momentos (Bühlmann–Straub con una observación por manzana y varianza de proceso binomial): una manzana con exposición igual a K da el mismo peso a su tasa y a la municipal. **Supuestos:** que lo suprimido sea 1 o 2 (decisión 18) y que dentro de un nivel el riesgo de no asistir sea homogéneo entre niños de una manzana.

## Distribución del índice

| Estadístico | `indice_min` | `indice` | `indice_max` |
|---|---|---|---|
| p10 | 0.285 | 0.297 | 0.308 |
| p25 | 0.374 | 0.386 | 0.397 |
| p50 | 0.478 | 0.490 | 0.502 |
| p75 | 0.594 | 0.608 | 0.621 |
| p90 | 0.699 | 0.711 | 0.724 |
| p99 | 0.853 | 0.860 | 0.866 |

Manzanas con componente de vulnerabilidad calculado: 53,191 de 58,549; las demás usan los otros tres con pesos renormalizados.

## Sensibilidad

| Variación | Spearman con el índice base | Solape del top 500 estatal |
|---|---|---|
| k = 1 contra k = 2 | 0.981 | 0.86 |
| Pesos: frecuencia 0.40, resto 0.20 | 0.952 | 0.83 |
| Pesos: exposición 0.40, resto 0.20 | 0.941 | 0.79 |
| Pesos: sin vulnerabilidad (1/3 cada uno) | 0.895 | 0.54 |

Solape mediano del top 50 de cada municipio (con al menos 100 manzanas) entre k = 1 y k = 2: 0.84.

## Las 10 manzanas con mayor índice (identificadores públicos del marco geoestadístico)

| Manzana | Municipio | Índice (mín–máx) | Exposición | Frecuencia | Lejanía | Vulnerabilidad | Niños (k medio) |
|---|---|---|---|---|---|---|---|
| `1101700010415001` | 017 | 0.982 (0.980–0.984) | 0.98 | 0.99 | 0.97 | 0.99 | 60 |
| `1102500340510018` | 025 | 0.972 (0.971–0.972) | 0.95 | 1.00 | 0.98 | 0.96 | 44 |
| `1101700012820014` | 017 | 0.969 (0.968–0.969) | 0.96 | 1.00 | 0.99 | 0.93 | 48 |
| `1102500340510016` | 025 | 0.964 (0.964–0.965) | 0.95 | 0.99 | 0.98 | 0.94 | 44 |
| `1102000011071028` | 020 | 0.963 (0.963–0.964) | 0.90 | 0.99 | 1.00 | 0.97 | 34 |
| `1102000014610007` | 020 | 0.963 (0.961–0.965) | 0.95 | 0.98 | 0.93 | 0.99 | 48 |
| `1103100010255032` | 031 | 0.961 (0.960–0.962) | 0.97 | 0.99 | 0.90 | 0.99 | 53 |
| `1101700010415003` | 017 | 0.959 (0.957–0.961) | 0.94 | 0.94 | 0.97 | 0.99 | 43 |
| `1102003170919800` | 020 | 0.958 (0.952–0.963) | 0.99 | 0.94 | 0.90 | 0.99 | 74 |
| `1102501550525016` | 025 | 0.957 (0.954–0.961) | 0.97 | 0.97 | 0.91 | 0.98 | 56 |

## Interpretación y límites

- Es un **índice de prioridad relativa**, no una probabilidad ni una pérdida esperada: ordena manzanas dentro de Guanajuato urbano.
- La asociación entre componentes no implica causalidad; la lejanía es en línea recta, no tiempo de viaje.
- Los pesos iguales son una decisión de transparencia, no un resultado estadístico; la sensibilidad muestra cuánto cambia el orden con otros pesos.
- La exposición incluye datos suprimidos imputados con 1 o 2; el rango entre `indice_min` e `indice_max` recoge esa incertidumbre, no la del censo.
- Las manzanas sin datos educativos publicados (1 o 2 viviendas) quedan con exposición 0 y frecuencia igual a la municipal.
