# Reporte de carga (carga real, 2026-11-30 00:35)

Base `proyecto_gto`; alcance: estado completo.

## Transformación

- manzanas_leidas: 65945
- variables_faltantes: []
- manzanas_en_alcance: 65945
- excluidas_sin_poblacion: 7396
- geometrias_con_error: {}
- excluidas_sin_centroide: 0
- centroide_lon: (-102.0244677246068, -99.7165738668207)
- centroide_lat: (19.954791476616524, 21.806688193540694)
- centroides_en_rectangulo: 58549
- valores_relativos_recortados_a_100: 0
- denue_leidos: 272543
- sector_61: 6122
- escuelas_en_alcance: 6122
- escuelas_excluidas: {'sin nombre': 0, 'sin coordenadas': 0, 'clase sin sostenimiento (último dígito fuera de 1, 2, 8, 9)': 3}
- escuelas_sin_estrato_valido: 0
- escuelas_por_nivel: {'primaria': 1531, 'mixta': 427, 'otro': 1151, 'preescolar': 1479, 'media_superior': 453, 'secundaria': 506, 'superior': 423, 'especial': 149}
- escuelas_lon: (-102.02293763, -99.71757356)
- escuelas_lat: (19.95895763, 21.80247393)
- manzanas_a_cargar: 58549
- escuelas_a_cargar: 6119
- municipios_a_cargar: 46
- tamaño estimado sin índices: 73 MB (supuesto de 1200 B por manzana y 450 B por escuela)
- espacio en disco usado hoy por todas las bases del clúster: 195 MB de 512 MB

## Carga

- manzanas: 52,889 insertados de 58,549; 5,660 rechazados por el validador (detalle en PROYECTO/datos/rechazados_manzanas.csv)
    - properties (_id): 5,660
- escuelas: 6,119 insertados de 6,119; 0 rechazados por el validador
- municipios: 46 insertados de 46; 0 rechazados por el validador

## Tamaño real en MongoDB

| Colección | Documentos | Tamaño medio (B) | Datos (MB) | Almacenamiento (MB) |
|---|---|---|---|---|
| manzanas | 52,889 | 635 | 33.6 | 10.3 |
| escuelas | 6,119 | 347 | 2.1 | 0.0 |
| municipios | 46 | 122 | 0.0 | 0.0 |
