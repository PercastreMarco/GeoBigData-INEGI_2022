# Arquitectura del proyecto: GeoBigData-INEGI_2022

## 1. Contexto

El notebook original (`GeoBigData_INEGI_2022.ipynb`) fue desarrollado en Google Colab y resuelve un problema de analítica geoespacial con datos abiertos de INEGI:

- **DENUE** (Directorio Estadístico Nacional de Unidades Económicas): ~5.5 millones de registros de negocios georreferenciados.
- **SCINCE** (Sistema para la Consulta de Información Censal): variables socioeconómicas a nivel manzana.

El flujo original combina Apache Spark + Apache Sedona (procesamiento y operaciones geoespaciales tipo `ST_Intersects`/`ST_Buffer`) con GeoPandas y Folium para visualización, todo dentro de una sesión efímera de Colab: los datos se descargan, procesan y se pierden al cerrar la sesión.

El objetivo de este repositorio es **replicar ese análisis en un entorno local, reproducible, con los datos persistidos en una base de datos en la nube (MongoDB Atlas)**, en lugar de depender de archivos temporales de Colab.

## 2. Decisión de arquitectura: modelo híbrido

Se evaluaron tres alternativas de arquitectura:

| Alternativa | Descripción |
|---|---|
| A. Spark puro + Mongo como disco | Se mantiene toda la lógica geoespacial en Spark/Sedona; Mongo solo almacena resultados planos. |
| B. Python puro (sin Spark) | pandas + geopandas + shapely + scikit-learn + PyMongo. |
| **C. Híbrida (elegida)** | PySpark para ETL y cómputo (K-Means), MongoDB Atlas para almacenamiento y consultas geoespaciales nativas. |

### 2.1 Por qué no la alternativa A (Spark + Mongo como disco plano)

Usar Mongo únicamente como reemplazo de los archivos parquet desaprovecha su capacidad geoespacial nativa (índices `2dsphere`, operadores `$geoNear`, `$geoIntersects`). Bajo ese esquema, los joins espaciales seguirían resolviéndose enteramente vía Sedona, y Mongo aportaría poco más que "un disco caro en la nube".

### 2.2 Por qué no la alternativa B (Python puro, sin Spark)

Es una opción válida y más simple de mantener — el volumen real de datos (DENUE ~1-2 GB, SCINCE de un estado en decenas de miles de manzanas) cabe perfectamente en memoria de una máquina local, por lo que Spark no es estrictamente necesario por volumen. Sin embargo:

- El notebook original y su nombre ("GeoBigData") están construidos explícitamente para demostrar dominio de Spark/Spark SQL.
- Se perdería la equivalencia directa con la lógica ya validada en el notebook (limpiezas con `if(isnull(...))`, `KMeans` de `pyspark.ml`), obligando a reescribir esa lógica en pandas/sklearn sin necesidad real.

### 2.3 Por qué la alternativa C (híbrida)

| Etapa | Herramienta | Justificación |
|---|---|---|
| **Ingesta / ETL** (leer parquet → limpiar → cargar) | **PySpark local** | Reutiliza la misma lógica de limpieza en Spark SQL ya validada en el notebook original; corre en paralelo aprovechando los cores de la máquina local. |
| **Almacenamiento** | **MongoDB Atlas** | Reemplaza los archivos parquet como fuente de verdad, persistente y reproducible en la nube. Los índices `2dsphere` permiten consultas geoespaciales nativas (`$geoNear`, `$geoIntersects`) para consultas por zona (`$geoWithin`, `$geoIntersects`, `$near`). MongoDB no tiene un equivalente de `ST_Buffer`, así que el join con buffer de 1500 m se mantiene en Spark + Sedona. |
| **Análisis** (K-Means, agregaciones) | **PySpark**, leyendo de Atlas con **PyMongo** (ver sección 5) | Mismo motor de cómputo ya usado en el notebook (`pyspark.ml.clustering.KMeans`), pero ahora lee de Atlas y escribe en Atlas los resultados. El pipeline queda 100% reproducible sin depender de tener los `.zip`/parquet originales en disco. |
| **Visualización** | **Folium** (GeoJSON leído de Atlas) | Mismos mapas del notebook; las geometrías ya están en WGS84 en Atlas, por lo que no hay reproyección ni `toPandas()`. |

