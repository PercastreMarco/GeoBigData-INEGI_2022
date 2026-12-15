# EDA de contexto por AGEB: marginación (CONAPO) y rezago social (CONEVAL)

Calculado el 2026-12-15 11:34. Unidad: AGEB urbana con al menos 30 niños de 3 a 14 años (2,002 de 2,935; 2,002 con IMU y 2,002 con GRS). Tasa = casos / niños de la AGEB (valor suprimido = 1; con 2 en la columna k=2).

Asociaciones a escala de AGEB: **no son efectos causales ni valen para un hogar** (falacia ecológica).

## 1. Grados entre los niños

| Grado | AGEB (IMU) | % niños (IMU) | AGEB (GRS) | % niños (GRS) |
|---|---|---|---|---|
| Muy bajo | 405 | 13.8% | 396 | 9.6% |
| Bajo | 598 | 29.4% | 696 | 32.0% |
| Medio | 694 | 36.7% | 1,289 | 49.6% |
| Alto | 359 | 15.9% | 487 | 8.4% |
| Muy alto | 158 | 3.5% | 67 | 0.4% |
| sin dato | 721 | 0.6% | 0 | 0.0% |

## 2. Asociación con la tasa de inasistencia por AGEB (Spearman, q de Benjamini–Hochberg)

Marginación: un `IM_2020` **mayor** significa **menor** marginación; por eso su correlación con la inasistencia es negativa. ★ = contiene contenido educativo (no usar como predictora).

| Fuente | Variable | ρ (k=1) | q (k=1) | ρ (k=2) | q (k=2) | n |
|---|---|---|---|---|---|---|
| IMU (CONAPO) | P6A14NAE ★ | 0.79 | 0 | 0.83 | 0 | 2,002 |
| GRS (CONEVAL) | i_asistesc_015a24 ★ | 0.65 | 3.73e-237 | 0.62 | 6.63e-213 | 2,002 |
| IMU (CONAPO) | IM_2020 ★ | -0.63 | 1.06e-220 | -0.63 | 4.99e-224 | 2,002 |
| GRS (CONEVAL) | i_nocomputadora | 0.50 | 3.55e-129 | 0.50 | 2.73e-124 | 2,002 |
| IMU (CONAPO) | SBASC ★ | 0.50 | 8.59e-128 | 0.51 | 7.61e-130 | 2,002 |
| IMU (CONAPO) | OVHAC | 0.49 | 5.74e-122 | 0.46 | 4.66e-107 | 2,002 |
| IMU (CONAPO) | OVSREF | 0.48 | 5.31e-114 | 0.45 | 4.02e-99 | 2,002 |
| IMU (CONAPO) | OVSINT | 0.47 | 1.09e-112 | 0.46 | 1.57e-106 | 2,002 |
| GRS (CONEVAL) | i_nolav | 0.41 | 1.74e-83 | 0.40 | 1.35e-75 | 2,002 |
| GRS (CONEVAL) | i_notelefono_fijo | 0.40 | 1.7e-76 | 0.37 | 2.15e-67 | 2,002 |
| GRS (CONEVAL) | i_analf ★ | 0.38 | 5.58e-70 | 0.38 | 7.17e-71 | 2,002 |
| IMU (CONAPO) | OVSCEL | 0.34 | 9.3e-55 | 0.35 | 6.88e-57 | 2,002 |
| IMU (CONAPO) | OVPT | 0.32 | 4.28e-48 | 0.32 | 2.02e-49 | 2,002 |
| IMU (CONAPO) | OVSAE | 0.32 | 4.28e-48 | 0.30 | 1.53e-41 | 2,002 |
| IMU (CONAPO) | OVSEE | 0.23 | 4.5e-26 | 0.22 | 3.47e-23 | 2,002 |
| GRS (CONEVAL) | i_nosan | 0.19 | 1.06e-17 | 0.19 | 1.34e-17 | 2,002 |
| IMU (CONAPO) | OVSDE | 0.18 | 3.97e-16 | 0.18 | 6.48e-16 | 2,002 |
| IMU (CONAPO) | PSDSS | 0.14 | 6.49e-10 | 0.14 | 5.58e-10 | 2,002 |

## 3. Solapamiento con las predictoras actuales (ρ de Spearman entre AGEB)

| Indicador | EDU40_R | EDU43_R | ECO28_R | VIV82_R | VIV83_R |
|---|---|---|---|---|---|
| IM_2020 | 0.90 | 0.67 | -0.13 | 0.65 | 0.79 |
| PSDSS | -0.19 | -0.19 | -0.08 | -0.02 | -0.11 |
| OVSDE | -0.43 | -0.34 | 0.24 | -0.32 | -0.43 |
| OVSEE | -0.40 | -0.22 | 0.08 | -0.28 | -0.36 |
| OVSAE | -0.51 | -0.35 | 0.03 | -0.38 | -0.43 |
| OVPT | -0.56 | -0.43 | 0.18 | -0.40 | -0.54 |
| OVSREF | -0.76 | -0.46 | 0.06 | -0.56 | -0.71 |
| OVSINT | -0.85 | -0.50 | 0.14 | -0.79 | -0.85 |
| OVSCEL | -0.62 | -0.46 | 0.34 | -0.51 | -0.58 |
| OVHAC | -0.82 | -0.49 | 0.06 | -0.62 | -0.76 |

Un |ρ| mayor que 0.8 con una predictora ya presente sugiere que la variable nueva repite información; confirmar con VIF antes de agregarla al modelo.

## 4. Circularidad

- `IM_2020` vs tasa: ρ = -0.63; `IM_2020` vs `SBASC` (sin educación básica): -0.90; vs `P6A14NAE`: -0.61.
- Compuesto de los componentes **no educativos** (promedio de percentiles) vs tasa: ρ = 0.48; vs `IM_2020`: -0.89.
- Lectura: si el índice completo se asocia mucho más con la tasa que el compuesto no educativo, la diferencia viene del contenido educativo del índice.

## 5. Validación externa de nuestra tasa

- Spearman entre nuestra tasa por AGEB y `P6A14NAE` (6 a 14 años que no asisten, CONAPO): ρ = 0.79 (k=1) y 0.83 (k=2), n = 2,002.
- Niveles: nuestra tasa media 13.9% (k=1) y 17.2% (k=2), de 3 a 14 años; `P6A14NAE` ponderado 6.9%, de 6 a 14 años. No son directamente comparables en nivel.

## 6. Índice de prioridad v1 por grado de marginación

| Grado | AGEB | Mediana del índice v1 |
|---|---|---|
| Muy bajo | 369 | 0.46 |
| Bajo | 560 | 0.50 |
| Medio | 630 | 0.59 |
| Alto | 314 | 0.68 |
| Muy alto | 129 | 0.73 |

ρ (índice v1, IM_2020) = -0.70; Kruskal–Wallis entre grados: p = 4.289141263233345e-198.

## Decisiones que salen de este EDA

- Predictoras candidatas: los componentes **sin ★** con q < 0.05 y |ρ| < 0.8 respecto de las predictoras actuales.
- `IM_2020`, `GM_2020`, `grs`, `P6A14NAE` y `SBASC`: solo validación o descripción de perfiles, nunca predictoras.
- Si se agregan al modelo binomial, agrupar los errores estándar por AGEB (además de municipio) y reportar la cobertura de la unión.
