# PROYECTO: rezago educativo y cobertura escolar en Guanajuato

Proyecto final del módulo de bases de datos documentales (MongoDB). Es independiente de los casos de estudio
de `casos/`.

**Estado:** avance de la semana 2 (problema, modelo, datos, validación e indexación). Ver
[`01_problema_y_modelo.md`](01_problema_y_modelo.md) para el problema, las preguntas, el modelo, las decisiones
pendientes y el estado frente a la guía.

## Contenido

- [`01_problema_y_modelo.md`](01_problema_y_modelo.md): problema, preguntas, modelo documental y decisiones.
- [`datos/`](datos/README.md): documentos sintéticos, reportes de volumen y de carga, evidencia de la primera carga.
- [`esquema/`](esquema/README.md): validadores `$jsonSchema`, diccionario de campos, prueba y decisiones de validación.
- [`consultas/`](consultas/README.md): patrones de consulta y script de medición con `explain`.
- [`indices/`](indices/README.md): estrategia, creación de índices, comparación antes y después e interpretación.
- [`analisis/`](analisis/README.md), [`dashboard/`](dashboard/README.md), [`seguridad/`](seguridad/README.md),
  [`scripts/`](scripts/README.md): pendientes de las semanas siguientes (los scripts de carga ya existen).

## Cómo reproducir

Desde la raíz del repositorio, con el entorno `.venv` activo y `MONGODB_URI` en `.env`:

```bash
# 1. Datos de Guanajuato (SCINCE y DENUE) en data/raw
python scripts/01_descargar_datos.py --config PROYECTO/config.yaml --conservar-zip

# 2. Validadores: prueba con 33 documentos válidos y 30 inválidos (resultado esperado: 33/33 y 30/30)
python PROYECTO/esquema/probar_validacion.py

# 3. Carga completa a la base proyecto_gto (resultado esperado: 58,549 manzanas, 6,119 escuelas,
#    46 municipios, 0 rechazados)
python PROYECTO/scripts/01_cargar_datos.py --reiniciar

# 4. Medición antes de indexar (requiere que no haya índices secundarios)
python PROYECTO/indices/crear_indices.py --borrar
python PROYECTO/consultas/ejecutar_consultas.py --etapa antes

# 5. Crear los índices, medir otra vez y comparar
python PROYECTO/indices/crear_indices.py
python PROYECTO/consultas/ejecutar_consultas.py --etapa despues
python PROYECTO/indices/comparar.py
```

El paso 3 vacía y recrea las colecciones, de modo que la comparación parte siempre de un estado conocido.
Las credenciales se leen de `.env` y no se versionan.

## Resultado en una línea

Los validadores aceptan los documentos correctos y rechazan las inconsistencias (33/33 y 30/30), y los tres
índices reducen los documentos examinados en las cinco consultas medidas, con resultados idénticos
(`indices/interpretacion.md`).
