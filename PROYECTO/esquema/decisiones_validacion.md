# Decisiones sobre datos que no cumplían las reglas

Registro de lo que ocurrió cuando los datos reales de Guanajuato se cargaron contra los validadores
`$jsonSchema`, y de lo que se decidió. Ningún dato se descarta sin criterio escrito.

## D1. Clave de manzana con letra en el AGEB (30-nov-2026)

**Qué pasó.** En la primera carga real se insertaron 52,889 de 58,549 manzanas. Las 5,660 restantes
(9.7%) fueron rechazadas por la misma regla: la del `_id`.

**Causa (verificada).** La regla exigía 16 dígitos. La clave de AGEB puede terminar en la letra `A`
y esa letra pasa a la clave de la manzana. De los 5,660 `_id` rechazados, los 5,660 tienen 16
caracteres, los 5,660 tienen `A` en la posición 13 y ninguno es solo dígitos. El campo `ageb`, en cambio,
ya aceptaba la letra: la regla del `_id` era inconsistente con la del `ageb`, un error de mi definición,
no del dato.

**Alternativas consideradas.**

| Opción | Efecto | Resultado |
|---|---|---|
| Excluir las manzanas rechazadas | Se pierde el 9.7% de las manzanas sin que el dato tenga defecto. | Descartada |
| Transformar la clave (sustituir la `A` por un dígito) | Altera una clave oficial y rompe la correspondencia con el SCINCE y el Marco Geoestadístico. | Descartada |
| **Corregir la regla** | La clave es correcta; la regla era la equivocada. | **Elegida** |

**Decisión.** Cambiar el patrón del `_id` (y de `manzana_id` en escuelas) a: `11`, 10 dígitos, un dígito o
`A`, y 3 dígitos. Se agregaron a los casos de prueba manzanas válidas con `A` y dos inválidas (letra en otra
posición y `a` minúscula).

**Resultado.** Prueba de validación: 33 de 33 documentos correctos aceptados y 30 de 30 inconsistencias
rechazadas. Recarga: 58,549 de 58,549 manzanas insertadas, 0 rechazadas.

**Evidencia.** `../datos/evidencia_reporte_carga_v1.md` (primera carga),
`../datos/evidencia_rechazos_v1_manzanas.csv` (las 5,660 claves rechazadas), `../datos/reporte_carga.md`
(recarga) y `resultados_validacion.md` (prueba).

**Lección.** La regla de significado se escribió a partir de mi suposición sobre cómo está formada la clave
y no se contrastó con los datos antes de cargarlos. La carga completa, con el rechazo documentado, sirvió para
descubrirlo; una muestra pequeña de sintéticos no lo habría mostrado.

## D2. Exclusiones decididas en la carga (no las hace el validador)

| Elemento | Cantidad | Criterio | Justificación |
|---|---|---|---|
| Manzanas sin población (`POB1` = 0 o sin dato) | 7,396 de 65,945 | Excluidas | Sin exposición; casi todas sus variables están suprimidas. Se pueden incluir con `--incluir-sin-poblacion`. |
| Escuelas de clase `611710` (servicios de apoyo a la educación) | 3 de 6,122 | Excluidas | La clase no tiene sostenimiento (público o privado) reconocible. |
| Manzanas con geometría MultiPolygon | 120 | Incluidas | Se decodifican y se cargan; ninguna geometría quedó sin decodificar. |

## D3. Rectángulo de coordenadas (cerrada)

El rectángulo de coordenadas del validador (lon −102.5 a −99.0, lat 19.5 a 22.2) cubre todos los datos.
Los extremos reales son lon −102.02 a −99.72 y lat 19.95 a 21.81 (centroides) y lon −102.02 a −99.72 y
lat 19.96 a 21.80 (escuelas). Se puede apretar con un margen; no hay documentos fuera de él.

**Decisión:** se mantiene el rectángulo actual. Los datos reales están dentro con margen, ningún documento queda fuera y apretarlo no cambia ningún resultado; el margen permite además corregir coordenadas sin tocar el validador.
