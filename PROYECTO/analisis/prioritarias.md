# Consulta D: manzanas prioritarias por municipio (pregunta 4)

2026-12-03 01:33 · MongoDB 8.0.39-patch-a3d00565977 · 58,549 manzanas con `riesgo` · índice `manz_mun_riesgo_desc_id` (1.79 MB).

```
db.manzanas.find({municipio: <mun>}, {riesgo: 1}).sort({"riesgo.indice": -1, _id: 1}).limit(50)
```

Línea base forzada con `hint {$natural: 1}`; con índices, el plan que elige el planificador.

| Municipio | Manzanas | Base: etapa / SORT en memoria / claves / documentos | Con índice: plan / SORT / claves / documentos | Devueltos | Resultados |
|---|---|---|---|---|---|
| Atarjea (más pequeño) | 21 | COLLSCAN / sí / 0 / 58,549 | IXSCAN (manz_mun_riesgo_desc_id) / no / 21 / 21 | 21 → 21 | idénticos |
| Apaseo el Alto (mediano) | 688 | COLLSCAN / sí / 0 / 58,549 | IXSCAN (manz_mun_riesgo_desc_id) / no / 50 / 50 | 50 → 50 | idénticos |
| León (más grande) | 16,826 | COLLSCAN / sí / 0 / 58,549 | IXSCAN (manz_mun_riesgo_desc_id) / no / 50 / 50 | 50 → 50 | idénticos |

## Las 10 primeras de León

| Manzana | Índice | Mínimo–máximo | Exposición | Frecuencia | Lejanía | Vulnerabilidad |
|---|---|---|---|---|---|---|
| `1102000011071028` | 0.963 | 0.963–0.964 | 0.90 | 0.99 | 1.00 | 0.97 |
| `1102000014610007` | 0.963 | 0.961–0.965 | 0.95 | 0.98 | 0.93 | 0.99 |
| `1102003170919800` | 0.958 | 0.952–0.963 | 0.99 | 0.94 | 0.90 | 0.99 |
| `1102000015464059` | 0.956 | 0.955–0.956 | 0.99 | 1.00 | 0.87 | 0.96 |
| `1102002637812018` | 0.945 | 0.943–0.948 | 0.94 | 0.91 | 0.94 | 0.99 |
| `1102003170919049` | 0.945 | 0.942–0.948 | 0.94 | 0.95 | 0.90 | 0.99 |
| `1102000016640004` | 0.944 | 0.943–0.945 | 0.99 | 1.00 | 0.79 | 0.99 |
| `1102000011391001` | 0.943 | 0.937–0.948 | 0.98 | 0.94 | 0.98 | 0.87 |
| `1102004516301043` | 0.943 | 0.939–0.946 | 0.99 | 0.97 | 0.82 | 1.00 |
| `1102000013326003` | 0.942 | 0.940–0.944 | 0.89 | 0.99 | 0.91 | 0.98 |

Interpretación: la lista ordena manzanas por **prioridad relativa** dentro del municipio, no por probabilidad; ver los límites en `riesgo_v1_reporte.md`. Costo del índice: cada recálculo del índice de riesgo (nueva corrida) actualiza las claves de este índice en las 58,549 manzanas; no se midió ese costo de escritura.
