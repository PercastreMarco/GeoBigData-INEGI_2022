# Análisis 4: modelo binomial de la inasistencia escolar

Calculado el 2026-12-04 01:39 · 58,549 manzanas en la base · predictoras elegidas en `eda_variables.md`.

## Método

GLM **binomial con enlace logit** sobre (no asisten, asisten) de cada manzana, un modelo por nivel y por escenario de supresión (k = 1, 2). Las predictoras continuas se estandarizan: el **OR** es el cambio en los momios de no asistir por **+1 desviación estándar**. `lejos_*` es binaria (escuela del nivel a más de 2 radios) porque el análisis 3 mostró un umbral y no una relación lineal. Errores estándar **robustos por conglomerado de municipio**. Solo manzanas con al menos 5 niños del nivel y datos completos en las predictoras; por eso el modelo pierde manzanas con variables suprimidas (columna «% del universo»). Q = valor p corregido con Benjamini–Hochberg dentro de cada modelo.

## Preescolar, k = 1

N = 12,193 manzanas (72% del universo con ≥ 5 niños) · tasa observada 36.81% · reducción de devianza 11.5% · dispersión de Pearson 1.48

| Variable | OR | IC 95% | q |
|---|---|---|---|
| `EDU40_R` | 0.727 | 0.704–0.752 | 6.6e-79 |
| `EDU43_R` | 1.105 | 1.084–1.127 | 7.0e-23 |
| `lejos_preescolar` (binaria) | 1.259 | 1.149–1.379 | 1.9e-06 |
| `log_POB1` | 1.054 | 1.031–1.078 | 7.6e-06 |
| `ECO28_R` | 0.955 | 0.926–0.985 | 5.5e-03 |
| `VIV82_R` | 0.961 | 0.931–0.991 | 1.5e-02 |
| `VIV83_R` | 0.964 | 0.935–0.993 | 1.7e-02 |
| `oferta_preescolar` | 0.984 | 0.961–1.007 | 1.7e-01 |

## Preescolar, k = 2

N = 14,900 manzanas (70% del universo con ≥ 5 niños) · tasa observada 39.36% · reducción de devianza 8.6% · dispersión de Pearson 0.93

| Variable | OR | IC 95% | q |
|---|---|---|---|
| `EDU40_R` | 0.807 | 0.789–0.826 | 1.2e-74 |
| `log_POB1` | 0.970 | 0.963–0.978 | 2.3e-13 |
| `EDU43_R` | 1.059 | 1.042–1.076 | 6.5e-12 |
| `lejos_preescolar` (binaria) | 1.208 | 1.133–1.288 | 1.5e-08 |
| `VIV83_R` | 0.972 | 0.950–0.994 | 2.2e-02 |
| `VIV82_R` | 0.971 | 0.947–0.996 | 3.0e-02 |
| `ECO28_R` | 0.981 | 0.960–1.002 | 8.6e-02 |
| `oferta_preescolar` | 1.004 | 0.985–1.023 | 7.0e-01 |

## Primaria, k = 1

N = 21,330 manzanas (66% del universo con ≥ 5 niños) · tasa observada 4.13% · reducción de devianza 3.4% · dispersión de Pearson 1.77

| Variable | OR | IC 95% | q |
|---|---|---|---|
| `EDU40_R` | 0.764 | 0.716–0.814 | 1.7e-15 |
| `lejos_primaria` (binaria) | 1.665 | 1.347–2.057 | 9.7e-06 |
| `oferta_primaria` | 1.110 | 1.061–1.162 | 1.9e-05 |
| `VIV82_R` | 0.902 | 0.857–0.949 | 1.3e-04 |
| `VIV83_R` | 1.132 | 1.059–1.210 | 4.0e-04 |
| `ECO28_R` | 0.958 | 0.923–0.994 | 3.0e-02 |
| `EDU43_R` | 0.959 | 0.871–1.056 | 4.5e-01 |
| `log_POB1` | 1.003 | 0.964–1.043 | 9.0e-01 |

## Primaria, k = 2

N = 21,671 manzanas (66% del universo con ≥ 5 niños) · tasa observada 6.35% · reducción de devianza 2.9% · dispersión de Pearson 1.87

| Variable | OR | IC 95% | q |
|---|---|---|---|
| `log_POB1` | 0.870 | 0.848–0.893 | 1.5e-25 |
| `oferta_primaria` | 1.120 | 1.082–1.159 | 7.0e-10 |
| `EDU40_R` | 0.842 | 0.790–0.897 | 3.5e-07 |
| `lejos_primaria` (binaria) | 1.537 | 1.226–1.926 | 3.9e-04 |
| `VIV82_R` | 0.930 | 0.886–0.976 | 5.1e-03 |
| `VIV83_R` | 1.082 | 1.013–1.156 | 2.6e-02 |
| `ECO28_R` | 0.972 | 0.942–1.003 | 8.2e-02 |
| `EDU43_R` | 0.946 | 0.876–1.022 | 1.6e-01 |

## Secundaria, k = 1

