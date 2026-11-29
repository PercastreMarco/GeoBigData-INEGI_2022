# Catálogo de variables disponibles (SCINCE 2020 y DENUE)

Generado el 29/11/2026 con `scripts/07_catalogo_variables.py` a partir de los Parquet de INEGI en `data/raw/`. Las descripciones verificadas viven en `config/descripciones_variables.yaml`; se amplían ahí y se vuelve a generar este archivo.

Este catálogo describe lo que **hay** en los archivos (Aguascalientes). Para elegir variables de un análisis, ver `casos/fase1_aguascalientes/config.yaml` (`variables`).

## 1. SCINCE 2020 (11_GTO)

Fuente: `data/raw/SCINCE_Parquets/11_GTO.parquet`. **65,945 manzanas** y **617 variables numéricas** (más `CVEGEO`, `OID` y la geometría).

Convención: un código terminado en `_R` es el indicador **relativo** (porcentaje); el mismo código sin `_R` es el **absoluto** (conteo). Los porcentajes se verifican con el rango observado de los valores válidos (máximo ≤ 100).

**Valores negativos.** En estos archivos los datos suprimidos o no aplicables no vienen como nulos sino como **números negativos** (p. ej. -8). Aquí `Válida` es el % de manzanas con valor >= 0, `Negativa` el % con código negativo, y mín/media/máx se calculan solo con valores válidos. El análisis actual trata nulos y negativos como 0 (celda 26 del notebook), así que esas manzanas entran al KMeans con 0. El significado de cada código negativo está pendiente de confirmar con la fuente oficial (ver 1.3).

### 1.1 Resumen por prefijo

| Prefijo | Tema (inferido) | Variables | Absolutas | Relativas (_R) | Solo relativa |
|---|---|---:|---:|---:|---:|
| `POB` | Población (incluye grupos de edad, sexo y otros indicadores demográficos) | 257 | 124 | 133 | 10 |
| `VIV` | Vivienda | 115 | 58 | 57 | 2 |
| `ECO` | Características económicas | 46 | 23 | 23 | 0 |
| `DISC` | Discapacidad | 40 | 20 | 20 | 0 |
| `EDU` | Educación | 35 | 16 | 19 | 3 |
| `MIG` | Migración | 30 | 15 | 15 | 0 |
| `HOGAR` | Hogares censales | 26 | 14 | 12 | 0 |
| `SALUD` | Servicios de salud | 20 | 10 | 10 | 0 |
| `INDI` | Etnicidad (población indígena) | 16 | 8 | 8 | 0 |
| `AFRO` | Etnicidad (población afrodescendiente) | 12 | 6 | 6 | 0 |
| `RELIG` | Religión | 8 | 4 | 4 | 0 |
| `SCONY` | Situación conyugal | 8 | 4 | 4 | 0 |
| `FEC` | Fecundidad | 3 | 0 | 3 | 3 |
| `MOR` | Mortalidad | 1 | 0 | 1 | 1 |

### 1.2 Todas las variables

`Válida` = % de manzanas con valor >= 0; `Negativa` = % con código negativo (suprimido). `Usada` marca las variables que usa el análisis actual (`casos/fase1_aguascalientes/config.yaml`). Descripción `pendiente` = aún sin verificar con la fuente oficial.

