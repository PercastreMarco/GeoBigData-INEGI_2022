
## Casos de estudio

Cada caso es una carpeta en `casos/` con su `config.yaml` (hereda de `config/base.yaml`) y su README.
El código en `scripts/` es único y compartido: `--config casos/<caso>/config.yaml` elige el caso.

| Caso | Qué analiza | Estado |
|---|---|---|
| `casos/fase1_aguascalientes` | Réplica exacta del notebook original (KMeans por manzana + farmacias a 1500 m) y variantes | etiqueta `fase1-aguascalientes` |
| `casos/fase2_aguascalientes_mun` | Municipio de Aguascalientes: derechohabiencia (SALUD2_R, SALUD3_R, SALUD4_R) y acceso a servicios de salud | etiqueta `fase2-aguascalientes-salud` |

Carpetas: `config/` (base común y descripciones de variables), `casos/`, `scripts/`, `docs/`;
`data/` y `salidas/` quedan fuera de git.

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

Documentos: `docs/ARQUITECTURA.md`, `docs/ESQUEMA_MONGODB.md`, `docs/GUIA_MONGODB_ATLAS.md`, `docs/VALIDACION_ENTRADA_MONGO.md`, `docs/CATALOGO_VARIABLES.md` (variables del SCINCE y el DENUE) y el README de cada caso.
