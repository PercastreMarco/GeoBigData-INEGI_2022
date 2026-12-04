# EDA de predictores de la inasistencia escolar

Calculado el 2026-12-03 23:24 · universo: manzanas con exposición ≥ 10 niños (30,355 con k = 1; 34,915 con k = 2).

## Método

Respuesta: tasa de inasistencia = no asisten / (asisten + no asisten), de 3 a 14 años. Cada variable se compara con ella con **Spearman** (robusto a asimetría y a valores atípicos). q es el valor p corregido por **Benjamini–Hochberg** sobre todas las variables probadas. Cobertura = % de manzanas del universo con la variable publicada (la supresión deja huecos). Se excluyen las variables que definen la respuesta. **Un ρ alto es asociación, no causa**, y variables muy correlacionadas entre sí cuentan la misma historia.

## Variables ordenadas por |ρ| (razones e índices primero)

| Variable | Qué es | ρ k=1 | ρ k=2 | ρ preesc. | ρ primaria | ρ secund. | q máx. | Cobertura |
|---|---|---|---|---|---|---|---|---|
| `EDU40_R` | % educación posbásica (15+) | -0.322 | -0.275 | -0.285 | -0.151 | -0.336 | 4.0e-300 | 99% |
| `EDU49_R` | grado promedio de escolaridad (15+) | -0.308 | -0.274 | -0.268 | -0.138 | -0.329 | 4.0e-300 | 100% |
| `EDU46_R` | % superior (25+) | -0.313 | -0.267 | -0.292 | -0.141 | -0.296 | 4.0e-300 | 83% |
| `VIV83_R` |  | -0.256 | -0.245 | -0.253 | -0.089 | -0.236 | 4.0e-300 | 74% |
| `VIV84_R` |  | -0.243 | -0.252 | -0.217 | -0.088 | -0.218 | 2.7e-280 | 70% |
| `VIV82_R` |  | -0.229 | -0.184 | -0.210 | -0.115 | -0.203 | 1.2e-243 | 94% |
| `ECO7_R` | % ocupada sin escolaridad | +0.253 | +0.155 | +0.214 | +0.175 | +0.279 | 4.5e-122 | 65% |
| `EDU43_R` | % media superior (18+) | -0.179 | -0.163 | -0.130 | -0.108 | -0.254 | 2.1e-195 | 97% |
| `ECO28_R` | % no económicamente activa | -0.077 | -0.054 | +0.002 | -0.031 | -0.070 | 1.3e-23 | 100% |
| `ECO1_R` | % económicamente activa | +0.073 | +0.053 | -0.005 | +0.027 | +0.065 | 7.1e-23 | 100% |
| `ECO25_R` | % desocupada | +0.084 | -0.009 | +0.082 | +0.085 | +0.089 | 1.8e-01 | 63% |
| `oferta_preescolar` |  | -0.028 | -0.035 | -0.036 | +0.032 | -0.012 | 1.8e-06 | 100% |
| `lejania_preescolar` |  | +0.025 | +0.027 | +0.030 | +0.001 | +0.005 | 1.5e-05 | 100% |
| `ECO4_R` | % ocupada | -0.044 | -0.002 | -0.053 | -0.035 | -0.049 | 7.6e-01 | 100% |
| `lejania_secundaria` |  | +0.014 | +0.029 | -0.019 | -0.001 | +0.040 | 1.8e-02 | 100% |
| `log_POB1` |  | +0.097 | -0.122 | +0.098 | +0.152 | +0.103 | 8.6e-64 | 100% |
| `oferta_secundaria` |  | +0.016 | +0.001 | -0.000 | +0.063 | +0.004 | 8.8e-01 | 100% |
| `lejania_primaria` |  | -0.004 | +0.014 | -0.018 | -0.015 | -0.013 | 4.8e-01 | 100% |
| `oferta_primaria` |  | +0.008 | -0.008 | +0.011 | +0.042 | +0.014 | 1.7e-01 | 100% |

### Variables absolutas (referencia; dependen del tamaño de la manzana)

| Variable | ρ k=1 | ρ k=2 | Cobertura |
|---|---|---|---|
| `POB1` | +0.097 | -0.122 | 100% |

## Colinealidad entre predictoras (|ρ| ≥ 0.70)

| Par | ρ |
|---|---|
| `ECO28_R` – `ECO1_R` | -1.00 |
| `EDU40_R` – `EDU49_R` | +0.95 |
| `EDU40_R` – `EDU46_R` | +0.91 |
| `EDU49_R` – `EDU46_R` | +0.91 |
| `oferta_preescolar` – `oferta_primaria` | +0.82 |
| `EDU46_R` – `VIV83_R` | +0.78 |
| `EDU49_R` – `VIV83_R` | +0.77 |
| `EDU40_R` – `VIV83_R` | +0.77 |
| `oferta_preescolar` – `oferta_secundaria` | +0.70 |

## Propuesta de predictoras para el GLM (análisis 4)

**Regla:** razón o índice, cobertura ≥ 70%, mismo signo en k = 1 y k = 2, q < 0.05 en ambos, y |ρ| < 0.8 con las ya elegidas (se recorre por |ρ| decreciente, máximo 10). Se incluyen siempre las tres lejanías (`lejania_*`, variable de interés del proyecto, sin importar su significancia) y `log_POB1` como control de tamaño.

| Variable | Qué es | ρ medio | VIF |
|---|---|---|---|
| `EDU40_R` | % educación posbásica (15+) | -0.299 | 3.86 |
| `VIV83_R` |  | -0.250 | 3.00 |
| `VIV82_R` |  | -0.206 | 1.56 |
| `EDU43_R` | % media superior (18+) | -0.171 | 1.53 |
| `ECO28_R` | % no económicamente activa | -0.065 | 1.04 |
| `oferta_preescolar` |  | -0.031 | 1.31 |
| `lejania_preescolar` |  | +0.026 | 3.12 |
| `lejania_secundaria` |  | +0.021 | 1.70 |
| `lejania_primaria` |  | +0.005 | 3.14 |
| `log_POB1` |  | -0.013 | 1.06 |

VIF > 5 sugiere colinealidad que infla la incertidumbre de los coeficientes; > 10, problema serio.

## Cómo leerlo

- El ranking responde a «qué se asocia más con la inasistencia», no a «qué la causa». La propuesta busca un conjunto poco redundante para el modelo.
- Una variable con ρ alto en un nivel y bajo en otro (columnas por nivel) puede ser relevante solo para ese nivel; el GLM puede ajustarse por nivel.
- Cobertura baja significa que el modelo perdería manzanas al exigir esa variable; se decide en el análisis 4 si se imputa o se excluye.
- Todo se calcula con k = 1 y k = 2; si el signo cambia entre ambos, la variable no se propone.
