# PROYECTO: rezago educativo y cobertura escolar en Guanajuato

Proyecto final del módulo de bases de datos documentales (MongoDB). Es independiente de los casos de estudio
de `casos/`.

**Estado:** terminado. Incluye las semanas 1 a 5 con sus componentes (problema, modelo, datos, validación, indexación, componente geoespacial, índice de riesgo, búsqueda de texto y seguridad), los cinco análisis estadísticos, el dashboard, la corrida integrada y el **informe final en PDF** ([`informe/`](informe/README.md)). No se hará presentación. Ver
[`01_problema_y_modelo.md`](01_problema_y_modelo.md) para el problema, las preguntas, el modelo, las decisiones
pendientes y el estado frente a la guía.

## Contenido

- [`informe/`](informe/README.md): **informe final en PDF** y los scripts que generan sus figuras y su maquetación.
- [`01_problema_y_modelo.md`](01_problema_y_modelo.md): problema, preguntas, modelo documental y decisiones.
- [`datos/`](datos/README.md): documentos sintéticos, reportes de volumen y de carga, evidencia de la primera carga.
- [`esquema/`](esquema/README.md): validadores `$jsonSchema`, diccionario de campos, prueba y decisiones de validación.
- [`consultas/`](consultas/README.md): patrones de consulta y script de medición con `explain`.
- [`indices/`](indices/README.md): estrategia, creación de índices, comparación antes y después e interpretación.
- [`geoespacial/`](geoespacial/README.md): decisión geoespacial, cobertura escolar por manzana, índice 2dsphere, consultas espaciales e interpretación (semana 3).
- [`analisis/`](analisis/README.md): índice de riesgo por manzana (v1), prioritarias por municipio y los cinco análisis estadísticos (concentración, municipios, distancia, GLM, perfiles) con su EDA y la sensibilidad v1 contra v2.
- [`busqueda/`](busqueda/): búsqueda de escuelas por nombre con índice de texto sobre un campo derivado.
- [`seguridad/`](seguridad/clasificacion_y_roles.md): clasificación, vistas, roles y revisión de credenciales.
- [`dashboard/`](dashboard/README.md): tablero en un solo HTML generado a partir de los análisis.
- [`ejecutar_todo.py`](ejecutar_todo.py) y [`ejecucion/`](ejecucion/): corrida integrada con comprobaciones y reporte de reproducibilidad.
- [`scripts/`](scripts/README.md): carga de datos a MongoDB.
- [`config.yaml`](config.yaml): configuración de la descarga de datos.

Orden sugerido de lectura: `informe/` (resumen de todo), `01_problema_y_modelo.md`, y después la carpeta de la semana que interese.

Nota de nombres: `datos/` (aquí) contiene solo documentación y reportes de la carga; los archivos fuente de SCINCE y DENUE se descargan en `data/raw` en la raíz
del repositorio y no se versionan.

## Cómo reproducir

Desde la raíz del repositorio, con el entorno `.venv` activo y `MONGODB_URI` en `.env`. Dependencias de Python: `numpy`, `pandas`,
`scipy`, `statsmodels`, `scikit-learn`, `plotly`, `folium`, `shapely`, `pymongo`, `python-dotenv`, y para el informe `matplotlib` y `reportlab`.

### Corrida integrada (recomendada)

```bash
python PROYECTO/ejecutar_todo.py --listar        # muestra el plan sin ejecutar nada
python PROYECTO/ejecutar_todo.py                 # corrida completa; pide escribir REINICIAR antes de vaciar las colecciones
python PROYECTO/ejecutar_todo.py --con-descarga  # incluye la descarga de SCINCE y DENUE
python PROYECTO/ejecutar_todo.py --desde riesgo --hasta a5_clusters   # solo un tramo
```

Ejecuta los pasos en orden, comprueba el estado de la base después de los que la cambian (58,549 manzanas, 6,119 escuelas, 46 municipios,
`riesgo` v1 en todas las manzanas, índices esperados) y escribe `ejecucion/ejecucion_integrada.md` con estado y tiempo de cada paso, el entorno y
la **reproducibilidad**: compara cifras clave de los análisis (semillas fijas) con las de la corrida anterior. Los logs completos quedan en
`ejecucion/logs/` y no se versionan. El paso de carga **vacía** las colecciones de `proyecto_gto`.

Con `--desde`/`--hasta` el reporte se sobrescribe con solo ese tramo; para conservar el de la corrida completa, restaurarlo con `git checkout` antes de confirmar.

### Paso a paso

