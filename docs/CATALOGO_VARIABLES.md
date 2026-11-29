# Catálogo de variables disponibles (SCINCE 2020 y DENUE)

Generado el 29/11/2026 con `scripts/07_catalogo_variables.py` a partir de los Parquet de INEGI en `data/raw/`. Las descripciones verificadas viven en `config/descripciones_variables.yaml`; se amplían ahí y se vuelve a generar este archivo.

Este catálogo describe lo que **hay** en los archivos (Aguascalientes). Para elegir variables de un análisis, ver `casos/fase1_aguascalientes/config.yaml` (`variables`).

## 1. SCINCE 2020 (01_AGS)

Fuente: `data/raw/SCINCE_Parquets/01_AGS.parquet`. **15,750 manzanas** y **617 variables numéricas** (más `CVEGEO`, `OID` y la geometría).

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
| `AFRO1` | absoluto | pendiente | 71.8% | 28.2% | 0.0 | 1.4 | 262.0 |  |
| `AFRO1_R` | relativo (%) | pendiente | 71.8% | 28.2% | 0.0 | 1.5 | 100.0 |  |
| `AFRO2` | absoluto | pendiente | 73.6% | 26.4% | 0.0 | 0.6 | 132.0 |  |
| `AFRO2_R` | relativo (%) | pendiente | 73.6% | 26.4% | 0.0 | 1.2 | 100.0 |  |
| `AFRO3` | absoluto | pendiente | 72.0% | 28.0% | 0.0 | 0.6 | 130.0 |  |
| `AFRO3_R` | relativo (%) | pendiente | 72.0% | 28.0% | 0.0 | 1.2 | 100.0 |  |
| `AFRO4` | absoluto | pendiente | 80.0% | 20.0% | 0.0 | 0.2 | 78.0 |  |
| `AFRO4_R` | relativo (%) | pendiente | 80.0% | 20.0% | 0.0 | 0.9 | 100.0 |  |
| `AFRO5` | absoluto | pendiente | 71.1% | 28.9% | 0.0 | 0.9 | 149.0 |  |
| `AFRO5_R` | relativo (%) | pendiente | 71.1% | 28.9% | 0.0 | 1.5 | 100.0 |  |
| `AFRO6` | absoluto | pendiente | 80.0% | 20.0% | 0.0 | 0.1 | 47.0 |  |
| `AFRO6_R` | relativo (%) | pendiente | 80.0% | 20.0% | 0.0 | 0.5 | 100.0 |  |
| `DISC1` | absoluto | pendiente | 60.6% | 39.4% | 0.0 | 5.6 | 69.0 |  |
| `DISC1_R` | relativo (%) | pendiente | 60.6% | 39.4% | 0.0 | 5.4 | 66.7 |  |
| `DISC2` | absoluto | pendiente | 54.6% | 45.4% | 0.0 | 2.9 | 44.0 |  |
| `DISC2_R` | relativo (%) | pendiente | 54.6% | 45.4% | 0.0 | 5.0 | 70.0 |  |
| `DISC3` | absoluto | pendiente | 52.5% | 47.5% | 0.0 | 2.4 | 33.0 |  |
| `DISC3_R` | relativo (%) | pendiente | 52.5% | 47.5% | 0.0 | 4.1 | 66.7 |  |
| `DISC4` | absoluto | pendiente | 64.6% | 35.4% | 0.0 | 0.2 | 11.0 |  |
| `DISC4_R` | relativo (%) | pendiente | 64.6% | 35.4% | 0.0 | 0.4 | 40.0 |  |
| `DISC5` | absoluto | pendiente | 54.6% | 45.4% | 0.0 | 2.3 | 53.0 |  |
| `DISC5_R` | relativo (%) | pendiente | 54.6% | 45.4% | 0.0 | 3.0 | 75.0 |  |
| `DISC6` | absoluto | pendiente | 55.7% | 44.3% | 0.0 | 2.4 | 49.0 |  |
| `DISC6_R` | relativo (%) | pendiente | 55.7% | 44.3% | 0.0 | 14.4 | 100.0 |  |
| `DISC7` | absoluto | pendiente | 54.2% | 45.8% | 0.0 | 2.5 | 38.0 |  |
| `DISC7_R` | relativo (%) | pendiente | 54.2% | 45.8% | 0.0 | 28.4 | 100.0 |  |
| `DISC8` | absoluto | pendiente | 55.8% | 44.2% | 0.0 | 2.1 | 58.0 |  |
| `DISC8_R` | relativo (%) | pendiente | 55.8% | 44.2% | 0.0 | 22.5 | 100.0 |  |
| `DISC9` | absoluto | pendiente | 59.6% | 40.4% | 0.0 | 0.3 | 13.0 |  |
| `DISC9_R` | relativo (%) | pendiente | 59.6% | 40.4% | 0.0 | 2.3 | 100.0 |  |
| `DISC10` | absoluto | pendiente | 56.6% | 43.4% | 0.0 | 0.5 | 13.0 |  |
| `DISC10_R` | relativo (%) | pendiente | 56.6% | 43.4% | 0.0 | 4.6 | 100.0 |  |
| `DISC11` | absoluto | pendiente | 56.2% | 43.8% | 0.0 | 0.5 | 27.0 |  |
| `DISC11_R` | relativo (%) | pendiente | 56.2% | 43.8% | 0.0 | 4.6 | 100.0 |  |
| `DISC12` | absoluto | pendiente | 56.7% | 43.3% | 0.0 | 0.5 | 19.0 |  |
| `DISC12_R` | relativo (%) | pendiente | 56.7% | 43.3% | 0.0 | 4.7 | 100.0 |  |
| `DISC13` | absoluto | pendiente | 52.0% | 48.0% | 0.0 | 1.2 | 30.0 |  |
| `DISC13_R` | relativo (%) | pendiente | 52.0% | 48.0% | 0.0 | 1.0 | 61.8 |  |
| `DISC14` | absoluto | pendiente | 84.9% | 15.1% | 0.0 | 73.4 | 1,061.0 |  |
| `DISC14_R` | relativo (%) | pendiente | 84.9% | 15.1% | 0.0 | 82.7 | 100.0 |  |
| `DISC15` | absoluto | pendiente | 71.8% | 28.2% | 0.0 | 12.3 | 154.0 |  |
| `DISC15_R` | relativo (%) | pendiente | 71.8% | 28.2% | 0.0 | 12.9 | 83.3 |  |
| `DISC16` | absoluto | pendiente | 63.4% | 36.6% | 0.0 | 7.1 | 84.0 |  |
| `DISC16_R` | relativo (%) | pendiente | 63.4% | 36.6% | 0.0 | 13.5 | 100.0 |  |
| `DISC17` | absoluto | pendiente | 61.2% | 38.8% | 0.0 | 6.3 | 70.0 |  |
| `DISC17_R` | relativo (%) | pendiente | 61.2% | 38.8% | 0.0 | 12.5 | 100.0 |  |
| `DISC18` | absoluto | pendiente | 57.8% | 42.2% | 0.0 | 0.8 | 20.0 |  |
| `DISC18_R` | relativo (%) | pendiente | 57.8% | 42.2% | 0.0 | 2.2 | 80.0 |  |
| `DISC19` | absoluto | pendiente | 65.1% | 34.9% | 0.0 | 8.2 | 127.0 |  |
| `DISC19_R` | relativo (%) | pendiente | 65.1% | 34.9% | 0.0 | 12.7 | 100.0 |  |
| `DISC20` | absoluto | pendiente | 56.8% | 43.2% | 0.0 | 3.8 | 45.0 |  |
| `DISC20_R` | relativo (%) | pendiente | 56.8% | 43.2% | 0.0 | 25.0 | 100.0 |  |
| `ECO1` | absoluto | pendiente | 84.8% | 15.2% | 0.0 | 45.0 | 688.0 |  |
| `ECO1_R` | relativo (%) | Porcentaje de población de 12 años y más económicamente activa (relativo, % de la población de 12 años y más) | 84.8% | 15.2% | 0.0 | 64.0 | 100.0 | sí |
| `ECO2` | absoluto | pendiente | 81.2% | 18.8% | 0.0 | 20.0 | 284.0 |  |
| `ECO2_R` | relativo (%) | Porcentaje de población femenina de 12 años y más económicamente activa (relativo, % de la población femenina de 12 años y más) | 81.2% | 18.8% | 0.0 | 53.3 | 100.0 |  |
| `ECO3` | absoluto | pendiente | 83.9% | 16.1% | 0.0 | 26.1 | 404.0 |  |
| `ECO3_R` | relativo (%) | Porcentaje de población masculina de 12 años y más económicamente activa (relativo, % de la población masculina de 12 años y más) | 83.9% | 16.1% | 0.0 | 76.7 | 100.0 |  |
| `ECO4` | absoluto | pendiente | 84.7% | 15.3% | 0.0 | 44.1 | 675.0 |  |
| `ECO4_R` | relativo (%) | Porcentaje de población de 12 años y más ocupada (relativo, % de la población económicamente activa) | 84.7% | 15.3% | 0.0 | 98.0 | 100.0 |  |
| `ECO5` | absoluto | pendiente | 81.0% | 19.0% | 0.0 | 19.8 | 281.0 |  |
| `ECO5_R` | relativo (%) | Porcentaje de población femenina de 12 años y más ocupada (relativo, % de la población femenina económicamente activa) | 81.0% | 19.0% | 0.0 | 97.9 | 100.0 |  |
| `ECO6` | absoluto | pendiente | 83.7% | 16.3% | 0.0 | 25.5 | 394.0 |  |
| `ECO6_R` | relativo (%) | Porcentaje de población masculina de 12 años y más ocupada (relativo, % de la población masculina económicamente activa) | 83.7% | 16.3% | 0.0 | 97.6 | 100.0 |  |
| `ECO7` | absoluto | pendiente | 65.0% | 35.0% | 0.0 | 0.3 | 18.0 |  |
| `ECO7_R` | relativo (%) | Porcentaje de población de 12 años y más ocupada sin escolaridad (relativo, % de la población de 12 años y más ocupada) | 65.0% | 35.0% | 0.0 | 0.5 | 75.0 |  |
| `ECO10` | absoluto | pendiente | 65.7% | 34.3% | 0.0 | 7.3 | 107.0 |  |
| `ECO10_R` | relativo (%) | Porcentaje de población de 12 años y más ocupada con al menos un grado aprobado en educación primaria (relativo, % de la población de 12 años y más ocupada) | 65.7% | 34.3% | 0.0 | 14.8 | 100.0 |  |
| `ECO13` | absoluto | pendiente | 55.7% | 44.3% | 0.0 | 1.2 | 44.0 |  |
| `ECO13_R` | relativo (%) | Porcentaje de población de 12 años y más ocupada con secundaria o equivalente incompleta (relativo, % de la población de 12 años y más ocupada) | 55.7% | 44.3% | 0.0 | 2.0 | 75.0 |  |
| `ECO16` | absoluto | pendiente | 72.3% | 27.7% | 0.0 | 13.7 | 241.0 |  |
| `ECO16_R` | relativo (%) | Porcentaje de población de 12 años y más ocupada con secundaria o equivalente completa (relativo, % de la población de 12 años y más ocupada) | 72.3% | 27.7% | 0.0 | 28.2 | 100.0 |  |
| `ECO19` | absoluto | pendiente | 73.6% | 26.4% | 0.0 | 11.8 | 221.0 |  |
| `ECO19_R` | relativo (%) | Porcentaje de población de 12 años y más ocupada con al menos un grado aprobado en educación media superior (relativo, % de la población de 12 años y más ocupada) | 73.6% | 26.4% | 0.0 | 24.1 | 100.0 |  |
| `ECO22` | absoluto | pendiente | 74.2% | 25.8% | 0.0 | 15.6 | 327.0 |  |
| `ECO22_R` | relativo (%) | Porcentaje de población de 12 años y más ocupada con al menos un grado aprobado en educación superior o posgrado (relativo, % de la población de 12 años y más ocupada) | 74.2% | 25.8% | 0.0 | 37.2 | 100.0 |  |
| `ECO25` | absoluto | pendiente | 55.9% | 44.1% | 0.0 | 0.7 | 18.0 |  |
| `ECO25_R` | relativo (%) | Porcentaje de población de 12 años y más desocupada (relativo, % de la población económicamente activa) | 55.9% | 44.1% | 0.0 | 1.1 | 100.0 |  |
| `ECO26` | absoluto | pendiente | 67.9% | 32.1% | 0.0 | 0.1 | 7.0 |  |
| `ECO26_R` | relativo (%) | Porcentaje de población femenina de 12 años y más desocupada (relativo, % de la población femenina económicamente activa) | 67.9% | 32.1% | 0.0 | 0.2 | 77.8 |  |
| `ECO27` | absoluto | pendiente | 59.1% | 40.9% | 0.0 | 0.4 | 16.0 |  |
| `ECO27_R` | relativo (%) | Porcentaje de población masculina de 12 años y más desocupada (relativo, % de la población masculina económicamente activa) | 59.1% | 40.9% | 0.0 | 0.9 | 91.7 |  |
| `ECO28` | absoluto | pendiente | 82.9% | 17.1% | 0.0 | 25.8 | 329.0 |  |
| `ECO28_R` | relativo (%) | Porcentaje de población de 12 años y más no económicamente activa (relativo, % de la población de 12 años y más) | 82.9% | 17.1% | 0.0 | 36.4 | 100.0 |  |
| `ECO29` | absoluto | pendiente | 80.9% | 19.1% | 0.0 | 18.0 | 292.0 |  |
| `ECO29_R` | relativo (%) | Porcentaje de población femenina de 12 años y más no económicamente activa (relativo, % de la población femenina de 12 años y más) | 80.9% | 19.1% | 0.0 | 48.4 | 100.0 |  |
| `ECO30` | absoluto | pendiente | 71.4% | 28.6% | 0.0 | 9.2 | 110.0 |  |
| `ECO30_R` | relativo (%) | Porcentaje de población masculina de 12 años y más no económicamente activa (relativo, % de la población masculina de 12 años y más) | 71.4% | 28.6% | 0.0 | 24.6 | 100.0 |  |
| `ECO31` | absoluto | pendiente | 58.4% | 41.6% | 0.0 | 3.8 | 64.0 |  |
| `ECO31_R` | relativo (%) | Porcentaje de población de 12 años y más no económicamente activa que es pensionada o jubilada (relativo, % de la población de 12 años y más no económicamente activa) | 58.4% | 41.6% | 0.0 | 11.7 | 100.0 |  |
| `ECO34` | absoluto | pendiente | 73.9% | 26.1% | 0.0 | 10.8 | 292.0 |  |
| `ECO34_R` | relativo (%) | Porcentaje de población de 12 años y más no económicamente activa que se dedica a estudiar (relativo, % de la población de 12 años y más no económicamente activa) | 73.9% | 26.1% | 0.0 | 39.1 | 100.0 |  |
| `ECO37` | absoluto | pendiente | 75.0% | 25.0% | 0.0 | 11.2 | 131.0 |  |
| `ECO37_R` | relativo (%) | Porcentaje de población de 12 años y más no económicamente activa que se dedica a los quehaceres del hogar (relativo, % de la población de 12 años y más no económicamente activa) | 75.0% | 25.0% | 0.0 | 41.6 | 100.0 |  |
| `ECO40` | absoluto | pendiente | 61.8% | 38.2% | 0.0 | 0.5 | 19.0 |  |
| `ECO40_R` | relativo (%) | Porcentaje de población de 12 años y más no económicamente activa que tiene alguna discapacidad, limitación, problema o situación mental permanente que le impide trabajar (relativo, % de la población de 12 años y más no económicamente activa) | 61.8% | 38.2% | 0.0 | 1.3 | 62.5 |  |
| `ECO43` | absoluto | pendiente | 55.3% | 44.7% | 0.0 | 2.1 | 104.0 |  |
| `ECO43_R` | relativo (%) | Porcentaje de población de 12 años y más no económicamente activa que tiene otra razón que le impide trabajar (relativo, % de la población de 12 años y más no económicamente activa) | 55.3% | 44.7% | 0.0 | 6.1 | 100.0 |  |
| `EDU1` | absoluto | pendiente | 53.6% | 46.4% | 0.0 | 3.8 | 45.0 |  |
| `EDU1_R` | relativo (%) | Porcentaje de población de 3 a 5 años que asiste a la escuela (relativo, % de la población de 3 a 5 años) | 53.6% | 46.4% | 0.0 | 48.8 | 100.0 |  |
| `EDU4` | absoluto | pendiente | 53.4% | 46.6% | 0.0 | 2.2 | 29.0 |  |
| `EDU4_R` | relativo (%) | Porcentaje de población de 3 a 5 años que no asiste a la escuela (relativo, % de la población de 3 a 5 años) | 53.4% | 46.6% | 0.0 | 23.5 | 100.0 |  |
| `EDU7` | absoluto | pendiente | 72.9% | 27.1% | 0.0 | 10.5 | 126.0 |  |
| `EDU7_R` | relativo (%) | Porcentaje de población de 6 a 11 años que asiste a la escuela (relativo, % de la población de 6 a 11 años) | 72.9% | 27.1% | 0.0 | 91.9 | 100.0 |  |
| `EDU10` | absoluto | pendiente | 70.5% | 29.5% | 0.0 | 0.1 | 16.0 |  |
| `EDU10_R` | relativo (%) | Porcentaje de población de 6 a 11 años que no asiste a la escuela (relativo, % de la población de 6 a 11 años) | 70.5% | 29.5% | 0.0 | 0.7 | 100.0 |  |
| `EDU13` | absoluto | pendiente | 60.7% | 39.3% | 0.0 | 5.5 | 83.0 |  |
| `EDU13_R` | relativo (%) | Porcentaje de población de 12 a 14 años que asiste a la escuela (relativo, % de la población de 12 a 14 años) | 60.7% | 39.3% | 0.0 | 77.4 | 100.0 |  |
| `EDU16` | absoluto | pendiente | 66.5% | 33.5% | 0.0 | 0.2 | 12.0 |  |
| `EDU16_R` | relativo (%) | Porcentaje de población de 12 a 14 años que no asiste a la escuela (relativo, % de la población de 12 a 14 años) | 66.5% | 33.5% | 0.0 | 1.6 | 100.0 |  |
| `EDU19` | absoluto | pendiente | 75.2% | 24.8% | 0.0 | 12.1 | 169.0 |  |
| `EDU19_R` | relativo (%) | Porcentaje de población de 8 a 14 años que sabe leer y escribir (relativo, % de la población de 8 a 14 años) | 75.2% | 24.8% | 0.0 | 94.0 | 100.0 |  |
| `EDU22` | absoluto | pendiente | 73.2% | 26.8% | 0.0 | 0.0 | 7.0 |  |
| `EDU22_R` | relativo (%) | Porcentaje de población de 8 a 14 años que no sabe leer y escribir (relativo, % de la población de 8 a 14 años) | 73.2% | 26.8% | 0.0 | 0.1 | 33.3 |  |
| `EDU25` | absoluto | pendiente | 85.0% | 15.0% | 0.0 | 64.2 | 920.0 |  |
| `EDU25_R` | relativo (%) | Porcentaje de población de 15 años y más alfabeta (relativo, % de la población de 15 años y más) | 85.0% | 15.0% | 0.0 | 98.1 | 100.0 |  |
| `EDU28` | absoluto | pendiente | 59.1% | 40.9% | 0.0 | 1.0 | 25.0 |  |
| `EDU28_R` | relativo (%) | Porcentaje de población de 15 años y más analfabeta (relativo, % de la población de 15 años y más) | 59.1% | 40.9% | 0.0 | 1.2 | 45.5 |  |
| `EDU31` | absoluto | pendiente | 58.4% | 41.6% | 0.0 | 1.4 | 36.0 |  |
| `EDU31_R` | relativo (%) | Porcentaje de población de 15 años y más sin escolaridad (no aprobó ningún grado escolar o solo tiene nivel preescolar) (relativo, % de la población de 15 años y más) | 58.4% | 41.6% | 0.0 | 1.7 | 63.6 |  |
| `EDU34` | absoluto | pendiente | 73.0% | 27.0% | 0.0 | 14.5 | 178.0 |  |
| `EDU34_R` | relativo (%) | Porcentaje de población de 15 años y más con educación básica incompleta (máxima escolaridad: algún grado en primaria, técnico o comercial con antecedente de primaria, o uno o dos grados en secundaria) (relativo, % de la población de 15 años y más) | 73.0% | 27.0% | 0.0 | 20.8 | 93.8 |  |
| `EDU37` | absoluto | pendiente | 76.3% | 23.7% | 0.0 | 19.1 | 324.0 |  |
| `EDU37_R` | relativo (%) | Porcentaje de población de 15 años y más con educación básica completa (máxima escolaridad: tres grados en secundaria) (relativo, % de la población de 15 años y más) | 76.3% | 23.7% | 0.0 | 27.5 | 100.0 |  |
| `EDU40` | absoluto | pendiente | 83.0% | 17.0% | 0.0 | 34.8 | 597.0 |  |
| `EDU40_R` | relativo (%) | Porcentaje de población de 15 años y más con educación posbásica (algún grado en bachillerato o más; incluye a quienes no especificaron los grados) (relativo, % de la población de 15 años y más) | 83.0% | 17.0% | 0.0 | 54.3 | 100.0 |  |
| `EDU43` | absoluto | pendiente | 77.4% | 22.6% | 0.0 | 15.2 | 273.0 |  |
| `EDU43_R` | relativo (%) | Porcentaje de población de 18 años y más con al menos un grado aprobado en educación media superior (relativo, % de la población de 18 años y más) | 77.4% | 22.6% | 0.0 | 23.5 | 80.0 |  |
| `EDU46` | absoluto | pendiente | 73.4% | 26.6% | 0.0 | 16.3 | 364.0 |  |
| `EDU46_R` | relativo (%) | Porcentaje de población de 25 años y más con al menos un grado aprobado en educación superior (relativo, % de la población de 25 años y más) | 73.4% | 26.6% | 0.0 | 33.8 | 100.0 | sí |
| `EDU49_R` | promedio (años; NO es %) | Grado promedio de escolaridad (años de escolaridad aprobados; excluye a quienes no especificaron los grados) (promedio; NO es porcentaje) | 85.0% | 15.0% | 0.0 | 10.9 | 17.8 |  |
| `EDU50_R` | promedio (años; NO es %) | Grado promedio de escolaridad de la población femenina (años de escolaridad aprobados) (promedio; NO es porcentaje) | 85.0% | 15.0% | 0.0 | 10.8 | 17.7 |  |
| `EDU51_R` | promedio (años; NO es %) | Grado promedio de escolaridad de la población masculina (años de escolaridad aprobados) (promedio; NO es porcentaje) | 85.0% | 15.0% | 0.0 | 11.0 | 19.0 |  |
| `FEC1_R` | relativo (%) | pendiente | 85.0% | 15.0% | 0.0 | 2.0 | 9.0 |  |
| `FEC2_R` | relativo (%) | pendiente | 85.0% | 15.0% | 0.0 | 1.5 | 6.0 |  |
| `FEC3_R` | relativo (%) | pendiente | 85.0% | 15.0% | 0.0 | 8.2 | 100.0 |  |
| `HOGAR1` | absoluto | pendiente | 85.0% | 15.0% | 0.0 | 24.6 | 321.0 |  |
| `HOGAR2` | absoluto | pendiente | 70.4% | 29.6% | 0.0 | 9.2 | 85.0 |  |
| `HOGAR2_R` | relativo (%) | pendiente | 70.4% | 29.6% | 0.0 | 33.0 | 100.0 |  |
| `HOGAR3` | absoluto | pendiente | 82.1% | 17.9% | 0.0 | 17.3 | 244.0 |  |
| `HOGAR3_R` | relativo (%) | pendiente | 82.1% | 17.9% | 0.0 | 69.7 | 100.0 |  |
| `HOGAR4` | absoluto | pendiente | 85.0% | 15.0% | 0.0 | 88.9 | 1,273.0 |  |
| `HOGAR5` | absoluto | pendiente | 82.1% | 17.9% | 0.0 | 26.4 | 300.0 |  |
| `HOGAR5_R` | relativo (%) | pendiente | 82.1% | 17.9% | 0.0 | 29.0 | 100.0 |  |
| `HOGAR6` | absoluto | pendiente | 84.7% | 15.3% | 0.0 | 63.5 | 1,009.0 |  |
| `HOGAR6_R` | relativo (%) | pendiente | 84.7% | 15.3% | 0.0 | 71.8 | 100.0 |  |
| `HOGAR7` | absoluto | pendiente | 54.0% | 46.0% | 0.0 | 3.8 | 65.0 |  |
| `HOGAR7_R` | relativo (%) | pendiente | 54.0% | 46.0% | 0.0 | 12.1 | 100.0 |  |
| `HOGAR10` | absoluto | pendiente | 78.3% | 21.7% | 0.0 | 10.0 | 181.0 |  |
| `HOGAR10_R` | relativo (%) | pendiente | 78.3% | 21.7% | 0.0 | 10.8 | 100.0 |  |
| `HOGAR13` | absoluto | pendiente | 81.0% | 19.0% | 0.0 | 16.6 | 259.0 |  |
| `HOGAR13_R` | relativo (%) | pendiente | 81.0% | 19.0% | 0.0 | 65.7 | 100.0 |  |
| `HOGAR16` | absoluto | pendiente | 84.7% | 15.3% | 0.0 | 61.5 | 1,068.0 |  |
| `HOGAR16_R` | relativo (%) | pendiente | 84.7% | 15.3% | 0.0 | 68.7 | 100.0 |  |
| `HOGAR19` | absoluto | pendiente | 62.1% | 37.9% | 0.0 | 7.3 | 92.0 |  |
| `HOGAR19_R` | relativo (%) | pendiente | 62.1% | 37.9% | 0.0 | 27.3 | 100.0 |  |
| `HOGAR22` | absoluto | pendiente | 78.3% | 21.7% | 0.0 | 19.5 | 241.0 |  |
| `HOGAR22_R` | relativo (%) | pendiente | 78.3% | 21.7% | 0.0 | 22.4 | 100.0 |  |
| `HOGAR25` | absoluto | pendiente | 51.1% | 48.9% | 0.0 | 3.1 | 42.0 |  |
| `HOGAR25_R` | relativo (%) | pendiente | 51.1% | 48.9% | 0.0 | 26.5 | 100.0 |  |
| `HOGAR26` | absoluto | pendiente | 81.8% | 18.2% | 0.0 | 9.1 | 158.0 |  |
| `HOGAR26_R` | relativo (%) | pendiente | 81.8% | 18.2% | 0.0 | 33.4 | 100.0 |  |
| `INDI1` | absoluto | pendiente | 77.5% | 22.5% | 0.0 | 0.1 | 28.0 |  |
| `INDI1_R` | relativo (%) | pendiente | 77.5% | 22.5% | 0.0 | 0.1 | 54.5 |  |
| `INDI4` | absoluto | pendiente | 84.9% | 15.1% | 0.0 | 0.0 | 7.0 |  |
| `INDI4_R` | relativo (%) | pendiente | 84.9% | 15.1% | 0.0 | 0.0 | 5.5 |  |
| `INDI7` | absoluto | pendiente | 77.6% | 22.4% | 0.0 | 0.1 | 28.0 |  |
| `INDI7_R` | relativo (%) | pendiente | 77.6% | 22.4% | 0.0 | 0.1 | 54.5 |  |
| `INDI10` | absoluto | pendiente | 77.5% | 22.5% | 0.0 | 0.1 | 27.0 |  |
| `INDI10_R` | relativo (%) | pendiente | 77.5% | 22.5% | 0.0 | 0.1 | 60.0 |  |
| `INDI13` | absoluto | pendiente | 84.9% | 15.1% | 0.0 | 0.0 | 6.0 |  |
| `INDI13_R` | relativo (%) | pendiente | 84.9% | 15.1% | 0.0 | 0.0 | 5.1 |  |
| `INDI16` | absoluto | pendiente | 77.6% | 22.4% | 0.0 | 0.1 | 27.0 |  |
| `INDI16_R` | relativo (%) | pendiente | 77.6% | 22.4% | 0.0 | 0.1 | 60.0 |  |
| `INDI19` | absoluto | pendiente | 77.8% | 22.2% | 0.0 | 0.0 | 9.0 |  |
| `INDI19_R` | relativo (%) | pendiente | 77.8% | 22.2% | 0.0 | 0.0 | 100.0 |  |
| `INDI20` | absoluto | pendiente | 82.9% | 17.1% | 0.0 | 0.3 | 41.0 |  |
| `INDI20_R` | relativo (%) | pendiente | 82.9% | 17.1% | 0.0 | 0.4 | 100.0 |  |
| `MIG1` | absoluto | pendiente | 84.8% | 15.2% | 0.0 | 69.4 | 981.0 |  |
| `MIG1_R` | relativo (%) | pendiente | 84.8% | 15.2% | 0.0 | 77.1 | 100.0 |  |
| `MIG2` | absoluto | pendiente | 83.9% | 16.1% | 0.0 | 35.8 | 496.0 |  |
| `MIG2_R` | relativo (%) | pendiente | 83.9% | 16.1% | 0.0 | 77.1 | 100.0 |  |
| `MIG3` | absoluto | pendiente | 83.8% | 16.2% | 0.0 | 34.3 | 485.0 |  |
| `MIG3_R` | relativo (%) | pendiente | 83.8% | 16.2% | 0.0 | 77.7 | 100.0 |  |
| `MIG4` | absoluto | pendiente | 78.2% | 21.8% | 0.0 | 20.3 | 324.0 |  |
| `MIG4_R` | relativo (%) | pendiente | 78.2% | 21.8% | 0.0 | 23.1 | 100.0 |  |
| `MIG5` | absoluto | pendiente | 72.4% | 27.6% | 0.0 | 11.3 | 295.0 |  |
| `MIG5_R` | relativo (%) | pendiente | 72.4% | 27.6% | 0.0 | 24.0 | 100.0 |  |
| `MIG6` | absoluto | pendiente | 71.9% | 28.1% | 0.0 | 10.3 | 158.0 |  |
| `MIG6_R` | relativo (%) | pendiente | 71.9% | 28.1% | 0.0 | 23.2 | 100.0 |  |
| `MIG7` | absoluto | pendiente | 62.9% | 37.1% | 0.0 | 0.7 | 45.0 |  |
| `MIG7_R` | relativo (%) | pendiente | 62.9% | 37.1% | 0.0 | 0.9 | 72.7 |  |
| `MIG8` | absoluto | pendiente | 84.9% | 15.1% | 0.0 | 77.0 | 1,099.0 |  |
| `MIG8_R` | relativo (%) | pendiente | 84.9% | 15.1% | 0.0 | 93.9 | 100.0 |  |
| `MIG9` | absoluto | pendiente | 84.5% | 15.5% | 0.0 | 40.0 | 550.0 |  |
| `MIG9_R` | relativo (%) | pendiente | 84.5% | 15.5% | 0.0 | 94.5 | 100.0 |  |
| `MIG10` | absoluto | pendiente | 84.4% | 15.6% | 0.0 | 37.4 | 549.0 |  |
| `MIG10_R` | relativo (%) | pendiente | 84.4% | 15.6% | 0.0 | 93.6 | 100.0 |  |
| `MIG11` | absoluto | pendiente | 66.5% | 33.5% | 0.0 | 4.5 | 129.0 |  |
| `MIG11_R` | relativo (%) | pendiente | 66.5% | 33.5% | 0.0 | 5.8 | 100.0 |  |
| `MIG12` | absoluto | pendiente | 61.9% | 38.1% | 0.0 | 2.1 | 128.0 |  |
| `MIG12_R` | relativo (%) | pendiente | 61.9% | 38.1% | 0.0 | 4.8 | 100.0 |  |
| `MIG13` | absoluto | pendiente | 59.3% | 40.7% | 0.0 | 2.2 | 42.0 |  |
| `MIG13_R` | relativo (%) | pendiente | 59.3% | 40.7% | 0.0 | 5.3 | 100.0 |  |
| `MIG14` | absoluto | pendiente | 80.2% | 19.8% | 0.0 | 0.1 | 24.0 |  |
| `MIG14_R` | relativo (%) | pendiente | 80.2% | 19.8% | 0.0 | 0.2 | 62.5 |  |
| `MIG15` | absoluto | pendiente | 70.8% | 29.2% | 0.0 | 0.1 | 13.0 |  |
| `MIG15_R` | relativo (%) | pendiente | 70.8% | 29.2% | 0.0 | 0.2 | 50.0 |  |
| `MOR1_R` | relativo (%) | pendiente | 85.0% | 15.0% | 0.0 | 5.4 | 100.0 |  |
| `POB1` | absoluto | pendiente | 100.0% | 0.0% | 0.0 | 75.9 | 1,273.0 |  |
| `POB2` | absoluto | pendiente | 60.5% | 39.5% | 0.0 | 5.5 | 58.0 |  |
| `POB2_R` | relativo (%) | pendiente | 60.5% | 39.5% | 0.0 | 5.1 | 33.3 |  |
| `POB3` | absoluto | pendiente | 70.0% | 30.0% | 0.0 | 8.8 | 105.0 |  |
| `POB3_R` | relativo (%) | pendiente | 70.0% | 30.0% | 0.0 | 8.9 | 37.5 |  |
| `POB4` | absoluto | pendiente | 62.1% | 37.9% | 0.0 | 6.0 | 72.0 |  |
| `POB4_R` | relativo (%) | pendiente | 62.1% | 37.9% | 0.0 | 5.6 | 31.3 |  |
| `POB5` | absoluto | pendiente | 73.3% | 26.7% | 0.0 | 10.8 | 126.0 |  |
| `POB5_R` | relativo (%) | pendiente | 73.3% | 26.7% | 0.0 | 11.2 | 44.4 |  |
| `POB6` | absoluto | pendiente | 75.5% | 24.5% | 0.0 | 12.3 | 172.0 |  |
| `POB6_R` | relativo (%) | pendiente | 75.5% | 24.5% | 0.0 | 12.8 | 46.2 |  |
| `POB7` | absoluto | pendiente | 62.0% | 38.0% | 0.0 | 6.0 | 86.0 |  |
| `POB7_R` | relativo (%) | pendiente | 62.0% | 38.0% | 0.0 | 5.6 | 33.3 |  |
| `POB8` | absoluto | pendiente | 81.6% | 18.4% | 0.0 | 24.4 | 342.0 |  |
| `POB8_R` | relativo (%) | pendiente | 81.6% | 18.4% | 0.0 | 26.3 | 61.1 |  |
| `POB9` | absoluto | pendiente | 62.1% | 37.9% | 0.0 | 6.0 | 112.0 |  |
| `POB9_R` | relativo (%) | pendiente | 62.1% | 37.9% | 0.0 | 5.6 | 36.4 |  |
| `POB10` | absoluto | pendiente | 79.2% | 20.8% | 0.0 | 17.2 | 337.0 |  |
| `POB10_R` | relativo (%) | pendiente | 79.2% | 20.8% | 0.0 | 18.3 | 85.3 |  |
| `POB11` | absoluto | pendiente | 82.3% | 17.7% | 0.0 | 24.3 | 417.0 |  |
| `POB11_R` | relativo (%) | pendiente | 82.3% | 17.7% | 0.0 | 26.5 | 90.9 |  |
| `POB12` | absoluto | pendiente | 84.9% | 15.1% | 0.0 | 59.5 | 913.0 |  |
| `POB12_R` | relativo (%) | pendiente | 84.9% | 15.1% | 0.0 | 66.8 | 100.0 |  |
| `POB13` | absoluto | pendiente | 75.6% | 24.4% | 0.0 | 12.5 | 329.0 |  |
| `POB13_R` | relativo (%) | pendiente | 75.6% | 24.4% | 0.0 | 13.0 | 83.3 |  |
| `POB14` | absoluto | pendiente | 83.3% | 16.7% | 0.0 | 24.6 | 391.0 |  |
| `POB14_R` | relativo (%) | pendiente | 83.3% | 16.7% | 0.0 | 27.8 | 71.4 |  |
| `POB15` | absoluto | pendiente | 71.1% | 28.9% | 0.0 | 9.9 | 140.0 |  |
| `POB15_R` | relativo (%) | pendiente | 71.1% | 28.9% | 0.0 | 10.3 | 55.6 |  |
| `POB16` | absoluto | pendiente | 56.5% | 43.5% | 0.0 | 3.9 | 55.0 |  |
| `POB16_R` | relativo (%) | pendiente | 56.5% | 43.5% | 0.0 | 3.8 | 33.3 |  |
| `POB17` | absoluto | pendiente | 85.0% | 15.0% | 0.0 | 84.6 | 1,215.0 |  |
| `POB17_R` | relativo (%) | pendiente | 85.0% | 15.0% | 0.0 | 95.2 | 100.0 |  |
| `POB18` | absoluto | pendiente | 85.0% | 15.0% | 0.0 | 81.4 | 1,168.0 |  |
| `POB18_R` | relativo (%) | pendiente | 85.0% | 15.0% | 0.0 | 91.7 | 100.0 |  |
| `POB19` | absoluto | pendiente | 85.0% | 15.0% | 0.0 | 70.2 | 1,017.0 |  |
| `POB19_R` | relativo (%) | pendiente | 85.0% | 15.0% | 0.0 | 79.5 | 100.0 |  |
| `POB20` | absoluto | pendiente | 85.0% | 15.0% | 0.0 | 65.5 | 931.0 |  |
| `POB20_R` | relativo (%) | pendiente | 85.0% | 15.0% | 0.0 | 74.3 | 100.0 |  |
| `POB21` | absoluto | pendiente | 85.0% | 15.0% | 0.0 | 60.7 | 819.0 |  |
| `POB21_R` | relativo (%) | pendiente | 85.0% | 15.0% | 0.0 | 69.0 | 100.0 |  |
| `POB22` | absoluto | pendiente | 84.9% | 15.1% | 0.0 | 49.4 | 622.0 |  |
| `POB22_R` | relativo (%) | pendiente | 84.9% | 15.1% | 0.0 | 56.6 | 100.0 |  |
| `POB23` | absoluto | pendiente | 69.6% | 30.4% | 0.0 | 10.8 | 143.0 |  |
| `POB23_R` | relativo (%) | pendiente | 69.6% | 30.4% | 0.0 | 12.5 | 75.0 |  |
| `POB24` | absoluto | pendiente | 64.1% | 35.9% | 0.0 | 7.5 | 133.0 |  |
| `POB24_R` | relativo (%) | pendiente | 64.1% | 35.9% | 0.0 | 8.6 | 75.0 |  |
| `POB25` | absoluto | pendiente | 59.4% | 40.6% | 0.0 | 4.8 | 109.0 |  |
| `POB25_R` | relativo (%) | pendiente | 59.4% | 40.6% | 0.0 | 5.4 | 61.1 |  |
| `POB26` | absoluto | pendiente | 70.6% | 29.4% | 0.0 | 9.3 | 104.0 |  |
| `POB26_R` | relativo (%) | pendiente | 70.6% | 29.4% | 0.0 | 9.4 | 42.9 |  |
| `POB27` | absoluto | pendiente | 70.8% | 29.2% | 0.0 | 9.2 | 133.0 |  |
| `POB27_R` | relativo (%) | pendiente | 70.8% | 29.2% | 0.0 | 9.2 | 37.5 |  |
| `POB28` | absoluto | pendiente | 71.0% | 29.0% | 0.0 | 9.4 | 177.0 |  |
| `POB28_R` | relativo (%) | pendiente | 71.0% | 29.0% | 0.0 | 9.5 | 40.0 |  |
| `POB29` | absoluto | pendiente | 71.2% | 28.8% | 0.0 | 9.2 | 233.0 |  |
| `POB29_R` | relativo (%) | pendiente | 71.2% | 28.8% | 0.0 | 9.3 | 59.0 |  |
| `POB30` | absoluto | pendiente | 69.8% | 30.2% | 0.0 | 8.8 | 108.0 |  |
| `POB30_R` | relativo (%) | pendiente | 69.8% | 30.2% | 0.0 | 8.9 | 70.0 |  |
| `POB31` | absoluto | pendiente | 68.9% | 31.1% | 0.0 | 8.0 | 99.0 |  |
| `POB31_R` | relativo (%) | pendiente | 68.9% | 31.1% | 0.0 | 8.3 | 50.0 |  |
| `POB32` | absoluto | pendiente | 67.3% | 32.7% | 0.0 | 7.5 | 78.0 |  |
| `POB32_R` | relativo (%) | pendiente | 67.3% | 32.7% | 0.0 | 7.7 | 50.0 |  |
| `POB33` | absoluto | pendiente | 66.0% | 34.0% | 0.0 | 7.1 | 143.0 |  |
| `POB33_R` | relativo (%) | pendiente | 66.0% | 34.0% | 0.0 | 7.0 | 55.6 |  |
| `POB34` | absoluto | pendiente | 64.4% | 35.6% | 0.0 | 6.6 | 113.0 |  |
| `POB34_R` | relativo (%) | pendiente | 64.4% | 35.6% | 0.0 | 6.5 | 33.3 |  |
| `POB35` | absoluto | pendiente | 61.8% | 38.2% | 0.0 | 6.0 | 72.0 |  |
| `POB35_R` | relativo (%) | pendiente | 61.8% | 38.2% | 0.0 | 5.8 | 42.9 |  |
| `POB36` | absoluto | pendiente | 57.8% | 42.2% | 0.0 | 4.8 | 68.0 |  |
| `POB36_R` | relativo (%) | pendiente | 57.8% | 42.2% | 0.0 | 4.6 | 36.8 |  |
| `POB37` | absoluto | pendiente | 54.5% | 45.5% | 0.0 | 2.8 | 38.0 |  |
| `POB37_R` | relativo (%) | pendiente | 54.5% | 45.5% | 0.0 | 2.7 | 62.5 |  |
| `POB38` | absoluto | pendiente | 55.6% | 44.4% | 0.0 | 1.7 | 39.0 |  |
| `POB38_R` | relativo (%) | pendiente | 55.6% | 44.4% | 0.0 | 1.7 | 40.0 |  |
| `POB39` | absoluto | pendiente | 57.9% | 42.1% | 0.0 | 0.9 | 18.0 |  |
| `POB39_R` | relativo (%) | pendiente | 57.9% | 42.1% | 0.0 | 0.8 | 42.9 |  |
| `POB40` | absoluto | pendiente | 61.9% | 38.1% | 0.0 | 0.4 | 28.0 |  |
| `POB40_R` | relativo (%) | pendiente | 61.9% | 38.1% | 0.0 | 0.4 | 30.8 |  |
| `POB41` | absoluto | pendiente | 63.5% | 36.5% | 0.0 | 0.3 | 24.0 |  |
| `POB41_R` | relativo (%) | pendiente | 63.5% | 36.5% | 0.0 | 0.3 | 36.0 |  |
| `POB42` | absoluto | pendiente | 84.8% | 15.2% | 0.0 | 45.8 | 635.0 |  |
| `POB42_R` | relativo (%) | pendiente | 84.8% | 15.2% | 0.0 | 51.4 | 98.4 |  |
| `POB43` | absoluto | pendiente | 51.3% | 48.7% | 0.0 | 2.6 | 33.0 |  |
| `POB43_R` | relativo (%) | pendiente | 51.3% | 48.7% | 0.0 | 2.2 | 30.0 |  |
| `POB44` | absoluto | pendiente | 58.5% | 41.5% | 0.0 | 4.7 | 56.0 |  |
| `POB44_R` | relativo (%) | pendiente | 58.5% | 41.5% | 0.0 | 4.3 | 37.5 |  |
| `POB45` | absoluto | pendiente | 51.3% | 48.7% | 0.0 | 3.0 | 32.0 |  |
| `POB45_R` | relativo (%) | pendiente | 51.3% | 48.7% | 0.0 | 2.4 | 20.0 |  |
| `POB46` | absoluto | pendiente | 61.9% | 38.1% | 0.0 | 5.9 | 68.0 |  |
| `POB46_R` | relativo (%) | pendiente | 61.9% | 38.1% | 0.0 | 5.6 | 33.3 |  |
| `POB47` | absoluto | pendiente | 64.5% | 35.5% | 0.0 | 6.7 | 83.0 |  |
| `POB47_R` | relativo (%) | pendiente | 64.5% | 35.5% | 0.0 | 6.4 | 42.1 |  |
| `POB48` | absoluto | pendiente | 51.8% | 48.2% | 0.0 | 2.9 | 40.0 |  |
| `POB48_R` | relativo (%) | pendiente | 51.8% | 48.2% | 0.0 | 2.4 | 23.5 |  |
| `POB49` | absoluto | pendiente | 75.6% | 24.4% | 0.0 | 12.8 | 172.0 |  |
| `POB49_R` | relativo (%) | pendiente | 75.6% | 24.4% | 0.0 | 13.4 | 50.0 |  |
| `POB50` | absoluto | pendiente | 51.0% | 49.0% | 0.0 | 3.0 | 50.0 |  |
| `POB50_R` | relativo (%) | pendiente | 51.0% | 49.0% | 0.0 | 2.4 | 27.3 |  |
| `POB51` | absoluto | pendiente | 71.3% | 28.7% | 0.0 | 9.3 | 326.0 |  |
| `POB51_R` | relativo (%) | pendiente | 71.3% | 28.7% | 0.0 | 9.3 | 82.5 |  |
| `POB52` | absoluto | pendiente | 76.5% | 23.5% | 0.0 | 13.0 | 334.0 |  |
| `POB52_R` | relativo (%) | pendiente | 76.5% | 23.5% | 0.0 | 13.5 | 84.6 |  |
| `POB53` | absoluto | pendiente | 83.3% | 16.7% | 0.0 | 25.0 | 403.0 |  |
| `POB53_R` | relativo (%) | pendiente | 83.3% | 16.7% | 0.0 | 27.6 | 87.8 |  |
| `POB54` | absoluto | pendiente | 84.3% | 15.7% | 0.0 | 31.0 | 453.0 |  |
| `POB54_R` | relativo (%) | pendiente | 84.3% | 15.7% | 0.0 | 34.6 | 88.4 |  |
| `POB55` | absoluto | pendiente | 65.8% | 34.2% | 0.0 | 6.9 | 322.0 |  |
| `POB55_R` | relativo (%) | pendiente | 65.8% | 34.2% | 0.0 | 6.6 | 81.5 |  |
| `POB56` | absoluto | pendiente | 78.5% | 21.5% | 0.0 | 13.6 | 207.0 |  |
| `POB56_R` | relativo (%) | pendiente | 78.5% | 21.5% | 0.0 | 14.7 | 45.5 |  |
| `POB57` | absoluto | pendiente | 59.7% | 40.3% | 0.0 | 5.9 | 72.0 |  |
| `POB57_R` | relativo (%) | pendiente | 59.7% | 40.3% | 0.0 | 5.6 | 33.3 |  |
| `POB58` | absoluto | pendiente | 50.8% | 49.2% | 0.0 | 1.9 | 31.0 |  |
| `POB58_R` | relativo (%) | pendiente | 50.8% | 49.2% | 0.0 | 1.6 | 25.0 |  |
| `POB59` | absoluto | pendiente | 84.8% | 15.2% | 0.0 | 43.6 | 602.0 |  |
| `POB59_R` | relativo (%) | pendiente | 84.8% | 15.2% | 0.0 | 49.0 | 89.4 |  |
| `POB60` | absoluto | pendiente | 84.8% | 15.2% | 0.0 | 42.0 | 579.0 |  |
| `POB60_R` | relativo (%) | pendiente | 84.8% | 15.2% | 0.0 | 47.2 | 89.4 |  |
| `POB61` | absoluto | pendiente | 84.7% | 15.3% | 0.0 | 36.5 | 503.0 |  |
| `POB61_R` | relativo (%) | pendiente | 84.7% | 15.3% | 0.0 | 41.2 | 89.1 |  |
| `POB62` | absoluto | pendiente | 84.7% | 15.3% | 0.0 | 34.2 | 463.0 |  |
| `POB62_R` | relativo (%) | pendiente | 84.7% | 15.3% | 0.0 | 38.6 | 88.9 |  |
| `POB63` | absoluto | pendiente | 84.6% | 15.4% | 0.0 | 31.9 | 413.0 |  |
| `POB63_R` | relativo (%) | pendiente | 84.6% | 15.4% | 0.0 | 36.1 | 87.8 |  |
| `POB64` | absoluto | pendiente | 84.2% | 15.8% | 0.0 | 26.3 | 314.0 |  |
| `POB64_R` | relativo (%) | pendiente | 84.2% | 15.8% | 0.0 | 29.9 | 75.0 |  |
| `POB65` | absoluto | pendiente | 60.4% | 39.6% | 0.0 | 6.5 | 112.0 |  |
| `POB65_R` | relativo (%) | pendiente | 60.4% | 39.6% | 0.0 | 7.0 | 58.3 |  |
| `POB66` | absoluto | pendiente | 56.5% | 43.5% | 0.0 | 4.3 | 105.0 |  |
| `POB66_R` | relativo (%) | pendiente | 56.5% | 43.5% | 0.0 | 4.6 | 52.0 |  |
| `POB67` | absoluto | pendiente | 55.3% | 44.7% | 0.0 | 2.5 | 86.0 |  |
| `POB67_R` | relativo (%) | pendiente | 55.3% | 44.7% | 0.0 | 2.6 | 52.0 |  |
| `POB68` | absoluto | pendiente | 59.1% | 40.9% | 0.0 | 5.1 | 53.0 |  |
| `POB68_R` | relativo (%) | pendiente | 59.1% | 40.9% | 0.0 | 4.6 | 30.0 |  |
| `POB69` | absoluto | pendiente | 58.4% | 41.6% | 0.0 | 5.0 | 63.0 |  |
| `POB69_R` | relativo (%) | pendiente | 58.4% | 41.6% | 0.0 | 4.5 | 33.3 |  |
| `POB70` | absoluto | pendiente | 59.4% | 40.6% | 0.0 | 5.1 | 95.0 |  |
| `POB70_R` | relativo (%) | pendiente | 59.4% | 40.6% | 0.0 | 4.6 | 29.4 |  |
| `POB71` | absoluto | pendiente | 59.7% | 40.3% | 0.0 | 5.1 | 231.0 |  |
| `POB71_R` | relativo (%) | pendiente | 59.7% | 40.3% | 0.0 | 4.6 | 58.5 |  |
| `POB72` | absoluto | pendiente | 57.0% | 43.0% | 0.0 | 4.9 | 47.0 |  |
| `POB72_R` | relativo (%) | pendiente | 57.0% | 43.0% | 0.0 | 4.5 | 33.3 |  |
| `POB73` | absoluto | pendiente | 56.4% | 43.6% | 0.0 | 4.5 | 54.0 |  |
| `POB73_R` | relativo (%) | pendiente | 56.4% | 43.6% | 0.0 | 4.2 | 37.5 |  |
| `POB74` | absoluto | pendiente | 54.7% | 45.3% | 0.0 | 4.2 | 44.0 |  |
| `POB74_R` | relativo (%) | pendiente | 54.7% | 45.3% | 0.0 | 3.8 | 28.6 |  |
| `POB75` | absoluto | pendiente | 53.2% | 46.8% | 0.0 | 4.0 | 74.0 |  |
| `POB75_R` | relativo (%) | pendiente | 53.2% | 46.8% | 0.0 | 3.5 | 33.3 |  |
| `POB76` | absoluto | pendiente | 52.5% | 47.5% | 0.0 | 3.7 | 53.0 |  |
| `POB76_R` | relativo (%) | pendiente | 52.5% | 47.5% | 0.0 | 3.2 | 20.0 |  |
| `POB77` | absoluto | pendiente | 51.5% | 48.5% | 0.0 | 3.3 | 37.0 |  |
| `POB77_R` | relativo (%) | pendiente | 51.5% | 48.5% | 0.0 | 2.8 | 33.3 |  |
| `POB78` | absoluto | pendiente | 50.5% | 49.5% | 0.0 | 2.4 | 35.0 |  |
| `POB78_R` | relativo (%) | pendiente | 50.5% | 49.5% | 0.0 | 2.0 | 21.1 |  |
| `POB79` | absoluto | pendiente | 52.1% | 47.9% | 0.0 | 1.1 | 21.0 |  |
| `POB79_R` | relativo (%) | pendiente | 52.1% | 47.9% | 0.0 | 1.0 | 37.5 |  |
| `POB80` | absoluto | pendiente | 56.6% | 43.4% | 0.0 | 0.7 | 26.0 |  |
| `POB80_R` | relativo (%) | pendiente | 56.6% | 43.4% | 0.0 | 0.6 | 28.6 |  |
| `POB81` | absoluto | pendiente | 61.4% | 38.6% | 0.0 | 0.3 | 14.0 |  |
| `POB81_R` | relativo (%) | pendiente | 61.4% | 38.6% | 0.0 | 0.2 | 17.6 |  |
| `POB82` | absoluto | pendiente | 66.3% | 33.7% | 0.0 | 0.1 | 24.0 |  |
| `POB82_R` | relativo (%) | pendiente | 66.3% | 33.7% | 0.0 | 0.1 | 23.1 |  |
| `POB83` | absoluto | pendiente | 67.9% | 32.1% | 0.0 | 0.1 | 22.0 |  |
| `POB83_R` | relativo (%) | pendiente | 67.9% | 32.1% | 0.0 | 0.1 | 36.0 |  |
| `POB84` | absoluto | pendiente | 84.8% | 15.2% | 0.0 | 43.4 | 638.0 |  |
| `POB84_R` | relativo, NO es % (máx > 100) | pendiente | 84.8% | 15.2% | 0.0 | 48.8 | 104.9 |  |
| `POB85` | absoluto | pendiente | 51.8% | 48.2% | 0.0 | 2.7 | 31.0 |  |
| `POB85_R` | relativo (%) | pendiente | 51.8% | 48.2% | 0.0 | 2.2 | 25.0 |  |
| `POB86` | absoluto | pendiente | 58.6% | 41.4% | 0.0 | 4.9 | 49.0 |  |
| `POB86_R` | relativo (%) | pendiente | 58.6% | 41.4% | 0.0 | 4.4 | 27.3 |  |
| `POB87` | absoluto | pendiente | 51.8% | 48.2% | 0.0 | 3.1 | 41.0 |  |
| `POB87_R` | relativo (%) | pendiente | 51.8% | 48.2% | 0.0 | 2.6 | 27.3 |  |
| `POB88` | absoluto | pendiente | 62.9% | 37.1% | 0.0 | 6.0 | 58.0 |  |
| `POB88_R` | relativo (%) | pendiente | 62.9% | 37.1% | 0.0 | 5.7 | 33.3 |  |
| `POB89` | absoluto | pendiente | 65.1% | 34.9% | 0.0 | 6.9 | 89.0 |  |
| `POB89_R` | relativo (%) | pendiente | 65.1% | 34.9% | 0.0 | 6.6 | 34.6 |  |
| `POB90` | absoluto | pendiente | 51.2% | 48.8% | 0.0 | 3.1 | 46.0 |  |
| `POB90_R` | relativo (%) | pendiente | 51.2% | 48.8% | 0.0 | 2.5 | 26.7 |  |
| `POB91` | absoluto | pendiente | 76.0% | 24.0% | 0.0 | 13.1 | 170.0 |  |
| `POB91_R` | relativo (%) | pendiente | 76.0% | 24.0% | 0.0 | 13.7 | 44.4 |  |
| `POB92` | absoluto | pendiente | 51.3% | 48.7% | 0.0 | 3.1 | 62.0 |  |
| `POB92_R` | relativo (%) | pendiente | 51.3% | 48.7% | 0.0 | 2.6 | 28.6 |  |
| `POB93` | absoluto | pendiente | 71.3% | 28.7% | 0.0 | 9.4 | 160.0 |  |
| `POB93_R` | relativo (%) | pendiente | 71.3% | 28.7% | 0.0 | 9.4 | 46.7 |  |
| `POB94` | absoluto | pendiente | 76.5% | 23.5% | 0.0 | 12.9 | 221.0 |  |
| `POB94_R` | relativo (%) | pendiente | 76.5% | 23.5% | 0.0 | 13.6 | 60.0 |  |
| `POB95` | absoluto | pendiente | 84.1% | 15.9% | 0.0 | 29.0 | 460.0 |  |
| `POB95_R` | relativo (%) | pendiente | 84.1% | 15.9% | 0.0 | 32.5 | 100.0 |  |
| `POB96` | absoluto | pendiente | 65.1% | 34.9% | 0.0 | 6.9 | 98.0 |  |
| `POB96_R` | relativo (%) | pendiente | 65.1% | 34.9% | 0.0 | 6.6 | 42.9 |  |
| `POB97` | absoluto | pendiente | 77.3% | 22.7% | 0.0 | 12.5 | 184.0 |  |
| `POB97_R` | relativo (%) | pendiente | 77.3% | 22.7% | 0.0 | 13.6 | 57.1 |  |
| `POB98` | absoluto | pendiente | 57.3% | 42.7% | 0.0 | 5.1 | 68.0 |  |
| `POB98_R` | relativo (%) | pendiente | 57.3% | 42.7% | 0.0 | 4.7 | 42.9 |  |
| `POB99` | absoluto | pendiente | 50.1% | 49.9% | 0.0 | 1.5 | 24.0 |  |
| `POB99_R` | relativo (%) | pendiente | 50.1% | 49.9% | 0.0 | 1.2 | 20.0 |  |
| `POB100` | absoluto | pendiente | 84.7% | 15.3% | 0.0 | 41.2 | 613.0 |  |
| `POB100_R` | relativo (%) | pendiente | 84.7% | 15.3% | 0.0 | 46.4 | 100.0 |  |
| `POB101` | absoluto | pendiente | 84.7% | 15.3% | 0.0 | 39.6 | 589.0 |  |
| `POB101_R` | relativo (%) | pendiente | 84.7% | 15.3% | 0.0 | 44.6 | 100.0 |  |
| `POB102` | absoluto | pendiente | 84.6% | 15.4% | 0.0 | 33.9 | 514.0 |  |
| `POB102_R` | relativo (%) | pendiente | 84.6% | 15.4% | 0.0 | 38.4 | 100.0 |  |
| `POB103` | absoluto | pendiente | 84.5% | 15.5% | 0.0 | 31.6 | 468.0 |  |
| `POB103_R` | relativo (%) | pendiente | 84.5% | 15.5% | 0.0 | 35.8 | 100.0 |  |
| `POB104` | absoluto | pendiente | 84.4% | 15.6% | 0.0 | 29.1 | 406.0 |  |
| `POB104_R` | relativo (%) | pendiente | 84.4% | 15.6% | 0.0 | 33.1 | 100.0 |  |
| `POB105` | absoluto | pendiente | 83.7% | 16.3% | 0.0 | 23.6 | 308.0 |  |
| `POB105_R` | relativo (%) | pendiente | 83.7% | 16.3% | 0.0 | 26.9 | 94.4 |  |
| `POB106` | absoluto | pendiente | 57.8% | 42.2% | 0.0 | 5.4 | 62.0 |  |
| `POB106_R` | relativo (%) | pendiente | 57.8% | 42.2% | 0.0 | 5.7 | 44.4 |  |
| `POB107` | absoluto | pendiente | 53.7% | 46.3% | 0.0 | 3.4 | 42.0 |  |
| `POB107_R` | relativo (%) | pendiente | 53.7% | 46.3% | 0.0 | 3.6 | 33.3 |  |
| `POB108` | absoluto | pendiente | 53.5% | 46.5% | 0.0 | 1.8 | 24.0 |  |
| `POB108_R` | relativo (%) | pendiente | 53.5% | 46.5% | 0.0 | 1.8 | 29.2 |  |
| `POB109` | absoluto | pendiente | 59.1% | 40.9% | 0.0 | 5.2 | 51.0 |  |
| `POB109_R` | relativo (%) | pendiente | 59.1% | 40.9% | 0.0 | 4.7 | 25.0 |  |
| `POB110` | absoluto | pendiente | 58.9% | 41.1% | 0.0 | 5.2 | 70.0 |  |
| `POB110_R` | relativo (%) | pendiente | 58.9% | 41.1% | 0.0 | 4.7 | 30.8 |  |
| `POB111` | absoluto | pendiente | 59.9% | 40.1% | 0.0 | 5.2 | 91.0 |  |
| `POB111_R` | relativo (%) | pendiente | 59.9% | 40.1% | 0.0 | 4.8 | 30.0 |  |
| `POB112` | absoluto | pendiente | 58.8% | 41.2% | 0.0 | 5.1 | 69.0 |  |
| `POB112_R` | relativo (%) | pendiente | 58.8% | 41.2% | 0.0 | 4.6 | 33.3 |  |
| `POB113` | absoluto | pendiente | 57.4% | 42.6% | 0.0 | 4.8 | 61.0 |  |
| `POB113_R` | relativo (%) | pendiente | 57.4% | 42.6% | 0.0 | 4.3 | 60.0 |  |
| `POB114` | absoluto | pendiente | 54.5% | 45.5% | 0.0 | 4.3 | 45.0 |  |
| `POB114_R` | relativo (%) | pendiente | 54.5% | 45.5% | 0.0 | 3.9 | 30.0 |  |
| `POB115` | absoluto | pendiente | 53.5% | 46.5% | 0.0 | 3.9 | 35.0 |  |
| `POB115_R` | relativo (%) | pendiente | 53.5% | 46.5% | 0.0 | 3.5 | 40.0 |  |
| `POB116` | absoluto | pendiente | 51.8% | 48.2% | 0.0 | 3.6 | 69.0 |  |
| `POB116_R` | relativo (%) | pendiente | 51.8% | 48.2% | 0.0 | 3.1 | 27.3 |  |
| `POB117` | absoluto | pendiente | 50.1% | 49.9% | 0.0 | 3.3 | 60.0 |  |
| `POB117_R` | relativo (%) | pendiente | 50.1% | 49.9% | 0.0 | 2.7 | 22.2 |  |
| `POB118` | absoluto | pendiente | 49.0% | 51.0% | 0.0 | 2.8 | 35.0 |  |
| `POB118_R` | relativo (%) | pendiente | 49.0% | 51.0% | 0.0 | 2.3 | 25.9 |  |
| `POB119` | absoluto | pendiente | 48.8% | 51.2% | 0.0 | 2.0 | 33.0 |  |
| `POB119_R` | relativo (%) | pendiente | 48.8% | 51.2% | 0.0 | 1.6 | 28.6 |  |
| `POB120` | absoluto | pendiente | 51.8% | 48.2% | 0.0 | 0.9 | 23.0 |  |
| `POB120_R` | relativo (%) | pendiente | 51.8% | 48.2% | 0.0 | 0.7 | 27.3 |  |
| `POB121` | absoluto | pendiente | 56.8% | 43.2% | 0.0 | 0.4 | 15.0 |  |
| `POB121_R` | relativo (%) | pendiente | 56.8% | 43.2% | 0.0 | 0.4 | 23.1 |  |
| `POB122` | absoluto | pendiente | 63.1% | 36.9% | 0.0 | 0.2 | 9.0 |  |
| `POB122_R` | relativo (%) | pendiente | 63.1% | 36.9% | 0.0 | 0.2 | 12.5 |  |
| `POB123` | absoluto | pendiente | 69.5% | 30.5% | 0.0 | 0.1 | 7.0 |  |
| `POB123_R` | relativo (%) | pendiente | 69.5% | 30.5% | 0.0 | 0.0 | 11.1 |  |
| `POB124` | absoluto | pendiente | 71.9% | 28.1% | 0.0 | 0.0 | 11.0 |  |
| `POB124_R` | relativo (%) | pendiente | 71.9% | 28.1% | 0.0 | 0.0 | 14.5 |  |
| `POB125_R` | relativo, NO es % (máx > 100) | pendiente | 85.0% | 15.0% | 0.0 | 98.1 | 1,700.0 |  |
| `POB126_R` | relativo, NO es % (máx > 100) | pendiente | 85.0% | 15.0% | 0.0 | 52.1 | 414.3 |  |
| `POB127_R` | relativo, NO es % (máx > 100) | pendiente | 85.0% | 15.0% | 0.0 | 40.2 | 176.7 |  |
| `POB128_R` | relativo, NO es % (máx > 100) | pendiente | 85.0% | 15.0% | 0.0 | 11.9 | 357.1 |  |
| `POB129_R` | relativo (%) | pendiente | 85.0% | 15.0% | 0.0 | 29.3 | 77.0 |  |
| `POB130_R` | relativo (%) | pendiente | 85.0% | 15.0% | 0.0 | 30.5 | 88.0 |  |
| `POB131_R` | relativo (%) | pendiente | 85.0% | 15.0% | 0.0 | 28.2 | 84.5 |  |
| `POB132_R` | relativo, NO es % (máx > 100) | pendiente | 84.1% | 15.9% | 0.0 | 68.7 | 4,200.0 |  |
| `POB133_R` | relativo, NO es % (máx > 100) | pendiente | 82.8% | 17.2% | 0.0 | 74.5 | 3,000.0 |  |
| `POB134_R` | relativo, NO es % (máx > 100) | pendiente | 82.9% | 17.1% | 0.0 | 57.7 | 1,500.0 |  |
| `RELIG1` | absoluto | pendiente | 84.9% | 15.1% | 0.0 | 78.7 | 1,145.0 |  |
| `RELIG1_R` | relativo (%) | pendiente | 84.9% | 15.1% | 0.0 | 88.5 | 100.0 |  |
| `RELIG2` | absoluto | pendiente | 72.4% | 27.6% | 0.0 | 5.5 | 76.0 |  |
| `RELIG2_R` | relativo (%) | pendiente | 72.4% | 27.6% | 0.0 | 5.8 | 100.0 |  |
| `RELIG3` | absoluto | pendiente | 80.2% | 19.8% | 0.0 | 0.1 | 12.0 |  |
| `RELIG3_R` | relativo (%) | pendiente | 80.2% | 19.8% | 0.0 | 0.1 | 46.2 |  |
| `RELIG4` | absoluto | pendiente | 68.3% | 31.7% | 0.0 | 6.0 | 108.0 |  |
| `RELIG4_R` | relativo (%) | pendiente | 68.3% | 31.7% | 0.0 | 6.3 | 80.0 |  |
| `SALUD1` | absoluto | Población afiliada a servicios de salud en alguna institución pública o privada (absoluto, habitantes) | 84.9% | 15.1% | 0.0 | 72.8 | 1,057.0 |  |
| `SALUD1_R` | relativo (%) | Población afiliada a servicios de salud en alguna institución pública o privada (relativo, % de la población total) | 84.9% | 15.1% | 0.0 | 81.5 | 100.0 |  |
| `SALUD2` | absoluto | Población sin afiliación a servicios de salud (absoluto, habitantes) | 78.4% | 21.6% | 0.0 | 17.4 | 216.0 |  |
| `SALUD2_R` | relativo (%) | Población sin afiliación a servicios de salud (relativo, % de la población total) | 78.4% | 21.6% | 0.0 | 19.3 | 92.3 |  |
| `SALUD3` | absoluto | Población afiliada a servicios de salud en el IMSS (absoluto, habitantes) | 83.6% | 16.4% | 0.0 | 52.5 | 930.0 |  |
| `SALUD3_R` | relativo (%) | Población afiliada a servicios de salud en el IMSS (relativo, % de la población afiliada a servicios de salud (SALUD1)) | 83.6% | 16.4% | 0.0 | 68.9 | 100.0 |  |
| `SALUD4` | absoluto | Población afiliada a servicios de salud en el ISSSTE (absoluto, habitantes) | 70.1% | 29.9% | 0.0 | 7.5 | 170.0 |  |
| `SALUD4_R` | relativo (%) | Población afiliada a servicios de salud en el ISSSTE (relativo, % de la población afiliada a servicios de salud (SALUD1)) | 70.1% | 29.9% | 0.0 | 10.8 | 100.0 |  |
| `SALUD5` | absoluto | Población afiliada a servicios de salud en el Instituto de Salud para el Bienestar (absoluto, habitantes) | 76.2% | 23.8% | 0.0 | 15.0 | 300.0 |  |
| `SALUD5_R` | relativo (%) | Población afiliada a servicios de salud en el Instituto de Salud para el Bienestar (relativo, % de la población afiliada a servicios de salud (SALUD1)) | 76.2% | 23.8% | 0.0 | 21.6 | 100.0 |  |
| `SALUD6` | absoluto | Población afiliada a servicios de salud en Pemex, Defensa o Marina (absoluto, habitantes) | 80.9% | 19.1% | 0.0 | 0.2 | 104.0 |  |
| `SALUD6_R` | relativo (%) | Población afiliada a servicios de salud en Pemex, Defensa o Marina (relativo, % de la población afiliada a servicios de salud (SALUD1)) | 80.9% | 19.1% | 0.0 | 0.2 | 100.0 |  |
| `SALUD7` | absoluto | Población afiliada a servicios de salud en una institución privada (absoluto, habitantes) | 72.8% | 27.2% | 0.0 | 2.4 | 158.0 |  |
| `SALUD7_R` | relativo (%) | Población afiliada a servicios de salud en una institución privada (relativo, % de la población afiliada a servicios de salud (SALUD1)) | 72.8% | 27.2% | 0.0 | 4.5 | 100.0 |  |
| `SALUD8` | absoluto | Población afiliada a servicios de salud en otra institución (absoluto, habitantes) | 80.4% | 19.6% | 0.0 | 0.2 | 43.0 |  |
| `SALUD8_R` | relativo (%) | Población afiliada a servicios de salud en otra institución (relativo, % de la población afiliada a servicios de salud (SALUD1)) | 80.4% | 19.6% | 0.0 | 0.2 | 73.1 |  |
| `SALUD9` | absoluto | Población afiliada a servicios de salud en el ISSSTE estatal (absoluto, habitantes) | 80.2% | 19.8% | 0.0 | 0.2 | 37.0 |  |
| `SALUD9_R` | relativo (%) | Población afiliada a servicios de salud en el ISSSTE estatal (relativo, % de la población afiliada a servicios de salud (SALUD1)) | 80.2% | 19.8% | 0.0 | 0.3 | 77.8 |  |
| `SALUD10` | absoluto | Población afiliada a servicios de salud en el IMSS Bienestar (absoluto, habitantes) | 82.3% | 17.7% | 0.0 | 0.1 | 42.0 |  |
| `SALUD10_R` | relativo (%) | Población afiliada a servicios de salud en el IMSS Bienestar (relativo, % de la población afiliada a servicios de salud (SALUD1)) | 82.3% | 17.7% | 0.0 | 0.1 | 48.0 |  |
| `SCONY1` | absoluto | pendiente | 82.7% | 17.3% | 0.0 | 26.3 | 423.0 |  |
| `SCONY1_R` | relativo (%) | pendiente | 82.7% | 17.3% | 0.0 | 36.2 | 100.0 |  |
| `SCONY4` | absoluto | pendiente | 84.5% | 15.5% | 0.0 | 36.9 | 513.0 |  |
| `SCONY4_R` | relativo (%) | pendiente | 84.5% | 15.5% | 0.0 | 53.5 | 100.0 |  |
| `SCONY7` | absoluto | pendiente | 69.7% | 30.3% | 0.0 | 9.3 | 81.0 |  |
| `SCONY7_R` | relativo (%) | pendiente | 69.7% | 30.3% | 0.0 | 11.8 | 66.7 |  |
| `SCONY10` | absoluto | pendiente | 62.6% | 37.4% | 0.0 | 3.7 | 57.0 |  |
| `SCONY10_R` | relativo (%) | pendiente | 62.6% | 37.4% | 0.0 | 17.2 | 100.0 |  |
| `VIV0` | absoluto | pendiente | 100.0% | 0.0% | 0.0 | 24.6 | 345.0 |  |
| `VIV1` | absoluto | pendiente | 89.7% | 10.3% | 0.0 | 23.4 | 321.0 |  |
| `VIV2` | absoluto | pendiente | 84.8% | 15.2% | 0.0 | 23.9 | 320.0 |  |
| `VIV2_R` | relativo (%) | pendiente | 84.8% | 15.2% | 0.0 | 97.1 | 100.0 |  |
| `VIV3` | absoluto | pendiente | 85.0% | 15.0% | 0.0 | 88.9 | 1,273.0 |  |
| `VIV3_R` | relativo (%) | pendiente | 85.0% | 15.0% | 0.0 | 99.8 | 100.0 |  |
| `VIV4` | absoluto | pendiente | 54.2% | 45.8% | 0.0 | 4.5 | 86.0 |  |
| `VIV4_R` | relativo (%) | pendiente | 54.2% | 45.8% | 0.0 | 13.0 | 93.5 |  |
| `VIV5` | absoluto | pendiente | 56.6% | 43.4% | 0.0 | 0.6 | 17.0 |  |
| `VIV5_R` | relativo (%) | pendiente | 56.6% | 43.4% | 0.0 | 1.5 | 69.2 |  |
| `VIV6` | absoluto | pendiente | 84.0% | 16.0% | 0.0 | 0.0 | 5.0 |  |
| `VIV6_R` | relativo (%) | pendiente | 84.0% | 16.0% | 0.0 | 0.0 | 6.1 |  |
| `VIV7` | absoluto | pendiente | 76.4% | 23.6% | 0.0 | 0.0 | 22.0 |  |
| `VIV7_R` | relativo (%) | pendiente | 76.4% | 23.6% | 0.0 | 0.1 | 41.7 |  |
| `VIV8` | absoluto | pendiente | 63.4% | 36.6% | 0.0 | 6.5 | 75.0 |  |
| `VIV8_R` | relativo (%) | pendiente | 63.4% | 36.6% | 0.0 | 23.5 | 100.0 |  |
| `VIV9` | absoluto | pendiente | 82.8% | 17.2% | 0.0 | 19.8 | 286.0 |  |
| `VIV9_R` | relativo (%) | pendiente | 82.8% | 17.2% | 0.0 | 78.8 | 100.0 |  |
| `VIV10` | absoluto | pendiente | 61.2% | 38.8% | 0.0 | 5.6 | 78.0 |  |
| `VIV10_R` | relativo (%) | pendiente | 61.2% | 38.8% | 0.0 | 20.3 | 100.0 |  |
| `VIV11` | absoluto | pendiente | 71.9% | 28.1% | 0.0 | 0.2 | 24.0 |  |
| `VIV11_R` | relativo (%) | pendiente | 71.9% | 28.1% | 0.0 | 0.6 | 82.6 |  |
| `VIV12` | absoluto | pendiente | 58.3% | 41.7% | 0.0 | 2.0 | 70.0 |  |
| `VIV12_R` | relativo (%) | pendiente | 58.3% | 41.7% | 0.0 | 6.6 | 100.0 |  |
| `VIV13` | absoluto | pendiente | 84.0% | 16.0% | 0.0 | 22.7 | 319.0 |  |
| `VIV13_R` | relativo (%) | pendiente | 84.0% | 16.0% | 0.0 | 91.4 | 100.0 |  |
| `VIV14` | absoluto | pendiente | 70.1% | 29.9% | 0.0 | 0.2 | 21.0 |  |
| `VIV14_R` | relativo (%) | pendiente | 70.1% | 29.9% | 0.0 | 0.5 | 60.9 |  |
| `VIV15` | absoluto | pendiente | 84.9% | 15.1% | 0.0 | 24.5 | 321.0 |  |
| `VIV15_R` | relativo (%) | pendiente | 84.9% | 15.1% | 0.0 | 99.6 | 100.0 |  |
| `VIV16` | absoluto | pendiente | 82.1% | 17.9% | 0.0 | 0.0 | 19.0 |  |
| `VIV16_R` | relativo (%) | pendiente | 82.1% | 17.9% | 0.0 | 0.0 | 60.0 |  |
| `VIV17` | absoluto | pendiente | 84.8% | 15.2% | 0.0 | 24.5 | 319.0 |  |
| `VIV17_R` | relativo (%) | pendiente | 84.8% | 15.2% | 0.0 | 99.5 | 100.0 |  |
| `VIV18` | absoluto | pendiente | 81.9% | 18.1% | 0.0 | 0.0 | 62.0 |  |
| `VIV18_R` | relativo (%) | pendiente | 81.9% | 18.1% | 0.0 | 0.1 | 100.0 |  |
| `VIV19` | absoluto | pendiente | 85.0% | 15.0% | 0.0 | 88.5 | 1,268.0 |  |
| `VIV19_R` | relativo (%) | pendiente | 85.0% | 15.0% | 0.0 | 99.5 | 100.0 |  |
| `VIV20` | absoluto | pendiente | 84.8% | 15.2% | 0.0 | 24.5 | 321.0 |  |
| `VIV20_R` | relativo (%) | pendiente | 84.8% | 15.2% | 0.0 | 99.5 | 100.0 |  |
| `VIV21` | absoluto | pendiente | 82.8% | 17.2% | 0.0 | 0.0 | 16.0 |  |
| `VIV21_R` | relativo (%) | pendiente | 82.8% | 17.2% | 0.0 | 0.0 | 42.9 |  |
| `VIV22` | absoluto | pendiente | 85.0% | 15.0% | 0.0 | 88.5 | 1,273.0 |  |
| `VIV22_R` | relativo (%) | pendiente | 85.0% | 15.0% | 0.0 | 99.4 | 100.0 |  |
| `VIV23` | absoluto | pendiente | 84.8% | 15.2% | 0.0 | 24.5 | 321.0 |  |
| `VIV23_R` | relativo (%) | pendiente | 84.8% | 15.2% | 0.0 | 99.6 | 100.0 |  |
| `VIV24` | absoluto | pendiente | 83.1% | 16.9% | 0.0 | 0.0 | 34.0 |  |
| `VIV24_R` | relativo (%) | pendiente | 83.1% | 16.9% | 0.0 | 0.1 | 100.0 |  |
| `VIV25` | absoluto | pendiente | 84.7% | 15.3% | 0.0 | 24.5 | 319.0 |  |
| `VIV25_R` | relativo (%) | pendiente | 84.7% | 15.3% | 0.0 | 99.2 | 100.0 |  |
| `VIV26` | absoluto | pendiente | 84.7% | 15.3% | 0.0 | 0.0 | 9.0 |  |
| `VIV26_R` | relativo (%) | pendiente | 84.7% | 15.3% | 0.0 | 0.0 | 9.1 |  |
| `VIV27` | absoluto | pendiente | 84.5% | 15.5% | 0.0 | 23.5 | 308.0 |  |
| `VIV27_R` | relativo (%) | pendiente | 84.5% | 15.5% | 0.0 | 95.2 | 100.0 |  |
| `VIV28` | absoluto | pendiente | 83.9% | 16.1% | 0.0 | 21.8 | 273.0 |  |
| `VIV28_R` | relativo (%) | pendiente | 83.9% | 16.1% | 0.0 | 88.2 | 100.0 |  |
| `VIV29` | absoluto | pendiente | 80.7% | 19.3% | 0.0 | 16.1 | 236.0 |  |
| `VIV29_R` | relativo (%) | pendiente | 80.7% | 19.3% | 0.0 | 65.7 | 100.0 |  |
| `VIV30` | absoluto | pendiente | 60.2% | 39.8% | 0.0 | 0.5 | 29.0 |  |
| `VIV30_R` | relativo (%) | pendiente | 60.2% | 39.8% | 0.0 | 1.5 | 100.0 |  |
| `VIV31` | absoluto | pendiente | 62.4% | 37.6% | 0.0 | 0.4 | 26.0 |  |
| `VIV31_R` | relativo (%) | pendiente | 62.4% | 37.6% | 0.0 | 1.2 | 75.0 |  |
| `VIV32` | absoluto | pendiente | 83.1% | 16.9% | 0.0 | 20.5 | 282.0 |  |
| `VIV32_R` | relativo (%) | pendiente | 83.1% | 16.9% | 0.0 | 81.8 | 100.0 |  |
| `VIV33` | absoluto | pendiente | 84.7% | 15.3% | 0.0 | 23.7 | 313.0 |  |
| `VIV33_R` | relativo (%) | pendiente | 84.7% | 15.3% | 0.0 | 96.2 | 100.0 |  |
| `VIV34` | absoluto | pendiente | 76.1% | 23.9% | 0.0 | 13.5 | 227.0 |  |
| `VIV34_R` | relativo (%) | pendiente | 76.1% | 23.9% | 0.0 | 53.1 | 100.0 |  |
| `VIV35` | absoluto | pendiente | 73.6% | 26.4% | 0.0 | 11.8 | 200.0 |  |
| `VIV35_R` | relativo (%) | pendiente | 73.6% | 26.4% | 0.0 | 45.0 | 100.0 |  |
| `VIV36` | absoluto | pendiente | 84.5% | 15.5% | 0.0 | 23.2 | 320.0 |  |
| `VIV36_R` | relativo (%) | pendiente | 84.5% | 15.5% | 0.0 | 94.0 | 100.0 |  |
| `VIV37` | absoluto | pendiente | 79.5% | 20.5% | 0.0 | 17.0 | 242.0 |  |
| `VIV37_R` | relativo (%) | pendiente | 79.5% | 20.5% | 0.0 | 66.8 | 100.0 |  |
| `VIV38` | absoluto | pendiente | 64.7% | 35.3% | 0.0 | 0.1 | 14.0 |  |
| `VIV38_R` | relativo (%) | pendiente | 64.7% | 35.3% | 0.0 | 0.2 | 50.0 |  |
| `VIV39` | absoluto | pendiente | 57.8% | 42.2% | 0.0 | 0.5 | 14.0 |  |
| `VIV39_R` | relativo (%) | pendiente | 57.8% | 42.2% | 0.0 | 1.5 | 60.0 |  |
| `VIV40` | absoluto | pendiente | 68.9% | 31.1% | 0.0 | 8.5 | 116.0 |  |
| `VIV40_R` | relativo (%) | pendiente | 68.9% | 31.1% | 0.0 | 33.3 | 100.0 |  |
| `VIV41` | absoluto | pendiente | 79.1% | 20.9% | 0.0 | 0.0 | 7.0 |  |
| `VIV41_R` | relativo (%) | pendiente | 79.1% | 20.9% | 0.0 | 0.0 | 25.0 |  |
| `VIV42` | absoluto | pendiente | 81.8% | 18.2% | 0.0 | 0.0 | 6.0 |  |
| `VIV42_R` | relativo (%) | pendiente | 81.8% | 18.2% | 0.0 | 0.0 | 11.5 |  |
| `VIV43` | absoluto | pendiente | 83.7% | 16.3% | 0.0 | 0.2 | 273.0 |  |
| `VIV43_R` | relativo (%) | pendiente | 83.7% | 16.3% | 0.0 | 0.3 | 100.0 |  |
| `VIV70` | absoluto | pendiente | 85.0% | 15.0% | 0.0 | 88.5 | 1,273.0 |  |
| `VIV70_R` | relativo (%) | pendiente | 85.0% | 15.0% | 0.0 | 99.5 | 100.0 |  |
| `VIV75` | absoluto | pendiente | 85.0% | 15.0% | 0.0 | 88.6 | 1,273.0 |  |
| `VIV75_R` | relativo (%) | pendiente | 85.0% | 15.0% | 0.0 | 99.6 | 100.0 |  |
| `VIV76` | absoluto | pendiente | 84.2% | 15.8% | 0.0 | 0.1 | 122.0 |  |
| `VIV76_R` | relativo (%) | pendiente | 84.2% | 15.8% | 0.0 | 0.2 | 100.0 |  |
| `VIV77` | absoluto | pendiente | 85.0% | 15.0% | 0.0 | 88.4 | 1,268.0 |  |
| `VIV77_R` | relativo (%) | pendiente | 85.0% | 15.0% | 0.0 | 99.3 | 100.0 |  |
| `VIV78` | absoluto | pendiente | 84.8% | 15.2% | 0.0 | 0.0 | 27.0 |  |
| `VIV78_R` | relativo (%) | pendiente | 84.8% | 15.2% | 0.0 | 0.0 | 21.1 |  |
| `VIV79` | absoluto | pendiente | 80.2% | 19.8% | 0.0 | 16.7 | 227.0 |  |
| `VIV79_R` | relativo (%) | pendiente | 80.2% | 19.8% | 0.0 | 66.3 | 100.0 |  |
| `VIV80` | absoluto | pendiente | 50.2% | 49.8% | 0.0 | 3.3 | 40.0 |  |
| `VIV80_R` | relativo (%) | pendiente | 50.2% | 49.8% | 0.0 | 11.1 | 100.0 |  |
| `VIV81` | absoluto | pendiente | 65.0% | 35.0% | 0.0 | 7.6 | 112.0 |  |
| `VIV81_R` | relativo (%) | pendiente | 65.0% | 35.0% | 0.0 | 29.5 | 100.0 |  |
| `VIV82` | absoluto | pendiente | 76.3% | 23.7% | 0.0 | 12.9 | 153.0 |  |
| `VIV82_R` | relativo (%) | Viviendas particulares habitadas con servicio de televisión de paga (relativo, %) | 76.3% | 23.7% | 0.0 | 49.7 | 100.0 | sí |
| `VIV83` | absoluto | pendiente | 67.4% | 32.6% | 0.0 | 8.5 | 159.0 |  |
| `VIV83_R` | relativo (%) | Viviendas particulares habitadas con servicio de películas, música o videos de paga por Internet ('streaming') (relativo, %) | 67.4% | 32.6% | 0.0 | 32.4 | 100.0 | sí |
| `VIV84` | absoluto | pendiente | 63.1% | 36.9% | 0.0 | 6.1 | 99.0 |  |
| `VIV84_R` | relativo (%) | Viviendas particulares habitadas con consola de videojuegos (relativo, %) | 63.1% | 36.9% | 0.0 | 21.8 | 100.0 | sí |
| `VIV90` | absoluto | pendiente | 80.2% | 19.8% | 0.0 | 19.7 | 311.0 |  |
| `VIV90_R` | relativo (%) | pendiente | 80.2% | 19.8% | 0.0 | 78.7 | 100.0 |  |
| `VIV91` | absoluto | pendiente | 69.3% | 30.7% | 0.0 | 12.5 | 251.0 |  |
| `VIV91_R` | relativo (%) | pendiente | 69.3% | 30.7% | 0.0 | 49.9 | 100.0 |  |
| `VIV92_R` | relativo (%) | pendiente | 85.0% | 15.0% | 0.0 | 3.6 | 9.7 |  |
| `VIV93_R` | relativo (%) | pendiente | 85.0% | 15.0% | 0.0 | 0.9 | 3.3 |  |
| `VIV94` | absoluto | pendiente | 84.9% | 15.1% | 0.0 | 24.6 | 321.0 |  |