| Código | Tipo | Descripción | Válida | Negativa | Mín | Media | Máx | Usada |
|---|---|---|---:|---:|---:|---:|---:|:---:|
| `AFRO1` | absoluto | pendiente | 68.0% | 32.0% | 0.0 | 1.8 | 399.0 |  |
| `AFRO1_R` | relativo (%) | pendiente | 68.0% | 32.0% | 0.0 | 1.9 | 100.0 |  |
| `AFRO2` | absoluto | pendiente | 70.2% | 29.8% | 0.0 | 0.8 | 196.0 |  |
| `AFRO2_R` | relativo (%) | pendiente | 70.2% | 29.8% | 0.0 | 1.6 | 100.0 |  |
| `AFRO3` | absoluto | pendiente | 69.5% | 30.5% | 0.0 | 0.8 | 203.0 |  |
| `AFRO3_R` | relativo (%) | pendiente | 69.5% | 30.5% | 0.0 | 1.6 | 100.0 |  |
| `AFRO4` | absoluto | pendiente | 76.9% | 23.1% | 0.0 | 0.3 | 112.0 |  |
| `AFRO4_R` | relativo (%) | pendiente | 76.9% | 23.1% | 0.0 | 1.0 | 100.0 |  |
| `AFRO5` | absoluto | pendiente | 68.1% | 31.9% | 0.0 | 1.1 | 252.0 |  |
| `AFRO5_R` | relativo (%) | pendiente | 68.1% | 31.9% | 0.0 | 1.8 | 100.0 |  |
| `AFRO6` | absoluto | pendiente | 75.5% | 24.5% | 0.0 | 0.1 | 54.0 |  |
| `AFRO6_R` | relativo (%) | pendiente | 75.5% | 24.5% | 0.0 | 0.7 | 100.0 |  |
| `DISC1` | absoluto | pendiente | 55.6% | 44.4% | 0.0 | 4.6 | 95.0 |  |
| `DISC1_R` | relativo (%) | pendiente | 55.6% | 44.4% | 0.0 | 4.4 | 62.5 |  |
| `DISC2` | absoluto | pendiente | 52.5% | 47.5% | 0.0 | 2.2 | 48.0 |  |
| `DISC2_R` | relativo (%) | pendiente | 52.5% | 47.5% | 0.0 | 3.7 | 62.5 |  |
| `DISC3` | absoluto | pendiente | 51.3% | 48.7% | 0.0 | 1.8 | 48.0 |  |
| `DISC3_R` | relativo (%) | pendiente | 51.3% | 48.7% | 0.0 | 3.1 | 60.0 |  |
| `DISC4` | absoluto | pendiente | 63.6% | 36.4% | 0.0 | 0.2 | 35.0 |  |
| `DISC4_R` | relativo (%) | pendiente | 63.6% | 36.4% | 0.0 | 0.4 | 55.6 |  |
| `DISC5` | absoluto | pendiente | 53.2% | 46.8% | 0.0 | 1.5 | 53.0 |  |
| `DISC5_R` | relativo (%) | pendiente | 53.2% | 46.8% | 0.0 | 2.0 | 66.7 |  |
| `DISC6` | absoluto | pendiente | 54.9% | 45.1% | 0.0 | 1.9 | 71.0 |  |
| `DISC6_R` | relativo (%) | pendiente | 54.9% | 45.1% | 0.0 | 10.8 | 100.0 |  |
| `DISC7` | absoluto | pendiente | 52.9% | 47.1% | 0.0 | 2.0 | 58.0 |  |
| `DISC7_R` | relativo (%) | pendiente | 52.9% | 47.1% | 0.0 | 22.5 | 100.0 |  |
| `DISC8` | absoluto | pendiente | 54.5% | 45.5% | 0.0 | 1.6 | 54.0 |  |
| `DISC8_R` | relativo (%) | pendiente | 54.5% | 45.5% | 0.0 | 17.1 | 100.0 |  |
| `DISC9` | absoluto | pendiente | 59.0% | 41.0% | 0.0 | 0.3 | 32.0 |  |
| `DISC9_R` | relativo (%) | pendiente | 59.0% | 41.0% | 0.0 | 2.7 | 100.0 |  |
| `DISC10` | absoluto | pendiente | 57.3% | 42.7% | 0.0 | 0.5 | 32.0 |  |
| `DISC10_R` | relativo (%) | pendiente | 57.3% | 42.7% | 0.0 | 4.2 | 100.0 |  |
| `DISC11` | absoluto | pendiente | 57.2% | 42.8% | 0.0 | 0.5 | 45.0 |  |
| `DISC11_R` | relativo (%) | pendiente | 57.2% | 42.8% | 0.0 | 4.4 | 100.0 |  |
| `DISC12` | absoluto | pendiente | 58.1% | 41.9% | 0.0 | 0.4 | 34.0 |  |
| `DISC12_R` | relativo (%) | pendiente | 58.1% | 41.9% | 0.0 | 3.6 | 100.0 |  |
| `DISC13` | absoluto | pendiente | 53.1% | 46.9% | 0.0 | 0.8 | 49.0 |  |
| `DISC13_R` | relativo (%) | pendiente | 53.1% | 46.9% | 0.0 | 0.6 | 80.0 |  |
| `DISC14` | absoluto | pendiente | 81.1% | 18.9% | 0.0 | 70.4 | 1,042.0 |  |
| `DISC14_R` | relativo, NO es % (máx > 100) | pendiente | 81.1% | 18.9% | 0.0 | 85.5 | 118.2 |  |
| `DISC15` | absoluto | pendiente | 64.2% | 35.8% | 0.0 | 9.7 | 198.0 |  |
| `DISC15_R` | relativo (%) | pendiente | 64.2% | 35.8% | 0.0 | 10.8 | 75.0 |  |
| `DISC16` | absoluto | pendiente | 57.2% | 42.8% | 0.0 | 5.5 | 108.0 |  |
| `DISC16_R` | relativo (%) | pendiente | 57.2% | 42.8% | 0.0 | 10.8 | 100.0 |  |
| `DISC17` | absoluto | pendiente | 55.1% | 44.9% | 0.0 | 4.7 | 95.0 |  |
| `DISC17_R` | relativo (%) | pendiente | 55.1% | 44.9% | 0.0 | 9.5 | 100.0 |  |
| `DISC18` | absoluto | pendiente | 57.8% | 42.2% | 0.0 | 0.5 | 31.0 |  |
| `DISC18_R` | relativo (%) | pendiente | 57.8% | 42.2% | 0.0 | 1.4 | 100.0 |  |
| `DISC19` | absoluto | pendiente | 58.6% | 41.4% | 0.0 | 5.8 | 150.0 |  |
| `DISC19_R` | relativo (%) | pendiente | 58.6% | 41.4% | 0.0 | 9.6 | 100.0 |  |
| `DISC20` | absoluto | pendiente | 54.7% | 45.3% | 0.0 | 3.2 | 80.0 |  |
| `DISC20_R` | relativo (%) | pendiente | 54.7% | 45.3% | 0.0 | 20.0 | 100.0 |  |
| `ECO1` | absoluto | pendiente | 80.8% | 19.2% | 0.0 | 41.9 | 598.0 |  |
| `ECO1_R` | relativo (%) | Porcentaje de población de 12 años y más económicamente activa (relativo, % de la población de 12 años y más) | 80.8% | 19.2% | 0.0 | 63.7 | 100.0 | sí |
| `ECO2` | absoluto | pendiente | 75.9% | 24.1% | 0.0 | 18.7 | 281.0 |  |
| `ECO2_R` | relativo (%) | Porcentaje de población femenina de 12 años y más económicamente activa (relativo, % de la población femenina de 12 años y más) | 75.9% | 24.1% | 0.0 | 52.6 | 100.0 |  |
| `ECO3` | absoluto | pendiente | 79.6% | 20.4% | 0.0 | 24.6 | 341.0 |  |
| `ECO3_R` | relativo (%) | Porcentaje de población masculina de 12 años y más económicamente activa (relativo, % de la población masculina de 12 años y más) | 79.6% | 20.4% | 0.0 | 77.3 | 100.0 |  |
| `ECO4` | absoluto | pendiente | 80.8% | 19.2% | 0.0 | 41.1 | 595.0 |  |
| `ECO4_R` | relativo (%) | Porcentaje de población de 12 años y más ocupada (relativo, % de la población económicamente activa) | 80.8% | 19.2% | 0.0 | 98.0 | 100.0 | sí |
| `ECO5` | absoluto | pendiente | 75.8% | 24.2% | 0.0 | 18.5 | 280.0 |  |
| `ECO5_R` | relativo (%) | Porcentaje de población femenina de 12 años y más ocupada (relativo, % de la población femenina económicamente activa) | 75.8% | 24.2% | 0.0 | 97.7 | 100.0 |  |
| `ECO6` | absoluto | pendiente | 79.5% | 20.5% | 0.0 | 24.0 | 333.0 |  |
| `ECO6_R` | relativo (%) | Porcentaje de población masculina de 12 años y más ocupada (relativo, % de la población masculina económicamente activa) | 79.5% | 20.5% | 0.0 | 97.5 | 100.0 |  |
| `ECO7` | absoluto | pendiente | 57.1% | 42.9% | 0.0 | 1.2 | 44.0 |  |
| `ECO7_R` | relativo (%) | Porcentaje de población de 12 años y más ocupada sin escolaridad (relativo, % de la población de 12 años y más ocupada) | 57.1% | 42.9% | 0.0 | 2.0 | 100.0 | sí |
| `ECO10` | absoluto | pendiente | 64.4% | 35.6% | 0.0 | 9.5 | 201.0 |  |
| `ECO10_R` | relativo (%) | Porcentaje de población de 12 años y más ocupada con al menos un grado aprobado en educación primaria (relativo, % de la población de 12 años y más ocupada) | 64.4% | 35.6% | 0.0 | 20.9 | 100.0 |  |
| `ECO13` | absoluto | pendiente | 53.4% | 46.6% | 0.0 | 1.3 | 38.0 |  |
| `ECO13_R` | relativo (%) | Porcentaje de población de 12 años y más ocupada con secundaria o equivalente incompleta (relativo, % de la población de 12 años y más ocupada) | 53.4% | 46.6% | 0.0 | 2.0 | 64.7 |  |
| `ECO16` | absoluto | pendiente | 69.7% | 30.3% | 0.0 | 13.5 | 224.0 |  |
| `ECO16_R` | relativo (%) | Porcentaje de población de 12 años y más ocupada con secundaria o equivalente completa (relativo, % de la población de 12 años y más ocupada) | 69.7% | 30.3% | 0.0 | 30.3 | 100.0 |  |
| `ECO19` | absoluto | pendiente | 67.4% | 32.6% | 0.0 | 10.9 | 201.0 |  |
| `ECO19_R` | relativo (%) | Porcentaje de población de 12 años y más ocupada con al menos un grado aprobado en educación media superior (relativo, % de la población de 12 años y más ocupada) | 67.4% | 32.6% | 0.0 | 23.6 | 100.0 |  |
| `ECO22` | absoluto | pendiente | 65.8% | 34.2% | 0.0 | 11.2 | 432.0 |  |
| `ECO22_R` | relativo (%) | Porcentaje de población de 12 años y más ocupada con al menos un grado aprobado en educación superior o posgrado (relativo, % de la población de 12 años y más ocupada) | 65.8% | 34.2% | 0.0 | 27.6 | 100.0 |  |
| `ECO25` | absoluto | pendiente | 57.1% | 42.9% | 0.0 | 0.6 | 50.0 |  |
| `ECO25_R` | relativo (%) | Porcentaje de población de 12 años y más desocupada (relativo, % de la población económicamente activa) | 57.1% | 42.9% | 0.0 | 1.0 | 100.0 | sí |
| `ECO26` | absoluto | pendiente | 68.9% | 31.1% | 0.0 | 0.0 | 17.0 |  |
| `ECO26_R` | relativo (%) | Porcentaje de población femenina de 12 años y más desocupada (relativo, % de la población femenina económicamente activa) | 68.9% | 31.1% | 0.0 | 0.1 | 100.0 |  |
| `ECO27` | absoluto | pendiente | 59.3% | 40.7% | 0.0 | 0.4 | 48.0 |  |
| `ECO27_R` | relativo (%) | Porcentaje de población masculina de 12 años y más desocupada (relativo, % de la población masculina económicamente activa) | 59.3% | 40.7% | 0.0 | 0.9 | 84.6 |  |
| `ECO28` | absoluto | pendiente | 78.3% | 21.7% | 0.0 | 24.6 | 492.0 |  |
| `ECO28_R` | relativo (%) | Porcentaje de población de 12 años y más no económicamente activa (relativo, % de la población de 12 años y más) | 78.3% | 21.7% | 0.0 | 36.8 | 100.0 | sí |
| `ECO29` | absoluto | pendiente | 75.7% | 24.3% | 0.0 | 17.5 | 345.0 |  |
| `ECO29_R` | relativo (%) | Porcentaje de población femenina de 12 años y más no económicamente activa (relativo, % de la población femenina de 12 años y más) | 75.7% | 24.3% | 0.0 | 49.7 | 100.0 |  |
| `ECO30` | absoluto | pendiente | 64.6% | 35.4% | 0.0 | 8.8 | 269.0 |  |
| `ECO30_R` | relativo (%) | Porcentaje de población masculina de 12 años y más no económicamente activa (relativo, % de la población masculina de 12 años y más) | 64.6% | 35.4% | 0.0 | 24.0 | 100.0 |  |
| `ECO31` | absoluto | pendiente | 56.2% | 43.8% | 0.0 | 2.5 | 73.0 |  |
| `ECO31_R` | relativo (%) | Porcentaje de población de 12 años y más no económicamente activa que es pensionada o jubilada (relativo, % de la población de 12 años y más no económicamente activa) | 56.2% | 43.8% | 0.0 | 7.6 | 100.0 |  |
| `ECO34` | absoluto | pendiente | 67.9% | 32.1% | 0.0 | 9.9 | 181.0 |  |
| `ECO34_R` | relativo (%) | Porcentaje de población de 12 años y más no económicamente activa que se dedica a estudiar (relativo, % de la población de 12 años y más no económicamente activa) | 67.9% | 32.1% | 0.0 | 37.3 | 100.0 |  |
| `ECO37` | absoluto | pendiente | 70.1% | 29.9% | 0.0 | 11.6 | 242.0 |  |
| `ECO37_R` | relativo (%) | Porcentaje de población de 12 años y más no económicamente activa que se dedica a los quehaceres del hogar (relativo, % de la población de 12 años y más no económicamente activa) | 70.1% | 29.9% | 0.0 | 44.2 | 100.0 |  |
| `ECO40` | absoluto | pendiente | 62.2% | 37.8% | 0.0 | 0.6 | 50.0 |  |
| `ECO40_R` | relativo (%) | Porcentaje de población de 12 años y más no económicamente activa que tiene alguna discapacidad, limitación, problema o situación mental permanente que le impide trabajar (relativo, % de la población de 12 años y más no económicamente activa) | 62.2% | 37.8% | 0.0 | 1.5 | 100.0 |  |
| `ECO43` | absoluto | pendiente | 54.8% | 45.2% | 0.0 | 2.4 | 265.0 |  |
| `ECO43_R` | relativo (%) | Porcentaje de población de 12 años y más no económicamente activa que tiene otra razón que le impide trabajar (relativo, % de la población de 12 años y más no económicamente activa) | 54.8% | 45.2% | 0.0 | 7.2 | 100.0 |  |
| `EDU1` | absoluto | pendiente | 49.7% | 50.3% | 0.0 | 3.5 | 49.0 | sí |
| `EDU1_R` | relativo (%) | Porcentaje de población de 3 a 5 años que asiste a la escuela (relativo, % de la población de 3 a 5 años) | 49.7% | 50.3% | 0.0 | 45.8 | 100.0 | sí |
| `EDU4` | absoluto | pendiente | 49.1% | 50.9% | 0.0 | 1.8 | 30.0 | sí |
| `EDU4_R` | relativo (%) | Porcentaje de población de 3 a 5 años que no asiste a la escuela (relativo, % de la población de 3 a 5 años) | 49.1% | 50.9% | 0.0 | 20.6 | 100.0 | sí |
| `EDU7` | absoluto | pendiente | 66.5% | 33.5% | 0.0 | 9.4 | 137.0 | sí |
| `EDU7_R` | relativo (%) | Porcentaje de población de 6 a 11 años que asiste a la escuela (relativo, % de la población de 6 a 11 años) | 66.5% | 33.5% | 0.0 | 88.6 | 100.0 | sí |
| `EDU10` | absoluto | pendiente | 64.2% | 35.8% | 0.0 | 0.2 | 26.0 | sí |
| `EDU10_R` | relativo (%) | Porcentaje de población de 6 a 11 años que no asiste a la escuela (relativo, % de la población de 6 a 11 años) | 64.2% | 35.8% | 0.0 | 1.3 | 100.0 | sí |
| `EDU13` | absoluto | pendiente | 54.9% | 45.1% | 0.0 | 4.9 | 69.0 | sí |
| `EDU13_R` | relativo (%) | Porcentaje de población de 12 a 14 años que asiste a la escuela (relativo, % de la población de 12 a 14 años) | 54.9% | 45.1% | 0.0 | 71.1 | 100.0 | sí |
| `EDU16` | absoluto | pendiente | 61.6% | 38.4% | 0.0 | 0.2 | 16.0 | sí |
| `EDU16_R` | relativo (%) | Porcentaje de población de 12 a 14 años que no asiste a la escuela (relativo, % de la población de 12 a 14 años) | 61.6% | 38.4% | 0.0 | 2.1 | 100.0 | sí |
| `EDU19` | absoluto | pendiente | 69.4% | 30.6% | 0.0 | 11.0 | 162.0 |  |
| `EDU19_R` | relativo (%) | Porcentaje de población de 8 a 14 años que sabe leer y escribir (relativo, % de la población de 8 a 14 años) | 69.4% | 30.6% | 0.0 | 92.2 | 100.0 |  |
| `EDU22` | absoluto | pendiente | 68.8% | 31.2% | 0.0 | 0.1 | 10.0 |  |
| `EDU22_R` | relativo (%) | Porcentaje de población de 8 a 14 años que no sabe leer y escribir (relativo, % de la población de 8 a 14 años) | 68.8% | 31.2% | 0.0 | 0.3 | 80.0 |  |
| `EDU25` | absoluto | pendiente | 81.1% | 18.9% | 0.0 | 59.1 | 929.0 |  |
| `EDU25_R` | relativo (%) | Porcentaje de población de 15 años y más alfabeta (relativo, % de la población de 15 años y más) | 81.1% | 18.9% | 0.0 | 96.1 | 100.0 |  |
| `EDU28` | absoluto | pendiente | 56.7% | 43.3% | 0.0 | 2.7 | 131.0 |  |
| `EDU28_R` | relativo (%) | Porcentaje de población de 15 años y más analfabeta (relativo, % de la población de 15 años y más) | 56.7% | 43.3% | 0.0 | 3.4 | 83.3 |  |
| `EDU31` | absoluto | pendiente | 57.4% | 42.6% | 0.0 | 3.7 | 131.0 |  |
| `EDU31_R` | relativo (%) | Porcentaje de población de 15 años y más sin escolaridad (no aprobó ningún grado escolar o solo tiene nivel preescolar) (relativo, % de la población de 15 años y más) | 57.4% | 42.6% | 0.0 | 4.8 | 75.0 |  |
| `EDU34` | absoluto | pendiente | 71.1% | 28.9% | 0.0 | 16.6 | 308.0 |  |
| `EDU34_R` | relativo (%) | Porcentaje de población de 15 años y más con educación básica incompleta (máxima escolaridad: algún grado en primaria, técnico o comercial con antecedente de primaria, o uno o dos grados en secundaria) (relativo, % de la población de 15 años y más) | 71.1% | 28.9% | 0.0 | 25.4 | 100.0 |  |
| `EDU37` | absoluto | pendiente | 73.8% | 26.2% | 0.0 | 18.5 | 359.0 |  |
| `EDU37_R` | relativo (%) | Porcentaje de población de 15 años y más con educación básica completa (máxima escolaridad: tres grados en secundaria) (relativo, % de la población de 15 años y más) | 73.8% | 26.2% | 0.0 | 28.9 | 100.0 |  |
| `EDU40` | absoluto | pendiente | 76.9% | 23.1% | 0.0 | 28.0 | 867.0 |  |
| `EDU40_R` | relativo (%) | Porcentaje de población de 15 años y más con educación posbásica (algún grado en bachillerato o más; incluye a quienes no especificaron los grados) (relativo, % de la población de 15 años y más) | 76.9% | 23.1% | 0.0 | 46.0 | 100.0 | sí |
| `EDU43` | absoluto | pendiente | 71.2% | 28.8% | 0.0 | 14.0 | 237.0 |  |
| `EDU43_R` | relativo (%) | Porcentaje de población de 18 años y más con al menos un grado aprobado en educación media superior (relativo, % de la población de 18 años y más) | 71.2% | 28.8% | 0.0 | 22.7 | 100.0 | sí |
| `EDU46` | absoluto | pendiente | 65.9% | 34.1% | 0.0 | 11.8 | 633.0 |  |
| `EDU46_R` | relativo (%) | Porcentaje de población de 25 años y más con al menos un grado aprobado en educación superior (relativo, % de la población de 25 años y más) | 65.9% | 34.1% | 0.0 | 25.0 | 100.0 | sí |
| `EDU49_R` | promedio (años; NO es %) | Grado promedio de escolaridad (años de escolaridad aprobados; excluye a quienes no especificaron los grados) (promedio; NO es porcentaje) | 81.1% | 18.9% | 0.0 | 9.8 | 22.8 | sí |
| `EDU50_R` | promedio (años; NO es %) | Grado promedio de escolaridad de la población femenina (años de escolaridad aprobados) (promedio; NO es porcentaje) | 81.1% | 18.9% | 0.0 | 9.7 | 23.0 |  |
| `EDU51_R` | promedio (años; NO es %) | Grado promedio de escolaridad de la población masculina (años de escolaridad aprobados) (promedio; NO es porcentaje) | 81.1% | 18.9% | 0.0 | 9.9 | 23.0 |  |
| `FEC1_R` | relativo (%) | pendiente | 81.1% | 18.9% | 0.0 | 2.0 | 11.0 |  |
| `FEC2_R` | relativo (%) | pendiente | 81.1% | 18.9% | 0.0 | 1.4 | 8.0 |  |
| `FEC3_R` | relativo (%) | pendiente | 81.1% | 18.9% | 0.0 | 7.7 | 100.0 |  |
| `HOGAR1` | absoluto | pendiente | 81.1% | 18.9% | 0.0 | 21.6 | 348.0 |  |
| `HOGAR2` | absoluto | pendiente | 64.5% | 35.5% | 0.0 | 8.7 | 122.0 |  |
| `HOGAR2_R` | relativo (%) | pendiente | 64.5% | 35.5% | 0.0 | 35.3 | 100.0 |  |
| `HOGAR3` | absoluto | pendiente | 76.3% | 23.7% | 0.0 | 15.1 | 300.0 |  |
| `HOGAR3_R` | relativo (%) | pendiente | 76.3% | 23.7% | 0.0 | 68.4 | 100.0 |  |
| `HOGAR4` | absoluto | pendiente | 81.1% | 18.9% | 0.0 | 82.5 | 1,191.0 |  |
| `HOGAR5` | absoluto | pendiente | 78.3% | 21.7% | 0.0 | 27.0 | 471.0 |  |
| `HOGAR5_R` | relativo (%) | pendiente | 78.3% | 21.7% | 0.0 | 32.0 | 100.0 |  |
| `HOGAR6` | absoluto | pendiente | 80.7% | 19.3% | 0.0 | 56.6 | 995.0 |  |
| `HOGAR6_R` | relativo (%) | pendiente | 80.7% | 19.3% | 0.0 | 68.9 | 100.0 |  |
| `HOGAR7` | absoluto | pendiente | 47.9% | 52.1% | 0.0 | 2.7 | 85.0 |  |
| `HOGAR7_R` | relativo (%) | pendiente | 47.9% | 52.1% | 0.0 | 9.1 | 100.0 |  |
| `HOGAR10` | absoluto | pendiente | 74.7% | 25.3% | 0.0 | 7.3 | 226.0 |  |
| `HOGAR10_R` | relativo (%) | pendiente | 74.7% | 25.3% | 0.0 | 9.2 | 100.0 |  |
| `HOGAR13` | absoluto | pendiente | 76.0% | 24.0% | 0.0 | 14.7 | 227.0 |  |
| `HOGAR13_R` | relativo (%) | pendiente | 76.0% | 24.0% | 0.0 | 66.7 | 100.0 |  |
| `HOGAR16` | absoluto | pendiente | 80.7% | 19.3% | 0.0 | 56.0 | 852.0 |  |
| `HOGAR16_R` | relativo (%) | pendiente | 80.7% | 19.3% | 0.0 | 68.7 | 100.0 |  |
| `HOGAR19` | absoluto | pendiente | 57.7% | 42.3% | 0.0 | 7.1 | 171.0 |  |
| `HOGAR19_R` | relativo (%) | pendiente | 57.7% | 42.3% | 0.0 | 27.5 | 100.0 |  |
| `HOGAR22` | absoluto | pendiente | 74.6% | 25.4% | 0.0 | 21.3 | 458.0 |  |
| `HOGAR22_R` | relativo (%) | pendiente | 74.6% | 25.4% | 0.0 | 23.9 | 100.0 |  |
| `HOGAR25` | absoluto | pendiente | 47.1% | 52.9% | 0.0 | 2.7 | 56.0 |  |
| `HOGAR25_R` | relativo (%) | pendiente | 47.1% | 52.9% | 0.0 | 23.2 | 100.0 |  |
| `HOGAR26` | absoluto | pendiente | 77.8% | 22.2% | 0.0 | 8.2 | 258.0 |  |
| `HOGAR26_R` | relativo (%) | pendiente | 77.8% | 22.2% | 0.0 | 31.0 | 100.0 |  |
| `INDI1` | absoluto | pendiente | 75.5% | 24.5% | 0.0 | 0.1 | 128.0 |  |
| `INDI1_R` | relativo (%) | pendiente | 75.5% | 24.5% | 0.0 | 0.2 | 100.0 |  |
| `INDI4` | absoluto | pendiente | 81.0% | 19.0% | 0.0 | 0.0 | 26.0 |  |
| `INDI4_R` | relativo (%) | pendiente | 81.0% | 19.0% | 0.0 | 0.0 | 8.7 |  |
| `INDI7` | absoluto | pendiente | 76.0% | 24.0% | 0.0 | 0.1 | 121.0 |  |
| `INDI7_R` | relativo (%) | pendiente | 76.0% | 24.0% | 0.0 | 0.2 | 100.0 |  |
| `INDI10` | absoluto | pendiente | 75.5% | 24.5% | 0.0 | 0.1 | 124.0 |  |
| `INDI10_R` | relativo (%) | pendiente | 75.5% | 24.5% | 0.0 | 0.2 | 100.0 |  |
| `INDI13` | absoluto | pendiente | 81.0% | 19.0% | 0.0 | 0.0 | 19.0 |  |
| `INDI13_R` | relativo (%) | pendiente | 81.0% | 19.0% | 0.0 | 0.0 | 6.7 |  |
| `INDI16` | absoluto | pendiente | 76.0% | 24.0% | 0.0 | 0.1 | 117.0 |  |
| `INDI16_R` | relativo (%) | pendiente | 76.0% | 24.0% | 0.0 | 0.2 | 100.0 |  |
| `INDI19` | absoluto | pendiente | 75.6% | 24.4% | 0.0 | 0.0 | 33.0 |  |
| `INDI19_R` | relativo (%) | pendiente | 75.6% | 24.4% | 0.0 | 0.1 | 100.0 |  |
| `INDI20` | absoluto | pendiente | 79.8% | 20.2% | 0.0 | 0.4 | 200.0 |  |
| `INDI20_R` | relativo (%) | pendiente | 79.8% | 20.2% | 0.0 | 0.5 | 100.0 |  |
| `MIG1` | absoluto | pendiente | 80.9% | 19.1% | 0.0 | 73.6 | 1,177.0 |  |
| `MIG1_R` | relativo, NO es % (máx > 100) | pendiente | 80.9% | 19.1% | 0.0 | 87.7 | 139.4 |  |
| `MIG2` | absoluto | pendiente | 80.3% | 19.7% | 0.0 | 38.2 | 595.0 |  |
| `MIG2_R` | relativo, NO es % (máx > 100) | pendiente | 80.3% | 19.7% | 0.0 | 88.2 | 168.8 |  |
| `MIG3` | absoluto | pendiente | 80.2% | 19.8% | 0.0 | 35.9 | 582.0 |  |
| `MIG3_R` | relativo, NO es % (máx > 100) | pendiente | 80.2% | 19.8% | 0.0 | 87.7 | 133.3 |  |
| `MIG4` | absoluto | pendiente | 65.7% | 34.3% | 0.0 | 10.1 | 376.0 |  |
| `MIG4_R` | relativo (%) | pendiente | 65.7% | 34.3% | 0.0 | 12.9 | 100.0 |  |
| `MIG5` | absoluto | pendiente | 58.6% | 41.4% | 0.0 | 5.4 | 191.0 |  |
| `MIG5_R` | relativo (%) | pendiente | 58.6% | 41.4% | 0.0 | 12.5 | 100.0 |  |
| `MIG6` | absoluto | pendiente | 57.8% | 42.2% | 0.0 | 5.3 | 195.0 |  |
| `MIG6_R` | relativo (%) | pendiente | 57.8% | 42.2% | 0.0 | 12.9 | 100.0 |  |
| `MIG7` | absoluto | pendiente | 65.5% | 34.5% | 0.0 | 0.4 | 90.0 |  |
| `MIG7_R` | relativo (%) | pendiente | 65.5% | 34.5% | 0.0 | 0.6 | 100.0 |  |
| `MIG8` | absoluto | pendiente | 81.0% | 19.0% | 0.0 | 73.5 | 1,075.0 |  |
| `MIG8_R` | relativo (%) | pendiente | 81.0% | 19.0% | 0.0 | 96.7 | 100.0 |  |
| `MIG9` | absoluto | pendiente | 80.7% | 19.3% | 0.0 | 38.2 | 549.0 |  |
| `MIG9_R` | relativo (%) | pendiente | 80.7% | 19.3% | 0.0 | 97.1 | 100.0 |  |
| `MIG10` | absoluto | pendiente | 80.6% | 19.4% | 0.0 | 35.6 | 530.0 |  |
| `MIG10_R` | relativo (%) | pendiente | 80.6% | 19.4% | 0.0 | 96.4 | 100.0 |  |
| `MIG11` | absoluto | pendiente | 66.4% | 33.6% | 0.0 | 1.9 | 329.0 |  |
| `MIG11_R` | relativo (%) | pendiente | 66.4% | 33.6% | 0.0 | 2.6 | 100.0 |  |
| `MIG12` | absoluto | pendiente | 65.6% | 34.4% | 0.0 | 0.7 | 155.0 |  |
| `MIG12_R` | relativo (%) | pendiente | 65.6% | 34.4% | 0.0 | 1.9 | 100.0 |  |
| `MIG13` | absoluto | pendiente | 64.0% | 36.0% | 0.0 | 0.8 | 174.0 |  |
| `MIG13_R` | relativo (%) | pendiente | 64.0% | 36.0% | 0.0 | 2.1 | 100.0 |  |
| `MIG14` | absoluto | pendiente | 78.8% | 21.2% | 0.0 | 0.0 | 34.0 |  |
| `MIG14_R` | relativo (%) | pendiente | 78.8% | 21.2% | 0.0 | 0.1 | 100.0 |  |
| `MIG15` | absoluto | pendiente | 71.6% | 28.4% | 0.0 | 0.1 | 20.0 |  |
| `MIG15_R` | relativo (%) | pendiente | 71.6% | 28.4% | 0.0 | 0.1 | 100.0 |  |
| `MOR1_R` | relativo (%) | pendiente | 81.1% | 18.9% | 0.0 | 5.9 | 100.0 |  |
| `POB1` | absoluto | pendiente | 100.0% | 0.0% | 0.0 | 67.5 | 6,269.0 | sí |
| `POB2` | absoluto | pendiente | 55.0% | 45.0% | 0.0 | 5.1 | 65.0 |  |
| `POB2_R` | relativo (%) | pendiente | 55.0% | 45.0% | 0.0 | 4.9 | 37.5 |  |
| `POB3` | absoluto | pendiente | 63.9% | 36.1% | 0.0 | 8.3 | 110.0 |  |
| `POB3_R` | relativo (%) | pendiente | 63.9% | 36.1% | 0.0 | 8.8 | 45.5 |  |
| `POB4` | absoluto | pendiente | 56.7% | 43.3% | 0.0 | 5.6 | 67.0 |  |
| `POB4_R` | relativo (%) | pendiente | 56.7% | 43.3% | 0.0 | 5.5 | 45.5 |  |
| `POB5` | absoluto | pendiente | 67.3% | 32.7% | 0.0 | 9.9 | 142.0 |  |
| `POB5_R` | relativo (%) | pendiente | 67.3% | 32.7% | 0.0 | 10.8 | 53.3 |  |
| `POB6` | absoluto | pendiente | 69.7% | 30.3% | 0.0 | 11.3 | 164.0 |  |
| `POB6_R` | relativo (%) | pendiente | 69.7% | 30.3% | 0.0 | 12.6 | 50.0 |  |
| `POB7` | absoluto | pendiente | 56.6% | 43.4% | 0.0 | 5.5 | 72.0 |  |
| `POB7_R` | relativo (%) | pendiente | 56.6% | 43.4% | 0.0 | 5.3 | 37.5 |  |
| `POB8` | absoluto | pendiente | 77.3% | 22.7% | 0.0 | 22.0 | 333.0 |  |
| `POB8_R` | relativo (%) | pendiente | 77.3% | 22.7% | 0.0 | 25.8 | 64.3 |  |
| `POB9` | absoluto | pendiente | 56.8% | 43.2% | 0.0 | 5.6 | 66.0 |  |
| `POB9_R` | relativo (%) | pendiente | 56.8% | 43.2% | 0.0 | 5.4 | 50.0 |  |
| `POB10` | absoluto | pendiente | 74.0% | 26.0% | 0.0 | 15.8 | 226.0 |  |
| `POB10_R` | relativo (%) | pendiente | 74.0% | 26.0% | 0.0 | 18.0 | 100.0 |  |
| `POB11` | absoluto | pendiente | 77.5% | 22.5% | 0.0 | 22.3 | 321.0 |  |
| `POB11_R` | relativo (%) | pendiente | 77.5% | 22.5% | 0.0 | 26.1 | 100.0 |  |
| `POB12` | absoluto | pendiente | 81.0% | 19.0% | 0.0 | 55.5 | 784.0 |  |
| `POB12_R` | relativo (%) | pendiente | 81.0% | 19.0% | 0.0 | 67.4 | 100.0 |  |
| `POB13` | absoluto | pendiente | 69.9% | 30.1% | 0.0 | 11.6 | 161.0 |  |
| `POB13_R` | relativo (%) | pendiente | 69.9% | 30.1% | 0.0 | 12.8 | 100.0 |  |
| `POB14` | absoluto | pendiente | 78.9% | 21.1% | 0.0 | 23.7 | 358.0 |  |
| `POB14_R` | relativo (%) | pendiente | 78.9% | 21.1% | 0.0 | 28.7 | 87.5 |  |
| `POB15` | absoluto | pendiente | 66.2% | 33.8% | 0.0 | 9.4 | 165.0 |  |
| `POB15_R` | relativo (%) | pendiente | 66.2% | 33.8% | 0.0 | 10.5 | 100.0 |  |
| `POB16` | absoluto | pendiente | 54.0% | 46.0% | 0.0 | 3.8 | 97.0 |  |
| `POB16_R` | relativo (%) | pendiente | 54.0% | 46.0% | 0.0 | 3.7 | 50.0 |  |
| `POB17` | absoluto | pendiente | 81.1% | 18.9% | 0.0 | 78.6 | 1,126.0 |  |
| `POB17_R` | relativo (%) | pendiente | 81.1% | 18.9% | 0.0 | 95.3 | 100.0 |  |
| `POB18` | absoluto | pendiente | 81.1% | 18.9% | 0.0 | 75.7 | 1,081.0 |  |
| `POB18_R` | relativo (%) | pendiente | 81.1% | 18.9% | 0.0 | 91.8 | 100.0 |  |
| `POB19` | absoluto | pendiente | 81.1% | 18.9% | 0.0 | 65.8 | 970.0 |  |
| `POB19_R` | relativo (%) | pendiente | 81.1% | 18.9% | 0.0 | 79.9 | 100.0 |  |
| `POB20` | absoluto | pendiente | 81.1% | 18.9% | 0.0 | 61.5 | 931.0 |  |
| `POB20_R` | relativo (%) | pendiente | 81.1% | 18.9% | 0.0 | 74.8 | 100.0 |  |
| `POB21` | absoluto | pendiente | 81.1% | 18.9% | 0.0 | 57.1 | 881.0 |  |
| `POB21_R` | relativo (%) | pendiente | 81.1% | 18.9% | 0.0 | 69.6 | 100.0 |  |
| `POB22` | absoluto | pendiente | 81.0% | 19.0% | 0.0 | 47.0 | 777.0 |  |
| `POB22_R` | relativo (%) | pendiente | 81.0% | 19.0% | 0.0 | 57.6 | 100.0 |  |
| `POB23` | absoluto | pendiente | 65.4% | 34.6% | 0.0 | 10.9 | 298.0 |  |
| `POB23_R` | relativo (%) | pendiente | 65.4% | 34.6% | 0.0 | 12.5 | 100.0 |  |
| `POB24` | absoluto | pendiente | 60.7% | 39.3% | 0.0 | 7.6 | 201.0 |  |
| `POB24_R` | relativo (%) | pendiente | 60.7% | 39.3% | 0.0 | 8.5 | 100.0 |  |
| `POB25` | absoluto | pendiente | 57.0% | 43.0% | 0.0 | 4.9 | 119.0 |  |
| `POB25_R` | relativo (%) | pendiente | 57.0% | 43.0% | 0.0 | 5.2 | 100.0 |  |
| `POB26` | absoluto | pendiente | 64.5% | 35.5% | 0.0 | 8.5 | 131.0 |  |
| `POB26_R` | relativo (%) | pendiente | 64.5% | 35.5% | 0.0 | 9.0 | 40.6 |  |
| `POB27` | absoluto | pendiente | 64.8% | 35.2% | 0.0 | 8.5 | 120.0 |  |
| `POB27_R` | relativo (%) | pendiente | 64.8% | 35.2% | 0.0 | 9.1 | 44.4 |  |
| `POB28` | absoluto | pendiente | 65.2% | 34.8% | 0.0 | 8.7 | 118.0 |  |
| `POB28_R` | relativo (%) | pendiente | 65.2% | 34.8% | 0.0 | 9.2 | 60.0 |  |
| `POB29` | absoluto | pendiente | 65.1% | 34.9% | 0.0 | 8.7 | 113.0 |  |
| `POB29_R` | relativo (%) | pendiente | 65.1% | 34.9% | 0.0 | 9.2 | 100.0 |  |
| `POB30` | absoluto | pendiente | 64.2% | 35.8% | 0.0 | 8.2 | 144.0 |  |
| `POB30_R` | relativo (%) | pendiente | 64.2% | 35.8% | 0.0 | 8.7 | 75.0 |  |
| `POB31` | absoluto | pendiente | 63.1% | 36.9% | 0.0 | 7.7 | 138.0 |  |
| `POB31_R` | relativo (%) | pendiente | 63.1% | 36.9% | 0.0 | 8.3 | 87.5 |  |
| `POB32` | absoluto | pendiente | 62.6% | 37.4% | 0.0 | 7.4 | 110.0 |  |
| `POB32_R` | relativo (%) | pendiente | 62.6% | 37.4% | 0.0 | 8.0 | 75.0 |  |
| `POB33` | absoluto | pendiente | 61.3% | 38.7% | 0.0 | 6.9 | 107.0 |  |
| `POB33_R` | relativo (%) | pendiente | 61.3% | 38.7% | 0.0 | 7.3 | 60.0 |  |
| `POB34` | absoluto | pendiente | 60.1% | 39.9% | 0.0 | 6.4 | 97.0 |  |
| `POB34_R` | relativo (%) | pendiente | 60.1% | 39.9% | 0.0 | 6.6 | 50.0 |  |
| `POB35` | absoluto | pendiente | 58.1% | 41.9% | 0.0 | 5.7 | 89.0 |  |
| `POB35_R` | relativo (%) | pendiente | 58.1% | 41.9% | 0.0 | 5.7 | 57.1 |  |
| `POB36` | absoluto | pendiente | 55.3% | 44.7% | 0.0 | 4.5 | 82.0 |  |
| `POB36_R` | relativo (%) | pendiente | 55.3% | 44.7% | 0.0 | 4.4 | 66.7 |  |
| `POB37` | absoluto | pendiente | 52.8% | 47.2% | 0.0 | 2.6 | 82.0 |  |
| `POB37_R` | relativo (%) | pendiente | 52.8% | 47.2% | 0.0 | 2.5 | 75.0 |  |
| `POB38` | absoluto | pendiente | 53.8% | 46.2% | 0.0 | 1.7 | 54.0 |  |
| `POB38_R` | relativo (%) | pendiente | 53.8% | 46.2% | 0.0 | 1.6 | 75.0 |  |
| `POB39` | absoluto | pendiente | 56.1% | 43.9% | 0.0 | 0.9 | 34.0 |  |
| `POB39_R` | relativo (%) | pendiente | 56.1% | 43.9% | 0.0 | 0.8 | 50.0 |  |
| `POB40` | absoluto | pendiente | 60.0% | 40.0% | 0.0 | 0.5 | 26.0 |  |
| `POB40_R` | relativo (%) | pendiente | 60.0% | 40.0% | 0.0 | 0.4 | 33.3 |  |
| `POB41` | absoluto | pendiente | 61.6% | 38.4% | 0.0 | 0.4 | 41.0 |  |
| `POB41_R` | relativo (%) | pendiente | 61.6% | 38.4% | 0.0 | 0.3 | 40.0 |  |
| `POB42` | absoluto | pendiente | 80.9% | 19.1% | 0.0 | 42.6 | 606.0 |  |
| `POB42_R` | relativo, NO es % (máx > 100) | pendiente | 80.9% | 19.1% | 0.0 | 51.5 | 153.8 |  |
| `POB43` | absoluto | pendiente | 47.7% | 52.3% | 0.0 | 2.3 | 35.0 |  |
| `POB43_R` | relativo (%) | pendiente | 47.7% | 52.3% | 0.0 | 1.9 | 33.3 |  |
| `POB44` | absoluto | pendiente | 52.8% | 47.2% | 0.0 | 4.4 | 59.0 |  |
| `POB44_R` | relativo (%) | pendiente | 52.8% | 47.2% | 0.0 | 4.1 | 33.3 |  |
| `POB45` | absoluto | pendiente | 47.9% | 52.1% | 0.0 | 2.7 | 32.0 |  |
| `POB45_R` | relativo (%) | pendiente | 47.9% | 52.1% | 0.0 | 2.2 | 30.0 |  |
| `POB46` | absoluto | pendiente | 56.3% | 43.7% | 0.0 | 5.3 | 71.0 |  |
| `POB46_R` | relativo (%) | pendiente | 56.3% | 43.7% | 0.0 | 5.2 | 53.3 |  |
| `POB47` | absoluto | pendiente | 59.0% | 41.0% | 0.0 | 6.2 | 77.0 |  |
| `POB47_R` | relativo (%) | pendiente | 59.0% | 41.0% | 0.0 | 6.2 | 40.0 |  |
| `POB48` | absoluto | pendiente | 47.7% | 52.3% | 0.0 | 2.6 | 39.0 |  |
| `POB48_R` | relativo (%) | pendiente | 47.7% | 52.3% | 0.0 | 2.1 | 30.0 |  |
| `POB49` | absoluto | pendiente | 70.0% | 30.0% | 0.0 | 11.8 | 166.0 |  |
| `POB49_R` | relativo (%) | pendiente | 70.0% | 30.0% | 0.0 | 13.1 | 62.5 |  |
| `POB50` | absoluto | pendiente | 47.7% | 52.3% | 0.0 | 2.7 | 36.0 |  |
| `POB50_R` | relativo (%) | pendiente | 47.7% | 52.3% | 0.0 | 2.2 | 33.3 |  |
| `POB51` | absoluto | pendiente | 65.2% | 34.8% | 0.0 | 8.6 | 114.0 |  |
| `POB51_R` | relativo (%) | pendiente | 65.2% | 34.8% | 0.0 | 9.2 | 100.0 |  |
| `POB52` | absoluto | pendiente | 70.7% | 29.3% | 0.0 | 12.1 | 158.0 |  |
| `POB52_R` | relativo (%) | pendiente | 70.7% | 29.3% | 0.0 | 13.5 | 100.0 |  |
| `POB53` | absoluto | pendiente | 79.1% | 20.9% | 0.0 | 23.4 | 326.0 |  |
| `POB53_R` | relativo (%) | pendiente | 79.1% | 20.9% | 0.0 | 28.0 | 100.0 |  |
| `POB54` | absoluto | pendiente | 80.2% | 19.8% | 0.0 | 29.0 | 402.0 |  |
| `POB54_R` | relativo (%) | pendiente | 80.2% | 19.8% | 0.0 | 35.1 | 100.0 |  |
| `POB55` | absoluto | pendiente | 59.4% | 40.6% | 0.0 | 6.4 | 78.0 |  |
| `POB55_R` | relativo (%) | pendiente | 59.4% | 40.6% | 0.0 | 6.4 | 100.0 |  |
| `POB56` | absoluto | pendiente | 73.5% | 26.5% | 0.0 | 13.2 | 187.0 |  |
| `POB56_R` | relativo (%) | pendiente | 73.5% | 26.5% | 0.0 | 15.3 | 80.0 |  |
| `POB57` | absoluto | pendiente | 55.9% | 44.1% | 0.0 | 5.5 | 84.0 |  |
| `POB57_R` | relativo (%) | pendiente | 55.9% | 44.1% | 0.0 | 5.4 | 42.9 |  |
| `POB58` | absoluto | pendiente | 49.3% | 50.7% | 0.0 | 1.8 | 56.0 |  |
| `POB58_R` | relativo (%) | pendiente | 49.3% | 50.7% | 0.0 | 1.5 | 37.5 |  |
| `POB59` | absoluto | pendiente | 80.9% | 19.1% | 0.0 | 40.6 | 572.0 |  |
| `POB59_R` | relativo (%) | pendiente | 80.9% | 19.1% | 0.0 | 49.1 | 100.0 |  |
| `POB60` | absoluto | pendiente | 80.8% | 19.2% | 0.0 | 39.2 | 549.0 |  |
| `POB60_R` | relativo (%) | pendiente | 80.8% | 19.2% | 0.0 | 47.4 | 100.0 |  |
| `POB61` | absoluto | pendiente | 80.7% | 19.3% | 0.0 | 34.3 | 492.0 |  |
| `POB61_R` | relativo (%) | pendiente | 80.7% | 19.3% | 0.0 | 41.6 | 100.0 |  |
| `POB62` | absoluto | pendiente | 80.7% | 19.3% | 0.0 | 32.2 | 473.0 |  |
| `POB62_R` | relativo (%) | pendiente | 80.7% | 19.3% | 0.0 | 39.1 | 100.0 |  |
| `POB63` | absoluto | pendiente | 80.6% | 19.4% | 0.0 | 30.1 | 443.0 |  |
| `POB63_R` | relativo (%) | pendiente | 80.6% | 19.4% | 0.0 | 36.5 | 100.0 |  |
| `POB64` | absoluto | pendiente | 80.1% | 19.9% | 0.0 | 25.1 | 390.0 |  |
| `POB64_R` | relativo (%) | pendiente | 80.1% | 19.9% | 0.0 | 30.5 | 100.0 |  |
| `POB65` | absoluto | pendiente | 56.5% | 43.5% | 0.0 | 6.4 | 150.0 |  |
| `POB65_R` | relativo (%) | pendiente | 56.5% | 43.5% | 0.0 | 6.8 | 100.0 |  |
| `POB66` | absoluto | pendiente | 53.3% | 46.7% | 0.0 | 4.3 | 94.0 |  |
| `POB66_R` | relativo (%) | pendiente | 53.3% | 46.7% | 0.0 | 4.3 | 78.3 |  |
| `POB67` | absoluto | pendiente | 52.7% | 47.3% | 0.0 | 2.6 | 61.0 |  |
| `POB67_R` | relativo (%) | pendiente | 52.7% | 47.3% | 0.0 | 2.4 | 76.7 |  |
| `POB68` | absoluto | pendiente | 53.3% | 46.7% | 0.0 | 4.5 | 61.0 |  |
| `POB68_R` | relativo (%) | pendiente | 53.3% | 46.7% | 0.0 | 4.2 | 40.0 |  |
| `POB69` | absoluto | pendiente | 53.7% | 46.3% | 0.0 | 4.6 | 61.0 |  |
| `POB69_R` | relativo (%) | pendiente | 53.7% | 46.3% | 0.0 | 4.2 | 40.0 |  |
| `POB70` | absoluto | pendiente | 53.9% | 46.1% | 0.0 | 4.7 | 61.0 |  |
| `POB70_R` | relativo (%) | pendiente | 53.9% | 46.1% | 0.0 | 4.4 | 60.0 |  |
| `POB71` | absoluto | pendiente | 53.9% | 46.1% | 0.0 | 4.7 | 55.0 |  |
| `POB71_R` | relativo (%) | pendiente | 53.9% | 46.1% | 0.0 | 4.4 | 100.0 |  |
| `POB72` | absoluto | pendiente | 52.9% | 47.1% | 0.0 | 4.6 | 79.0 |  |
| `POB72_R` | relativo (%) | pendiente | 52.9% | 47.1% | 0.0 | 4.3 | 42.9 |  |
| `POB73` | absoluto | pendiente | 51.6% | 48.4% | 0.0 | 4.4 | 64.0 |  |
| `POB73_R` | relativo (%) | pendiente | 51.6% | 48.4% | 0.0 | 4.1 | 50.0 |  |
| `POB74` | absoluto | pendiente | 50.6% | 49.4% | 0.0 | 4.2 | 58.0 |  |
| `POB74_R` | relativo (%) | pendiente | 50.6% | 49.4% | 0.0 | 3.9 | 37.5 |  |
| `POB75` | absoluto | pendiente | 49.9% | 50.1% | 0.0 | 3.9 | 61.0 |  |
| `POB75_R` | relativo (%) | pendiente | 49.9% | 50.1% | 0.0 | 3.5 | 33.3 |  |
| `POB76` | absoluto | pendiente | 49.3% | 50.7% | 0.0 | 3.5 | 52.0 |  |
| `POB76_R` | relativo (%) | pendiente | 49.3% | 50.7% | 0.0 | 3.0 | 37.5 |  |
| `POB77` | absoluto | pendiente | 48.6% | 51.4% | 0.0 | 3.0 | 47.0 |  |
| `POB77_R` | relativo (%) | pendiente | 48.6% | 51.4% | 0.0 | 2.6 | 33.3 |  |
| `POB78` | absoluto | pendiente | 48.0% | 52.0% | 0.0 | 2.2 | 47.0 |  |
| `POB78_R` | relativo (%) | pendiente | 48.0% | 52.0% | 0.0 | 1.9 | 42.9 |  |
| `POB79` | absoluto | pendiente | 51.1% | 48.9% | 0.0 | 1.1 | 33.0 |  |
| `POB79_R` | relativo (%) | pendiente | 51.1% | 48.9% | 0.0 | 0.9 | 30.8 |  |
| `POB80` | absoluto | pendiente | 54.6% | 45.4% | 0.0 | 0.6 | 29.0 |  |
| `POB80_R` | relativo (%) | pendiente | 54.6% | 45.4% | 0.0 | 0.5 | 62.5 |  |
| `POB81` | absoluto | pendiente | 59.4% | 40.6% | 0.0 | 0.3 | 16.0 |  |
| `POB81_R` | relativo (%) | pendiente | 59.4% | 40.6% | 0.0 | 0.2 | 30.0 |  |
| `POB82` | absoluto | pendiente | 63.8% | 36.2% | 0.0 | 0.1 | 16.0 |  |
| `POB82_R` | relativo (%) | pendiente | 63.8% | 36.2% | 0.0 | 0.1 | 23.1 |  |
| `POB83` | absoluto | pendiente | 64.7% | 35.3% | 0.0 | 0.1 | 26.0 |  |
| `POB83_R` | relativo (%) | pendiente | 64.7% | 35.3% | 0.0 | 0.1 | 40.0 |  |
| `POB84` | absoluto | pendiente | 80.8% | 19.2% | 0.0 | 40.2 | 585.0 |  |
| `POB84_R` | relativo, NO es % (máx > 100) | pendiente | 80.8% | 19.2% | 0.0 | 48.7 | 175.0 |  |
| `POB85` | absoluto | pendiente | 47.9% | 52.1% | 0.0 | 2.4 | 34.0 |  |
| `POB85_R` | relativo (%) | pendiente | 47.9% | 52.1% | 0.0 | 2.0 | 30.0 |  |
| `POB86` | absoluto | pendiente | 53.4% | 46.6% | 0.0 | 4.5 | 54.0 |  |
| `POB86_R` | relativo (%) | pendiente | 53.4% | 46.6% | 0.0 | 4.2 | 30.8 |  |
| `POB87` | absoluto | pendiente | 48.4% | 51.6% | 0.0 | 2.8 | 39.0 |  |
| `POB87_R` | relativo (%) | pendiente | 48.4% | 51.6% | 0.0 | 2.3 | 27.3 |  |
| `POB88` | absoluto | pendiente | 56.4% | 43.6% | 0.0 | 5.5 | 71.0 |  |
| `POB88_R` | relativo (%) | pendiente | 56.4% | 43.6% | 0.0 | 5.4 | 41.7 |  |
| `POB89` | absoluto | pendiente | 59.4% | 40.6% | 0.0 | 6.4 | 87.0 |  |
| `POB89_R` | relativo (%) | pendiente | 59.4% | 40.6% | 0.0 | 6.4 | 40.0 |  |
| `POB90` | absoluto | pendiente | 48.1% | 51.9% | 0.0 | 2.7 | 52.0 |  |
| `POB90_R` | relativo (%) | pendiente | 48.1% | 51.9% | 0.0 | 2.2 | 26.7 |  |
| `POB91` | absoluto | pendiente | 70.5% | 29.5% | 0.0 | 12.0 | 167.0 |  |
| `POB91_R` | relativo (%) | pendiente | 70.5% | 29.5% | 0.0 | 13.5 | 64.3 |  |
| `POB92` | absoluto | pendiente | 47.9% | 52.1% | 0.0 | 2.7 | 40.0 |  |
| `POB92_R` | relativo (%) | pendiente | 47.9% | 52.1% | 0.0 | 2.3 | 27.3 |  |
| `POB93` | absoluto | pendiente | 65.2% | 34.8% | 0.0 | 8.7 | 136.0 |  |
| `POB93_R` | relativo (%) | pendiente | 65.2% | 34.8% | 0.0 | 9.2 | 78.6 |  |
| `POB94` | absoluto | pendiente | 70.3% | 29.7% | 0.0 | 12.0 | 257.0 |  |
| `POB94_R` | relativo (%) | pendiente | 70.3% | 29.7% | 0.0 | 13.2 | 92.9 |  |
| `POB95` | absoluto | pendiente | 79.8% | 20.2% | 0.0 | 27.0 | 499.0 |  |
| `POB95_R` | relativo (%) | pendiente | 79.8% | 20.2% | 0.0 | 32.6 | 100.0 |  |
| `POB96` | absoluto | pendiente | 59.6% | 40.4% | 0.0 | 6.4 | 135.0 |  |
| `POB96_R` | relativo (%) | pendiente | 59.6% | 40.4% | 0.0 | 6.4 | 78.6 |  |
| `POB97` | absoluto | pendiente | 71.8% | 28.2% | 0.0 | 12.1 | 223.0 |  |
| `POB97_R` | relativo (%) | pendiente | 71.8% | 28.2% | 0.0 | 13.9 | 80.0 |  |
| `POB98` | absoluto | pendiente | 53.9% | 46.1% | 0.0 | 4.9 | 86.0 |  |
| `POB98_R` | relativo (%) | pendiente | 53.9% | 46.1% | 0.0 | 4.7 | 50.0 |  |
| `POB99` | absoluto | pendiente | 48.5% | 51.5% | 0.0 | 1.4 | 41.0 |  |
| `POB99_R` | relativo (%) | pendiente | 48.5% | 51.5% | 0.0 | 1.1 | 37.5 |  |
| `POB100` | absoluto | pendiente | 80.8% | 19.2% | 0.0 | 38.2 | 554.0 |  |
| `POB100_R` | relativo (%) | pendiente | 80.8% | 19.2% | 0.0 | 46.3 | 100.0 |  |
| `POB101` | absoluto | pendiente | 80.8% | 19.2% | 0.0 | 36.7 | 534.0 |  |
| `POB101_R` | relativo (%) | pendiente | 80.8% | 19.2% | 0.0 | 44.5 | 100.0 |  |
| `POB102` | absoluto | pendiente | 80.6% | 19.4% | 0.0 | 31.7 | 505.0 |  |
| `POB102_R` | relativo (%) | pendiente | 80.6% | 19.4% | 0.0 | 38.5 | 100.0 |  |
| `POB103` | absoluto | pendiente | 80.4% | 19.6% | 0.0 | 29.6 | 505.0 |  |
| `POB103_R` | relativo (%) | pendiente | 80.4% | 19.6% | 0.0 | 35.9 | 100.0 |  |
| `POB104` | absoluto | pendiente | 80.2% | 19.8% | 0.0 | 27.5 | 504.0 |  |
| `POB104_R` | relativo (%) | pendiente | 80.2% | 19.8% | 0.0 | 33.3 | 100.0 |  |
| `POB105` | absoluto | pendiente | 79.4% | 20.6% | 0.0 | 22.5 | 387.0 |  |
| `POB105_R` | relativo (%) | pendiente | 79.4% | 20.6% | 0.0 | 27.4 | 100.0 |  |
| `POB106` | absoluto | pendiente | 54.8% | 45.2% | 0.0 | 5.4 | 148.0 |  |
| `POB106_R` | relativo (%) | pendiente | 54.8% | 45.2% | 0.0 | 5.6 | 75.0 |  |
| `POB107` | absoluto | pendiente | 52.0% | 48.0% | 0.0 | 3.5 | 107.0 |  |
| `POB107_R` | relativo (%) | pendiente | 52.0% | 48.0% | 0.0 | 3.4 | 66.7 |  |
| `POB108` | absoluto | pendiente | 52.0% | 48.0% | 0.0 | 2.0 | 58.0 |  |
| `POB108_R` | relativo (%) | pendiente | 52.0% | 48.0% | 0.0 | 1.8 | 40.0 |  |
| `POB109` | absoluto | pendiente | 53.8% | 46.2% | 0.0 | 4.7 | 71.0 |  |
| `POB109_R` | relativo (%) | pendiente | 53.8% | 46.2% | 0.0 | 4.4 | 40.0 |  |
| `POB110` | absoluto | pendiente | 54.2% | 45.8% | 0.0 | 4.7 | 67.0 |  |
| `POB110_R` | relativo (%) | pendiente | 54.2% | 45.8% | 0.0 | 4.4 | 37.5 |  |
| `POB111` | absoluto | pendiente | 54.4% | 45.6% | 0.0 | 4.8 | 58.0 |  |
| `POB111_R` | relativo (%) | pendiente | 54.4% | 45.6% | 0.0 | 4.5 | 42.1 |  |
| `POB112` | absoluto | pendiente | 54.0% | 46.0% | 0.0 | 4.7 | 112.0 |  |
| `POB112_R` | relativo (%) | pendiente | 54.0% | 46.0% | 0.0 | 4.3 | 77.8 |  |
| `POB113` | absoluto | pendiente | 52.7% | 47.3% | 0.0 | 4.3 | 121.0 |  |
| `POB113_R` | relativo (%) | pendiente | 52.7% | 47.3% | 0.0 | 3.9 | 75.0 |  |
| `POB114` | absoluto | pendiente | 50.7% | 49.3% | 0.0 | 3.9 | 89.0 |  |
| `POB114_R` | relativo (%) | pendiente | 50.7% | 49.3% | 0.0 | 3.6 | 50.0 |  |
| `POB115` | absoluto | pendiente | 49.5% | 50.5% | 0.0 | 3.8 | 67.0 |  |
| `POB115_R` | relativo (%) | pendiente | 49.5% | 50.5% | 0.0 | 3.4 | 42.9 |  |
| `POB116` | absoluto | pendiente | 48.4% | 51.6% | 0.0 | 3.5 | 52.0 |  |
| `POB116_R` | relativo (%) | pendiente | 48.4% | 51.6% | 0.0 | 3.0 | 37.5 |  |
| `POB117` | absoluto | pendiente | 47.6% | 52.4% | 0.0 | 3.1 | 51.0 |  |
| `POB117_R` | relativo (%) | pendiente | 47.6% | 52.4% | 0.0 | 2.7 | 33.3 |  |
| `POB118` | absoluto | pendiente | 47.1% | 52.9% | 0.0 | 2.6 | 43.0 |  |
| `POB118_R` | relativo (%) | pendiente | 47.1% | 52.9% | 0.0 | 2.1 | 27.3 |  |
| `POB119` | absoluto | pendiente | 47.3% | 52.7% | 0.0 | 1.8 | 43.0 |  |
| `POB119_R` | relativo (%) | pendiente | 47.3% | 52.7% | 0.0 | 1.5 | 50.0 |  |
| `POB120` | absoluto | pendiente | 51.2% | 48.8% | 0.0 | 0.8 | 49.0 |  |
| `POB120_R` | relativo (%) | pendiente | 51.2% | 48.8% | 0.0 | 0.7 | 50.0 |  |
| `POB121` | absoluto | pendiente | 55.2% | 44.8% | 0.0 | 0.5 | 25.0 |  |
| `POB121_R` | relativo (%) | pendiente | 55.2% | 44.8% | 0.0 | 0.4 | 27.8 |  |
| `POB122` | absoluto | pendiente | 59.9% | 40.1% | 0.0 | 0.2 | 18.0 |  |
| `POB122_R` | relativo (%) | pendiente | 59.9% | 40.1% | 0.0 | 0.1 | 25.0 |  |
| `POB123` | absoluto | pendiente | 65.8% | 34.2% | 0.0 | 0.1 | 13.0 |  |
| `POB123_R` | relativo (%) | pendiente | 65.8% | 34.2% | 0.0 | 0.1 | 15.0 |  |
| `POB124` | absoluto | pendiente | 68.0% | 32.0% | 0.0 | 0.1 | 15.0 |  |
| `POB124_R` | relativo (%) | pendiente | 68.0% | 32.0% | 0.0 | 0.0 | 17.4 |  |
| `POB125_R` | relativo, NO es % (máx > 100) | pendiente | 81.1% | 18.9% | 0.0 | 98.4 | 23,200.0 |  |
| `POB126_R` | relativo, NO es % (máx > 100) | pendiente | 81.1% | 18.9% | 0.0 | 51.1 | 700.0 |  |
| `POB127_R` | relativo, NO es % (máx > 100) | pendiente | 81.1% | 18.9% | 0.0 | 39.0 | 230.0 |  |
| `POB128_R` | relativo, NO es % (máx > 100) | pendiente | 81.1% | 18.9% | 0.0 | 12.0 | 700.0 |  |
| `POB129_R` | relativo (%) | pendiente | 81.1% | 18.9% | 0.0 | 29.8 | 81.5 |  |
| `POB130_R` | relativo (%) | pendiente | 81.1% | 18.9% | 0.0 | 30.8 | 83.5 |  |
| `POB131_R` | relativo (%) | pendiente | 81.1% | 18.9% | 0.0 | 28.8 | 83.0 |  |
| `POB132_R` | relativo, NO es % (máx > 100) | pendiente | 80.1% | 19.9% | 0.0 | 64.9 | 4,800.0 |  |
| `POB133_R` | relativo, NO es % (máx > 100) | pendiente | 78.7% | 21.3% | 0.0 | 69.7 | 3,300.0 |  |
| `POB134_R` | relativo, NO es % (máx > 100) | pendiente | 78.8% | 21.2% | 0.0 | 56.2 | 1,800.0 |  |
| `RELIG1` | absoluto | pendiente | 81.0% | 19.0% | 0.0 | 74.1 | 1,146.0 |  |
| `RELIG1_R` | relativo (%) | pendiente | 81.0% | 19.0% | 0.0 | 89.1 | 100.0 |  |
| `RELIG2` | absoluto | pendiente | 69.8% | 30.2% | 0.0 | 4.2 | 104.0 |  |
| `RELIG2_R` | relativo (%) | pendiente | 69.8% | 30.2% | 0.0 | 5.0 | 100.0 |  |
| `RELIG3` | absoluto | pendiente | 78.3% | 21.7% | 0.0 | 0.0 | 35.0 |  |
| `RELIG3_R` | relativo (%) | pendiente | 78.3% | 21.7% | 0.0 | 0.1 | 71.4 |  |
| `RELIG4` | absoluto | pendiente | 66.3% | 33.7% | 0.0 | 5.1 | 127.0 |  |
| `RELIG4_R` | relativo (%) | pendiente | 66.3% | 33.7% | 0.0 | 6.3 | 100.0 |  |
| `SALUD1` | absoluto | Población afiliada a servicios de salud en alguna institución pública o privada (absoluto, habitantes) | 80.9% | 19.1% | 0.0 | 65.2 | 957.0 |  |
| `SALUD1_R` | relativo (%) | Población afiliada a servicios de salud en alguna institución pública o privada (relativo, % de la población total) | 80.9% | 19.1% | 0.0 | 78.7 | 100.0 |  |
| `SALUD2` | absoluto | Población sin afiliación a servicios de salud (absoluto, habitantes) | 74.2% | 25.8% | 0.0 | 18.9 | 325.0 |  |
| `SALUD2_R` | relativo (%) | Población sin afiliación a servicios de salud (relativo, % de la población total) | 74.2% | 25.8% | 0.0 | 22.5 | 100.0 |  |
| `SALUD3` | absoluto | Población afiliada a servicios de salud en el IMSS (absoluto, habitantes) | 77.2% | 22.8% | 0.0 | 37.7 | 664.0 |  |
| `SALUD3_R` | relativo (%) | Población afiliada a servicios de salud en el IMSS (relativo, % de la población afiliada a servicios de salud (SALUD1)) | 77.2% | 22.8% | 0.0 | 53.5 | 100.0 |  |
| `SALUD4` | absoluto | Población afiliada a servicios de salud en el ISSSTE (absoluto, habitantes) | 67.7% | 32.3% | 0.0 | 5.3 | 178.0 |  |
| `SALUD4_R` | relativo (%) | Población afiliada a servicios de salud en el ISSSTE (relativo, % de la población afiliada a servicios de salud (SALUD1)) | 67.7% | 32.3% | 0.0 | 8.6 | 100.0 |  |
| `SALUD5` | absoluto | Población afiliada a servicios de salud en el Instituto de Salud para el Bienestar (absoluto, habitantes) | 75.1% | 24.9% | 0.0 | 23.7 | 599.0 |  |
| `SALUD5_R` | relativo (%) | Población afiliada a servicios de salud en el Instituto de Salud para el Bienestar (relativo, % de la población afiliada a servicios de salud (SALUD1)) | 75.1% | 24.9% | 0.0 | 38.0 | 100.0 |  |
| `SALUD6` | absoluto | Población afiliada a servicios de salud en Pemex, Defensa o Marina (absoluto, habitantes) | 77.5% | 22.5% | 0.0 | 0.6 | 166.0 |  |
| `SALUD6_R` | relativo (%) | Población afiliada a servicios de salud en Pemex, Defensa o Marina (relativo, % de la población afiliada a servicios de salud (SALUD1)) | 77.5% | 22.5% | 0.0 | 1.0 | 100.0 |  |
| `SALUD7` | absoluto | Población afiliada a servicios de salud en una institución privada (absoluto, habitantes) | 71.7% | 28.3% | 0.0 | 1.6 | 559.0 |  |
| `SALUD7_R` | relativo (%) | Población afiliada a servicios de salud en una institución privada (relativo, % de la población afiliada a servicios de salud (SALUD1)) | 71.7% | 28.3% | 0.0 | 3.1 | 100.0 |  |
| `SALUD8` | absoluto | Población afiliada a servicios de salud en otra institución (absoluto, habitantes) | 76.2% | 23.8% | 0.0 | 0.3 | 177.0 |  |
| `SALUD8_R` | relativo (%) | Población afiliada a servicios de salud en otra institución (relativo, % de la población afiliada a servicios de salud (SALUD1)) | 76.2% | 23.8% | 0.0 | 0.5 | 100.0 |  |
| `SALUD9` | absoluto | Población afiliada a servicios de salud en el ISSSTE estatal (absoluto, habitantes) | 77.4% | 22.6% | 0.0 | 0.2 | 66.0 |  |
| `SALUD9_R` | relativo (%) | Población afiliada a servicios de salud en el ISSSTE estatal (relativo, % de la población afiliada a servicios de salud (SALUD1)) | 77.4% | 22.6% | 0.0 | 0.3 | 87.5 |  |
| `SALUD10` | absoluto | Población afiliada a servicios de salud en el IMSS Bienestar (absoluto, habitantes) | 77.5% | 22.5% | 0.0 | 0.2 | 100.0 |  |
| `SALUD10_R` | relativo (%) | Población afiliada a servicios de salud en el IMSS Bienestar (relativo, % de la población afiliada a servicios de salud (SALUD1)) | 77.5% | 22.5% | 0.0 | 0.3 | 100.0 |  |
| `SCONY1` | absoluto | pendiente | 77.9% | 22.1% | 0.0 | 24.1 | 334.0 |  |
| `SCONY1_R` | relativo (%) | pendiente | 77.9% | 22.1% | 0.0 | 35.1 | 100.0 |  |
| `SCONY4` | absoluto | pendiente | 80.5% | 19.5% | 0.0 | 35.7 | 595.0 |  |
| `SCONY4_R` | relativo (%) | pendiente | 80.5% | 19.5% | 0.0 | 55.2 | 100.0 |  |
| `SCONY7` | absoluto | pendiente | 63.4% | 36.6% | 0.0 | 8.6 | 133.0 |  |
| `SCONY7_R` | relativo (%) | pendiente | 63.4% | 36.6% | 0.0 | 11.2 | 100.0 |  |
| `SCONY10` | absoluto | pendiente | 58.4% | 41.6% | 0.0 | 3.6 | 71.0 |  |
| `SCONY10_R` | relativo (%) | pendiente | 58.4% | 41.6% | 0.0 | 17.5 | 100.0 |  |
| `VIV0` | absoluto | pendiente | 100.0% | 0.0% | 0.0 | 21.4 | 412.0 |  |
| `VIV1` | absoluto | pendiente | 88.8% | 11.2% | 0.0 | 19.8 | 348.0 |  |
| `VIV2` | absoluto | pendiente | 80.8% | 19.2% | 0.0 | 21.0 | 348.0 |  |
| `VIV2_R` | relativo (%) | pendiente | 80.8% | 19.2% | 0.0 | 97.4 | 100.0 |  |
| `VIV3` | absoluto | pendiente | 81.1% | 18.9% | 0.0 | 82.5 | 1,191.0 |  |
| `VIV3_R` | relativo (%) | pendiente | 81.1% | 18.9% | 0.0 | 99.8 | 100.0 |  |
| `VIV4` | absoluto | pendiente | 53.1% | 46.9% | 0.0 | 4.9 | 108.0 |  |
| `VIV4_R` | relativo (%) | pendiente | 53.1% | 46.9% | 0.0 | 15.9 | 95.3 |  |
| `VIV5` | absoluto | pendiente | 59.6% | 40.4% | 0.0 | 0.7 | 204.0 |  |
| `VIV5_R` | relativo (%) | pendiente | 59.6% | 40.4% | 0.0 | 2.3 | 94.0 |  |
| `VIV6` | absoluto | pendiente | 80.3% | 19.7% | 0.0 | 0.0 | 3.0 |  |
| `VIV6_R` | relativo (%) | pendiente | 80.3% | 19.7% | 0.0 | 0.0 | 60.0 |  |
| `VIV7` | absoluto | pendiente | 66.3% | 33.7% | 0.0 | 0.2 | 33.0 |  |
| `VIV7_R` | relativo (%) | pendiente | 66.3% | 33.7% | 0.0 | 0.9 | 100.0 |  |
| `VIV8` | absoluto | pendiente | 57.7% | 42.3% | 0.0 | 6.4 | 108.0 |  |
| `VIV8_R` | relativo (%) | pendiente | 57.7% | 42.3% | 0.0 | 25.4 | 100.0 |  |
| `VIV9` | absoluto | pendiente | 77.3% | 22.7% | 0.0 | 17.2 | 259.0 |  |
| `VIV9_R` | relativo (%) | pendiente | 77.3% | 22.7% | 0.0 | 77.6 | 100.0 |  |
| `VIV10` | absoluto | pendiente | 57.2% | 42.8% | 0.0 | 5.8 | 106.0 |  |
| `VIV10_R` | relativo (%) | pendiente | 57.2% | 42.8% | 0.0 | 23.4 | 100.0 |  |
| `VIV11` | absoluto | pendiente | 64.0% | 36.0% | 0.0 | 0.3 | 43.0 |  |
| `VIV11_R` | relativo (%) | pendiente | 64.0% | 36.0% | 0.0 | 1.0 | 100.0 |  |
| `VIV12` | absoluto | pendiente | 53.2% | 46.8% | 0.0 | 3.2 | 96.0 |  |
| `VIV12_R` | relativo (%) | pendiente | 53.2% | 46.8% | 0.0 | 11.8 | 100.0 |  |
| `VIV13` | absoluto | pendiente | 78.5% | 21.5% | 0.0 | 19.0 | 346.0 |  |
| `VIV13_R` | relativo (%) | pendiente | 78.5% | 21.5% | 0.0 | 86.3 | 100.0 |  |
| `VIV14` | absoluto | pendiente | 62.9% | 37.1% | 0.0 | 0.3 | 29.0 |  |
| `VIV14_R` | relativo (%) | pendiente | 62.9% | 37.1% | 0.0 | 0.9 | 100.0 |  |
| `VIV15` | absoluto | pendiente | 80.9% | 19.1% | 0.0 | 21.5 | 348.0 |  |
| `VIV15_R` | relativo (%) | pendiente | 80.9% | 19.1% | 0.0 | 99.5 | 100.0 |  |
| `VIV16` | absoluto | pendiente | 77.8% | 22.2% | 0.0 | 0.0 | 16.0 |  |
| `VIV16_R` | relativo (%) | pendiente | 77.8% | 22.2% | 0.0 | 0.0 | 100.0 |  |
| `VIV17` | absoluto | pendiente | 80.0% | 20.0% | 0.0 | 21.4 | 348.0 |  |
| `VIV17_R` | relativo (%) | pendiente | 80.0% | 20.0% | 0.0 | 97.7 | 100.0 |  |
| `VIV18` | absoluto | pendiente | 74.1% | 25.9% | 0.0 | 0.3 | 75.0 |  |
| `VIV18_R` | relativo (%) | pendiente | 74.1% | 25.9% | 0.0 | 2.2 | 100.0 |  |
| `VIV19` | absoluto | pendiente | 81.0% | 19.0% | 0.0 | 80.8 | 1,191.0 |  |
| `VIV19_R` | relativo (%) | pendiente | 81.0% | 19.0% | 0.0 | 97.1 | 100.0 |  |
| `VIV20` | absoluto | pendiente | 80.7% | 19.3% | 0.0 | 21.5 | 348.0 |  |
| `VIV20_R` | relativo (%) | pendiente | 80.7% | 19.3% | 0.0 | 98.9 | 100.0 |  |
| `VIV21` | absoluto | pendiente | 77.0% | 23.0% | 0.0 | 0.0 | 20.0 |  |
| `VIV21_R` | relativo (%) | pendiente | 77.0% | 23.0% | 0.0 | 0.1 | 100.0 |  |
| `VIV22` | absoluto | pendiente | 81.0% | 19.0% | 0.0 | 81.6 | 1,169.0 |  |
| `VIV22_R` | relativo (%) | pendiente | 81.0% | 19.0% | 0.0 | 98.5 | 100.0 |  |
| `VIV23` | absoluto | pendiente | 80.7% | 19.3% | 0.0 | 21.5 | 348.0 |  |
| `VIV23_R` | relativo (%) | pendiente | 80.7% | 19.3% | 0.0 | 98.9 | 100.0 |  |
| `VIV24` | absoluto | pendiente | 76.3% | 23.7% | 0.0 | 0.1 | 50.0 |  |
| `VIV24_R` | relativo (%) | pendiente | 76.3% | 23.7% | 0.0 | 0.4 | 100.0 |  |
| `VIV25` | absoluto | pendiente | 79.8% | 20.2% | 0.0 | 21.3 | 348.0 |  |
| `VIV25_R` | relativo (%) | pendiente | 79.8% | 20.2% | 0.0 | 97.0 | 100.0 |  |
| `VIV26` | absoluto | pendiente | 80.4% | 19.6% | 0.0 | 0.0 | 15.0 |  |
| `VIV26_R` | relativo (%) | pendiente | 80.4% | 19.6% | 0.0 | 0.0 | 100.0 |  |
| `VIV27` | absoluto | pendiente | 80.0% | 20.0% | 0.0 | 20.5 | 348.0 |  |
| `VIV27_R` | relativo (%) | pendiente | 80.0% | 20.0% | 0.0 | 94.2 | 100.0 |  |
| `VIV28` | absoluto | pendiente | 78.5% | 21.5% | 0.0 | 18.7 | 347.0 |  |
| `VIV28_R` | relativo (%) | pendiente | 78.5% | 21.5% | 0.0 | 84.7 | 100.0 |  |
| `VIV29` | absoluto | pendiente | 71.6% | 28.4% | 0.0 | 12.5 | 344.0 |  |
| `VIV29_R` | relativo (%) | pendiente | 71.6% | 28.4% | 0.0 | 55.7 | 100.0 |  |
| `VIV30` | absoluto | pendiente | 56.0% | 44.0% | 0.0 | 0.6 | 40.0 |  |
| `VIV30_R` | relativo (%) | pendiente | 56.0% | 44.0% | 0.0 | 2.1 | 100.0 |  |
| `VIV31` | absoluto | pendiente | 57.5% | 42.5% | 0.0 | 0.5 | 38.0 |  |
| `VIV31_R` | relativo (%) | pendiente | 57.5% | 42.5% | 0.0 | 1.7 | 100.0 |  |
| `VIV32` | absoluto | pendiente | 77.1% | 22.9% | 0.0 | 16.6 | 344.0 |  |
| `VIV32_R` | relativo (%) | pendiente | 77.1% | 22.9% | 0.0 | 75.1 | 100.0 |  |
| `VIV33` | absoluto | pendiente | 80.4% | 19.6% | 0.0 | 20.7 | 347.0 |  |
| `VIV33_R` | relativo (%) | pendiente | 80.4% | 19.6% | 0.0 | 95.6 | 100.0 |  |
| `VIV34` | absoluto | pendiente | 67.0% | 33.0% | 0.0 | 10.7 | 337.0 |  |
| `VIV34_R` | relativo (%) | pendiente | 67.0% | 33.0% | 0.0 | 45.2 | 100.0 |  |
| `VIV35` | absoluto | pendiente | 67.6% | 32.4% | 0.0 | 10.1 | 324.0 |  |
| `VIV35_R` | relativo (%) | pendiente | 67.6% | 32.4% | 0.0 | 41.8 | 100.0 |  |
| `VIV36` | absoluto | pendiente | 79.9% | 20.1% | 0.0 | 19.7 | 346.0 |  |
| `VIV36_R` | relativo (%) | pendiente | 79.9% | 20.1% | 0.0 | 91.0 | 100.0 |  |
| `VIV37` | absoluto | pendiente | 71.9% | 28.1% | 0.0 | 13.8 | 343.0 |  |
| `VIV37_R` | relativo (%) | pendiente | 71.9% | 28.1% | 0.0 | 59.2 | 100.0 |  |
| `VIV38` | absoluto | pendiente | 59.3% | 40.7% | 0.0 | 0.2 | 45.0 |  |
| `VIV38_R` | relativo (%) | pendiente | 59.3% | 40.7% | 0.0 | 0.5 | 100.0 |  |
| `VIV39` | absoluto | pendiente | 52.9% | 47.1% | 0.0 | 1.1 | 70.0 |  |
| `VIV39_R` | relativo (%) | pendiente | 52.9% | 47.1% | 0.0 | 3.7 | 100.0 |  |
| `VIV40` | absoluto | pendiente | 66.1% | 33.9% | 0.0 | 9.4 | 244.0 |  |
| `VIV40_R` | relativo (%) | pendiente | 66.1% | 33.9% | 0.0 | 42.5 | 100.0 |  |
| `VIV41` | absoluto | pendiente | 71.6% | 28.4% | 0.0 | 0.0 | 45.0 |  |
| `VIV41_R` | relativo (%) | pendiente | 71.6% | 28.4% | 0.0 | 0.1 | 100.0 |  |
| `VIV42` | absoluto | pendiente | 76.0% | 24.0% | 0.0 | 0.0 | 36.0 |  |
| `VIV42_R` | relativo (%) | pendiente | 76.0% | 24.0% | 0.0 | 0.0 | 65.5 |  |
| `VIV43` | absoluto | pendiente | 79.2% | 20.8% | 0.0 | 1.6 | 326.0 |  |
| `VIV43_R` | relativo (%) | pendiente | 79.2% | 20.8% | 0.0 | 2.8 | 100.0 |  |
| `VIV70` | absoluto | pendiente | 81.1% | 18.9% | 0.0 | 81.7 | 1,169.0 |  |
| `VIV70_R` | relativo (%) | pendiente | 81.1% | 18.9% | 0.0 | 98.8 | 100.0 |  |
| `VIV75` | absoluto | pendiente | 81.1% | 18.9% | 0.0 | 81.7 | 1,181.0 |  |
| `VIV75_R` | relativo (%) | pendiente | 81.1% | 18.9% | 0.0 | 98.8 | 100.0 |  |
| `VIV76` | absoluto | pendiente | 79.5% | 20.5% | 0.0 | 0.5 | 211.0 |  |
| `VIV76_R` | relativo (%) | pendiente | 79.5% | 20.5% | 0.0 | 0.9 | 100.0 |  |
| `VIV77` | absoluto | pendiente | 81.0% | 19.0% | 0.0 | 80.3 | 1,181.0 |  |
| `VIV77_R` | relativo (%) | pendiente | 81.0% | 19.0% | 0.0 | 96.3 | 100.0 |  |
| `VIV78` | absoluto | pendiente | 80.7% | 19.3% | 0.0 | 0.0 | 59.0 |  |
| `VIV78_R` | relativo (%) | pendiente | 80.7% | 19.3% | 0.0 | 0.0 | 100.0 |  |
| `VIV79` | absoluto | pendiente | 72.2% | 27.8% | 0.0 | 13.4 | 340.0 |  |
| `VIV79_R` | relativo (%) | pendiente | 72.2% | 27.8% | 0.0 | 58.3 | 100.0 |  |
| `VIV80` | absoluto | pendiente | 53.7% | 46.3% | 0.0 | 5.1 | 102.0 |  |
| `VIV80_R` | relativo (%) | pendiente | 53.7% | 46.3% | 0.0 | 20.7 | 100.0 |  |
| `VIV81` | absoluto | pendiente | 64.7% | 35.3% | 0.0 | 9.5 | 158.0 |  |
| `VIV81_R` | relativo (%) | pendiente | 64.7% | 35.3% | 0.0 | 41.2 | 100.0 |  |
| `VIV82` | absoluto | pendiente | 70.2% | 29.8% | 0.0 | 12.1 | 319.0 |  |
| `VIV82_R` | relativo (%) | Viviendas particulares habitadas con servicio de televisión de paga (relativo, %) | 70.2% | 29.8% | 0.0 | 51.8 | 100.0 | sí |
| `VIV83` | absoluto | pendiente | 59.0% | 41.0% | 0.0 | 5.3 | 317.0 |  |
| `VIV83_R` | relativo (%) | Viviendas particulares habitadas con servicio de películas, música o videos de paga por Internet ('streaming') (relativo, %) | 59.0% | 41.0% | 0.0 | 21.2 | 100.0 | sí |
| `VIV84` | absoluto | pendiente | 54.7% | 45.3% | 0.0 | 3.6 | 146.0 |  |
| `VIV84_R` | relativo (%) | Viviendas particulares habitadas con consola de videojuegos (relativo, %) | 54.7% | 45.3% | 0.0 | 13.2 | 100.0 | sí |
| `VIV90` | absoluto | pendiente | 77.4% | 22.6% | 0.0 | 18.6 | 347.0 |  |
| `VIV90_R` | relativo (%) | pendiente | 77.4% | 22.6% | 0.0 | 83.9 | 100.0 |  |
| `VIV91` | absoluto | pendiente | 63.3% | 36.7% | 0.0 | 8.9 | 348.0 |  |
| `VIV91_R` | relativo (%) | pendiente | 63.3% | 36.7% | 0.0 | 38.6 | 100.0 |  |
| `VIV92_R` | relativo (%) | pendiente | 81.1% | 18.9% | 0.0 | 3.8 | 10.5 |  |
| `VIV93_R` | relativo (%) | pendiente | 81.1% | 18.9% | 0.0 | 1.0 | 4.0 |  |
| `VIV94` | absoluto | pendiente | 81.1% | 18.9% | 0.0 | 21.5 | 348.0 |  |

