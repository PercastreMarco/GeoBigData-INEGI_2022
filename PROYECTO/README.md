# PROYECTO: rezago educativo y cobertura escolar en Guanajuato

Proyecto final del módulo de bases de datos documentales (MongoDB). Es independiente de los casos de estudio
de `casos/`.

**Estado:** avance de la semana 3 (problema, modelo, datos, validación, indexación y componente geoespacial). Ver
[`01_problema_y_modelo.md`](01_problema_y_modelo.md) para el problema, las preguntas, el modelo, las decisiones
pendientes y el estado frente a la guía.

## Contenido

- [`01_problema_y_modelo.md`](01_problema_y_modelo.md): problema, preguntas, modelo documental y decisiones.
- [`datos/`](datos/README.md): documentos sintéticos, reportes de volumen y de carga, evidencia de la primera carga.
- [`esquema/`](esquema/README.md): validadores `$jsonSchema`, diccionario de campos, prueba y decisiones de validación.
- [`consultas/`](consultas/README.md): patrones de consulta y script de medición con `explain`.
- [`indices/`](indices/README.md): estrategia, creación de índices, comparación antes y después e interpretación.
- [`geoespacial/`](geoespacial/README.md): decisión geoespacial, cobertura escolar por manzana, índice 2dsphere, consultas espaciales e interpretación (semana 3).
- [`analisis/`](analisis/README.md), [`dashboard/`](dashboard/README.md), [`seguridad/`](seguridad/README.md),
  [`scripts/`](scripts/README.md): pendientes de las semanas siguientes (los scripts de carga ya existen).

## Cómo reproducir

Desde la raíz del repositorio, con el entorno `.venv` activo y `MONGODB_URI` en `.env`:

```bash
# 1. Datos de Guanajuato (SCINCE y DENUE) en data/raw
python scripts/01_descargar_datos.py --config PROYECTO/config.yaml --conservar-zip

# 2. Validadores: prueba con 33 documentos válidos y 37 inválidos (resultado esperado: 33/33 y 37/37)
python PROYECTO/esquema/probar_validacion.py

# 3. Carga completa a la base proyecto_gto (resultado esperado: 58,549 manzanas, 6,119 escuelas,
#    46 municipios, 0 rechazados)
python PROYECTO/scripts/01_cargar_datos.py --reiniciar

# 4. Medición antes de indexar (requiere que no haya índices secundarios)
python PROYECTO/indices/crear_indices.py --borrar
python PROYECTO/geoespacial/01_crear_indice_geo.py --borrar   # si ya existe; evita mezclar con la semana 3
python PROYECTO/consultas/ejecutar_consultas.py --etapa antes

# 5. Crear los índices, medir otra vez y comparar
python PROYECTO/indices/crear_indices.py
python PROYECTO/consultas/ejecutar_consultas.py --etapa despues
python PROYECTO/indices/comparar.py

# 6. Semana 3 (detalle en geoespacial/README.md): índice 2dsphere, cobertura, verificación y consultas
python PROYECTO/geoespacial/00_verificar_estado.py
python PROYECTO/geoespacial/01_crear_indice_geo.py
python PROYECTO/geoespacial/02_calcular_cobertura.py
python PROYECTO/geoespacial/03_verificar_con_mongo.py
python PROYECTO/geoespacial/04_consultas_espaciales.py
```

El paso 3 vacía y recrea las colecciones, de modo que la comparación parte siempre de un estado conocido.
Las credenciales se leen de `.env` y no se versionan.

## Resultado en una línea

Los validadores aceptan los documentos correctos y rechazan las inconsistencias (33/33 y 37/37), y los tres
índices reducen los documentos examinados en las cinco consultas medidas, con resultados idénticos
(`indices/interpretacion.md`). La cobertura escolar por manzana se verificó contra `$geoNear` sin discrepancias en 615 comparaciones (`geoespacial/interpretacion_s3.md`).
