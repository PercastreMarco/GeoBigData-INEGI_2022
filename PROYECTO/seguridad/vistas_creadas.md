# Vistas para el rol de consulta

2026-12-04 01:40 · MongoDB 8.0.39-patch-a3d00565977.

| Vista | Sobre | Documentos | Campos que expone | Campos omitidos |
|---|---|---|---|---|
| v_prioridades | manzanas | 53,454 de 58,549 | `_id`, `municipio`, `centroide`, `riesgo` | `variables`, `variables_suprimidas`, `cobertura_escolar`, `riesgo.componentes`, `riesgo.corrida_id`, `meta` |
| v_escuelas | escuelas | 6,119 de 6,119 | `_id`, `nombre`, `nivel`, `sostenimiento`, `ubicacion`, `municipio` | `manzana_id`, `scian`, `per_ocu`, `meta` |

Documento de ejemplo de `v_prioridades` (el centroide original tiene 8 decimales; aquí 3):

```
{'_id': '1100100010059013', 'municipio': '001', 'centroide': {'type': 'Point', 'coordinates': [-101.53, 20.451]}, 'riesgo': {'indice': 0.29, 'indice_min': 0.28, 'indice_max': 0.3, 'version': 'v1'}}
```

Las vistas se leen con `find` y `aggregate`; no se pueden escribir. `$near` y `$geoNear` no funcionan sobre vistas; `$geoWithin` sí, pero sobre el centroide ya redondeado y sin usar el índice 2dsphere de la colección.