### 1.3 Códigos negativos presentes

Valores negativos distintos encontrados en todas las variables y cuántas veces aparecen (celdas manzana x variable). Su significado debe confirmarse con la fuente oficial.

| Valor | Apariciones |
|---:|---:|
| -9 | 3,769 |
| -8 | 4,547,925 |
| -7 | 6,732 |
| -6 | 8,867,646 |

Las variables `_R` con máximo > 100 no son porcentajes. El tema Población de SCINCE incluye 'medidas' (relación hombres-mujeres, razón de dependencia, edad mediana e índice de envejecimiento), que pueden pasar de 100; confirmar cuál es cuál con la fuente oficial.

Verificación: relativas con máximo > 100: 13 (POB42_R, POB84_R, POB125_R, POB126_R, POB127_R, POB128_R, POB132_R, POB133_R, POB134_R, DISC14_R). Variables con descripción pendiente: 552 de 617.

## 2. DENUE (11, edición 05/2022)

Fuente: `data/raw/DENUE_Parquets/11.parquet`. **272,543 establecimientos** y **43 columnas**.

### 2.1 Campos

Las descripciones siguen la nomenclatura del DENUE y deben confirmarse con el descriptor de INEGI. `Presente` = % de registros con valor no vacío.

| Campo | Tipo | Descripción | Presente | Ejemplo |
|---|---|---|---:|---|
| `id` | int64 | Identificador numérico del registro | 100.0% | 9315750 |
| `clee` | string | Clave del establecimiento (CLEE), única por unidad económica | 100.0% | 11007237131000051000000000U7 |
| `nom_estab` | string | Nombre comercial del establecimiento | 100.0% | TRANSFORMA PROYECTO Y CONSTRUCCION SA DE |
| `raz_social` | string | Razón social | 15.6% | TRANSFORMA PROYECTO Y CONSTRUCCION SA DE |
| `codigo_act` | string | Código de la clase de actividad económica (SCIAN, 6 dígitos) | 100.0% | 237131 |
| `nombre_act` | string | Nombre de la clase de actividad económica | 100.0% | Construcción de obras de generación y co |
| `per_ocu` | string | Estrato de personal ocupado | 100.0% | 0 a 5 personas |
| `tipo_vial` | string | Tipo de vialidad | 99.8% | CALLE |
| `nom_vial` | string | Nombre de la vialidad | 100.0% | TENOCHTITLAN |
| `tipo_v_e_1` | string | Tipo de la 1.ª vialidad de referencia (entre calles) | 99.0% | PRIVADA |
| `nom_v_e_1` | string | Nombre de la 1.ª vialidad de referencia | 99.1% | LOS PIRULES |
| `tipo_v_e_2` | string | Tipo de la 2.ª vialidad de referencia | 99.0% | CALLE |
| `nom_v_e_2` | string | Nombre de la 2.ª vialidad de referencia | 99.1% | RAFAEL MOLINA |
| `tipo_v_e_3` | string | Tipo de la vialidad posterior | 99.1% | CALLE |
| `nom_v_e_3` | string | Nombre de la vialidad posterior | 99.2% | FRAY JOSU PALANCARTE |
| `numero_ext` | string | Número exterior | 83.5% | 616 |
| `letra_ext` | string | Letra o parte alfanumérica del número exterior | 37.0% | SN |
| `edificio` | string | Edificio | 6.2% | EDIFICIO TOME |
| `edificio_e` | string | Piso o nivel del edificio | 6.4% | PISO 2 |
| `numero_int` | string | Número interior | 33.2% | 301 |
| `letra_int` | string | Letra o parte alfanumérica del número interior | 3.5% | B Y 2B |
| `tipo_asent` | string | Tipo de asentamiento humano | 99.9% | COLONIA |
| `nomb_asent` | string | Nombre del asentamiento humano | 100.0% | ALAMEDA |
| `tipoCenCom` | string | Tipo de centro comercial | 6.1% | CENTRO Y PLAZA COMERCIAL |
| `nom_CenCom` | string | Nombre del centro comercial | 6.1% | CIUDAD INDUSTRIAL |
| `num_local` | string | Número de local | 6.2% | SN |
| `cod_postal` | string | Código postal | 98.9% | 38050 |
| `cve_ent` | string | Clave de entidad | 100.0% | 11 |
| `entidad` | string | Nombre de la entidad | 100.0% | GUANAJUATO |
| `cve_mun` | string | Clave de municipio | 100.0% | 007 |
| `municipio` | string | Nombre del municipio | 100.0% | Celaya |
| `cve_loc` | string | Clave de localidad | 100.0% | 0001 |
| `localidad` | string | Nombre de la localidad | 100.0% | Celaya |
| `ageb` | string | Clave del AGEB | 100.0% | 0122 |
| `manzana` | string | Clave de la manzana | 100.0% | 015 |
| `telefono` | string | Teléfono | 28.2% | 4771264274 |
| `correoelec` | string | Correo electrónico | 11.7% | ADMINISTRACION@TREECONTACTO.COM |
| `www` | string | Sitio de Internet | 4.5% | WWW.TREECONTACTO.COM |
| `tipoUniEco` | string | Tipo de unidad económica (fija o semifija) | 100.0% | Fijo |
| `latitud` | double | Latitud (grados, WGS84) | 100.0% | 20.52887881 |
| `longitud` | double | Longitud (grados, WGS84) | 100.0% | -100.80391523 |
| `fecha_alta` | string | Fecha de incorporación al DENUE | 100.0% | 2020-11 |
| `geometry` | list<element: int8 not null> | Geometría del punto (serialización de Sedona; ver docs/ESQUEMA_MONGODB.md) | 100.0% | — |

