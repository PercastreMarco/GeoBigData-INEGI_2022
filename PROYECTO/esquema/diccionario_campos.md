# Diccionario de campos y reglas de calidad

Base `proyecto_gto`. Las reglas están implementadas en `validadores.py` y se prueban con
`probar_validacion.py` (evidencia en `resultados_validacion.md`). Los documentos válidos e inválidos
vienen de `../datos/sinteticos.py`.

**Clase de regla:** *E* = estructural (tipo, presencia, forma); *S* = depende del significado del problema
(dominio, rango, catálogo). Un campo declarado en `properties` no es obligatorio por ese solo hecho:
lo es únicamente si aparece en `required`.

## Colección `manzanas`

Raíz: documento (`object`), sin campos no declarados. Obligatorios: `_id`, `entidad`, `municipio`,
`centroide`, `variables`, `meta`.

| Campo o ruta | Tipo BSON | Presencia | Restricción y justificación | Clase | Caso de prueba que la verifica |
|---|---|---|---|---|---|
| `_id` | string | obligatorio | 16 caracteres: `11`, 10 dígitos, un dígito o la letra `A` (último carácter de la clave de AGEB) y 3 dígitos. Es la clave geoestadística de la manzana; una clave de otra entidad, incompleta o con letra en otra posición no identifica una manzana de Guanajuato. La letra `A` se descubrió con los datos reales (ver `decisiones_validacion.md`). | S | `_id` con 15 dígitos; `_id` de otra entidad; letra fuera de la posición del AGEB; `a` minúscula |
| `entidad` | string | obligatorio | Solo `11`. | S | (cubierta por el patrón de `_id`) |
| `municipio` | string | obligatorio | `001` a `046`: los 46 municipios del estado. Es el campo de agrupación de las consultas. | S | municipio fuera de catálogo |
| `localidad` | string | opcional | Cuatro dígitos. | E | — |
| `ageb` | string | opcional | Tres dígitos y un dígito o la letra `A`. | E | — |
| `centroide` | object (Point) | obligatorio | `type = Point`; `coordinates` = arreglo de 2 `double` en orden [lon, lat] dentro de un rectángulo alrededor del estado (lon −102.5 a −99.0; lat 19.5 a 22.2). Se requiere para las consultas por cercanía. El rectángulo es una aproximación **[PENDIENTE: ajustar con los datos]**. | E y S | sin centroide; fuera de Guanajuato; orden [lat, lon] |
| `geometria` | object | opcional | `Polygon` o `MultiPolygon`. Opcional hasta decidir si se guarda el polígono (ocupa espacio en el M0). | E | — |
| `variables` | object | obligatorio | Sin claves no declaradas. Nombre: letras mayúsculas, dígitos y `_R` opcional. Relativas (`_R`): número de 0 a 100. Promedios `EDU49_R` a `EDU51_R`: de 0 a 30 (años). Absolutas: número ≥ 0. Los códigos de supresión (−6, −7) **no** se guardan aquí. | E y S | relativa > 100; código de supresión; nombre en minúsculas; promedio 75; valor como texto |
| `variables_suprimidas` | array de string | opcional | Cada elemento es un nombre de variable válido; sin repetidos. Registra qué variables estaban suprimidas, para no confundirlas con cero. | E y S | nombre inválido; elementos repetidos |
| `cobertura_escolar` | object | opcional | Solo los niveles `preescolar`, `primaria` y `secundaria`. | S | nivel inexistente (posgrado) |
| `cobertura_escolar.<nivel>.radio_m` | int o long | obligatorio si existe el nivel | ≥ 1. | E | — |
| `cobertura_escolar.<nivel>.n_en_radio` | int o long | obligatorio si existe el nivel | ≥ 0. | S | — |
| `cobertura_escolar.<nivel>.mas_cercana.escuela_id` | string | obligatorio si existe `mas_cercana` | Referencia a `escuelas._id`. | E | — |
| `cobertura_escolar.<nivel>.mas_cercana.dist_m` | número | obligatorio si existe `mas_cercana` | ≥ 0. | S | distancia negativa; sin distancia |
| `cobertura_escolar.<nivel>.mixta.n_en_radio` y `.dist_m` | int o long; número | opcional; ambos obligatorios si existe `mixta` | ≥ 0. Escuelas de nivel `mixta` dentro del radio y distancia a la más cercana; sensibilidad de la decisión 17. | S | conteo negativo; sin distancia |
| `riesgo` | object | opcional | Índice de riesgo educativo de la manzana (`analisis/01_indice_riesgo.py`). | E | — |
| `riesgo.indice` | número | obligatorio si existe `riesgo` | De 0 a 1. | S | índice fuera de [0, 1] |
| `riesgo.version` | string | obligatorio si existe `riesgo` | No vacío: el índice no es interpretable sin su versión. | S | riesgo sin versión |
| `riesgo.indice_min`, `riesgo.indice_max` | número | opcional | De 0 a 1. Índice con cada dato suprimido valiendo 1 y valiendo 2 (rango por supresión). | S | índice mínimo negativo |
| `riesgo.componentes.<exposicion, frecuencia, lejania, vulnerabilidad>` | número | opcional | De 0 a 1 (percentil entre manzanas). No admite otros nombres. | S | componente fuera de [0, 1]; componente no declarado |
| `riesgo.corrida_id` | string | opcional | Identifica la corrida que lo calculó. | E | — |
| `meta.fuente` | string | obligatorio | Origen del dato. | E | — |
| `meta.carga` | date | obligatorio | Fecha de carga, como fecha y no como texto. | E | fecha de carga como texto |
| (cualquier otro campo) | — | prohibido | `additionalProperties = false`: un campo con error de escritura no entra en silencio. | E | campo no declarado |

