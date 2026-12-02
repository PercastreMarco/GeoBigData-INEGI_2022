# Estado inicial de la semana 3

2026-12-02 00:42 · MongoDB 8.0.39-patch-a3d00565977 · base `proyecto_gto`.

## Colecciones y validadores

| Colección | Documentos | Esperados | Validador | Nivel / acción |
|---|---|---|---|---|
| manzanas | 58,549 | 58,549 | sí | strict / error |
| escuelas | 6,119 | 6,119 | sí | strict / error |
| municipios | 46 | 46 | sí | strict / error |

## Documentos con geometría utilizable

Point con dos coordenadas numéricas, longitud en [−180, 180] y latitud en [−90, 90], además de estar dentro del rectángulo de Guanajuato.

| Colección | Campo | Con geometría utilizable | Total | Fuera del rectángulo de Guanajuato |
|---|---|---|---|---|
| manzanas | centroide | 58,549 | 58,549 | 0 |
| escuelas | ubicacion | 6,119 | 6,119 | 0 |

## Extremos de coordenadas

| Colección | lon mín | lon máx | lat mín | lat máx |
|---|---|---|---|---|
| manzanas | -102.02447 | -99.71657 | 19.95479 | 21.80669 |
| escuelas | -102.02294 | -99.71757 | 19.95896 | 21.80247 |

## getIndexes()

**manzanas**

| Nombre | Claves |
|---|---|
| _id_ | `{'_id': 1}` |
| manz_mun_edu4R_desc_id_pob1 | `{'municipio': 1, 'variables.EDU4_R': -1, '_id': 1, 'variables.POB1': 1}` |
| manz_mun_suprimidas_id | `{'municipio': 1, 'variables_suprimidas': 1, '_id': 1}` |

**escuelas**

| Nombre | Claves |
|---|---|
| _id_ | `{'_id': 1}` |
| esc_nivel_ubic_2dsphere | `{'nivel': 1, 'ubicacion': '2dsphere'}` |

**Resultado:** el estado coincide con el esperado.
