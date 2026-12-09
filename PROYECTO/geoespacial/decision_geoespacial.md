# Semana 3: decisión sobre el componente geoespacial

Estado: v0.5 (8-dic-2026). Lo marcado **[PENDIENTE]** es una decisión abierta.

## 1. ¿Es pertinente el análisis geoespacial?

Sí. Dos de las cinco preguntas del proyecto no se pueden responder sin ubicación (1 y 2), y una tercera usa la distancia como factor del riesgo (4). Las otras dos (3 y 5) no necesitan un operador espacial propio; se dejan así de forma explícita para no agregar uno solo por usarlo.

| Pregunta del problema | Entidad y geometría | Relación espacial | Decisión y justificación |
|---|---|---|---|
| 1. Brecha de cobertura: manzanas con población en edad escolar sin escuela del nivel a menos de 1 km (preescolar, primaria) o 3 km (secundaria). | `manzanas.centroide` (Point) frente a `escuelas.ubicacion` (Point). | Proximidad: la escuela más cercana de un nivel y cuántas hay dentro de un radio. | **Integrar.** Es el componente central. Se calcula una vez por manzana y se guarda en `cobertura_escolar` (valor derivado, con su fecha y parámetros). Se verifica contra consultas `$geoNear` de MongoDB en una muestra. |
| 2. Oferta alrededor de un punto, ordenada por distancia y por nivel. | `escuelas.ubicacion` (Point); el punto de consulta es un Point. | Proximidad con orden por distancia. | **Integrar.** `$near` para la lista ordenada y `$geoNear` cuando la distancia debe seguir dentro de un pipeline (conteo y distancia media por sostenimiento). Usa el índice `esc_nivel_ubic_2dsphere`, que ya existe desde la semana 2. |
| 2 y 5 (variante). Qué población atiende una escuela o una zona. | `manzanas.centroide` dentro de un círculo alrededor de una escuela. | Pertenencia: `$geoWithin` con `$centerSphere`. | **Integrar.** Es la consulta inversa (de la escuela a las manzanas) y necesita un índice 2dsphere sobre `manzanas.centroide`. Se crea aparte del índice convencional (`geoespacial/01_crear_indice_geo.py`). |
| 3. Concentración por municipio de casos sin cobertura. | Ninguna nueva. | La cercanía ya está en `cobertura_escolar`; el municipio es un atributo (`municipio`), no una geometría. | **Descartar un operador espacial propio.** Se resuelve con una agregación sobre campos ya calculados (semana 4). |
| 4. Riesgo combinado: exposición, inasistencia, lejanía y vulnerabilidad. | Ninguna nueva. | La distancia entra como un factor numérico del índice. | **Posponer.** Usa el resultado de la pregunta 1; no necesita otro operador. |
| 5. Búsqueda de escuelas por nombre. | Ninguna. | Ninguna en la búsqueda; solo la reutilización de la consulta de pertenencia para ver la zona. | **Posponer** al componente textual (índice de texto). |

`$geoIntersects` se descarta: no hay polígonos en el modelo (ver §3) y ninguna pregunta pide intersecciones de áreas. Si más adelante se guardara el polígono de la manzana o del municipio, se reconsidera.

## 2. Qué relación modifica la decisión del analista

- Pregunta 1: la **selección** (qué manzanas son candidatas a nueva oferta) y el **orden** (por exposición y lejanía).
- Pregunta 2: el **orden** (más cercana primero) y la **interpretación** (de cuántas escuelas se dispone alrededor de un punto).

Límite desde ahora: la distancia es en línea recta entre dos puntos, no tiempo de viaje ni accesibilidad (ríos, carreteras, transporte). Una manzana "a 800 m" puede estar a 2 km por calles. Y una asociación espacial no demuestra que la distancia cause la inasistencia.

## 3. Datos geográficos (guía 3.3)

| Aspecto | Registro |
|---|---|
| Qué se localiza y con qué geometría | **Escuelas:** punto (latitud y longitud del DENUE para el establecimiento). **Manzanas:** punto (centroide del polígono de la manzana). Se guarda un punto y no el polígono porque ninguna pregunta usa la forma, y 58,549 polígonos urbanos ocuparían una parte grande de los 512 MB de Atlas M0. (decisión 24, cerrada) |
| Fuente y fecha | SCINCE 2020 (INEGI), geometría de manzanas urbanas; DENUE 05/2022 (INEGI). Archivos de origen con fecha de 24-oct-2022 (DENUE) y 25-oct-2022 (SCINCE); descargados y extraídos en el proyecto el 29-nov-2026 (fecha del sistema de archivos de `data/raw`). |
| Sistema de referencia, orden y unidades | Los polígonos del SCINCE están en EPSG:6372 (proyectado, metros); el centroide se calcula en ese sistema y luego se transforma a EPSG:4326 con pyproj. GeoJSON en MongoDB: `[longitud, latitud]`, grados. Distancias de MongoDB sobre la esfera, en metros. Validador: lon −102.5 a −99.0, lat 19.5 a 22.2. |
| Granularidad y exactitud | La del centroide de una manzana (decenas a cientos de metros según su tamaño) y la del DENUE (puede estar geocodificado a la calle o a la manzana). Una distancia de pocos cientos de metros está dentro del error de ubicación. Por eso las bandas de distancia no se interpretan más finas que 250 m. |
| Atributos que acompañan la geometría | Manzana: `municipio`, `variables`, `variables_suprimidas`. Escuela: `nivel`, `sostenimiento`, `scian`, `per_ocu`, `municipio`. |
| Anonimización y protección | Las escuelas son establecimientos públicos del DENUE (sin teléfono, correo ni web; el validador los rechaza). Las manzanas son agregados del censo: no hay domicilios ni personas. Con un centroide por manzana no se identifica a nadie; no se agrega ningún dato con ubicación de personas. |
| Nota de la guía sobre el entorno | El proyecto se ejecuta en MongoDB Atlas M0 (decisión del usuario), no en Learner Lab. Los resultados son de MongoDB Atlas 8.0 y no se atribuyen a otro motor. No se verificó qué operadores y opciones de índice 2dsphere admite Amazon DocumentDB: queda declarado como límite, porque el proyecto no se ejecuta ahí. |

