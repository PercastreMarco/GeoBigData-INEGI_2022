# Verificación de la cobertura escolar contra `$geoNear` (G4)

2026-12-03 00:48 · MongoDB 8.0.39-patch-a3d00565977 · 205 manzanas (200 al azar con semilla 2026 más las más cercanas y más lejanas de cada nivel) × 3 niveles.

Consulta por nivel: `[{$geoNear: {near: centroide, distanceField: 'd', spherical: true, query: {nivel}}}, {$limit: 1}]`; para el conteo se añade `maxDistance` igual al radio y `$count`. Índice usado: `esc_nivel_ubic_2dsphere`.

| Comparación | Hechas | Discrepancias | Criterio |
|---|---|---|---|
| Distancia a la más cercana | 615 | 0 | diferencia mayor de 1.0 m |
| Id de la más cercana | 615 | 0 | distinto id con distancia distinta (empates de distancia aparte: 21) |
| Escuelas dentro del radio | 615 | 0 | conteo distinto |
| Distancia a la mixta más cercana | 615 | 0 | diferencia mayor de 1.0 m |

**Resultado:** sin discrepancias.