```bash
# 1. Datos de Guanajuato (SCINCE y DENUE) en data/raw
python scripts/01_descargar_datos.py --config PROYECTO/config.yaml --conservar-zip

# 2. Validadores: 33 documentos válidos y 42 inválidos (resultado esperado: 33/33 y 42/42)
python PROYECTO/esquema/probar_validacion.py

# 3. Carga completa a proyecto_gto (esperado: 58,549 manzanas, 6,119 escuelas, 46 municipios, 0 rechazados)
python PROYECTO/scripts/01_cargar_datos.py --reiniciar

# 4. Línea base: sin índices secundarios
python PROYECTO/indices/crear_indices.py --borrar
python PROYECTO/geoespacial/01_crear_indice_geo.py --borrar
python PROYECTO/analisis/02_prioritarias.py --borrar
python PROYECTO/busqueda/01_busqueda_texto.py --borrar
python PROYECTO/consultas/ejecutar_consultas.py --etapa antes

# 5. Índices de la semana 2, medición y comparación
python PROYECTO/indices/crear_indices.py
python PROYECTO/consultas/ejecutar_consultas.py --etapa despues
python PROYECTO/indices/comparar.py

# 6. Semana 3: índice 2dsphere, cobertura, verificación y consultas espaciales
python PROYECTO/geoespacial/00_verificar_estado.py
python PROYECTO/geoespacial/01_crear_indice_geo.py
python PROYECTO/geoespacial/02_calcular_cobertura.py
python PROYECTO/geoespacial/03_verificar_con_mongo.py
python PROYECTO/geoespacial/04_consultas_espaciales.py

# 7. Índice de riesgo y análisis (en este orden: el EDA produce las predictoras del GLM)
python PROYECTO/analisis/01_indice_riesgo.py
python PROYECTO/analisis/02_prioritarias.py
python PROYECTO/analisis/03_concentracion.py
python PROYECTO/analisis/04_entre_municipios.py
python PROYECTO/analisis/05_distancia_escuela.py
python PROYECTO/analisis/06_eda_variables.py
python PROYECTO/analisis/07_glm_binomial.py
python PROYECTO/analisis/08_comparar_v2.py
python PROYECTO/analisis/09_clusters_kmeans.py

# 8. Búsqueda, seguridad y dashboard
python PROYECTO/busqueda/01_busqueda_texto.py
python PROYECTO/seguridad/03_revisar_credenciales.py
python PROYECTO/seguridad/01_crear_vistas.py
python PROYECTO/seguridad/02_verificar_roles.py          # requiere los usuarios de Atlas en .env
python PROYECTO/dashboard/generar_dashboard.py

# 9. Informe (no usa MongoDB; solo lee los resultados de analisis/)
python PROYECTO/informe/generar_figuras.py
python PROYECTO/informe/generar_informe.py
```

El paso 3 vacía y recrea las colecciones, de modo que la comparación parte siempre de un estado conocido.
Las credenciales se leen de `.env` y no se versionan.

## Resultado en una línea

Los validadores aceptan los documentos correctos y rechazan las inconsistencias (33/33 y 42/42), y los tres
índices reducen los documentos examinados en las cinco consultas medidas, con resultados idénticos
(`indices/interpretacion.md`). La cobertura escolar por manzana se verificó contra `$geoNear` sin discrepancias en 615 comparaciones (`geoespacial/interpretacion_s3.md`).
La inasistencia escolar se concentra por manzana más que por municipio: el municipio explica solo 2% a 3% de la variación de la tasa, y el 10% de las manzanas
reúne entre 37% y 46% de los casos (`informe/`).

## Scripts de mongosh (.js)

Versión en JavaScript de las colecciones, los índices y las consultas, para ejecutar directamente en `mongosh`. Es una versión paralela a los
scripts de Python, que siguen siendo los oficiales del flujo de 29 pasos (`ejecutar_todo.py`).

| Archivo | Qué hace | Cambia la base |
|---|---|---|
| `scripts/01_colecciones.js` | Crea `manzanas`, `escuelas` y `municipios` con su validador `$jsonSchema` (traducción de `esquema/validadores.py`). Si la colección existe, no la toca; con `ACTUALIZAR=true` aplica el validador con `collMod` | Solo si falta una colección |
| `scripts/02_indices.js` | Crea los seis índices de `manzanas` y `escuelas` (con `BORRAR=true` los elimina) y lista `getIndexes()` | Crea índices (idempotente) |
| `scripts/03_consultas.js` | Consultas A, B, C y D, `$near` (G1), `$geoNear` con `$group` (G2), `$geoWithin` con tasa agrupada (G3), cobertura por manzana y búsqueda de texto | No: solo lectura |

Requieren `mongosh` y la cadena de conexión de `.env`, desde la raíz del repositorio:

```bash
URI=$(grep -m1 '^MONGODB_URI=' .env | cut -d= -f2- | tr -d '"')
mongosh "$URI" --file PROYECTO/scripts/03_consultas.js      # solo lectura
mongosh "$URI" --file PROYECTO/scripts/02_indices.js
mongosh "$URI" --file PROYECTO/scripts/01_colecciones.js
```

Las consultas usan puntos de referencia fijos (León, Celaya e Irapuato); el índice y el texto de búsqueda siguen las mismas definiciones que los
scripts de Python.

## Límites declarados

- Los valores de 1 o 2 los suprime el INEGI por confidencialidad; los análisis se calculan con 1 y con 2 y se reporta el rango.
- Los códigos −6 y −7 de los datos de origen no están documentados por el INEGI; se asumieron como supresión (decisión 18 en `01_problema_y_modelo.md`).
- Los resultados son asociaciones transversales, solo de zonas urbanas.
