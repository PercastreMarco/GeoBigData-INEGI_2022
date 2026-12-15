# Análisis 4 (sensibilidad): modelo binomial con variables de contexto por AGEB

Calculado el 2026-12-15 13:01. **El modelo oficial no cambia** (`glm_binomial.md`); esto prueba si agregar indicadores no educativos de la AGEB altera sus conclusiones.

## Selección de variables

Candidatos (13): marginación urbana CONAPO 2020 y rezago social CONEVAL 2020, solo indicadores **sin contenido educativo**. Se quitó, de uno en uno, el de mayor VIF mientras el máximo superara 5; las predictoras oficiales no se quitan.

| Descartada | VIF al descartarla |
|---|---|
| `i_nosan` (sin sanitario) | 12.12 |
| `i_nocomputadora` (sin computadora) | 12.07 |
| `OVSINT` (sin internet) | 6.5 |

**Se agregan (10):** `PSDSS` (sin derechohabiencia), `OVSDE` (sin drenaje/excusado), `OVSEE` (sin electricidad), `OVSAE` (sin agua entubada), `OVPT` (piso de tierra), `OVSREF` (sin refrigerador), `OVSCEL` (sin celular), `OVHAC` (hacinamiento), `i_nolav` (sin lavadora), `i_notelefono_fijo` (sin teléfono fijo).
Las manzanas con todas esas variables son 96.7% de las de la base. Las variables son de la AGEB (todas las manzanas de una AGEB comparten valor): asociación **ecológica**, no efecto por hogar.

## Variantes

- **oficial**: el modelo de `07_glm_binomial.py`.
- **oficial_muestra**: el mismo modelo sobre las manzanas con las variables nuevas (comparación justa).
- **ampliado**: oficial más las variables nuevas, errores por municipio.
- **ampliado_ageb**: igual, errores por AGEB.

## Preescolar, k = 1

| Variante | N manzanas | Reducción de devianza | AIC |
|---|---|---|---|
| oficial | 12,193 | 11.5% | 47,273 |
| oficial_muestra | 12,183 | 11.6% | 47,232 |
| ampliado | 12,183 | 12.2% | 47,110 |

Con la misma muestra, agregar las variables cambia el AIC en **-122** (negativo = mejor) y la reducción de devianza en **+0.6 puntos**.

| Variable | OR oficial (misma muestra) | OR ampliado | IC 95% ampliado (municipio) | IC 95% ampliado (AGEB) | q ampliado |
|---|---|---|---|---|---|
| `EDU40_R` | 0.727 | 0.759 | 0.735–0.784 | 0.727–0.792 | 5.5e-61 |
| `VIV83_R` | 0.964 | 0.969 | 0.944–0.995 | 0.936–1.003 | 6.7e-02 |
| `VIV82_R` | 0.961 | 0.967 | 0.934–1.001 | 0.944–0.990 | 1.3e-01 |
| `EDU43_R` | 1.105 | 1.089 | 1.070–1.108 | 1.063–1.115 | 9.1e-21 |
| `ECO28_R` | 0.955 | 0.975 | 0.947–1.003 | 0.956–0.994 | 1.5e-01 |
| `log_POB1` | 1.054 | 1.058 | 1.033–1.083 | 1.043–1.072 | 2.6e-05 |
| `oferta_preescolar` | 0.983 | 1.018 | 0.993–1.043 | 0.995–1.041 | 2.7e-01 |
| `lejos_preescolar` | 1.258 | 1.193 | 1.100–1.295 | 1.034–1.377 | 1.0e-04 |
| `PSDSS` (sin derechohabiencia) (nueva) | — | 1.009 | 0.974–1.045 | 0.986–1.033 | 7.4e-01 |
| `OVSDE` (sin drenaje/excusado) (nueva) | — | 0.975 | 0.943–1.009 | 0.945–1.007 | 2.7e-01 |
| `OVSEE` (sin electricidad) (nueva) | — | 0.993 | 0.975–1.011 | 0.973–1.013 | 5.7e-01 |
| `OVSAE` (sin agua entubada) (nueva) | — | 1.003 | 0.988–1.018 | 0.983–1.024 | 7.8e-01 |
| `OVPT` (piso de tierra) (nueva) | — | 0.974 | 0.938–1.012 | 0.952–0.997 | 2.7e-01 |
| `OVSREF` (sin refrigerador) (nueva) | — | 1.060 | 1.008–1.114 | 1.020–1.101 | 6.7e-02 |
| `OVSCEL` (sin celular) (nueva) | — | 0.981 | 0.948–1.015 | 0.957–1.007 | 3.9e-01 |
| `OVHAC` (hacinamiento) (nueva) | — | 0.994 | 0.919–1.075 | 0.961–1.028 | 8.8e-01 |
| `i_nolav` (sin lavadora) (nueva) | — | 1.005 | 0.950–1.063 | 0.973–1.038 | 8.8e-01 |
| `i_notelefono_fijo` (sin teléfono fijo) (nueva) | — | 1.066 | 1.008–1.128 | 1.028–1.106 | 6.7e-02 |