### 2.2 Jerarquía del SCIAN en `codigo_act`

`codigo_act` tiene 6 dígitos (clase): sector = 2 primeros, subsector = 3, rama = 4, subrama = 5, clase = 6. En Atlas se guardan como `actividad.sector`, `actividad.rama` y `actividad.clase`.

### 2.3 Establecimientos por sector

| Sector | Nombre | Establecimientos |
|---|---|---:|
| 46 | Comercio al por menor | 114,004 |
| 81 | Otros servicios excepto actividades gubernamentales | 36,649 |
| 72 | Servicios de alojamiento temporal y de preparación de alimentos y bebidas | 32,112 |
| 31 | Industrias manufactureras | 19,462 |
| 62 | Servicios de salud y de asistencia social | 11,992 |
| 43 | Comercio al por mayor | 10,497 |
| 33 | Industrias manufactureras | 7,200 |
| 32 | Industrias manufactureras | 6,513 |
| 61 | Servicios educativos | 6,122 |
| 54 | Servicios profesionales, científicos y técnicos | 5,496 |
| 53 | Servicios inmobiliarios y de alquiler de bienes muebles e intangibles | 4,319 |
| 52 | Servicios financieros y de seguros | 4,269 |
| 56 | Servicios de apoyo a los negocios y manejo de residuos | 3,919 |
| 71 | Servicios de esparcimiento culturales y deportivos, y otros servicios recreativos | 2,936 |
| 93 | Actividades legislativas, gubernamentales y de impartición de justicia | 2,760 |
| 48 | Transportes, correos y almacenamiento | 1,304 |
| 23 | Construcción | 1,217 |
| 51 | Información en medios masivos | 942 |
| 49 | Transportes, correos y almacenamiento | 383 |
| 22 | Energía eléctrica, agua y gas | 264 |
| 11 | Agricultura, cría y explotación de animales, aprovechamiento forestal, pesca y caza | 102 |
| 21 | Minería | 67 |
| 55 | Corporativos | 14 |

