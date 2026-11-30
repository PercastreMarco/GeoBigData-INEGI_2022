# Estrategia de indexación (versión inicial)

Parte de las tres consultas de `../consultas/patrones_de_consulta.md` y de la medición inicial
(`medicion_antes.json`, 30-nov-2026, 58,549 manzanas y 6,119 escuelas). Son tres índices secundarios, uno por
patrón; no hay índice por campo. La propuesta se comprueba con evidencia (`comparacion_antes_despues.md`),
no se da por buena porque aparezca IXSCAN.

## Punto de partida medido (sin índices secundarios)

| Consulta | Plan | Claves | Documentos examinados | Devueltos |
|---|---|---|---|---|
| A. Ranking de inasistencia preescolar (León) | COLLSCAN + SORT | 0 | 58,549 | 50 |
| B1 a B3. Escuelas primarias a 1 km de un punto | COLLSCAN | 0 | 6,119 | 13, 23 y 23 |
| C. Manzanas de León con `EDU10` suprimida | IXSCAN sobre `_id_` | 58,549 | 58,549 | 4,944 |

El caso C muestra por qué IXSCAN no basta: el plan recorre todo el índice de `_id` para dar el orden pedido
y revisa las 58,549 manzanas para devolver 4,944. Hay índice, pero no es selectivo para esta consulta.

## Índice 1. `manz_mun_edu4R_desc_id_pob1` (colección `manzanas`)

1. **Patrón de claves:** `{ municipio: 1, "variables.EDU4_R": -1, _id: 1, "variables.POB1": 1 }`.
2. **Consulta que apoya:** A (ranking de manzanas por inasistencia preescolar dentro de un municipio).
3. **Orden de los campos:**
   - `municipio` va primero: es la igualdad.
   - `variables.EDU4_R` descendente y `_id` ascendente van en el orden pedido por la consulta: así el
     índice entrega los resultados ya ordenados y se evita la etapa SORT independiente. La condición
     `EDU4_R >= 0` es un rango sobre el mismo campo del orden y se resuelve con los límites del índice.
   - `_id` está incluido porque es el desempate del orden; sin él el orden no sería completo en el índice.
   - `variables.POB1` va al final: es un rango (≥ 50) que no se puede usar para saltar entradas después de un
     rango previo, pero sí para descartar entradas del índice sin leer el documento. Se espera que
     los documentos examinados bajen hasta los devueltos.
4. **Reutilización de prefijos:** el prefijo `{ municipio }` sirve a cualquier consulta con igualdad en
   `municipio`, como la agregación por municipio de los análisis 2 y 5; el prefijo
   `{ municipio, variables.EDU4_R }` sirve a rankings sin desempate.
5. **Multikey:** no. Ningún campo del índice es un arreglo.
6. **Costo esperado:** cuatro claves por manzana. Se mide con `crear_indices.py` (tamaño por índice).
   Cada inserción o actualización de una de esas variables actualiza el índice; en este proyecto la carga
   es por lotes y poco frecuente, por lo que el costo de escritura es bajo. Las manzanas sin `EDU4_R`
   (suprimida) también entran al índice con valor nulo y lo ocupan sin servir a esta consulta.

## Índice 2. `esc_nivel_ubic_2dsphere` (colección `escuelas`)

1. **Patrón de claves:** `{ nivel: 1, ubicacion: "2dsphere" }`.
2. **Consulta que apoya:** B (escuelas de un nivel dentro de un radio de un punto), con `$geoWithin`.
3. **Orden de los campos:** `nivel` primero, porque es una igualdad presente siempre en la consulta y
   reduce el espacio geográfico a las escuelas de ese nivel. `ubicacion` va después, como parte
   geoespacial.
4. **Reutilización de prefijos:** el prefijo `{ nivel }` sirve para contar o filtrar escuelas por nivel sin
   condición geográfica. Una búsqueda por cercanía sin `nivel` no aprovecha bien este índice.
5. **Multikey:** no. `ubicacion` es un único punto GeoJSON por escuela.
6. **Costo esperado:** pequeño, por el volumen (unas 6 mil escuelas). Las escrituras actualizan la
   cobertura geoespacial del punto; en este proyecto son por lotes. `$geoNear` (la escuela más cercana)
   exige un índice geoespacial para ejecutarse, por lo que el índice es además requisito funcional.

## Índice 3. `manz_mun_suprimidas_id` (colección `manzanas`)

1. **Patrón de claves:** `{ municipio: 1, variables_suprimidas: 1, _id: 1 }`.
2. **Consulta que apoya:** C (manzanas de un municipio donde una variable dada está suprimida).
3. **Orden de los campos:** las dos igualdades (`municipio` y un elemento de `variables_suprimidas`) van
   primero y `_id` después, para que el orden pedido salga del propio índice sin SORT.
4. **Reutilización de prefijos:** `{ municipio }` y `{ municipio, variables_suprimidas }` sirven para contar,
   por municipio y variable, las manzanas con dato suprimido, que es lo que repite el análisis de
   sensibilidad. El prefijo `{ municipio }` también lo cubre el índice 1.
5. **Multikey:** sí, por `variables_suprimidas` (un arreglo). El índice guarda una entrada por cada
   elemento de cada documento. Restricciones y costos que se aceptan: un índice compuesto no puede
   tener dos campos que sean arreglos en el mismo documento (aquí solo hay uno), y el índice crece con
   el número de variables suprimidas por manzana.
6. **Costo esperado:** el mayor de los tres: una entrada por variable suprimida de cada manzana, con
   muchas manzanas con varias variables suprimidas. El tamaño real queda registrado en `indices_creados.json`
   y se discute en la interpretación.

## Lo que no se indexa, y por qué

- Ningún índice por campo individual: cada índice nace de una consulta de la lista.
- No se indexa `nombre` para texto todavía: la búsqueda por texto no es una de las tres consultas de
  esta etapa; se evaluará con el componente textual.
- No se indexa `riesgo.indice`: todavía no existe en los datos.

## Hipótesis que la comparación debe confirmar o refutar

Son expectativas, no resultados:

- A: desaparece la etapa SORT y los documentos examinados bajan de 58,549 a cerca de 50.
- B: el plan pasa de COLLSCAN a IXSCAN con menos de 6,119 documentos examinados. El volumen es pequeño, así
  que se espera una mejora medible en documentos, pero no concluyente sobre cargas mayores.
- C: documentos examinados cercanos a los 4,944 devueltos, en lugar de 58,549.

Si el planificador elige otro plan, o el resultado cambia, se registra tal cual.
