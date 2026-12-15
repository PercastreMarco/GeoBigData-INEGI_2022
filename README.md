# GeoBigData-INEGI_2022

Análisis geoespacial de datos abiertos del INEGI (Censo de Población y Vivienda 2020, SCINCE, y DENUE 2022) sobre MongoDB Atlas.
Incluye casos de estudio sobre Aguascalientes y un **proyecto final sobre rezago educativo y cobertura escolar en Guanajuato**.

![MongoDB Atlas](https://img.shields.io/badge/MongoDB%20Atlas-M0%20Free-lightgreen?logo=mongodb)
![Python](https://img.shields.io/badge/Python-3.10-blue?logo=python&logoColor=white)
![Datos](https://img.shields.io/badge/datos-INEGI%20Censo%202020%20%2B%20DENUE-informational)
![Estado](https://img.shields.io/badge/estado-completo-success)

> Módulo 6 (M6-NOSQL): Conceptos avanzados de bases de datos NoSQL · Diplomado en manejo de bases de datos SQL y NoSQL en un entorno de nube ·
> Programa de Educación Continua, IIMAS-UNAM.

## Proyecto final: Guanajuato

| | |
|---|---|
| **Pregunta** | ¿Dónde se concentra la inasistencia escolar de niños de 3 a 14 años en las zonas urbanas de Guanajuato y qué la acompaña? |
| **Datos** | 58,549 manzanas (SCINCE 2020, urbano) y 6,119 escuelas (DENUE 05/2022), en MongoDB Atlas |
| **Método** | Índice de prioridad con lógica actuarial y cinco análisis: concentración, municipios, distancia a la escuela, modelo binomial y perfiles (KMeans) |
| **Hallazgo** | La inasistencia se concentra por manzana más que por municipio: el municipio explica solo 2% a 3% de la variación de la tasa |
| **Contexto** | Validación y sensibilidad con marginación (CONAPO) y rezago social (CONEVAL) por AGEB; no cambia el índice ni los análisis (sección 4.6 del informe) |
| **Informe** | [`PROYECTO/informe/Informe_Inasistencia_Escolar_Guanajuato.pdf`](PROYECTO/informe/Informe_Inasistencia_Escolar_Guanajuato.pdf) |
| **Tablero** | [`PROYECTO/dashboard/`](PROYECTO/dashboard/README.md) (un solo HTML con gráficos y mapa) |
| **Documentación** | [`PROYECTO/README.md`](PROYECTO/README.md): contenido, cómo reproducir y límites declarados |

Reproducción completa en un comando (con `.venv` activo y `MONGODB_URI` en `.env`):

```bash
python PROYECTO/ejecutar_todo.py --listar   # muestra el plan
python PROYECTO/ejecutar_todo.py            # corrida completa (~16 min); vacía las colecciones de proyecto_gto
python PROYECTO/ejecutar_todo.py --con-contexto   # además, los pasos opcionales de marginación y rezago (requieren data/raw/imu_2020.csv y grs_ageb_2020.csv)
```

## Casos de estudio

Cada caso es una carpeta en `casos/` con su `config.yaml` (hereda de `config/base.yaml`) y su README.
El código en `scripts/` es único y compartido: `--config casos/<caso>/config.yaml` elige el caso.

| Caso | Qué analiza | Estado |
|---|---|---|
| `casos/fase1_aguascalientes` | Réplica exacta del notebook original (KMeans por manzana + farmacias a 1500 m) y variantes | etiqueta `fase1-aguascalientes` |
| `casos/fase2_aguascalientes_mun` | Municipio de Aguascalientes: derechohabiencia (SALUD2_R, SALUD3_R, SALUD4_R) y acceso a servicios de salud | etiqueta `fase2-aguascalientes-salud` |

## Estructura del repositorio

```
.
├── PROYECTO/     proyecto final (Guanajuato): datos, esquema, índices, geoespacial, análisis, seguridad, dashboard e informe
├── casos/        casos de estudio (Aguascalientes, fases 1 y 2)
├── config/       configuración base común y descripciones de variables
├── scripts/      código compartido de descarga, carga, análisis y mapas
├── docs/         arquitectura, esquema de MongoDB, guía de Atlas, validación y catálogo de variables
├── data/         archivos fuente (no se versiona)
└── salidas/      resultados de las corridas (no se versiona)
```

## Flujo de ejecución (caso Fase 1: Aguascalientes)

Con el entorno listo (`docs/ENTORNO_LOCAL.md`), `.venv` activo y `.env` con `MONGODB_URI`, `MONGODB_DB` y, para los mapas, `MONGODB_URI_LECTURA`:

```bash
python scripts/01_descargar_datos.py                  # descarga SCINCE y DENUE a data/raw/
python scripts/02_inspeccionar_parquets.py            # revisa columnas, tipos y llaves
python scripts/03_cargar_mongodb.py --completo        # ETL a Atlas (validadores e índices incluidos)
python scripts/04_analisis.py --sin-mongo             # réplica desde Parquet, compara con el notebook
python scripts/04_analisis.py                         # lo mismo y guarda la corrida en Atlas
python scripts/04_analisis.py --entrada mongo         # lee de Atlas y compara con notebook y corrida guardada
python scripts/06_mapas.py                            # genera salidas/<id de la corrida>/mapa_clusters.html y mapa_farmacias.html
```

### Flujo del caso Fase 2 (municipio de Aguascalientes, salud)

Las variables nuevas se **fusionan** en Atlas (no borran las de Fase 1) y el DENUE no se recarga:

```bash
CFG=casos/fase2_aguascalientes_mun/config.yaml
python scripts/03_cargar_mongodb.py --config $CFG --completo --solo manzanas
python scripts/04_analisis.py --config $CFG                    # KMeans del municipio y guarda en Atlas
python scripts/04_analisis.py --config $CFG --entrada mongo    # lee de Atlas y compara con la corrida guardada
python scripts/06_mapas.py --config $CFG                       # mapa de clusters (con leyenda) y de servicios
```

## Documentos

- [`docs/ARQUITECTURA.md`](docs/ARQUITECTURA.md)
- [`docs/ESQUEMA_MONGODB.md`](docs/ESQUEMA_MONGODB.md)
- [`docs/GUIA_MONGODB_ATLAS.md`](docs/GUIA_MONGODB_ATLAS.md)
- [`docs/VALIDACION_ENTRADA_MONGO.md`](docs/VALIDACION_ENTRADA_MONGO.md)
- [`docs/CATALOGO_VARIABLES.md`](docs/CATALOGO_VARIABLES.md): variables del SCINCE y el DENUE
- El README de cada caso en `casos/`

## Fuentes y créditos

Datos: INEGI, Censo de Población y Vivienda 2020 (SCINCE) y Directorio Estadístico Nacional de Unidades Económicas (DENUE). Contexto del proyecto final: CONAPO, Índice de marginación urbana por AGEB 2020, y CONEVAL, Grado de rezago social por AGEB urbana 2020 (datos.gob.mx).
Los archivos de origen no se versionan. Autor del proyecto final: Marco Percastre.