### 2.4 Las 40 clases de actividad más frecuentes

| `codigo_act` | `nombre_act` | Establecimientos |
|---|---|---:|
| 461110 | Comercio al por menor en tiendas de abarrotes, ultramarinos y misceláneas | 29,697 |
| 463211 | Comercio al por menor de ropa, excepto de bebé y lencería | 10,470 |
| 812110 | Salones y clínicas de belleza y peluquerías | 10,454 |
| 722514 | Restaurantes con servicio de preparación de tacos y tortas | 6,728 |
| 722513 | Restaurantes con servicio de preparación de antojitos | 6,339 |
| 465311 | Comercio al por menor de artículos de papelería | 5,989 |
| 461130 | Comercio al por menor de frutas y verduras frescas | 4,692 |
| 311830 | Elaboración de tortillas de maíz y molienda de nixtamal | 4,304 |
| 722515 | Cafeterías, fuentes de sodas, neverías, refresquerías y similares | 4,261 |
| 461121 | Comercio al por menor de carnes rojas | 3,969 |
| 811111 | Reparación mecánica en general de automóviles y camiones | 3,926 |
| 463310 | Comercio al por menor de calzado | 3,920 |
| 722517 | Restaurantes con servicio de preparación de pizzas, hamburguesas, hot dogs y pollos rostizados para llevar | 3,550 |
| 332320 | Fabricación de productos de herrería | 3,522 |
| 621211 | Consultorios dentales del sector privado | 3,235 |
| 467111 | Comercio al por menor en ferreterías y tlapalerías | 3,175 |
| 722519 | Servicios de preparación de otros alimentos para consumo inmediato | 2,617 |
| 813210 | Asociaciones y organizaciones religiosas | 2,590 |
| 316211 | Fabricación de calzado con corte de piel y cuero | 2,561 |
| 522110 | Banca múltiple | 2,532 |
| 311812 | Panificación tradicional | 2,453 |
| 466410 | Comercio al por menor de artículos usados | 2,431 |
| 722511 | Restaurantes con servicio de preparación de alimentos a la carta o de comida corrida | 2,342 |
| 722518 | Restaurantes que preparan otro tipo de alimentos para llevar | 2,338 |
| 464111 | Farmacias sin minisúper | 2,327 |
| 465912 | Comercio al por menor de regalos | 2,303 |
| 461190 | Comercio al por menor de otros alimentos | 2,070 |
| 561432 | Servicios de acceso a computadoras | 2,058 |
| 621113 | Consultorios de medicina especializada del sector privado | 2,049 |
| 316213 | Fabricación de calzado de plástico | 1,988 |
| 621111 | Consultorios de medicina general del sector privado | 1,896 |
| 461122 | Comercio al por menor de carne de aves | 1,879 |
| 462112 | Comercio al por menor en minisupers | 1,835 |
| 531113 | Alquiler sin intermediación de salones para fiestas y convenciones | 1,823 |
| 467115 | Comercio al por menor de artículos para la limpieza | 1,821 |
| 468211 | Comercio al por menor de partes y refacciones nuevas para automóviles, camionetas y camiones | 1,793 |
| 315229 | Confección en serie de otra ropa exterior de materiales textiles | 1,778 |
| 812410 | Estacionamientos y pensiones para vehículos automotores | 1,769 |
| 461160 | Comercio al por menor de dulces y materias primas para repostería | 1,714 |
| 541110 | Bufetes jurídicos | 1,634 |

