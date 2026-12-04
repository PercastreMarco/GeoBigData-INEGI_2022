# Análisis 2: diferencias entre municipios y dentro de ellos

Calculado el 2026-12-03 23:12. Manzanas con exposición ≥ 10 niños; municipios con ≥ 30 de ellas.

## Método

Prueba de **Kruskal–Wallis** (no paramétrica: la tasa por manzana es asimétrica y con muchos ceros) y tamaño de efecto **ε² = (H − g + 1)/(N − g)**; valores cercanos a 0 indican que el municipio explica poco; cercanos a 1, mucho. Con miles de manzanas el valor p casi siempre es chico, por eso se interpreta ε², no p.

## Resultados

| Variable | k | Manzanas | Municipios | H | p | ε² |
|---|---|---|---|---|---|---|
| tasa | 1 | 30,215 | 38 | 995.1 | 8.95e-185 | 0.032 |
| indice | 1 | 30,215 | 38 | 2,924.1 | 0.00e+00 | 0.096 |
| tasa | 2 | 34,832 | 41 | 663.8 | 4.93e-114 | 0.018 |
| indice | 2 | 34,832 | 41 | 2,894.1 | 0.00e+00 | 0.082 |

Tasa mediana entre municipios (percentiles 10–90): 8.3% a 13.4%; rango intercuartil de las medianas: 2.4 puntos; rango intercuartil **dentro** de un municipio (mediana): 11.4 puntos (k = 1).

## Los 10 municipios con mayor tasa ponderada (k = 1)

| Municipio | Manzanas | Tasa ponderada | Tasa mediana | Índice mediano |
|---|---|---|---|---|
| 025 | 448 | 18.05% | 16.67% | 0.679 |
| 031 | 606 | 17.36% | 15.38% | 0.634 |
| 042 | 571 | 16.02% | 13.33% | 0.622 |
| 022 | 61 | 15.86% | 13.79% | 0.630 |
| 026 | 210 | 15.35% | 13.40% | 0.577 |
| 020 | 10,876 | 14.74% | 12.50% | 0.585 |
| 008 | 134 | 14.62% | 10.53% | 0.633 |
| 017 | 3,255 | 14.57% | 11.54% | 0.570 |
| 035 | 420 | 14.44% | 11.60% | 0.629 |
| 037 | 872 | 14.29% | 12.50% | 0.588 |

## Cómo leerlo

- Si ε² es bajo, la desigualdad está **dentro** de los municipios: focalizar por manzana aporta más que por municipio.
- Si es alto, el municipio ya resume buena parte del riesgo y conviene combinar ambos niveles.
- Se excluyen manzanas con poca exposición para que la tasa no sea puro ruido; esto es un supuesto que cambia el universo analizado.
- Diferencias entre municipios no implican causalidad ni que el municipio sea el factor operativo (puede ser composición urbana).