**Resumen de la decisión**: se conserva Spark como motor de cómputo (ETL y K-Means) por continuidad con el análisis original y por ser el objetivo pedagógico del proyecto, y se introduce MongoDB Atlas no como simple almacenamiento sino como **fuente de verdad geoespacial** (GeoJSON WGS84 + índices `2dsphere`); Sedona se mantiene en Spark para el buffer y el join espacial.

## 3. Estrategia de implementación en dos fases

Para minimizar el riesgo de depurar dos problemas a la vez (lógica del pipeline + diseño de parametrización), la implementación se hace en dos fases secuenciales.

### Fase 1 — Réplica exacta (validación del pipeline)

Se implementa el flujo completo con los mismos valores fijos del notebook original:

```
Parquet (SCINCE/DENUE) → PySpark (limpieza)  → MongoDB Atlas (storage)
                                                       ↓
                           PySpark (lee de Atlas con PyMongo, K-Means k=5)
                                                       ↓
                           Folium (mapas, caso: farmacias en Aguascalientes)
```

Parámetros fijos en esta fase:

- Estado: Aguascalientes (`01_AGS`).
- Variables SCINCE: las 5 usadas originalmente (económicas y de vivienda).
- Número de clusters: `k = 5`.
- Giro comercial de interés: farmacias (códigos SCIAN correspondientes).
- Radio de búsqueda: 1500 metros.

**Criterio de éxito de la Fase 1**: los resultados (clusters, mapa de densidad, cruces socioeconómicos) deben coincidir con los obtenidos en `GeoBigData_INEGI_2022.ipynb`. Solo al confirmar esta equivalencia se avanza a la Fase 2.

### Fase 2 — Generalización por configuración

Una vez validada la Fase 1, los valores fijos se extraen a un archivo de configuración (`config.yaml`), sin modificar la lógica interna de los scripts:

```yaml
estado: "01_AGS"
variables:
  - "ECO1_R"
  - "EDU46_R"
  - "VIV82_R"
  - "VIV83_R"
  - "VIV84_R"
k_clusters: 5
codigo_actividad_interes:
  - "464111"
  - "464112"
nombre_amenidad: "Farmacias"
radio_buffer_metros: 1500
```

Esto permite ejecutar el análisis para cualquier estado, conjunto de variables o giro comercial (por ejemplo, escuelas, bancos, gimnasios) sin tocar el código fuente, simplemente cambiando el archivo de configuración o pasándolo como argumento (`python scripts/04_analisis.py --config casos/<caso>/config.yaml`).

**Implementación (28/11/2026):** la generalización se materializó como una carpeta por caso en `casos/`, cada una con su `config.yaml` que hereda de `config/base.yaml` (CRS y origen de datos). El código en `scripts/` es único. Ver la sección 5.

## 4. Justificación del orden de las fases

Abordar primero la réplica exacta permite:

1. Aislar y resolver únicamente los problemas de migración (Spark local vs. Colab, conexión a Mongo Atlas, lectura Spark-Mongo) sin mezclarlos con decisiones de diseño de parametrización.
2. Tener un punto de comparación objetivo: si los resultados no coinciden con el notebook original, el error está en la migración de infraestructura, no en un rediseño de la lógica.
3. Generalizar sobre una base ya probada, reduciendo el riesgo de construir una capa de configuración flexible sobre un pipeline que aún no se sabe si funciona correctamente.

## 5. Estado de implementación (Fase 1 completada 27/11/2026; primer caso de la Fase 2, 28/11/2026)

La Fase 1 está implementada y validada para Aguascalientes:

1. **ETL** (`scripts/03_cargar_mongodb.py`): Parquet → Spark + Sedona → reproyección LCC (EPSG:6372) a WGS84 → Atlas, con validadores `$jsonSchema` e índices (`scripts/esquema_mongodb.py`).
2. **Análisis** (`scripts/04_analisis.py`): dos entradas, `--entrada parquet` y `--entrada mongo`, con resultados idénticos al notebook (clusters y 14,645 manzanas con farmacia). Resultados guardados en `corridas`, `resultados_manzanas` y `resultados_clusters`.
3. **Mapas** (`scripts/06_mapas.py`): Folium leyendo de Atlas con un usuario de solo lectura.

### Desviación respecto al diseño original: PyMongo en lugar del Mongo Spark Connector