## Preescolar, k = 2

| Variante | N manzanas | Reducción de devianza | AIC |
|---|---|---|---|
| oficial | 14,900 | 8.6% | 51,114 |
| oficial_muestra | 14,877 | 8.6% | 51,049 |
| ampliado | 14,877 | 9.1% | 50,991 |

Con la misma muestra, agregar las variables cambia el AIC en **-57** (negativo = mejor) y la reducción de devianza en **+0.4 puntos**.

| Variable | OR oficial (misma muestra) | OR ampliado | IC 95% ampliado (municipio) | IC 95% ampliado (AGEB) | q ampliado |
|---|---|---|---|---|---|
| `EDU40_R` | 0.807 | 0.831 | 0.804–0.858 | 0.806–0.856 | 1.3e-28 |
| `VIV83_R` | 0.972 | 0.976 | 0.955–0.999 | 0.953–1.001 | 9.7e-02 |
| `VIV82_R` | 0.971 | 0.974 | 0.947–1.002 | 0.957–0.992 | 1.4e-01 |
| `EDU43_R` | 1.059 | 1.051 | 1.035–1.067 | 1.033–1.069 | 7.0e-10 |
| `ECO28_R` | 0.980 | 0.993 | 0.975–1.011 | 0.979–1.007 | 6.0e-01 |
| `log_POB1` | 0.970 | 0.971 | 0.963–0.980 | 0.961–0.982 | 1.1e-10 |
| `oferta_preescolar` | 1.004 | 1.022 | 1.002–1.043 | 1.005–1.040 | 8.8e-02 |
| `lejos_preescolar` | 1.207 | 1.156 | 1.080–1.238 | 1.043–1.282 | 1.3e-04 |
| `PSDSS` (sin derechohabiencia) (nueva) | — | 1.009 | 0.982–1.037 | 0.991–1.027 | 6.0e-01 |
| `OVSDE` (sin drenaje/excusado) (nueva) | — | 0.977 | 0.952–1.002 | 0.954–1.001 | 1.4e-01 |
| `OVSEE` (sin electricidad) (nueva) | — | 0.990 | 0.975–1.005 | 0.975–1.006 | 3.1e-01 |
| `OVSAE` (sin agua entubada) (nueva) | — | 1.004 | 0.992–1.016 | 0.987–1.021 | 6.0e-01 |
| `OVPT` (piso de tierra) (nueva) | — | 0.981 | 0.955–1.007 | 0.963–0.998 | 2.4e-01 |
| `OVSREF` (sin refrigerador) (nueva) | — | 1.047 | 1.007–1.088 | 1.016–1.079 | 7.6e-02 |
| `OVSCEL` (sin celular) (nueva) | — | 0.993 | 0.971–1.015 | 0.974–1.012 | 6.0e-01 |
| `OVHAC` (hacinamiento) (nueva) | — | 0.997 | 0.933–1.065 | 0.970–1.025 | 9.3e-01 |
| `i_nolav` (sin lavadora) (nueva) | — | 1.005 | 0.961–1.051 | 0.980–1.031 | 8.8e-01 |
| `i_notelefono_fijo` (sin teléfono fijo) (nueva) | — | 1.037 | 0.996–1.079 | 1.008–1.066 | 1.4e-01 |

## Primaria, k = 1

| Variante | N manzanas | Reducción de devianza | AIC |
|---|---|---|---|
| oficial | 21,330 | 3.4% | 43,002 |
| oficial_muestra | 21,261 | 3.4% | 42,933 |
| ampliado | 21,261 | 3.9% | 42,805 |

Con la misma muestra, agregar las variables cambia el AIC en **-128** (negativo = mejor) y la reducción de devianza en **+0.5 puntos**.

