# Análisis 1: concentración de la inasistencia y poder de discriminación del índice

Calculado el 2026-12-04 01:37 · 58,549 manzanas · bootstrap de 300 remuestras (semilla 2022).

## Método

Se ordenan las manzanas de mayor a menor puntaje y se acumula exposición (niños de 3 a 14 años) contra casos (no asisten). **Gini = 2·AUC − 1.** El índice no se reajusta en cada remuestra: el IC mide la variabilidad por la muestra de manzanas, no la incertidumbre de construir el índice. La tasa observada (techo) se ordena con los mismos datos que mide, por lo que sobreestima.

## Resultados

| Orden | Gini k=1 (IC 95%) | Gini k=2 (IC 95%) | % de casos en el 10% de la exposición (k=1 / k=2) | en el 20% (k=1 / k=2) |
|---|---|---|---|---|
| indice de riesgo | 0.254 (0.250–0.257) | 0.211 (0.208–0.214) | 17.4% / 15.9% | 32.5% / 29.8% |
| frecuencia suavizada | 0.369 (0.366–0.372) | 0.334 (0.331–0.336) | 23.9% / 22.0% | 41.0% / 38.4% |
| tasa observada (techo) | 0.404 | 0.358 | 26.1% / 23.4% | 43.0% / 39.5% |

Casos totales (niños que no asisten, suprimidos = 1 / 2): 121,536 / 166,548 sobre una exposición de 875,857 / 968,398.
El 10% de las manzanas con más casos concentra 45.5% (k=1) / 36.9% (k=2) de los casos; 35.1% / 35.1% de las manzanas no tienen casos.

## Cómo leerlo

- Un Gini positivo del índice indica que sus manzanas de mayor prioridad concentran más casos que su peso en la exposición; el valor de referencia es 0 (orden sin información).
- El índice mezcla lejanía y vulnerabilidad además de la frecuencia, así que **no se espera que alcance el Gini de la frecuencia suavizada**: la diferencia es el costo de priorizar con criterios de acceso.
- Los casos son conteos del censo 2020 con supresión; el rango k=1 a k=2 es la incertidumbre por dato oculto, no por muestreo.
- Concentración no implica causalidad: la curva describe dónde están los casos, no por qué.