N = 13,091 manzanas (72% del universo con ≥ 5 niños) · tasa observada 8.56% · reducción de devianza 15.3% · dispersión de Pearson 1.36

| Variable | OR | IC 95% | q |
|---|---|---|---|
| `EDU40_R` | 0.563 | 0.508–0.625 | 1.8e-26 |
| `ECO28_R` | 0.861 | 0.820–0.905 | 1.2e-08 |
| `EDU43_R` | 0.904 | 0.869–0.940 | 1.2e-06 |
| `log_POB1` | 1.046 | 1.021–1.070 | 3.7e-04 |
| `VIV83_R` | 1.090 | 1.032–1.152 | 3.4e-03 |
| `VIV82_R` | 0.962 | 0.911–1.016 | 2.2e-01 |
| `oferta_secundaria` | 1.027 | 0.962–1.096 | 4.9e-01 |
| `lejos_secundaria` (binaria) | 0.793 | 0.387–1.624 | 5.3e-01 |

## Secundaria, k = 2

N = 14,049 manzanas (70% del universo con ≥ 5 niños) · tasa observada 13.30% · reducción de devianza 11.5% · dispersión de Pearson 1.43

| Variable | OR | IC 95% | q |
|---|---|---|---|
| `log_POB1` | 0.864 | 0.848–0.880 | 2.6e-56 |
| `EDU40_R` | 0.668 | 0.619–0.721 | 2.3e-24 |
| `EDU43_R` | 0.905 | 0.880–0.930 | 3.5e-12 |
| `ECO28_R` | 0.884 | 0.850–0.919 | 9.2e-10 |
| `VIV83_R` | 1.041 | 1.001–1.084 | 7.4e-02 |
| `oferta_secundaria` | 1.038 | 0.992–1.087 | 1.4e-01 |
| `VIV82_R` | 0.976 | 0.945–1.008 | 1.7e-01 |
| `lejos_secundaria` (binaria) | 0.787 | 0.446–1.390 | 4.1e-01 |

## Calibración (k = 1): tasa predicha contra observada por decil de predicción

**Preescolar**

| Decil | Predicha | Observada | Niños |
|---|---|---|---|
| 1 | 20.59% | 20.29% | 9,207 |
| 2 | 27.50% | 27.49% | 9,766 |
| 3 | 31.63% | 31.68% | 10,173 |
| 4 | 34.30% | 34.11% | 10,363 |
| 5 | 36.35% | 36.61% | 10,738 |
| 6 | 38.07% | 38.76% | 11,437 |
| 7 | 39.56% | 39.86% | 11,703 |
| 8 | 41.02% | 41.44% | 13,063 |
| 9 | 42.56% | 42.08% | 14,091 |
| 10 | 45.31% | 44.79% | 16,661 |

**Primaria**

| Decil | Predicha | Observada | Niños |
|---|---|---|---|
| 1 | 2.35% | 2.80% | 21,753 |
| 2 | 2.74% | 2.62% | 24,281 |
| 3 | 3.05% | 2.87% | 25,197 |
| 4 | 3.39% | 3.41% | 26,634 |
| 5 | 3.72% | 3.72% | 28,424 |
| 6 | 4.04% | 3.87% | 30,293 |
| 7 | 4.38% | 4.45% | 31,911 |
| 8 | 4.75% | 4.62% | 34,055 |
| 9 | 5.24% | 5.00% | 32,951 |
| 10 | 6.25% | 6.65% | 32,066 |

**Secundaria**

| Decil | Predicha | Observada | Niños |
|---|---|---|---|
| 1 | 2.56% | 3.27% | 9,899 |
| 2 | 3.54% | 3.58% | 10,802 |
| 3 | 4.59% | 4.52% | 11,448 |
| 4 | 5.77% | 5.71% | 11,329 |
| 5 | 7.00% | 7.11% | 11,705 |
| 6 | 8.30% | 8.12% | 12,030 |
| 7 | 9.60% | 8.92% | 12,618 |
| 8 | 11.05% | 10.51% | 13,204 |
| 9 | 12.92% | 12.72% | 13,402 |
| 10 | 16.46% | 17.46% | 13,555 |

## Cómo leerlo

- OR < 1: a más de la variable, menores momios de no asistir; OR > 1, mayores. Es el efecto **condicional**: el de la variable con las demás fijas.
- La **dispersión de Pearson** mayor que 1 indica más variabilidad que la binomial pura (esperable: niños de una manzana se parecen); por eso los errores son robustos por municipio.
- La **reducción de devianza** es modesta por naturaleza: la inasistencia depende de factores del hogar que el censo por manzana no observa.
- La calibración compara tasas medias por decil; si predicha y observada se separan en los extremos, el modelo no captura la cola de mayor riesgo.
- **Asociación, no causa.** La falacia ecológica aplica: lo que vale entre manzanas no tiene por qué valer para un hogar concreto.
- Comparar k = 1 con k = 2 muestra cuánto depende cada coeficiente de lo que se supone sobre los datos suprimidos.