### 1.3 Códigos negativos presentes

Valores negativos distintos encontrados en todas las variables y cuántas veces aparecen (celdas manzana x variable). Su significado debe confirmarse con la fuente oficial.

| Valor | Apariciones |
|---:|---:|
| -9 | 827 |
| -8 | 997,530 |
| -6 | 1,821,224 |

Las variables `_R` con máximo > 100 no son porcentajes. El tema Población de SCINCE incluye 'medidas' (relación hombres-mujeres, razón de dependencia, edad mediana e índice de envejecimiento), que pueden pasar de 100; confirmar cuál es cuál con la fuente oficial.

Verificación: relativas con máximo > 100: 8 (POB84_R, POB125_R, POB126_R, POB127_R, POB128_R, POB132_R, POB133_R, POB134_R). Variables con descripción pendiente: 552 de 617.

## 2. DENUE (01, edición 05/2022)

Fuente: `data/raw/DENUE_Parquets/01.parquet`. **61,645 establecimientos** y **43 columnas**.

### 2.1 Campos

Las descripciones siguen la nomenclatura del DENUE y deben confirmarse con el descriptor de INEGI. `Presente` = % de registros con valor no vacío.

| Campo | Tipo | Descripción | Presente | Ejemplo |
|---|---|---|---:|---|
| `id` | int64 | Identificador numérico del registro | 100.0% | 18016 |
| `clee` | string | Clave del establecimiento (CLEE), única por unidad económica | 100.0% | 01001436112000081000000000M4 |
| `nom_estab` | string | Nombre comercial del establecimiento | 100.0% | REFACCIONARIA ROSALIO |
| `raz_social` | string | Razón social | 19.4% | REFACCIONARIA ROSALIO SA DE CV |
| `codigo_act` | string | Código de la clase de actividad económica (SCIAN, 6 dígitos) | 100.0% | 436112 |
| `nombre_act` | string | Nombre de la clase de actividad económica | 100.0% | Comercio al por mayor de partes y refacc |
| `per_ocu` | string | Estrato de personal ocupado | 100.0% | 0 a 5 personas |
| `tipo_vial` | string | Tipo de vialidad | 99.8% | AVENIDA |
| `nom_vial` | string | Nombre de la vialidad | 100.0% | CONVENCION DE 1914 NORTE |
| `tipo_v_e_1` | string | Tipo de la 1.ª vialidad de referencia (entre calles) | 98.6% | PRIVADA |
| `nom_v_e_1` | string | Nombre de la 1.ª vialidad de referencia | 98.7% | NINGUNO |
| `tipo_v_e_2` | string | Tipo de la 2.ª vialidad de referencia | 98.5% | CALLE |
| `nom_v_e_2` | string | Nombre de la 2.ª vialidad de referencia | 98.7% | 20 DE NOVIEMBRE |
| `tipo_v_e_3` | string | Tipo de la vialidad posterior | 98.6% | CALLE |
| `nom_v_e_3` | string | Nombre de la vialidad posterior | 98.7% | CELSO BERNAL |
| `numero_ext` | string | Número exterior | 87.4% | 312 |
| `letra_ext` | string | Letra o parte alfanumérica del número exterior | 33.6% | A |
| `edificio` | string | Edificio | 7.0% | CENTRO Y PLAZA COMERCIAL |
| `edificio_e` | string | Piso o nivel del edificio | 7.3% | PISO 2 |
| `numero_int` | string | Número interior | 34.8% | 0 |
| `letra_int` | string | Letra o parte alfanumérica del número interior | 3.9% | 20 LOCAL |
| `tipo_asent` | string | Tipo de asentamiento humano | 99.8% | COLONIA |
| `nomb_asent` | string | Nombre del asentamiento humano | 99.9% | MORELOS |
| `tipoCenCom` | string | Tipo de centro comercial | 7.6% | CENTRO Y PLAZA COMERCIAL |
| `nom_CenCom` | string | Nombre del centro comercial | 7.6% | TORRE PLAZA BOSQUES |
| `num_local` | string | Número de local | 7.7% | 26 |
| `cod_postal` | string | Código postal | 98.5% | 20140 |
| `cve_ent` | string | Clave de entidad | 100.0% | 01 |
| `entidad` | string | Nombre de la entidad | 100.0% | AGUASCALIENTES |
| `cve_mun` | string | Clave de municipio | 100.0% | 001 |
| `municipio` | string | Nombre del municipio | 100.0% | Aguascalientes |
| `cve_loc` | string | Clave de localidad | 100.0% | 0001 |
| `localidad` | string | Nombre de la localidad | 100.0% | Aguascalientes |
| `ageb` | string | Clave del AGEB | 100.0% | 198A |
| `manzana` | string | Clave de la manzana | 100.0% | 056 |
| `telefono` | string | Teléfono | 42.6% | 4491284399 |
| `correoelec` | string | Correo electrónico | 22.2% | REFACCROSALIO2006@HOTMAIL.COM |
| `www` | string | Sitio de Internet | 7.5% | WWW.SIREBASA.COM |
| `tipoUniEco` | string | Tipo de unidad económica (fija o semifija) | 100.0% | Fijo |
| `latitud` | double | Latitud (grados, WGS84) | 100.0% | 21.90148817 |
| `longitud` | double | Longitud (grados, WGS84) | 100.0% | -102.28996232 |
| `fecha_alta` | string | Fecha de incorporación al DENUE | 100.0% | 2010-07 |
| `geometry` | list<element: int8 not null> | Geometría del punto (serialización de Sedona; ver docs/ESQUEMA_MONGODB.md) | 100.0% | — |

