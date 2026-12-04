# Análisis 3: inasistencia según la distancia a la escuela más cercana

Calculado el 2026-12-04 01:38 · bootstrap de 300 remuestras de manzanas (semilla 2022).

## Método

Distancia en línea recta a la escuela más cercana **del mismo nivel**, expresada en múltiplos del radio de cobertura (1 km preescolar y primaria, 3 km secundaria). Tasa de cada banda = casos / exposición del nivel. **IC de Wilson** supone niños independientes, por lo que queda estrecho; el **IC bootstrap por manzana** respeta que los niños de una misma manzana se parecen y es el que se debe citar. Spearman y Kruskal–Wallis usan manzanas con al menos 5 niños del nivel.

## Resultados con dato suprimido = 1

| Nivel | Manzanas | Spearman ρ (tasa–distancia) | Kruskal–Wallis ε² entre bandas | Sin distancia calculable |
|---|---|---|---|---|
| preescolar | 46,388 | +0.030 (p = 9.6e-05) | 0.003 | 0 |
| primaria | 50,447 | -0.015 (p = 6.4e-03) | 0.001 | 0 |
| secundaria | 46,271 | +0.040 (p = 8.6e-08) | 0.001 | 0 |

**Preescolar, k = 1**

| Banda (radios) | Manzanas | Exposición | Tasa | IC95 Wilson | IC95 bootstrap |
|---|---|---|---|---|---|
| ≤ 0.5 radio | 33,101 | 155,917 | 37.20% | 36.96–37.44% | 36.91–37.51% |
| 0.5–1 | 10,320 | 46,052 | 38.21% | 37.77–38.66% | 37.69–38.71% |
| 1–2 | 2,057 | 9,301 | 35.38% | 34.42–36.36% | 34.12–36.76% |
| > 2 | 910 | 4,702 | 43.58% | 42.17–45.00% | 41.98–45.13% |

Tasa por banda dentro de terciles de vulnerabilidad económica (baja / media / alta):

| Banda | Baja | Media | Alta |
|---|---|---|---|
| ≤ 0.5 radio | 28.52% | 36.68% | 41.68% |
| 0.5–1 | 28.15% | 38.47% | 43.78% |
| 1–2 | 26.17% | 40.02% | 46.59% |
| > 2 | 30.64% | 46.26% | 48.95% |

**Primaria, k = 1**

| Banda (radios) | Manzanas | Exposición | Tasa | IC95 Wilson | IC95 bootstrap |
|---|---|---|---|---|---|
| ≤ 0.5 radio | 31,501 | 294,301 | 4.40% | 4.33–4.47% | 4.29–4.49% |
| 0.5–1 | 14,339 | 113,987 | 4.20% | 4.09–4.32% | 4.04–4.36% |
| 1–2 | 3,417 | 24,727 | 4.23% | 3.99–4.49% | 3.92–4.54% |
| > 2 | 1,190 | 10,228 | 5.87% | 5.43–6.34% | 5.32–6.51% |

Tasa por banda dentro de terciles de vulnerabilidad económica (baja / media / alta):

| Banda | Baja | Media | Alta |
|---|---|---|---|
| ≤ 0.5 radio | 3.10% | 4.23% | 5.13% |
| 0.5–1 | 3.04% | 3.96% | 5.16% |
| 1–2 | 3.34% | 4.37% | 5.16% |
| > 2 | 4.44% | 6.39% | 6.67% |

**Secundaria, k = 1**

| Banda (radios) | Manzanas | Exposición | Tasa | IC95 Wilson | IC95 bootstrap |
|---|---|---|---|---|---|
| ≤ 0.5 radio | 42,016 | 199,315 | 9.63% | 9.50–9.76% | 9.46–9.80% |
| 0.5–1 | 3,352 | 14,021 | 11.43% | 10.91–11.96% | 10.74–12.15% |
| 1–2 | 754 | 2,826 | 12.60% | 11.42–13.87% | 11.16–14.14% |
| > 2 | 149 | 480 | 11.25% | 8.73–14.39% | 8.47–14.86% |

Tasa por banda dentro de terciles de vulnerabilidad económica (baja / media / alta):

| Banda | Baja | Media | Alta |
|---|---|---|---|
| ≤ 0.5 radio | 4.82% | 8.33% | 13.34% |
| 0.5–1 | 4.39% | 9.73% | 17.34% |
| 1–2 | 3.26% | 15.33% | 16.26% |
| > 2 | 0.00% | 3.70% | 14.37% |

## Resultados con dato suprimido = 2