| Variable | OR oficial (misma muestra) | OR ampliado | IC 95% ampliado (municipio) | IC 95% ampliado (AGEB) | q ampliado |
|---|---|---|---|---|---|
| `EDU40_R` | 0.763 | 0.744 | 0.695–0.796 | 0.673–0.822 | 1.9e-16 |
| `VIV83_R` | 1.132 | 1.131 | 1.054–1.214 | 1.024–1.249 | 3.0e-03 |
| `VIV82_R` | 0.901 | 0.907 | 0.861–0.954 | 0.864–0.951 | 1.7e-03 |
| `EDU43_R` | 0.958 | 0.979 | 0.891–1.075 | 0.926–1.034 | 7.3e-01 |
| `ECO28_R` | 0.958 | 0.938 | 0.898–0.979 | 0.895–0.982 | 1.3e-02 |
| `log_POB1` | 1.000 | 1.001 | 0.969–1.033 | 0.971–1.032 | 9.6e-01 |
| `oferta_primaria` | 1.110 | 1.073 | 1.031–1.117 | 1.026–1.123 | 2.9e-03 |
| `lejos_primaria` | 1.665 | 1.555 | 1.132–2.137 | 1.191–2.031 | 1.9e-02 |
| `PSDSS` (sin derechohabiencia) (nueva) | — | 0.957 | 0.906–1.011 | 0.915–1.000 | 1.7e-01 |
| `OVSDE` (sin drenaje/excusado) (nueva) | — | 0.918 | 0.833–1.012 | 0.852–0.989 | 1.4e-01 |
| `OVSEE` (sin electricidad) (nueva) | — | 1.030 | 0.997–1.064 | 0.994–1.067 | 1.4e-01 |
| `OVSAE` (sin agua entubada) (nueva) | — | 1.032 | 1.002–1.062 | 1.000–1.064 | 7.8e-02 |
| `OVPT` (piso de tierra) (nueva) | — | 0.992 | 0.920–1.069 | 0.947–1.038 | 8.8e-01 |
| `OVSREF` (sin refrigerador) (nueva) | — | 1.079 | 0.968–1.204 | 1.003–1.161 | 2.4e-01 |
| `OVSCEL` (sin celular) (nueva) | — | 1.066 | 0.992–1.145 | 0.989–1.148 | 1.4e-01 |
| `OVHAC` (hacinamiento) (nueva) | — | 0.946 | 0.862–1.038 | 0.885–1.011 | 3.1e-01 |
| `i_nolav` (sin lavadora) (nueva) | — | 1.030 | 0.923–1.149 | 0.969–1.094 | 7.2e-01 |
| `i_notelefono_fijo` (sin teléfono fijo) (nueva) | — | 0.907 | 0.836–0.984 | 0.842–0.976 | 4.7e-02 |

## Primaria, k = 2

| Variante | N manzanas | Reducción de devianza | AIC |
|---|---|---|---|
| oficial | 21,671 | 2.9% | 57,844 |
| oficial_muestra | 21,598 | 2.9% | 57,703 |
| ampliado | 21,598 | 3.5% | 57,516 |

Con la misma muestra, agregar las variables cambia el AIC en **-186** (negativo = mejor) y la reducción de devianza en **+0.5 puntos**.