### 2.2 Jerarquía del SCIAN en `codigo_act`

`codigo_act` tiene 6 dígitos (clase): sector = 2 primeros, subsector = 3, rama = 4, subrama = 5, clase = 6. En Atlas se guardan como `actividad.sector`, `actividad.rama` y `actividad.clase`.

### 2.3 Establecimientos por sector

| Sector | Nombre | Establecimientos |
|---|---|---:|
| 46 | Comercio al por menor | 22,786 |
| 81 | Otros servicios excepto actividades gubernamentales | 9,369 |
| 72 | Servicios de alojamiento temporal y de preparación de alimentos y bebidas | 8,758 |
| 62 | Servicios de salud y de asistencia social | 3,283 |
| 31 | Industrias manufactureras | 2,691 |
| 43 | Comercio al por mayor | 2,302 |
| 33 | Industrias manufactureras | 1,943 |
| 54 | Servicios profesionales, científicos y técnicos | 1,645 |
| 61 | Servicios educativos | 1,563 |
| 32 | Industrias manufactureras | 1,276 |
| 52 | Servicios financieros y de seguros | 1,195 |
| 53 | Servicios inmobiliarios y de alquiler de bienes muebles e intangibles | 1,132 |
| 56 | Servicios de apoyo a los negocios y manejo de residuos | 1,081 |
| 71 | Servicios de esparcimiento culturales y deportivos, y otros servicios recreativos | 759 |
| 23 | Construcción | 522 |
| 93 | Actividades legislativas, gubernamentales y de impartición de justicia | 518 |
| 48 | Transportes, correos y almacenamiento | 391 |
| 51 | Información en medios masivos | 221 |
| 49 | Transportes, correos y almacenamiento | 89 |
| 22 | Energía eléctrica, agua y gas | 64 |
| 11 | Agricultura, cría y explotación de animales, aprovechamiento forestal, pesca y caza | 34 |
| 21 | Minería | 19 |
| 55 | Corporativos | 4 |