## Colección `escuelas`

Obligatorios: `_id`, `nombre`, `scian`, `nivel`, `sostenimiento`, `ubicacion`, `municipio`, `meta`.

| Campo o ruta | Tipo BSON | Presencia | Restricción y justificación | Clase | Caso de prueba que la verifica |
|---|---|---|---|---|---|
| `_id` | string | obligatorio | No vacío. Id del establecimiento en el DENUE. | E | — |
| `nombre` | string | obligatorio | No vacío. Base del índice de texto. | E | — |
| `scian.sector` / `rama` / `clase` | string | obligatorio | `61`; `61` + 2 dígitos; `61` + 4 dígitos. Solo servicios educativos. | S | clase de otro sector |
| `nivel` | enum | obligatorio | `preescolar`, `primaria`, `secundaria`, `media_superior`, `superior`, `mixta`, `especial`, `otro`. | S | nivel inexistente |
| `sostenimiento` | enum | obligatorio | `publico` o `privado`. | S | sostenimiento inexistente |
| `per_ocu` | enum | opcional | Los 7 estratos de personal ocupado del DENUE. Aproximación del tamaño, no de la matrícula. | S | estrato fuera de catálogo |
| `ubicacion` | object (Point) | obligatorio | Igual que `centroide`. | E y S | ubicación que no es un punto |
| `municipio` | string | obligatorio | `001` a `046`. | S | — |
| `manzana_id` | string | opcional | Mismo patrón que `manzanas._id`; referencia a `manzanas._id`. Opcional porque no toda escuela cae en una manzana urbana. | E | — |
| `meta.fuente` y `meta.corte` | string y date | obligatorio | Procedencia del dato y fecha del corte del DENUE. | E | — |
| (cualquier otro campo) | — | prohibido | Excluye los campos de contacto del DENUE (`telefono`, `correoelec`, `www`, `raz_social`): protección de datos. | S | campo de contacto (telefono) |

## Colección `municipios`

Obligatorios: `_id`, `nombre`, `entidad`. `agregados` (object) es opcional y se llena con valores calculados.
Casos: clave de 2 dígitos; sin nombre.

## Reglas que el validador no puede expresar

`$jsonSchema` valida cada documento por separado y no compara campos entre sí. Estas reglas se verifican
en la carga, no en la base:

| Regla | Dónde se verifica |
|---|---|
| Una variable no puede estar a la vez en `variables` y en `variables_suprimidas`. | Script de carga |
| `municipio` coincide con los dígitos 3 a 5 de `_id`. | Script de carga |
| `nivel` y `sostenimiento` coinciden con la clase SCIAN (último dígito: 1 y 8 privado, 2 y 9 público). | Script de carga |
| `mas_cercana.escuela_id` existe en `escuelas`. | Script de cálculo de cobertura |

## Documentos que no cumplen una regla nueva

La colección se crea con el validador antes de cargar, así que no hay documentos previos que lo incumplan.
Si la carga rechaza un documento, el script registra su `_id`, la regla incumplida y el criterio aplicado
(corregir, transformar o excluir); no se descarta ningún dato sin esa constancia.
