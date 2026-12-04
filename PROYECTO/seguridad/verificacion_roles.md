# Verificación de roles

2026-12-03 19:36. P = permitido, D = denegado.

| Rol | Diseño de privilegios | Estado |
|---|---|---|
| consulta | `find` solo en las vistas | **comprobado**: 10 de 10 coinciden con lo esperado |
| analista | `read` en la base | **comprobado**: 10 de 10 coinciden con lo esperado |
| carga | `find`, `insert`, `update` | **comprobado**: 10 de 10 coinciden con lo esperado |

## Rol `consulta`

| Operación | Esperado | Observado | Detalle | Coincide |
|---|---|---|---|---|
| find en v_prioridades | P | P | ok | sí |
| find en v_escuelas | P | P | ok | sí |
| find en manzanas | D | D | denegado (8000): acción find sobre proyecto_gto.manzanas | sí |
| find en escuelas | D | D | denegado (8000): acción find sobre proyecto_gto.escuelas | sí |
| aggregate en municipios | D | D | denegado (8000): acción find sobre proyecto_gto.municipios | sí |
| insert en manzanas | D | D | denegado (8000): acción insert sobre proyecto_gto.manzanas | sí |
| update en manzanas | D | D | denegado (8000): acción update sobre proyecto_gto.manzanas | sí |
| crear índice en escuelas | D | D | denegado (8000): acción createIndex sobre proyecto_gto.escuelas | sí |
| eliminar una colección | D | D | denegado (8000): acción dropCollection sobre proyecto_gto.coleccion_inexistente_prueba_seguridad | sí |
| cambiar el validador (collMod) | D | D | denegado (8000): acción collMod sobre proyecto_gto.escuelas | sí |

Salida protegida: un documento de `v_prioridades` solo trae los campos ['_id', 'municipio', 'centroide', 'riesgo'] (riesgo: ['indice', 'indice_min', 'indice_max', 'version']); en la vista hay 53,454 manzanas.

## Rol `analista`

| Operación | Esperado | Observado | Detalle | Coincide |
|---|---|---|---|---|
| find en v_prioridades | P | P | ok | sí |
| find en v_escuelas | P | P | ok | sí |
| find en manzanas | P | P | ok | sí |
| find en escuelas | P | P | ok | sí |
| aggregate en municipios | P | P | ok | sí |
| insert en manzanas | D | D | denegado (8000): acción insert sobre proyecto_gto.manzanas | sí |
| update en manzanas | D | D | denegado (8000): acción update sobre proyecto_gto.manzanas | sí |
| crear índice en escuelas | D | D | denegado (8000): acción createIndex sobre proyecto_gto.escuelas | sí |
| eliminar una colección | D | D | denegado (8000): acción dropCollection sobre proyecto_gto.coleccion_inexistente_prueba_seguridad | sí |
| cambiar el validador (collMod) | D | D | denegado (8000): acción collMod sobre proyecto_gto.escuelas | sí |

## Rol `carga`

| Operación | Esperado | Observado | Detalle | Coincide |
|---|---|---|---|---|
| find en v_prioridades | P | P | ok | sí |
| find en v_escuelas | P | P | ok | sí |
| find en manzanas | P | P | ok | sí |
| find en escuelas | P | P | ok | sí |
| aggregate en municipios | P | P | ok | sí |
| insert en manzanas | P | P | autorizado; el validador rechazó el documento de prueba (121) | sí |
| update en manzanas | P | P | ok | sí |
| crear índice en escuelas | D | D | denegado (8000): acción createIndex sobre proyecto_gto.escuelas | sí |
| eliminar una colección | D | D | denegado (8000): acción dropCollection sobre proyecto_gto.coleccion_inexistente_prueba_seguridad | sí |
| cambiar el validador (collMod) | D | D | denegado (8000): acción collMod sobre proyecto_gto.escuelas | sí |