## 4. Plan de consultas espaciales

Se construyen en orden: primero la selección espacial sola, luego el filtro temático, luego el pipeline.

| Id | Pregunta | Operador | Referencia y distancia | Índice | Casos de control |
|---|---|---|---|---|---|
| G1 | 2 | `$near` sobre `escuelas` con `nivel`, `sostenimiento` | Punto = centroide de una manzana conocida; `$maxDistance` 1,500 m | `esc_nivel_ubic_2dsphere` | Punto sobre una escuela (distancia 0), punto lejano (0 resultados), nivel que no existe cerca (excluida por el filtro temático) |
| G2 | 2 | `$geoNear` (primera etapa) + `$group` por sostenimiento | Mismo punto; 2,000 m; distancia en metros | `esc_nivel_ubic_2dsphere` | Igual que G1; el conteo debe coincidir con G1 |
| G3 | 1, 2, 5 | `$geoWithin` con `$centerSphere` sobre `manzanas` + `$group` | Centro = una escuela; radio 1,000 m (radianes = m / 6,378,100) | `manz_centroide_2dsphere` | Una manzana dentro, otra fuera, y un punto en el borde del círculo |
| G4 | 1 | `$geoNear` por manzana para verificar `cobertura_escolar` (muestra) | Centroide de la manzana; nivel de la consulta | `esc_nivel_ubic_2dsphere` | Contraste con el cálculo local en 200 manzanas; deben coincidir los ids y la distancia (tolerancia ±1 m) |

Interpretación esperada: un **conteo** de manzanas y de población en edad escolar dentro del radio **no es una tasa**; la tasa de inasistencia necesita denominador (población del grupo de edad) y en este proyecto hay supresión (el dato faltante no es cero). G3 devuelve conteos y una tasa agrupada solo con las manzanas que tienen ambos datos publicados, e informa cuántas se excluyeron.

## 5. Pruebas de geometría (guía 3.4)

Casos que se prueban por separado, sobre el validador (Point) y sobre el constructor de regiones de consulta (polígono). Los casos están en `datos/sinteticos.py` y se ejecutan con `esquema/probar_validacion.py`.

| Caso | Dónde se prueba | Estado |
|---|---|---|
| Geometría válida | validador | Hecho (33 documentos válidos aceptados). |
| `type` que no corresponde (`LineString` en `ubicacion`) | validador | Hecho. |
| Coordenadas con tipo o estructura incorrectos (texto, un solo número, tres componentes) | validador | Casos añadidos en esta versión: texto, tres componentes y un solo número. |
| Longitud o latitud fuera de intervalo (±180 / ±90) | validador | Casos añadidos: longitud 190 y latitud 95 (además del caso previo fuera de Guanajuato y el orden `[lat, lon]`). |
| Polígono sin cierre o con anidamiento incorrecto | constructor de la región de consulta | Hecho: `region.py` valida posiciones, intervalos y cierre del anillo, y `04_consultas_espaciales.py` prueba las regiones inválidas (incluido el polígono sin cierre) contra el constructor local y contra el servidor (`consultas_espaciales.md`). El modelo no guarda polígonos. |

## 6. Decisiones

| # | Decisión | Estado |
|---|---|---|
| 17 | La cobertura de cada nivel cuenta solo escuelas con ese `nivel`. Las de nivel `mixta` se guardan aparte (`cobertura_escolar.<nivel>.mixta`: conteo en el radio y distancia a la más cercana) como sensibilidad. Costo: puede exagerar brechas donde solo hay una escuela mixta (427 en el estado). | **CERRADA** |
| 23 | Índice `manz_centroide_2dsphere` sobre `manzanas.centroide`, justificado por G3 (0.86 MB, versión 3). No se indexan otras geometrías. | **CERRADA** (481 documentos examinados para 390 devueltos, contra 58,549 sin índice) |
| 24 | Se guardan solo puntos; no se guardan polígonos de manzanas ni de municipios. Costo: sin mapa con la forma de la manzana desde la base; el dashboard usa puntos. | **CERRADA** |
| 25 | `cobertura_escolar` se calcula localmente (BallTree, distancia haversine con R = 6,378,100 m) y se verifica contra `$geoNear` en una muestra (G4). Es un valor derivado: si cambian las escuelas hay que recalcularlo. | **CERRADA** (G4: 615 comparaciones, 0 discrepancias) |
| 26 | Umbrales de cobertura: 1 km en preescolar y primaria, 3 km en secundaria. Son un supuesto del proyecto, no una norma oficial. Se reportan además las bandas 0–500, 500–1,000, 1,000–2,000, 2,000–3,000 y más de 3,000 m. | **CERRADA** |
| 27 | Un solo índice 2dsphere en `escuelas`, con `nivel` como prefijo: sin filtro por `nivel`, `$near` y `$geoNear` fallan, y la pregunta 2 se consulta por nivel. | **CERRADA** |
