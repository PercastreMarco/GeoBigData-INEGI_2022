# Comparación del índice v1 con la variante v2 (vulnerabilidad)

Calculado el 2026-12-04 01:39 · 58,549 manzanas · no se modificó MongoDB.

## Qué cambia

| Versión | Variables de vulnerabilidad |
|---|---|
| v1 | `ECO25_R`, `ECO7_R` (mayor = más vulnerable); `EDU49_R`, `EDU40_R`, `VIV82_R`, `VIV83_R` (mayor = menos) |
| v2 | `EDU40_R`, `EDU49_R`, `VIV82_R`, `VIV83_R`, `VIV84_R` (mayor = menos) |

Exposición, frecuencia suavizada, lejanía, pesos (0.25 cada uno) y tratamiento de la supresión son idénticos.

## ¿Cambia el orden?

| Medida | Valor |
|---|---|
| Spearman entre el índice v1 y v2 | 0.988 |
| Solape del top 500 estatal | 80.6% (97 manzanas entran al top 500) |
| Solape del top 5,000 estatal | 87.1% |
| Mediana del solape del top 50 de cada municipio (≥ 100 manzanas) | 88.0% |
| Manzanas con componente de vulnerabilidad calculado | v1 90.8% · v2 88.9% |

## ¿Discrimina mejor? (Gini de la curva de concentración, como en el análisis 1)

| Versión | k | Gini del índice | Gini solo del componente de vulnerabilidad | % de casos en el 10% de la exposición |
|---|---|---|---|---|
| v1 | 1 | 0.254 | 0.120 | 17.4% |
| v1 | 2 | 0.211 | 0.092 | 15.9% |
| v2 | 1 | 0.260 | 0.120 | 17.6% |
| v2 | 2 | 0.219 | 0.099 | 16.2% |

Diferencia media de Gini del índice (v2 − v1): +0.007.

## Cómo decidir

- Si el Spearman es alto (≥ 0.95) y el solape del top 500 también, la v1 era robusta a esta elección y se documenta como análisis de sensibilidad, sin cambiar `riesgo`.
- Si la v2 discrimina claramente mejor (Gini mayor en k = 1 **y** k = 2) y cubre más manzanas, hay motivo para adoptarla; hacerlo exige volver a correr `01_indice_riesgo.py` con las nuevas variables, el análisis 2 y el dashboard.
- Mejor Gini no implica mejor medida de riesgo: el Gini mide separación de **casos observados en el mismo censo**, y la v2 usa variables del mismo censo (escolaridad adulta) más cercanas a la respuesta.
- Los componentes de la v2 están correlacionados entre sí (escolaridad adulta y bienes de la vivienda), de modo que el componente pesa más a la dimensión socioeconómica general; es una decisión de contenido, no un resultado estadístico.
