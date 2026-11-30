# Patrones de consulta seleccionados para la estrategia de indexación

Estado: **provisional** (semana 2). Las tres consultas conservan exactamente esta forma durante toda la
comparación antes y después de indexar. Si cambian la consulta, los datos y los índices a la vez, no se
podrá atribuir la diferencia a una sola decisión.

Los valores concretos (municipio, punto, umbrales) se fijan en el script de consultas y no cambian entre
mediciones.

## Patrón A. Ranking de manzanas con mayor inasistencia preescolar en un municipio

- **Pregunta del problema:** ¿en qué manzanas de un municipio hay mayor porcentaje de niños de 3 a 5 años
  que no asisten a la escuela, entre las que tienen población suficiente? (preguntas 1 y 4 del documento de
  trabajo).
- **Consulta:**
  ```js
  db.manzanas.find({
      municipio: "020",
      "variables.EDU4_R": { $gte: 0 },
      "variables.POB1": { $gte: 50 }
  }).sort({ "variables.EDU4_R": -1, _id: 1 }).limit(50)
  ```
- **Igualdad:** `municipio`.
- **Rango:** `variables.EDU4_R` (≥ 0, deja fuera las manzanas sin dato) y `variables.POB1` (≥ 50, descarta
  manzanas con muy poca exposición).
- **Ordenamiento:** `variables.EDU4_R` descendente y `_id` ascendente. El `_id` desempata para que el orden
  sea idéntico antes y después, y los resultados se puedan comparar.
- **Arreglos:** ninguno.
- **Por qué merece análisis:** es la consulta base del dashboard y del análisis de prioridades. Se repite por
  cada municipio (46) y por cada nivel (3 variables de asistencia) cada vez que se actualiza la carga, y sin
  índice cada ejecución revisa todas las manzanas de la colección (unas 66 mil) para devolver 50.

## Patrón B. Escuelas de un nivel cerca de un punto

- **Pregunta del problema:** ¿qué escuelas primarias hay a menos de 1 km de una ubicación dada? (pregunta 2).
- **Consulta:**
  ```js
  db.escuelas.find({
      nivel: "primaria",
      ubicacion: { $geoWithin: { $centerSphere: [[-101.6827, 21.1221], 1000 / 6378100] } }
  })
  ```
  Se ejecuta para tres puntos fijos de referencia (León, Celaya e Irapuato) y se promedian las métricas.
- **Igualdad:** `nivel`.
- **Rango:** ninguno numérico; la condición geográfica `$geoWithin` sobre `ubicacion`.
- **Ordenamiento:** ninguno en la consulta medida (la aplicación ordena después por distancia). Para ordenar
  por cercanía en la base se usa `$geoNear`, que exige un índice geoespacial y por eso no tiene medición
  "antes" comparable.
- **Arreglos:** ninguno (las coordenadas son un arreglo interno de GeoJSON, no un campo que se consulte por
  elementos).
- **Por qué merece análisis:** es la consulta de aplicación del proyecto (cobertura alrededor de un punto).
  **Límite honesto:** la colección tiene alrededor de 6 mil escuelas, un volumen pequeño; se espera una
  diferencia medible en documentos revisados, pero no se debe extrapolar a volúmenes mayores.

## Patrón C. Manzanas de un municipio con una variable suprimida

- **Pregunta del problema:** ¿en qué manzanas de un municipio está suprimida una variable dada? Alimenta el
  análisis de sensibilidad (suprimidos imputados con 1 y con 2) y las listas de exclusión. Responde a la regla
  de que el dato suprimido nunca se trata como cero.
- **Consulta:**
  ```js
  db.manzanas.find({
      municipio: "020",
      variables_suprimidas: "EDU10"
  }).sort({ _id: 1 })
  ```
- **Igualdad:** `municipio` y un elemento de `variables_suprimidas`.
- **Rango:** ninguno.
- **Ordenamiento:** `_id` ascendente.
- **Arreglos:** sí, `variables_suprimidas`. Un índice sobre ese campo es *multikey*: guarda una entrada por
  elemento, y un índice compuesto no puede tener dos campos de arreglo en el mismo documento.
- **Por qué merece análisis:** el análisis de sensibilidad la repite para cada municipio y cada variable
  suprimida de interés. La supresión alcanza entre 25 % y 45 % de las manzanas con población en las variables
  de asistencia, así que el resultado no es pequeño.

## Resultados esperados

Antes de crear índices, cada consulta guarda la lista ordenada de `_id` que devuelve (y su número). Después de
indexar se compara esa lista: debe ser idéntica, salvo en el patrón B, donde no hay orden definido y se
compara como conjunto.

## Métricas por consulta (`explain("executionStats")`)

Etapa principal del plan (COLLSCAN o IXSCAN), presencia de una etapa SORT independiente, `nReturned`,
`totalKeysExamined` y `totalDocsExamined`. El tiempo de ejecución se anota como dato complementario, no como
criterio, porque depende de la caché y de la carga del servidor.
