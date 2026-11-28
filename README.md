
## Flujo de ejecución (Fase 1: Aguascalientes)

Con el entorno listo (`docs/ENTORNO_LOCAL.md`), `.venv` activo y `.env` con `MONGODB_URI`, `MONGODB_DB` y, para los mapas, `MONGODB_URI_LECTURA`:

```bash
python scripts/01_descargar_datos.py                  # descarga SCINCE y DENUE a data/raw/
python scripts/02_inspeccionar_parquets.py            # revisa columnas, tipos y llaves
python scripts/03_cargar_mongodb.py --completo        # ETL a Atlas (validadores e índices incluidos)
python scripts/04_analisis.py --sin-mongo             # réplica desde Parquet, compara con el notebook
python scripts/04_analisis.py                         # lo mismo y guarda la corrida en Atlas
python scripts/04_analisis.py --entrada mongo         # lee de Atlas y compara con notebook y corrida guardada
python scripts/06_mapas.py                            # genera salidas/mapa_clusters.html y mapa_farmacias.html
```

Documentos: `docs/ARQUITECTURA.md`, `docs/ESQUEMA_MONGODB.md`, `docs/GUIA_MONGODB_ATLAS.md`, `docs/VALIDACION_ENTRADA_MONGO.md`.
