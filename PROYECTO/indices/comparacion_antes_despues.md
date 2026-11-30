# Comparación antes y después de indexar

Medición antes: 2026-11-30T00:47:29 · después: 2026-11-30T00:51:09 · MongoDB 8.0.39-patch-a3d00565977 · manzanas: 58,549 · escuelas: 6,119

| Consulta | Patrón e índice | Plan antes → después | Claves examinadas | Documentos examinados | Devueltos | Resultados |
|---|---|---|---|---|---|---|
| A: Ranking de manzanas con mayor inasistencia preescolar (León) | `manz_mun_edu4R_desc_id_pob1` {municipio: 1, variables.EDU4_R: -1, _id: 1, variables.POB1: 1} | COLLSCAN + SORT → IXSCAN (manz_mun_edu4R_desc_id_pob1) | 0 → 63 | 58,549 → 50 (-100%) | 50 → 50 | idénticos |
| B1: Escuelas primarias a 1 km de un punto (León) | `esc_nivel_ubic_2dsphere` {nivel: 1, ubicacion: 2dsphere} | COLLSCAN → IXSCAN (esc_nivel_ubic_2dsphere) | 0 → 36 | 6,119 → 15 (-100%) | 13 → 13 | idénticos |
| B2: Escuelas primarias a 1 km de un punto (Celaya) | `esc_nivel_ubic_2dsphere` {nivel: 1, ubicacion: 2dsphere} | COLLSCAN → IXSCAN (esc_nivel_ubic_2dsphere) | 0 → 43 | 6,119 → 24 (-100%) | 23 → 23 | idénticos |
| B3: Escuelas primarias a 1 km de un punto (Irapuato) | `esc_nivel_ubic_2dsphere` {nivel: 1, ubicacion: 2dsphere} | COLLSCAN → IXSCAN (esc_nivel_ubic_2dsphere) | 0 → 46 | 6,119 → 28 (-100%) | 23 → 23 | idénticos |
| C: Manzanas de León con EDU10 suprimida | `manz_mun_suprimidas_id` {municipio: 1, variables_suprimidas: 1, _id: 1} | IXSCAN (_id_) → IXSCAN (manz_mun_suprimidas_id) | 58,549 → 4,944 | 58,549 → 4,944 (-92%) | 4,944 → 4,944 | idénticos |

Tiempo mediano de 5 ejecuciones (dato complementario; depende de la caché y de la carga del servidor):

| Consulta | Antes (ms) | Después (ms) |
|---|---|---|
| A | 118.8 | 64.2 |
| B1 | 69.2 | 63.2 |
| B2 | 69.0 | 63.0 |
| B3 | 69.0 | 63.5 |
| C | 319.0 | 188.3 |

Definición de los índices (getIndexes) después de crearlos:

- `manzanas._id_`: `{'_id': 1}`
- `manzanas.manz_mun_edu4R_desc_id_pob1`: `{'municipio': 1, 'variables.EDU4_R': -1, '_id': 1, 'variables.POB1': 1}`
- `manzanas.manz_mun_suprimidas_id`: `{'municipio': 1, 'variables_suprimidas': 1, '_id': 1}`
- `escuelas._id_`: `{'_id': 1}`
- `escuelas.esc_nivel_ubic_2dsphere`: `{'nivel': 1, 'ubicacion': '2dsphere'}`

**Conjunto y orden de resultados:** sin cambios en las cinco consultas.