La entrada desde Atlas se lee con PyMongo y se construyen los DataFrames de Spark, en lugar de usar el conector. Motivos: el conector infiere mal el esquema de la geometría GeoJSON, hay riesgo de inversión de ejes lon/lat al combinarlo con Sedona, y el volumen es pequeño (15,750 manzanas y 469 farmacias de interés). El conector queda como alternativa a evaluar si el volumen crece (varios estados).

### MongoDB no sustituye a Sedona por completo

MongoDB aporta el almacenamiento geoespacial y las consultas por zona, pero no tiene `ST_Buffer`; el join con buffer de 1500 m sigue en Spark + Sedona. Detalle de la validación y de la única diferencia observada (1 de 15,750 manzanas, por el buffer poligonal) en `docs/VALIDACION_ENTRADA_MONGO.md`.

### Fase 2 implementada (primer caso: municipio de Aguascalientes, salud)

Caso `casos/fase2_aguascalientes_mun` (etiqueta `fase2-aguascalientes-salud`): KMeans (k=4) del perfil de
derechohabiencia de las manzanas del municipio 001 y conteo de servicios de salud del DENUE (SCIAN 621 y 622)
a 1500 m. Lo que se añadió al pipeline:

- **Casos y configuración:** `casos/<caso>/config.yaml` con herencia (`base:`, varios niveles) de `config/base.yaml`;
  utilidades compartidas en `scripts/comun.py`. Los ids de corrida de la Fase 1 no cambiaron.
- **Parámetros nuevos del config:** `metodo_buffer` (`poligono` | `distancia_exacta`), `tratamiento_suprimidos`
  (`cero` | `excluir_sin_dato` | `excluir_alguna`), `municipio`, `estandarizar`, códigos SCIAN de 2, 3 o 6 dígitos (prefijo) y,
  para los mapas, `colores_categoricos` y `escala_percentil`. El id de corrida lleva el ámbito
  (`01` estado, `01001` municipio).
- **Municipio:** se filtran las manzanas por los dígitos 3 a 5 del CVEGEO. El DENUE no se filtra: los negocios de
  municipios vecinos dentro del radio cuentan, por lo que no hace falta guardar el municipio del DENUE en Atlas.
- **ETL que fusiona:** las manzanas se actualizan en Atlas con `$set` por variable (`--solo manzanas`), de modo que
  un caso nuevo añade variables sin borrar las de otro. Atlas guarda solo las variables que usan los casos:
  las 617 variables de Aguascalientes ocuparían unos 200 MB del M0.
- **Distancia exacta:** el conteo con `distancia_exacta` usa shapely (`dwithin`); el join por distancia de
  Sedona 1.2.0 descartó pares en las pruebas.

Hallazgos sobre los datos del SCINCE que condicionan los análisis:

- **Valores suprimidos:** los códigos negativos (-6, -8, -9) son supresión por confidencialidad. Las manzanas con
  todas las variables suprimidas son prácticamente deshabitadas (población total mediana 0), y la supresión
  parcial se concentra en manzanas poco pobladas. Esto explica el cluster de menor media de la Fase 1. El
  significado exacto de cada código no está confirmado con la fuente oficial.
- **Denominadores de las variables relativas:** no son uniformes. `SALUD1_R` y `SALUD2_R` son porcentaje de la
  población total; `SALUD3_R` a `SALUD10_R` son porcentaje de la población afiliada (`SALUD1`). Se verificó
  contra los datos; sumar variables `_R` sin revisarlo da más de 100 %.
- **Descripciones:** hay 25 de 617 variables con descripción oficial (las 5 de la Fase 1 y `SALUD1` a `SALUD10`,
  absolutas y relativas); el resto aparece como "pendiente" en `docs/CATALOGO_VARIABLES.md`.

### Pendiente

- Evaluar otras especificaciones del caso de salud (más variables, como población de 60 años y más y
  discapacidad). La estandarización y la elección de k ya están hechas (`scripts/08_elegir_k.py`).
- Soporte de varios estados (revisar la capacidad del M0 de 512 MB) y otros temas y amenidades.
- Completar las descripciones de variables con el diccionario de datos del SCINCE 2020 y confirmar el significado
  de los códigos negativos.
- Medir el acceso por red vial en lugar de línea recta, y evaluar el Mongo Spark Connector si el volumen crece.