| Variable | OR oficial (misma muestra) | OR ampliado | IC 95% ampliado (municipio) | IC 95% ampliado (AGEB) | q ampliado |
|---|---|---|---|---|---|
| `EDU40_R` | 0.841 | 0.817 | 0.764–0.873 | 0.761–0.876 | 3.2e-08 |
| `VIV83_R` | 1.082 | 1.077 | 1.006–1.152 | 1.007–1.152 | 6.5e-02 |
| `VIV82_R` | 0.930 | 0.930 | 0.884–0.978 | 0.897–0.964 | 1.5e-02 |
| `EDU43_R` | 0.945 | 0.964 | 0.895–1.038 | 0.926–1.003 | 3.7e-01 |
| `ECO28_R` | 0.972 | 0.952 | 0.920–0.985 | 0.922–0.983 | 1.5e-02 |
| `log_POB1` | 0.869 | 0.869 | 0.852–0.887 | 0.848–0.890 | 2.2e-41 |
| `oferta_primaria` | 1.119 | 1.077 | 1.045–1.110 | 1.040–1.115 | 7.0e-06 |
| `lejos_primaria` | 1.537 | 1.447 | 1.098–1.909 | 1.170–1.790 | 2.3e-02 |
| `PSDSS` (sin derechohabiencia) (nueva) | — | 0.967 | 0.926–1.010 | 0.935–1.000 | 1.7e-01 |
| `OVSDE` (sin drenaje/excusado) (nueva) | — | 0.925 | 0.849–1.007 | 0.874–0.979 | 1.2e-01 |
| `OVSEE` (sin electricidad) (nueva) | — | 1.020 | 0.995–1.045 | 0.992–1.048 | 1.7e-01 |
| `OVSAE` (sin agua entubada) (nueva) | — | 1.033 | 1.006–1.060 | 1.008–1.059 | 3.7e-02 |
| `OVPT` (piso de tierra) (nueva) | — | 0.994 | 0.943–1.048 | 0.959–1.030 | 8.2e-01 |
| `OVSREF` (sin refrigerador) (nueva) | — | 1.058 | 0.980–1.143 | 0.999–1.121 | 1.9e-01 |
| `OVSCEL` (sin celular) (nueva) | — | 1.056 | 1.002–1.113 | 1.001–1.114 | 7.8e-02 |
| `OVHAC` (hacinamiento) (nueva) | — | 0.955 | 0.891–1.023 | 0.907–1.005 | 2.3e-01 |
| `i_nolav` (sin lavadora) (nueva) | — | 1.041 | 0.951–1.140 | 0.992–1.093 | 4.0e-01 |
| `i_notelefono_fijo` (sin teléfono fijo) (nueva) | — | 0.894 | 0.844–0.946 | 0.845–0.946 | 4.6e-04 |

## Secundaria, k = 1

| Variante | N manzanas | Reducción de devianza | AIC |
|---|---|---|---|
| oficial | 13,091 | 15.3% | 28,733 |
| oficial_muestra | 13,072 | 15.3% | 28,713 |
| ampliado | 13,072 | 16.1% | 28,580 |

Con la misma muestra, agregar las variables cambia el AIC en **-133** (negativo = mejor) y la reducción de devianza en **+0.8 puntos**.

| Variable | OR oficial (misma muestra) | OR ampliado | IC 95% ampliado (municipio) | IC 95% ampliado (AGEB) | q ampliado |
|---|---|---|---|---|---|
| `EDU40_R` | 0.563 | 0.590 | 0.530–0.656 | 0.538–0.646 | 3.0e-21 |
| `VIV83_R` | 1.090 | 1.082 | 1.016–1.151 | 1.000–1.169 | 3.5e-02 |
| `VIV82_R` | 0.962 | 0.955 | 0.908–1.004 | 0.918–0.993 | 1.4e-01 |
| `EDU43_R` | 0.904 | 0.923 | 0.887–0.960 | 0.876–0.972 | 1.8e-04 |
| `ECO28_R` | 0.862 | 0.868 | 0.829–0.909 | 0.839–0.898 | 1.4e-08 |
| `log_POB1` | 1.044 | 1.044 | 1.024–1.065 | 1.019–1.070 | 7.8e-05 |
| `oferta_secundaria` | 1.026 | 1.022 | 0.963–1.085 | 0.986–1.060 | 5.9e-01 |
| `lejos_secundaria` | 0.791 | 0.819 | 0.441–1.520 | 0.380–1.763 | 5.9e-01 |
| `PSDSS` (sin derechohabiencia) (nueva) | — | 0.998 | 0.952–1.046 | 0.962–1.034 | 9.2e-01 |
| `OVSDE` (sin drenaje/excusado) (nueva) | — | 0.927 | 0.894–0.960 | 0.898–0.957 | 9.6e-05 |
| `OVSEE` (sin electricidad) (nueva) | — | 1.006 | 0.964–1.050 | 0.974–1.040 | 8.1e-01 |
| `OVSAE` (sin agua entubada) (nueva) | — | 1.007 | 0.986–1.029 | 0.980–1.035 | 5.9e-01 |
| `OVPT` (piso de tierra) (nueva) | — | 0.965 | 0.911–1.023 | 0.930–1.002 | 4.2e-01 |
| `OVSREF` (sin refrigerador) (nueva) | — | 1.219 | 1.135–1.310 | 1.146–1.297 | 3.0e-07 |
| `OVSCEL` (sin celular) (nueva) | — | 1.014 | 0.972–1.058 | 0.961–1.070 | 5.9e-01 |
| `OVHAC` (hacinamiento) (nueva) | — | 1.030 | 0.966–1.100 | 0.979–1.085 | 5.9e-01 |
| `i_nolav` (sin lavadora) (nueva) | — | 0.960 | 0.865–1.065 | 0.905–1.019 | 5.9e-01 |
| `i_notelefono_fijo` (sin teléfono fijo) (nueva) | — | 0.905 | 0.823–0.995 | 0.847–0.968 | 9.0e-02 |

