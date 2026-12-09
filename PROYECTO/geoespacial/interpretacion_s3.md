# Semana 3: resultados e interpretación del componente geoespacial

Evidencia: `estado_inicial_s3.md`, `indice_geo_creado.json`, `cobertura_reporte.md`, `cobertura_verificacion.md` y `consultas_espaciales.md` (con su `.json`). Entorno: MongoDB 8.0.39 en Atlas M0. Decisiones y diseño: `decision_geoespacial.md`.

## 1. Tabla de resultados (guía 3.7)

| Pregunta | Operador y referencia | Selección | Resultado | Interpretación y límite |
|---|---|---|---|---|
| 1. Brecha de cobertura | Proximidad calculada para cada manzana (árbol de búsqueda local, haversine) y verificada con `$geoNear` en 205 manzanas. Radios: 1 km preescolar y primaria, 3 km secundaria. | 58,549 manzanas | Sin escuela del nivel dentro del radio: preescolar 4,047 (6.9 %), primaria 5,886 (10.1 %), secundaria 1,264 (2.2 %). Contando escuelas `mixta`: 3,456, 4,677 y 953. Verificación: 615 comparaciones de distancia, id, conteo y distancia a la mixta, **0 discrepancias** (21 empates de distancia entre escuelas distintas). | Son **manzanas, no población**: no dicen cuántos niños quedan sin cobertura (eso es la semana 4, con denominadores y supresión). Es distancia en línea recta, no tiempo de viaje ni accesibilidad. |
| 2. Oferta alrededor de un punto (G1, G2) | `$near` y `$geoNear` sobre `escuelas.ubicacion`; punto = centroide de la manzana `1102000011601001` (León); 1,500 m; `nivel` = primaria. | 65 escuelas de cualquier nivel a menos de 1,500 m; 21 primarias; 20 públicas. | 20 públicas (distancia media 1,012 m, mínima 500 m) y 1 privada (1,103 m). Conjunto idéntico al del cálculo local; orden por distancia no decreciente. | Son conteos y distancias de establecimientos del DENUE, no capacidad ni calidad. Dos turnos de un mismo plantel cuentan como dos (se observaron 2 pares con la misma distancia). |
| 1, 2 y 5. Población alrededor de una escuela (G3, círculo) | `$geoWithin` con `$centerSphere` sobre `manzanas.centroide`; centro = escuela `1134129`; 1,000 m. | 390 manzanas, 43,888 habitantes (`POB1`). | Niños de 6 a 11 años que no asisten: **entre 5.1 % y 8.1 %** (con cada dato suprimido valiendo 1 o 2). Con solo datos publicados sale 3.1 %, pero esa cifra no es una cota inferior (ver §3). | Es una **tasa**, con denominador: describe la zona y no prueba que la distancia a la escuela cause la inasistencia. 131 de las 390 manzanas tienen `EDU10` suprimido y 33 tienen `EDU7` suprimido (no entran). |
| 1, 2 y 5. Zona rectangular (G3, polígono) | `$geoWithin` con `$geometry` (cuadrado de 2 km de lado alrededor de la misma escuela). | 471 manzanas | Idéntico al cálculo local con shapely (0 diferencias). | La región es una forma elegida por quien consulta; no hay polígonos guardados (decisión 24). |

## 2. Índices geoespaciales

| Índice | Consulta | Evidencia |
|---|---|---|
| `esc_nivel_ubic_2dsphere` (semana 2) | G1, G2, G4 | G1 con `nivel`: 50 claves y 33 documentos examinados para 21 devueltos. **Sin filtro por `nivel`, `$near` y `$geoNear` fallan** ("unable to find index for $geoNear query"): el prefijo `nivel` es obligatorio. Coherente con la pregunta 2, que pide la oferta "de cada nivel"; no se crea un índice solo sobre `ubicacion` (decisión 27). |
| `manz_centroide_2dsphere` (S3, 0.86 MB, versión 3) | G3 | Círculo: 510 claves y 481 documentos examinados para 390 devueltas, contra 58,549 documentos sin índice (`hint $natural`). Polígono: 604 claves y 580 documentos para 471. |

`getIndexes()` y los 58,549 centroides y 6,119 ubicaciones utilizables están en `estado_inicial_s3.md` y `indice_geo_creado.json`. El índice geoespacial se conserva aparte de los convencionales de la semana 2.

## 3. Hallazgo sobre la supresión

En el círculo de G3, la tasa con datos publicados (72 de 2,321 niños, 3.1 %) **subestima** la de la zona: el SCINCE oculta los valores 1 y 2 y publica el 0, así que una manzana con `EDU10` suprimido tiene al menos un niño que no asiste y quedó fuera del numerador. Con cada valor suprimido igual a 1 la tasa es 5.06 % y con 2 es 8.06 %. Para las zonas con mucha supresión (aquí 131 de 390 manzanas) hay que reportar el **rango**, no la cifra publicada. Esto vale si la regla de 1 o 2 es la única causa de supresión; el significado de −6 y −7 sigue pendiente (decisión 18).