| Nivel | Manzanas | Spearman ρ (tasa–distancia) | Kruskal–Wallis ε² entre bandas | Sin distancia calculable |
|---|---|---|---|---|
| preescolar | 46,388 | +0.025 (p = 3.1e-04) | 0.003 | 0 |
| primaria | 50,447 | -0.009 (p = 1.1e-01) | 0.001 | 0 |
| secundaria | 46,271 | +0.050 (p = 2.5e-12) | 0.002 | 0 |

**Preescolar, k = 2**

| Banda (radios) | Manzanas | Exposición | Tasa | IC95 Wilson | IC95 bootstrap |
|---|---|---|---|---|---|
| ≤ 0.5 radio | 33,101 | 185,506 | 39.42% | 39.20–39.64% | 39.21–39.67% |
| 0.5–1 | 10,320 | 55,515 | 40.07% | 39.66–40.48% | 39.66–40.52% |
| 1–2 | 2,057 | 11,180 | 37.57% | 36.67–38.47% | 36.51–38.61% |
| > 2 | 910 | 5,484 | 44.02% | 42.71–45.34% | 42.65–45.31% |

Tasa por banda dentro de terciles de vulnerabilidad económica (baja / media / alta):

| Banda | Baja | Media | Alta |
|---|---|---|---|
| ≤ 0.5 radio | 32.72% | 39.37% | 43.08% |
| 0.5–1 | 31.75% | 40.49% | 44.71% |
| 1–2 | 29.97% | 41.25% | 47.07% |
| > 2 | 32.89% | 46.46% | 48.98% |

**Primaria, k = 2**

| Banda (radios) | Manzanas | Exposición | Tasa | IC95 Wilson | IC95 bootstrap |
|---|---|---|---|---|---|
| ≤ 0.5 radio | 31,501 | 306,866 | 6.59% | 6.51–6.68% | 6.47–6.72% |
| 0.5–1 | 14,339 | 120,120 | 6.41% | 6.28–6.55% | 6.23–6.60% |
| 1–2 | 3,417 | 26,212 | 6.46% | 6.16–6.76% | 6.05–6.86% |
| > 2 | 1,190 | 10,758 | 8.22% | 7.71–8.75% | 7.55–8.92% |

Tasa por banda dentro de terciles de vulnerabilidad económica (baja / media / alta):

| Banda | Baja | Media | Alta |
|---|---|---|---|
| ≤ 0.5 radio | 5.20% | 6.45% | 7.36% |
| 0.5–1 | 5.12% | 6.15% | 7.47% |
| 1–2 | 5.41% | 6.32% | 7.82% |
| > 2 | 6.56% | 8.93% | 9.07% |

**Secundaria, k = 2**

| Banda (radios) | Manzanas | Exposición | Tasa | IC95 Wilson | IC95 bootstrap |
|---|---|---|---|---|---|
| ≤ 0.5 radio | 42,016 | 226,436 | 13.64% | 13.50–13.79% | 13.46–13.81% |
| 0.5–1 | 3,352 | 16,353 | 15.21% | 14.67–15.77% | 14.55–15.81% |
| 1–2 | 754 | 3,382 | 16.91% | 15.69–18.21% | 15.39–18.46% |
| > 2 | 149 | 586 | 15.70% | 12.98–18.87% | 12.41–19.07% |

Tasa por banda dentro de terciles de vulnerabilidad económica (baja / media / alta):

| Banda | Baja | Media | Alta |
|---|---|---|---|
| ≤ 0.5 radio | 7.70% | 12.60% | 17.90% |
| 0.5–1 | 6.69% | 14.56% | 21.69% |
| 1–2 | 5.13% | 21.64% | 21.24% |
| > 2 | 0.00% | 6.21% | 19.52% |

## Cómo leerlo

- Una banda con tasa mayor y un IC bootstrap que no se traslapa con el de la banda cercana es evidencia de asociación con la lejanía; un Spearman cercano a 0 con p chico solo indica que, con decenas de miles de manzanas, cualquier asociación es detectable: se interpreta ρ y ε², no p.
- **La distancia no se asigna al azar**: las manzanas lejanas suelen ser periferia con más vulnerabilidad. La tabla por terciles sirve para ver si la diferencia entre bandas se mantiene a igual vulnerabilidad; si desaparece, la lejanía era un indicador de pobreza.
- Es distancia en línea recta, no tiempo de viaje, y no distingue escuela pública de privada ni la capacidad de la escuela.
- Es descriptivo y transversal (censo 2020, DENUE 2022): no se afirma que acercar una escuela reduzca la inasistencia.