### 2.5 Estratos de personal ocupado (`per_ocu`)

| Valor | Establecimientos |
|---|---:|
| 0 a 5 personas | 237,436 |
| 6 a 10 personas | 17,657 |
| 11 a 30 personas | 11,830 |
| 31 a 50 personas | 2,414 |
| 51 a 100 personas | 1,485 |
| 101 a 250 personas | 1,034 |
| 251 y más personas | 687 |

### 2.6 Tipo de unidad económica (`tipoUniEco`)

| Valor | Establecimientos |
|---|---:|
| Fijo | 267,192 |
| Semifijo | 5,351 |

### 2.7 Actividad de interés del análisis actual

- `611111`: Escuelas de educación preescolar del sector privado (414 establecimientos)
- `611112`: Escuelas de educación preescolar del sector público (1,065 establecimientos)
- `611121`: Escuelas de educación primaria del sector privado (102 establecimientos)
- `611122`: Escuelas de educación primaria del sector público (1,429 establecimientos)
- `611131`: Escuelas de educación secundaria general del sector privado (32 establecimientos)
- `611132`: Escuelas de educación secundaria general del sector público (410 establecimientos)
- `611141`: Escuelas de educación secundaria técnica del sector privado (1 establecimientos)
- `611142`: Escuelas de educación secundaria técnica del sector público (63 establecimientos)
