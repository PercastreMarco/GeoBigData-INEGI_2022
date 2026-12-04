# Búsqueda de escuelas por nombre (pregunta 5)

2026-12-04 01:40 · MongoDB 8.0.39-patch-a3d00565977 · índice `esc_nombre_busq_texto` (`{nombre_busqueda: "text"}`, idioma español, 0.35 MB) sobre 6,119 escuelas.

El índice se construye sobre `nombre_busqueda`, un campo **derivado** (minúsculas, sin acentos, con espacio entre letras y dígitos; el nombre original no cambia), y las búsquedas se normalizan igual: la primera versión, con índice sobre `nombre`, no encontraba nombres con letras mayúsculas acentuadas (`PRIMARÍA`) ni palabras pegadas a números (`TELESECUNDARIA162`); la columna "Antes" lo muestra. `$text` reduce las palabras a su raíz (español) e ignora palabras vacías; una búsqueda de varias palabras es **OR**; las frases entre comillas se exigen completas (varias frases son **AND**); `-palabra` excluye.

| Id | Caso | Búsqueda `$text` | Antes (sobre `nombre`) | Coincidencias | Referencia local | Contraste |
|---|---|---|---|---|---|---|
| T1 | término presente | `telesecundaria` | 234 | 238 | 237 (subcadena `telesecundaria`) | en común 237; solo `$text`: 1; solo local: 0 |
| T2a | con acento | `técnica` | 80 | 80 | - | (se compara abajo) |
| T2b | sin acento | `tecnica` | 80 | 80 | - | (se compara abajo) |
| T2c | mayúsculas | `TÉCNICA` | 80 | 80 | - | (se compara abajo) |
| T3 | siglas | `conalep` | 14 | 14 | 14 (subcadena `conalep`) | mismo conjunto |
| T4a | varias palabras (semántica OR) | `escuela primaria` | 2,120 | 2,120 | 2,120 (contiene `escuela` O `primaria`) | mismo conjunto |
| T4b | frase exacta | `"escuela primaria"` | 1,142 | 1,144 | 1,144 (subcadena `escuela primaria`) | mismo conjunto |
| T4c | dos frases (AND) | `"escuela" "primaria"` | 1,162 | 1,162 | 1,162 (contiene `escuela` Y `primaria`) | mismo conjunto |
| T5a | sin exclusión | `primaria` | 1,283 | 1,308 | 1,308 (subcadena `primaria`) | mismo conjunto |
| T5b | con exclusión de `vespertino` | `primaria -vespertino` | 1,214 | 1,237 | 1,258 (`primaria` sin `vespertino`) | en común 1,237; solo `$text`: 0; solo local: 21 |
| T6a | término ausente | `zzzxyz` | 0 | 0 | 0 (ninguno) | mismo conjunto |
| T6b | solo palabras vacías | `de la` | 0 | 0 | 0 (ninguno (palabras vacías)) | mismo conjunto |

Diacríticos y mayúsculas: `técnica`, `tecnica` y `TÉCNICA` devuelven **el mismo conjunto** (80). La raíz común hace que también coincidan variantes (por ejemplo `TECNICO`), por eso `$text` devuelve más que la subcadena exacta.
Exclusión: `primaria -vespertino` quita 71 de las 1,308 coincidencias de `primaria`; todas contienen la raíz `vespertin` (VESPERTINO, VESPERTINA) en el nombre: sí; contienen exactamente `vespertino`: 50.

## Diferencias entre `$text` y la referencia local (nombres de establecimientos públicos del DENUE)

- T1, solo `$text` (1): `ESCUELA TELESECUNDARI NO 379`
- T1, solo la subcadena local (0): (ninguno)
- T5a, solo la subcadena `primaria` (0): (ninguno)
- T5b, excluidas por `-vespertino` sin contener la subcadena `vespertino` (21): `ESCUELA PRIMARIA FEDERAL VESPERTINA IGNACIO ALLENDE`; `ESCUELA PRIMARIA URBANA ESTATAL VESPERTINA JOSE MA MORELOS NUM3`; `ESCUELA PRIMARIA URBANA VESPERTINA MELCHOR OCAMPO`; `ESCUELA PRIMARIA VESPERTINA PROFESOR JOSE SOSTENES LIRA`; `ESCUELA PRIMARIA URBANA FEDERAL HERMANOS ALDAMA VESPERTINA`; `ESCUELA PRIMARIA VESPERTINA MIGUEL LERDO DE TEJADA`

## Caso de control

Frase exacta con el nombre de la escuela `1134129`: devuelve 1 resultado(s); la primera es la escuela buscada: **sí**.

## `$text` frente a expresión regular (patrón estructurado)

| Consulta | Resultado | Plan (índice) | Claves / documentos examinados |
|---|---|---|---|
| `$text: telesecundaria` | 238 | TEXT_MATCH › FETCH › IXSCAN (esc_nombre_busq_texto) | 238 / 238 |
| `$regex: /telesecundaria/i` | 233 | COLLSCAN (sin índice) | 0 / 6,119 |
| `$regex: ^ESCUELA PRIMARIA` (anclada) | 1,114 | COLLSCAN (sin índice) | 0 / 6,119 |
| `$regex: /t[eé]cnica/i` (acento explícito) | 69 | COLLSCAN (sin índice) | 0 / 6,119 |

La expresión regular sin índice recorre toda la colección (6,119 documentos); la búsqueda de texto usa el índice. Para patrones estructurados (siglas, prefijos fijos) la regular es suficiente y exacta; para lenguaje libre (variantes, acentos, exclusiones) conviene `$text`.

## Búsqueda de texto y zona de influencia (preguntas 2 y 5)

Las tres telesecundarias con mayor puntuación y las manzanas urbanas a 3 km (`$geoWithin`), con la población (`POB1`). `$text` no se combina con `$near` en una misma consulta, por eso son dos pasos. El orden por puntuación favorece los nombres más cortos y los empates se resuelven por `_id`: las tres primeras ilustran la unión de texto y espacio, no son las más relevantes para una persona.

| Escuela | Nivel | Municipio | Manzanas a 3 km | Población (`POB1`) |
|---|---|---|---|---|
| TELESECUNDARIA (`1147864`) | secundaria | 020 | 1,754 | 188,240 |
| TELESECUNDARIA (`1328477`) | secundaria | 005 | 487 | 32,685 |
| TELESECUNDARIA (`7993502`) | secundaria | 037 | 91 | 6,055 |

Límites: el nombre del DENUE no siempre contiene el nivel (por eso se informa también el campo `nivel`); la población a 3 km es **población total** de la zona, no la que atiende la escuela ni su matrícula, y una manzana puede estar a 3 km de varias escuelas.
