# geoespacial/: componente geoespacial (semana 3)

Desde la raíz del repo, con `.venv` activo y `MONGODB_URI` en `.env`. Requiere `scikit-learn` y `shapely`.

| Orden | Script | Qué hace | Resultado esperado |
|---|---|---|---|
| 0 | `00_verificar_estado.py` | Comprueba colecciones, validadores, geometrías utilizables y `getIndexes()` | 58,549 manzanas, 6,119 escuelas, 46 municipios; "el estado coincide con el esperado" |
| 1 | `01_crear_indice_geo.py` | Crea `manz_centroide_2dsphere` (con `--borrar` lo elimina) | 58,549 centroides indexados |
| 2 | `02_calcular_cobertura.py` | Calcula y escribe `cobertura_escolar` por manzana y nivel | 58,549 manzanas escritas; `cobertura_reporte.md` |
| 3 | `03_verificar_con_mongo.py` | Compara la cobertura con `$geoNear` en 205 manzanas | 0 discrepancias |
| 4 | `04_consultas_espaciales.py` | G1, G2 y G3, con casos de control y regiones inválidas | `consultas_espaciales.md` |

`region.py` construye y comprueba polígonos de consulta. Documentos: `decision_geoespacial.md` (decisión, datos y plan) e `interpretacion_s3.md` (resultados, límites y lista de verificación).

Antes de medir los índices de la semana 2 desde cero (`indices/`), elimina el índice geoespacial con `01_crear_indice_geo.py --borrar` y vuelve a crearlo después. Si se recarga con `01_cargar_datos.py --reiniciar`, hay que repetir los pasos 1 a 3.