## Secundaria, k = 2

| Variante | N manzanas | Reducción de devianza | AIC |
|---|---|---|---|
| oficial | 14,049 | 11.5% | 40,097 |
| oficial_muestra | 14,022 | 11.5% | 40,032 |
| ampliado | 14,022 | 12.1% | 39,905 |

Con la misma muestra, agregar las variables cambia el AIC en **-127** (negativo = mejor) y la reducción de devianza en **+0.6 puntos**.

| Variable | OR oficial (misma muestra) | OR ampliado | IC 95% ampliado (municipio) | IC 95% ampliado (AGEB) | q ampliado |
|---|---|---|---|---|---|
| `EDU40_R` | 0.668 | 0.676 | 0.626–0.730 | 0.635–0.719 | 1.3e-22 |
| `VIV83_R` | 1.043 | 1.041 | 0.997–1.088 | 0.990–1.095 | 1.3e-01 |
| `VIV82_R` | 0.974 | 0.965 | 0.933–0.999 | 0.938–0.993 | 9.1e-02 |
| `EDU43_R` | 0.906 | 0.925 | 0.901–0.950 | 0.890–0.962 | 4.9e-08 |
| `ECO28_R` | 0.884 | 0.877 | 0.845–0.910 | 0.856–0.898 | 3.9e-11 |
| `log_POB1` | 0.864 | 0.859 | 0.847–0.872 | 0.843–0.876 | 4.5e-90 |
| `oferta_secundaria` | 1.038 | 1.026 | 0.980–1.074 | 0.999–1.053 | 4.2e-01 |
| `lejos_secundaria` | 0.786 | 0.803 | 0.470–1.373 | 0.390–1.653 | 5.9e-01 |
| `PSDSS` (sin derechohabiencia) (nueva) | — | 0.991 | 0.952–1.031 | 0.965–1.017 | 7.9e-01 |
| `OVSDE` (sin drenaje/excusado) (nueva) | — | 0.939 | 0.908–0.971 | 0.912–0.967 | 5.0e-04 |
| `OVSEE` (sin electricidad) (nueva) | — | 1.005 | 0.976–1.036 | 0.982–1.029 | 8.2e-01 |
| `OVSAE` (sin agua entubada) (nueva) | — | 1.000 | 0.980–1.021 | 0.981–1.019 | 9.8e-01 |
| `OVPT` (piso de tierra) (nueva) | — | 0.973 | 0.934–1.015 | 0.947–1.001 | 3.3e-01 |
| `OVSREF` (sin refrigerador) (nueva) | — | 1.141 | 1.081–1.205 | 1.091–1.194 | 6.9e-06 |
| `OVSCEL` (sin celular) (nueva) | — | 1.034 | 1.001–1.068 | 0.998–1.071 | 9.1e-02 |
| `OVHAC` (hacinamiento) (nueva) | — | 1.014 | 0.977–1.052 | 0.976–1.053 | 6.1e-01 |
| `i_nolav` (sin lavadora) (nueva) | — | 1.003 | 0.933–1.077 | 0.961–1.046 | 9.8e-01 |
| `i_notelefono_fijo` (sin teléfono fijo) (nueva) | — | 0.891 | 0.840–0.945 | 0.850–0.934 | 3.3e-04 |

## Cómo leerlo

- Si los OR de las predictoras oficiales casi no cambian entre *oficial_muestra* y *ampliado*, las conclusiones del modelo oficial son robustas a incluir el contexto de la AGEB.
- Un OR de una variable nueva con q < 0.05 indica asociación condicional con las demás; con pocas manzanas por AGEB y valores repetidos, los errores por AGEB (columna correspondiente) son la referencia más prudente.
- Una mejora pequeña del AIC o de la devianza significa que las variables nuevas aportan poco información adicional sobre la inasistencia.
- Son asociaciones a escala de AGEB; no son causales ni valen para un hogar.