### 2.4 Las 40 clases de actividad más frecuentes

| `codigo_act` | `nombre_act` | Establecimientos |
|---|---|---:|
| 461110 | Comercio al por menor en tiendas de abarrotes, ultramarinos y misceláneas | 4,962 |
| 812110 | Salones y clínicas de belleza y peluquerías | 2,917 |
| 722513 | Restaurantes con servicio de preparación de antojitos | 2,822 |
| 463211 | Comercio al por menor de ropa, excepto de bebé y lencería | 1,825 |
| 722514 | Restaurantes con servicio de preparación de tacos y tortas | 1,562 |
| 465311 | Comercio al por menor de artículos de papelería | 1,476 |
| 722515 | Cafeterías, fuentes de sodas, neverías, refresquerías y similares | 1,091 |
| 811111 | Reparación mecánica en general de automóviles y camiones | 934 |
| 461130 | Comercio al por menor de frutas y verduras frescas | 931 |
| 621211 | Consultorios dentales del sector privado | 828 |
| 522110 | Banca múltiple | 797 |
| 467111 | Comercio al por menor en ferreterías y tlapalerías | 753 |
| 722519 | Servicios de preparación de otros alimentos para consumo inmediato | 747 |
| 461121 | Comercio al por menor de carnes rojas | 737 |
| 722517 | Restaurantes con servicio de preparación de pizzas, hamburguesas, hot dogs y pollos rostizados para llevar | 694 |
| 332320 | Fabricación de productos de herrería | 692 |
| 621113 | Consultorios de medicina especializada del sector privado | 654 |
| 311830 | Elaboración de tortillas de maíz y molienda de nixtamal | 581 |
| 813210 | Asociaciones y organizaciones religiosas | 550 |
| 462112 | Comercio al por menor en minisupers | 548 |
| 311812 | Panificación tradicional | 502 |
| 531113 | Alquiler sin intermediación de salones para fiestas y convenciones | 496 |
| 461160 | Comercio al por menor de dulces y materias primas para repostería | 491 |
| 722511 | Restaurantes con servicio de preparación de alimentos a la carta o de comida corrida | 491 |
| 467115 | Comercio al por menor de artículos para la limpieza | 481 |
| 468211 | Comercio al por menor de partes y refacciones nuevas para automóviles, camionetas y camiones | 462 |
| 463310 | Comercio al por menor de calzado | 459 |
| 461190 | Comercio al por menor de otros alimentos | 440 |
| 466410 | Comercio al por menor de artículos usados | 435 |
| 811121 | Hojalatería y pintura de automóviles y camiones | 433 |
| 541110 | Bufetes jurídicos | 426 |
| 465912 | Comercio al por menor de regalos | 425 |
| 812210 | Lavanderías y tintorerías | 420 |
| 466212 | Comercio al por menor de teléfonos y otros aparatos de comunicación | 416 |
| 461212 | Comercio al por menor de cerveza | 412 |
| 321910 | Fabricación de productos de madera para la construcción | 405 |
| 722518 | Restaurantes que preparan otro tipo de alimentos para llevar | 393 |
| 461170 | Comercio al por menor de paletas de hielo y helados | 376 |
| 561432 | Servicios de acceso a computadoras | 375 |
| 811499 | Reparación y mantenimiento de otros artículos para el hogar y personales | 372 |

### 2.5 Estratos de personal ocupado (`per_ocu`)

| Valor | Establecimientos |
|---|---:|
| 0 a 5 personas | 51,604 |
| 6 a 10 personas | 4,824 |
| 11 a 30 personas | 3,541 |
| 31 a 50 personas | 688 |
| 51 a 100 personas | 460 |
| 101 a 250 personas | 330 |
| 251 y más personas | 198 |

### 2.6 Tipo de unidad económica (`tipoUniEco`)

| Valor | Establecimientos |
|---|---:|
| Fijo | 60,470 |
| Semifijo | 1,175 |

### 2.7 Actividad de interés del análisis actual

- `464111`: Farmacias sin minisúper (334 establecimientos)
- `464112`: Farmacias con minisúper (135 establecimientos)