## 4. Casos de control (guía 3.8)

| Caso | Resultado |
|---|---|
| Punto sobre una escuela (S, 100 m) | La primera devuelta es S. |
| Punto lejano (manzana a 8,551 m de la primaria más cercana, 1,500 m) | 0 resultados. |
| Exclusión por filtro temático | 65 escuelas de cualquier nivel cerca de P, 21 de nivel primaria (44 excluidas), 20 si además son públicas (1 privada excluida). |
| Punto dentro y fuera del círculo | Sin diferencias con el cálculo local sobre los 58,549 centroides. |
| Borde del círculo | Manzana a 599.771 m de S (haversine local): incluida con el radio exacto y con 1 mm menos; **excluida con 1 cm menos** y con 10 cm y 1 m menos. El motor decide el borde con una tolerancia de entre 1 mm y 1 cm para este caso. No se generaliza a otras geometrías ni distancias. |
| Vértice del polígono | Con la escuela S como vértice del cuadrado, `$geoWithin` sobre `escuelas` la incluye. Observado en este caso. |
| Región mal formada | Los seis casos (type, anidamiento, texto, longitud 190, latitud 95, anillo sin cierre) se rechazan en `region.py` y también el servidor responde con error; la estructura correcta no prueba que la coordenada sea exacta. |

## 5. Distinciones que la interpretación debe respetar

- **Conteo:** cuántas escuelas o manzanas hay en una región.
- **Tasa:** casos sobre exposición, solo cuando ambos datos están publicados; aquí con rango por la supresión.
- **Proximidad:** distancia en línea recta entre dos puntos; no tiempo de viaje ni acceso real.
- **Asociación y causalidad:** las escuelas se construyen donde hay niños, así que la distancia a una escuela no explica por sí sola la inasistencia.

## 6. Límites

- El centroide de la manzana y la coordenada del DENUE tienen error de decenas a cientos de metros; las bandas de distancia no se interpretan más finas que 250 m.
- Solo hay manzanas urbanas: la población rural no entra en la cobertura, y las escuelas de localidades rurales solo cuentan para las manzanas urbanas cercanas. Las distancias máximas (8.3 a 11.8 km según el nivel) son de manzanas lejos de cualquier escuela del nivel; no se investigó si son localidades aisladas.
- `cobertura_escolar` es un valor derivado con fecha y parámetros; si cambian las escuelas hay que recalcularlo.
- El DENUE (mayo de 2022) y el censo (2020) no son de la misma fecha.
- `n_en_radio` cuenta establecimientos, no planteles ni capacidad.
- Resultados en MongoDB Atlas 8.0; no se atribuyen a otro motor (queda por revisar Amazon DocumentDB).

## 7. Pendientes para la semana siguiente

Quedaron resueltos: decisiones 11 (rango con k = 1 y 2), 13 (credibilidad), 16 (fuera de alcance) y 20 (se mantiene el rectángulo); riesgo por manzana, los cinco análisis y el dashboard (`analisis/`, `dashboard/`); índice de texto (`busqueda/`); seguridad (`seguridad/`). Sigue abierta la decisión 18 (significado de los códigos −6 y −7), declarada como límite.

## 8. Lista de verificación de la semana 3

| Punto | Estado | Evidencia |
|---|---|---|
| El avance de la semana 2 sigue ejecutable y coherente | Cumplido (estado verificado: 58,549, 6,119 y 46 documentos, validadores y 3 índices). La reconstrucción desde cero se ejecutó de punta a punta con `ejecutar_todo.py` el 4-dic-2026 (29 pasos sin fallas; `ejecucion/ejecucion_integrada.md`). | `estado_inicial_s3.md` |
| Decisión sobre el análisis geoespacial justificada con las preguntas | Cumplido | `decision_geoespacial.md` |
| Sin ubicaciones personales; procedencia, precisión y vigencia | Cumplido | `decision_geoespacial.md` §3 |
| Geometrías con estructura, intervalos y orden lon–lat correctos | Cumplido: 58,549 y 6,119 puntos utilizables; extremos dentro de Guanajuato | `estado_inicial_s3.md` |
| Diccionario y validador incluyen la geometría | Cumplido: 42 casos inválidos rechazados (incluye los de geometría) y 33 válidos aceptados | `esquema/resultados_validacion.md` |
| Índice 2dsphere vinculado con una consulta y verificado con `getIndexes()` | Cumplido | `indice_geo_creado.json`, `consultas_espaciales.md` |
| Operador que representa la relación | Cumplido: `$near`/`$geoNear` (proximidad), `$geoWithin` (pertenencia); `$geoIntersects` descartado | `decision_geoespacial.md` |
| Selección espacial comprobada antes de agrupar | Cumplido: capas en G1 y G3 | `consultas_espaciales.md` |
| Casos conocidos incluidos y excluidos | Cumplido | §4 |
| Interpretación distingue conteo, tasa, proximidad, asociación y causalidad | Cumplido | §5 |
| Todas las personas pueden ejecutar y explicar el avance | Pasos en `README.md` | `geoespacial/README.md` |
