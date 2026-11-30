# Interpretación de la comparación antes y después

Cifras de `comparacion_antes_despues.md` (MongoDB 8.0 en Atlas M0, 30-nov-2026; 58,549 manzanas y 6,119
escuelas). Mismas consultas, mismos datos y solo cambian los índices. Los resultados de cada consulta fueron
idénticos (mismo conjunto y, donde la consulta define orden, mismo orden).

## Tabla de resultados e interpretación

| Consulta | Patrón e índice | Plan antes → después | Métricas (claves / documentos / devueltos) | Qué trabajo cambió y qué límite conserva la evidencia |
|---|---|---|---|---|
| **A.** Ranking de manzanas con mayor inasistencia preescolar (León) | `manz_mun_edu4R_desc_id_pob1`: municipio, `EDU4_R` desc, `_id`, `POB1` | COLLSCAN + SORT → IXSCAN, sin SORT | 0 → 63 claves; 58,549 → 50 documentos; 50 devueltos | Desaparece la lectura de toda la colección y la ordenación en memoria. Se leen exactamente los 50 documentos devueltos; las 13 claves de más (63 − 50) corresponden, probablemente, a entradas descartadas por `POB1` dentro del índice sin leer el documento (inferencia, no se inspeccionó el plan en detalle). Límite: un solo municipio (León) y un solo ranking (`EDU4_R`). |
| **B1 a B3.** Escuelas primarias a 1 km de un punto | `esc_nivel_ubic_2dsphere`: nivel, ubicación 2dsphere | COLLSCAN → IXSCAN | 0 → 36, 43 y 46 claves; 6,119 → 15, 24 y 28 documentos; 13, 23 y 23 devueltos | De revisar todas las escuelas se pasa a revisar unas pocas decenas. Se examinan unos documentos más que los devueltos (15 contra 13, por ejemplo): el índice geoespacial entrega candidatos por celdas y el filtro exacto descarta los sobrantes. Límite: la colección es pequeña, y el efecto en tiempo es pequeño (ver abajo). |
| **C.** Manzanas de León con `EDU10` suprimida | `manz_mun_suprimidas_id`: municipio, `variables_suprimidas` (multikey), `_id` | IXSCAN sobre `_id_` → IXSCAN sobre el índice nuevo | 58,549 → 4,944 claves; 58,549 → 4,944 documentos; 4,944 devueltos | Aquí el "antes" ya mostraba IXSCAN, pero del índice de `_id`, que recorría todas las manzanas para dar el orden. Con el índice nuevo se leen solo las manzanas que cumplen: claves, documentos y devueltos coinciden. Límite: el costo en almacenamiento es el más alto de los tres (abajo). |

## Beneficios

- **A:** −99.9% de documentos examinados y sin etapa SORT. Es el mayor beneficio medido y coincide con la
  hipótesis de la estrategia (cerca de 50 documentos).
- **B:** −99.5% a −99.8% de documentos examinados, con el mismo resultado.
- **C:** −91.6% de claves y documentos examinados; la lectura queda igual al resultado.
- Las tres hipótesis de `estrategia_de_indices.md` se cumplieron. Ninguna es una prueba de que el mismo índice
  mejore otra consulta u otro volumen.

## Costos

| Índice | Tamaño | Relación con los datos |
|---|---|---|
| `manz_mun_edu4R_desc_id_pob1` | 1.15 MB | 3.1% de los 37.2 MB de datos de `manzanas` |
| `manz_mun_suprimidas_id` | 6.16 MB | 16.6%; es el 84% del peso de los índices secundarios de `manzanas` |
| `esc_nivel_ubic_2dsphere` | 0.12 MB | 5.7% de los 2.1 MB de datos de `escuelas` |

- Los índices secundarios de `manzanas` suman 7.31 MB, cerca del 20% del tamaño de los datos. Es poco frente a
  los 512 MB del M0, pero no es gratuito: el índice 3 es multikey y guarda una entrada por cada variable
  suprimida de cada manzana, por eso es el más grande.
- Los índices 1 y 3 comparten el prefijo `municipio`, lo que supone cierta redundancia aceptada a cambio de
  servir a dos patrones distintos.
- **Escritura:** no se midió el costo de mantener los índices durante una carga. En este proyecto la carga es
  por lotes y poco frecuente, pero eso es una razón de diseño, no una medición.

## Sobre el tiempo

La columna de tiempo es un dato complementario. En las consultas B el tiempo apenas baja (69 → 63 ms) y se
estabiliza en torno a 63 ms, un valor compatible con la latencia de red hacia Atlas, que no se separó del tiempo de ejecución en el
servidor. En A (119 → 64 ms) y C (319 → 188 ms) la bajada es mayor, pero depende de la caché y del tráfico de
resultados, así que el criterio de decisión son las claves y documentos examinados.

## Límites de la evidencia

- Un solo conjunto de datos (Guanajuato urbano, unas 58 mil manzanas) y un solo motor (MongoDB 8.0 en Atlas M0,
  infraestructura compartida). No se atribuye a otro motor.
- Las consultas A y C se midieron para un solo municipio (León); no se midió un municipio pequeño, donde la ganancia absoluta sería menor.
- No se probó el índice 1 sin `POB1` al final. Las 13 claves de diferencia sugieren que el filtro dentro del
  índice evita lecturas, pero no está comprobado que sea necesario ni que compense su tamaño.
- No se midió la escritura ni carga concurrente.
- La colección de escuelas es pequeña: la reducción en documentos es clara, pero no se puede extrapolar a
  volúmenes mayores.

## Respuesta a la pregunta de la guía

*¿Los índices propuestos reducen el trabajo de las consultas para las que fueron diseñados?* Sí, en este entorno
y con estos datos: para las cinco consultas bajaron los documentos examinados, en A desapareció la ordenación
independiente, y los resultados fueron idénticos. La medición sustenta la decisión aquí; no demuestra que los mismos
índices mejoren cualquier carga de trabajo.

## Pruebas adicionales pendientes

Variante del índice 1 sin `POB1`, un municipio pequeño y el tiempo de una recarga con y sin índices (decisión 22
del documento de trabajo).
