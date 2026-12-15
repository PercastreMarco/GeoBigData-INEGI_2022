# Proyecto final: rezago educativo y cobertura escolar en Guanajuato, con enfoque actuarial y base documental

**Estado:** versión 1.0 (8-dic-2026). Terminados: datos cargados y verificados, esquema validado, índices medidos, componente geoespacial, índice de riesgo, búsqueda de texto, seguridad, los cinco análisis estadísticos, el dashboard y la corrida integrada desde cero (`ejecucion/ejecucion_integrada.md`). Pendientes: informe en PDF y exposición, y la decisión 18, que se declara como límite. Lo marcado **[PENDIENTE]** es una decisión abierta, no un error.
**Motor:** MongoDB (Atlas M0). **Alcance geográfico:** estado de Guanajuato (clave `11`, 46 municipios).
**Fuentes:** SCINCE 2020 (INEGI, nivel manzana urbana) y DENUE 05/2022 (INEGI, establecimientos del sector 61, servicios educativos).

---

## 1. Problema

En Guanajuato la planeación de oferta educativa y de apoyos suele apoyarse en cifras municipales. Esos totales ocultan lo que pasa dentro de cada municipio: hay manzanas con mucha población en edad escolar que quedan lejos de una escuela del nivel que les corresponde, y que además se ubican en hogares con menor capacidad económica. La solución propuesta es una base de datos documental a nivel de manzana que une el censo 2020 con las escuelas registradas en el DENUE, y que permite preguntar por zonas concretas, no por promedios.

El enfoque es actuarial en el sentido de tratar el rezago educativo como un riesgo medible:

- **Exposición:** población en edad escolar de cada manzana, por nivel: 3 a 5 años (preescolar), 6 a 11 (primaria) y 12 a 14 (secundaria).
- **Frecuencia:** porcentaje de esa población que no asiste a la escuela (`EDU4_R`, `EDU10_R` y `EDU16_R`; la población de referencia es el propio grupo de edad).
- **Casos:** el SCINCE publica además el conteo de personas que no asisten (`EDU4`, `EDU10`, `EDU16`), así que los casos se observan; la frecuencia sirve para comparar zonas de distinto tamaño.
- **Factores agravantes:** distancia a la escuela más cercana del nivel correspondiente y vulnerabilidad económica y educativa del entorno (desocupación, escolaridad de los adultos, bienes de la vivienda).

Con ellos se construye un índice de riesgo por manzana, con versión y parámetros explícitos.

**Quién lo usaría y qué decisión apoya:**

- Un analista de planeación educativa (estatal o municipal) que decide dónde ubicar nueva oferta o programas de apoyo.
- Como uso secundario, un analista de una entidad que ofrece seguros o ahorro educativo, que decide en qué zonas hay demanda potencial.

**Límites que se declaran desde el inicio:**

- No hay matrícula ni capacidad de cada escuela. El DENUE solo da el estrato de personal ocupado, que sería una aproximación al tamaño, no al cupo. **Decisión:** no se usa como capacidad ni como tamaño; `per_ocu` se conserva solo como atributo de la escuela y la cobertura cuenta establecimientos, no plazas.
- El censo es de 2020 y el DENUE de 2022, con la pandemia de por medio.
- **Solo zona urbana.** El SCINCE publica manzanas únicamente en localidades urbanas: 65,945 manzanas, 58,549 con población, 4,454,382 habitantes. Las localidades rurales quedan fuera y el proyecto no dice nada de ellas.
- El SCINCE tiene indicadores de asistencia escolar solo para 3 a 14 años. Media superior (15 a 17) se conoce únicamente por escolaridad alcanzada (`EDU43_R`), así que no tiene frecuencia de inasistencia y entra solo como contexto.
- El SCINCE no muestra indicadores con valor 1 o 2 (confidencialidad), y en manzanas con una o dos viviendas habitadas solo publica VIV0, VIV1 y POB1. Los conteos de inasistencia por manzana son pequeños, así que justo ahí cae la supresión: en las 58,549 manzanas de Guanajuato con población, `EDU4` tiene dato en 55.4%, `EDU10` en 72.3% y `EDU16` en 69.4%. El dato faltante no es cero. Si la regla de 1 o 2 fuera la única causa de supresión, una suma por AGEB o municipio quedaría acotada entre la suma publicada y esa suma más 2 por cada manzana suprimida (para `EDU10`: 8,261 publicados y un techo de 40,683) La cota solo vale si esa regla es la única causa de supresión; el significado de −6, −8 y −9 y la posible supresión complementaria no se han confirmado (decisión 18), por eso se reporta el rango y se declara el límite.
- Una escuela cercana no implica que la manzana tenga lugar en ella.

## 2. Preguntas que se responderán con los datos

Expresadas en términos del problema; la técnica con la que se resuelven es una decisión posterior.

1. **Brecha de cobertura.** ¿Qué manzanas tienen población en edad escolar relevante y no cuentan con ninguna escuela del nivel correspondiente a menos de una distancia razonable (por ejemplo 1 km en preescolar y primaria, 3 km en secundaria)?
2. **Oferta alrededor de un punto.** Dada una ubicación (una colonia, una dirección), ¿qué escuelas de cada nivel hay cerca, ordenadas por distancia, y de qué tamaño aproximado son?
3. **Concentración territorial.** ¿Qué municipios concentran más casos esperados de inasistencia sin cobertura cercana, y cómo cambia el orden si se mira por tamaño de población o por casos esperados?
4. **Riesgo combinado.** ¿Qué manzanas acumulan a la vez alta exposición, alta inasistencia, lejanía y vulnerabilidad económica, y cuáles son las 50 prioritarias de cada municipio?
5. **Búsqueda de escuelas.** ¿Cómo localizar escuelas por nombre o por palabras del nombre (por ejemplo, "telesecundaria", "técnica", "CONALEP") y ver qué zonas atienden?

Cada pregunta ejercita un patrón de consulta distinto, para poder justificar un índice por patrón:

| Pregunta | Patrón | Índice candidato |
|---|---|---|
| 1 | filtro de varios campos + geoespacial | compuesto sobre `municipio` y cobertura |
| 2 | consulta puntual por cercanía | 2dsphere sobre `escuelas.ubicacion` |
| 3 | agregación por municipio | índice de apoyo sobre `municipio` |
| 4 | filtro + orden + límite | compuesto `manz_mun_riesgo_desc_id` (`municipio`, `riesgo.indice` descendente, `_id`): creado y medido, 50 documentos examinados en lugar de 58,549 (`analisis/prioritarias.md`) |
| 5 | búsqueda de texto | índice de texto `esc_nombre_busq_texto` sobre el campo derivado `nombre_busqueda` (`busqueda/busqueda_texto.md`) |

## 3. Modelo documental

### Colecciones

| Colección | Papel | Contenido |
|---|---|---|
| `manzanas` | **principal** | Una manzana por documento: variables del SCINCE seleccionadas, cobertura escolar calculada e índice de riesgo. |
| `escuelas` | relacionada | Establecimientos del sector 61 del DENUE, un documento por escuela. |
| `municipios` | relacionada (catálogo) | 46 documentos con nombre, clave y agregados precalculados. |

### Documento representativo: `manzanas`

Los valores son **ilustrativos**. La estructura es la propuesta, no los datos reales.

```json
{
  "_id": "1102000010123045",
  "entidad": "11",
  "municipio": "020",
  "localidad": "0001",
  "ageb": "0123",
  "centroide": { "type": "Point", "coordinates": [-101.68, 21.12] },
  "variables": {
    "POB1": 214,
    "EDU4": 4,
    "EDU4_R": 9.8,
    "EDU16_R": 6.1,
    "EDU40_R": 47.2,
    "EDU49_R": 8.4,
    "ECO1_R": 58.3,
    "ECO25_R": 3.9,
    "VIV82_R": 41.7
  },
  "variables_suprimidas": ["EDU10", "EDU10_R"],
  "cobertura_escolar": {
    "primaria": {
      "radio_m": 1000,
      "n_en_radio": 2,
      "mas_cercana": { "escuela_id": "9999001", "dist_m": 410 }
    },
    "secundaria": {
      "radio_m": 3000,
      "n_en_radio": 1,
      "mas_cercana": { "escuela_id": "9999002", "dist_m": 1850 },
      "mixta": { "n_en_radio": 0, "dist_m": 2400 }
    }
  },
  "riesgo": { "indice": 0.37, "indice_min": 0.35, "indice_max": 0.39, "version": "v1", "corrida_id": "11_gto_v1_20261203",
              "componentes": { "exposicion": 0.41, "frecuencia": 0.33, "lejania": 0.52, "vulnerabilidad": 0.22 } },
  "meta": { "fuente": "SCINCE 2020", "carga": "2026-12-01" }
}
```

### Documento representativo: `escuelas`

Nombre y datos de ejemplo ficticios.

```json
{
  "_id": "9999001",
  "nombre": "PRIMARIA EJEMPLO",
  "nombre_busqueda": "primaria ejemplo",
  "scian": { "clase": "611122", "rama": "6111", "sector": "61" },
  "nivel": "primaria",
  "sostenimiento": "publico",
  "per_ocu": "31 a 50 personas",
  "ubicacion": { "type": "Point", "coordinates": [-101.681, 21.118] },
  "municipio": "020",
  "manzana_id": "1102000010123045",
  "meta": { "fuente": "DENUE 05/2022", "corte": "2022-05-01" }
}
```

Los campos `meta.carga` y `meta.corte` son fechas (tipo `date` en BSON; aquí se escriben como texto). En `scian`, `rama` tiene 4 dígitos, como en el SCIAN; el repo llama "rama" a los 3 dígitos del subsector, así que no hay que mezclar ambos nombres. Las reglas de validación de estas dos estructuras están en `esquema/validadores.py` y su prueba en `esquema/resultados_validacion.md`.

### Decisiones de anidamiento y referencia

| Decisión | Justificación |
|---|---|
| `variables` anidadas como subdocumento dentro de la manzana. | Se leen siempre junto con la manzana, son un conjunto acotado y estable, y evitan una colección con un documento por variable. |
| `cobertura_escolar` anidada, con un objeto por nivel (no arreglo). | Son pocos niveles y se leen con la manzana. Un objeto permite indexar `cobertura_escolar.primaria.mas_cercana.dist_m` con un índice normal, sin multikey. Es un valor **calculado** al cargar, no una referencia en vivo. |
| `escuelas` como colección aparte, referenciada por `escuela_id`. | Una escuela atiende a muchas manzanas y su cantidad no está acotada dentro de una manzana. Anidarla duplicaría documentos y complicaría las actualizaciones. |
| `manzana_id` en la escuela. | Permite pasar de la escuela a su manzana. Es opcional en el validador y la versión final **no lo calcula**: ninguna consulta lo necesita, porque la cobertura se obtiene por distancia del centroide a la escuela y no por contención espacial (una escuela rural no cae en una manzana urbana). |
| Agregados precalculados en `municipios`. | La pregunta 3 se consulta a menudo y recalcularla sobre cientos de miles de manzanas no vale la pena. Se refrescan con cada carga. |
| `variables_suprimidas` como lista aparte. | Distingue "sin dato por confidencialidad" de "valor cero". |

### Variables del SCINCE que usa el proyecto (verificadas con el diccionario)

| Variable | Qué mide | Población de referencia | En nuestro Parquet |
|---|---|---|---|
| `EDU1_R` / `EDU4_R` | % que asiste / % que no asiste a la escuela | 3 a 5 años | sí |
| `EDU7_R` / `EDU10_R` | ídem | 6 a 11 años | sí |
| `EDU13_R` / `EDU16_R` | ídem | 12 a 14 años | sí |
| `EDU40_R` | % con educación posbásica | 15 años y más | sí |
| `EDU43_R` | % con al menos un grado en media superior | 18 años y más | sí |
| `EDU46_R` | % con al menos un grado en educación superior | 25 años y más | sí |
| `EDU49_R` | grado promedio de escolaridad (**años**, no porcentaje) | 15 años y más | sí |
| `ECO1_R` | % económicamente activa | 12 años y más | sí |
| `ECO4_R` | % ocupada | población económicamente activa | sí |
| `ECO25_R` | % desocupada | población económicamente activa | sí |
| `ECO28_R` | % no económicamente activa | 12 años y más | sí |
| `ECO7_R` | % ocupada sin escolaridad | población ocupada de 12 años y más | sí |

Las columnas de edad y de ocupación tienen denominadores distintos entre sí, igual que en SALUD; no se pueden promediar ni sumar entre variables sin tenerlo presente.

## 4. Datos de prueba

| Conjunto | Origen | Uso |
|---|---|---|
| Manzanas de Guanajuato | SCINCE 2020, públicos, agregados, sin datos personales. | Consultas reales y medición de índices. |
| Escuelas | DENUE 05/2022, solo sector 61. Se descartan campos de contacto (teléfono, correo, web). | Consultas por cercanía, filtro y texto. |
| Documentos sintéticos (unos 30 a 50, generados a mano) | Propios. Incluyen válidos e inválidos. | Probar las reglas de validación: aceptar los correctos y rechazar inconsistencias (coordenadas fuera de rango, porcentajes mayores a 100, municipio inexistente, `_id` malformado). |

Volumen medido en Guanajuato (detalle en `datos/volumen_guanajuato.md`): 65,945 manzanas y 272,543 establecimientos en el DENUE, de los cuales 6,122 son del sector 61. Por nivel (clases 6111xx; el último dígito de la clase indica sostenimiento: 1 y 8 privado, 2 y 9 público; la clase 611710 no lo tiene y se excluye): preescolar 1,479, primaria 1,531, secundaria 506 y media superior 453. El resto del sector 61 incluye escuelas de varios niveles (427), educación especial (149), superior (402) y clases que no son escuelas de nivel básico (deporte, arte, idiomas, oficios, profesores particulares).

La carga real se hace con el mismo esquema de upsert del repo. La base será `proyecto_gto`, con usuarios propios, separada de las bases de los casos.

## 5. Decisiones pendientes

| # | Tema | Estado |
|---|---|---|
| 1 | Variables de asistencia escolar. El diccionario ya las identifica (`EDU1/4` para 3 a 5 años, `EDU7/10` para 6 a 11, `EDU13/16` para 12 a 14). Las seis existen a nivel manzana, en absoluto y relativo (verificado en el Parquet de Guanajuato). | **CERRADA** |
| 2 | Población por grupo de edad para la exposición: se deriva de asiste + no asiste de cada nivel (`EDU1 + EDU4`, `EDU7 + EDU10`, `EDU13 + EDU16`), con cada dato suprimido valiendo k. Si la manzana no publica ninguna de las seis variables la exposición es 0: no se inventa población (`analisis/01_indice_riesgo.py`). | **CERRADA** |
| 3 | Variables de vulnerabilidad. El índice v1 usa seis: `ECO25_R`, `ECO7_R`, `EDU49_R`, `EDU40_R`, `VIV82_R` y `VIV83_R`. El EDA (`analisis/eda_variables.md`) mostró que `ECO25_R` y `ECO7_R` se asocian poco o de forma inestable con la inasistencia y tienen 63 % y 65 % de cobertura; la variante v2 que las reemplaza no mejora el orden de forma apreciable (decisión 31). | **CERRADA** (v1 oficial, v2 como sensibilidad) |
| 4 | Unidad de análisis: la manzana urbana (disponible en el Parquet del SCINCE). El AGEB queda como línea futura (decisión 16). | **CERRADA** |
| 5 | Clases SCIAN de escuelas por nivel y sostenimiento (6111xx): verificadas con el DENUE de Guanajuato. | **CERRADA** (queda la decisión 17) |
| 6 | `fecha_alta` existe (2010-07 a 2022-05) pero parece la fecha de registro en el directorio, no la de apertura de la escuela. No se usa para un análisis temporal. | **CERRADA** |
| 7 | Que Guanajuato (`11_GTO`) esté en los zips del Drive. | **CERRADA** (extraído en `data/raw`) |
| 8 | Capacidad del M0. Carga real: manzanas 37.2 MB de datos (635 B por documento) y escuelas 2.1 MB (347 B); índices secundarios unos 7.4 MB. El clúster ocupaba 195 MB antes de la carga. Se guarda solo el centroide; falta decidir si se guarda también `geometria`. | **CERRADA** (queda lo del polígono) |
| 9 | Pesos del índice de riesgo v1: iguales (0.25 por componente: exposición, frecuencia suavizada, lejanía y vulnerabilidad), con sensibilidad a otros pesos (`analisis/riesgo_v1_reporte.md`). Son una decisión de transparencia, no un resultado estadístico. Los umbrales de distancia están en la decisión 26. | **CERRADA** |
| 10 | Técnica especializada principal: geoespacial (semana 3), con búsqueda de texto como técnica secundaria (semanas 4 y 5). | **CERRADA** |
| 11 | Tratamiento de la supresión en agregados: se reporta el **rango** con cada dato suprimido valiendo 1 y 2 (en el índice, `indice_min` e `indice_max`); la tasa con solo datos publicados subestima (zona de G3: 3.1 % publicada contra 5.1 % a 8.1 %). Depende de la decisión 18. | **CERRADA** (condicionada a la 18) |
| 12 | Media superior: sin indicador de asistencia, queda como contexto y se excluye de las preguntas de cobertura. `EDU43_R` (educación media superior de los adultos de 18 años o más) es una variable del entorno y no mide asistencia. | **CERRADA** (contexto) |
| 13 | Suavizado de tasas por credibilidad tipo Bühlmann–Straub con K estimado por momentos: K = 28.5 (supresión = 1) y 26.6 (supresión = 2); peso medio de la tasa propia 0.31. No hay exposición mínima: las manzanas sin datos educativos (5,095) tienen exposición 0 y frecuencia igual a la municipal. | **CERRADA** |
| 14 | Herramienta del dashboard: Plotly para las gráficas y Folium (Leaflet) para el mapa, con mosaicos de Esri. Se probó antes el mapa de Plotly, que dibuja con WebGL y salió en blanco en el navegador del equipo; los mosaicos de OpenStreetMap devuelven 403 cuando la página se abre desde un archivo local. Dependencias confirmadas: `statsmodels`, `plotly`, `scikit-learn`, `scipy`, `folium`. | **CERRADA** |
| 15 | Librería de clúster: scikit-learn (KMeans, silhouette) sobre un DataFrame de pandas; no se monta Spark. | **CERRADA** |
| 16 | Complementar con el SCINCE a nivel AGEB, que tiene menos supresión que la manzana. No está en nuestros zips; habría que obtenerlo de INEGI. No se hace: queda como línea futura y como límite declarado (la supresión se maneja con el rango k = 1 y k = 2). | **CERRADA** (fuera de alcance) |
| 17 | Las escuelas de nivel `mixta` no cuentan como cobertura de un nivel; se guardan aparte (`cobertura_escolar.<nivel>.mixta`) como sensibilidad: contarlas reduce las manzanas sin cobertura de 5,886 a 4,677 en primaria. Las de nivel `otro` (1,151) no entran. | **CERRADA** |
| 18 | Significado de los códigos −6 (dominante) y −7 (11 manzanas, igual en todas las variables). Los −8 y −9 no aparecen en Guanajuato. Sin el significado oficial, se asume que la supresión solo oculta valores 1 o 2 y se reporta el rango; si los códigos significaran otra cosa, el rango podría no cubrir el valor real. Se declara como límite en el informe. | **PENDIENTE** (límite declarado) |
| 19 | Validadores `$jsonSchema` de las tres colecciones: 33 de 33 documentos correctos aceptados y 42 de 42 inconsistencias rechazadas (incluye geometría, `mixta`, `riesgo` y `nombre_busqueda`), en MongoDB (Atlas). | **CERRADA** |
| 20 | Rectángulo de coordenadas del validador (lon −102.5 a −99.0, lat 19.5 a 22.2): cubre todos los datos cargados (extremos reales: lon −102.02 a −99.72, lat 19.95 a 21.81). Se mantiene con ese margen: no hay documentos fuera y apretarlo no cambia ningún resultado (`esquema/decisiones_validacion.md`, D3). | **CERRADA** |
| 21 | Estrategia de indexación: tres índices, medición antes y después, resultados idénticos en las cinco consultas (`indices/`). | **CERRADA** (primera versión) |
| 22 | Pruebas adicionales de índices (`indices/pruebas_adicionales.md`): sin `POB1` el índice 1 examina 8–13 documentos más (9 contra 1 en Atarjea) y pesa 0.14 MB menos; se conserva `POB1`. En un municipio pequeño C examina 9 documentos en lugar de 58,549. La escritura no cambia de forma detectable con índices (109.9 s contra 107.8 s en manzanas) y crearlos después toma 1.2 s. | **CERRADA** |
| 23 | Índice `manz_centroide_2dsphere` sobre `manzanas.centroide`, para `$geoWithin`: examina 481 documentos para 390 devueltos, contra 58,549 sin índice (`geoespacial/interpretacion_s3.md`). | **CERRADA** |
| 24 | Se guardan solo puntos; no se guardan polígonos de manzanas ni de municipios. El mapa del dashboard usa puntos (centroides). | **CERRADA** |
| 25 | `cobertura_escolar` se calcula localmente (haversine, R = 6,378,100 m) y se verificó contra `$geoNear`: 205 manzanas, 615 comparaciones, 0 discrepancias. | **CERRADA** |
| 26 | Umbrales de cobertura: 1 km en preescolar y primaria, 3 km en secundaria (supuesto del proyecto, no norma) y bandas de 500 m, 1, 2 y 3 km. Reemplaza la parte de umbrales de la decisión 9. | **CERRADA** |
| 27 | Un solo índice 2dsphere en `escuelas` (con `nivel` como prefijo): `$near` y `$geoNear` sin `nivel` fallan en este índice y la pregunta 2 se consulta por nivel. | **CERRADA** |
| 28 | Campo derivado `escuelas.nombre_busqueda` (minúsculas, sin acentos, espacio entre letras y dígitos) y el índice de texto sobre él. El índice sobre `nombre` no encontraba nombres con mayúsculas acentuadas (`PRIMARÍA`, `TELESECUNDARÍA`) ni palabras pegadas a números: se perdía 1.7 % de las telesecundarias y 1.9 % de las primarias; con el campo derivado se recuperan (1,308 de 1,308 en `primaria`). | **CERRADA** |
| 29 | Seguridad: clasificación de datos, vistas `v_prioridades` (53,454 manzanas; centroide a 3 decimales, sin `variables`) y `v_escuelas`, y matriz de cuatro roles con privilegio mínimo (`seguridad/clasificacion_y_roles.md`). Credenciales en `.env` (permisos 600, no versionado, sin secretos en los archivos ni en el historial más allá de marcadores de ejemplo); Atlas rechaza una conexión sin TLS. Roles comprobados con usuarios reales de Atlas (`seguridad/verificacion_roles.md`): 10 de 10 operaciones coinciden con lo esperado en cada uno de los tres roles. | **CERRADA** |
| 30 | Componente temporal: no pertinente (sección 10). | **CERRADA** |
| 31 | Índice de riesgo oficial: v1. La variante v2 (vulnerabilidad con `EDU40_R`, `EDU49_R`, `VIV82_R`, `VIV83_R` y `VIV84_R`, sin `ECO25_R` ni `ECO7_R`) conserva el orden (Spearman 0.988) y mejora el Gini solo 0.007; cubre menos manzanas (88.9 % contra 90.8 %). El top 500 cambia (solape 80.6 %), así que la lista fina depende de esa elección (`analisis/comparacion_v1_v2.md`). | **CERRADA** |
| 32 | Exposición mínima en los análisis: 10 niños de 3 a 14 años por manzana en el análisis 2 (tasas menos ruidosas); 5 niños del nivel en los análisis 3 y 4. El índice y el análisis 1 no excluyen manzanas con exposición, porque la credibilidad suaviza las tasas pequeñas. | **CERRADA** |
| 33 | Distancia a la escuela: bandas en múltiplos del radio de cobertura del nivel (≤ 0.5, 0.5–1, 1–2 y más de 2 radios), no en metros fijos. En el modelo (análisis 4) la lejanía entra como indicador de más de 2 radios porque el análisis 3 mostró un umbral y no un gradiente. | **CERRADA** |
| 34 | Corrida integrada: `ejecutar_todo.py` ejecuta los pasos en orden, comprueba el estado de la base y compara cifras clave con la corrida anterior (`ejecucion/ejecucion_integrada.md`). Primera corrida completa: 29 pasos en 15.6 minutos, sin fallas, 8 cifras idénticas. | **CERRADA** |

## 6. Análisis estadístico y dashboard

### Reglas comunes a todos los análisis

- **Datos de entrada:** se leen de MongoDB con un usuario de solo lectura. Cada resultado cita su `n` y cuántas manzanas se excluyeron y por qué (sin dato, exposición menor al mínimo; umbrales en la decisión 32).
- **Dato suprimido:** nunca se trata como cero. Cada análisis que dependa de conteos se repite como sensibilidad con los suprimidos imputados con 1 y con 2, y se reporta si la conclusión cambia. Con la supresión medida en Guanajuato, el conteo publicado puede ser solo alrededor de una quinta parte del techo (`EDU10`), por lo que el análisis 1 se presenta como rango y no como cifra única.
- **Tasas con poca exposición:** una manzana con 3 niños de 3 a 5 años da tasas inestables. Las frecuencias se suavizan con un estimador de **credibilidad** (tipo Bühlmann: el peso de la manzana crece con su exposición y el resto se toma de la tasa municipal) (decisión 13: K estimado por momentos, K = 28.5 con supresión = 1).
- **Alcance de las conclusiones:** son asociaciones. La ubicación de las escuelas no es aleatoria (se construyen donde hay niños), así que no se afirma que la distancia cause inasistencia.

### Los cinco análisis: implementación y resultado

Todos usan el índice v1 y se calculan con k = 1 y k = 2. Resultados completos en `analisis/*.md`; son asociaciones, no efectos causales.

| # | Pregunta | Técnica (script) | Resultado principal | Responde |
|---|---|---|---|---|
| 1 | ¿Qué tan concentrado está el problema? | Curva de concentración y Gini del índice, de la frecuencia suavizada y de la tasa observada (techo), con IC por bootstrap (`03_concentracion.py`). | Gini del índice 0.254 (k = 1) y 0.211 (k = 2); frecuencia suavizada 0.369 y 0.334. El 10 % de la exposición con mayor índice reúne 15.9 % a 17.4 % de los casos. El 10 % de las manzanas con más casos concentra 36.9 % a 45.5 %. | 3, 4 |
| 2 | ¿El promedio municipal esconde diferencias dentro del municipio? | Kruskal-Wallis y ε² entre municipios, con manzanas de 10 o más niños (`04_entre_municipios.py`). | ε² de la tasa 0.032 y 0.018; del índice 0.096 y 0.082. El rango intercuartil dentro de un municipio (11.4 puntos) supera al de las medianas municipales (2.4). La desigualdad está sobre todo dentro de los municipios. | 3 |
| 3 | ¿Estar lejos de una escuela se asocia con más inasistencia? | Tasa por banda de distancia con IC de Wilson y bootstrap por manzana, Spearman, Kruskal-Wallis y terciles de vulnerabilidad (`05_distancia_escuela.py`). | Asociación lineal casi nula (\|ρ\| ≤ 0.05, ε² ≤ 0.003); efecto de umbral: a más de 2 radios la tasa de primaria es 5.9 % contra 4.4 % (k = 1) y persiste dentro de cada tercil de vulnerabilidad. En secundaria no es concluyente (149 manzanas). | 1 |
| 4 | ¿Qué factores se asocian con la inasistencia una vez considerados los demás? | EDA con Spearman y Benjamini-Hochberg (`06_eda_variables.py`) y GLM binomial por nivel con errores robustos por municipio (`07_glm_binomial.py`). | La escolaridad de los adultos (`EDU40_R`) es la más fuerte: OR por +1 DE de 0.73 (preescolar), 0.76 (primaria) y 0.56 (secundaria) con k = 1. Escuela a más de 2 radios: OR 1.26 (preescolar) y 1.67 (primaria). Reducción de devianza de 3 % a 15 %. | 4 |
| 5 | ¿Dónde actuar primero y qué perfiles de zona hay? | Índice de riesgo v1 y KMeans sobre sus cuatro componentes, con silhouette y estabilidad (`09_clusters_kmeans.py`). | K = 5 (silhouette 0.225, estructura débil; estable entre semillas, ARI 0.98; entre k = 1 y k = 2, ARI 0.57). El grupo 2 reúne 20 % de las manzanas, 31 % de los niños y 45 % de los casos. | 1, 4 |

Las preguntas 2 (oferta alrededor de un punto) y 5 (búsqueda por texto) son consultas de aplicación, no análisis estadísticos: se demuestran en `consultas/`, `geoespacial/` y `busqueda/`, no en el dashboard.

### Contexto por AGEB: marginación y rezago social (sensibilidad)

**Decisión.** Se incorporan la marginación urbana 2020 (CONAPO) y el rezago social 2020 (CONEVAL) por AGEB como contexto y validación externa, sin cambiar las cinco preguntas, los cinco análisis ni el índice v1. El modelo binomial oficial queda igual; el ampliado es una sensibilidad (`12_glm_sensibilidad_contexto.py`).

**Unión.** La clave de AGEB son los primeros 13 caracteres del `_id` de la manzana. La marginación cubre 96.7% de las manzanas y 99.4% de los niños (las AGEB faltantes son muy pequeñas); el rezago social cubre 100%.

**Circularidad.** `IM_2020`, `GM_2020` y `grs` contienen la inasistencia de 6 a 14 años y la falta de educación básica, es decir, la variable de resultado. Por eso no entran como predictoras; solo se probaron indicadores sin contenido educativo (10 sobrevivieron a la poda por VIF > 5; se descartaron sin sanitario, sin computadora y sin internet).

**Resultado.** La tasa por AGEB se correlaciona 0.79 (k = 1) y 0.83 (k = 2) con el porcentaje de 6 a 14 años que no asiste del CONAPO. En el modelo ampliado, la escolaridad de los adultos y la lejanía (primaria y preescolar) conservan sus conclusiones; el AIC baja entre 57 y 186 puntos y la devianza explicada sube entre 0.4 y 0.8 puntos. Solo «sin refrigerador» muestra un efecto positivo claro, en secundaria. Se mantiene el modelo oficial.

**Límite.** Son valores de la AGEB repetidos en todas sus manzanas: asociación ecológica, no efecto por hogar. Los archivos fuente no se versionan (`data/raw/`).

### Carpeta `dashboard/`

`generar_dashboard.py` crea `dashboard.html`, una sola página con las gráficas de los análisis 1 a 5, un mapa de las 500 manzanas de mayor índice y la tabla de las 15 primeras. Cada sección dice su hallazgo, la fuente, la incertidumbre por supresión y sus límites.

- **Origen de los datos:** los resultados de `analisis/` (calculados desde MongoDB) y, solo al generar la página, consultas a MongoDB para los nombres de municipio y las manzanas del mapa. El HTML no contiene credenciales ni se conecta a la base.
- **Herramientas:** Plotly (gráficas) y Folium (mapa); decisión 14.
- **Clúster sin Spark:** a diferencia de los casos, el proyecto lee las manzanas de Guanajuato desde MongoDB a un DataFrame de pandas y agrupa con scikit-learn. La silueta se calcula sobre una muestra de 10,000 manzanas, porque su costo crece con el cuadrado del número de manzanas.

## 7. Estructura de la carpeta `PROYECTO/`

```
PROYECTO/
  README.md                    resumen y cómo reproducir
  01_problema_y_modelo.md      este documento
  datos/                       muestra sintética y notas de origen
  esquema/                     validadores $jsonSchema
  indices/                     definiciones y comparación antes/después
  consultas/                   las consultas de cada pregunta, reproducibles
  analisis/                    índice de riesgo, prioritarias por municipio y análisis estadísticos
  dashboard/                   página con las cinco visualizaciones y su generador
  seguridad/                   clasificación, vistas, roles y revisión de credenciales
  geoespacial/                 componente geoespacial de la semana 3 (decisión, cobertura, consultas, interpretación)
  busqueda/                    búsqueda de texto de escuelas (índice, casos, comparación con regex)
  scripts/                     carga de datos
  ejecutar_todo.py             corrida integrada (pasos, comprobaciones y reproducibilidad)
  ejecucion/                   reporte de la corrida integrada (los logs no se versionan)
```

Los scripts de `scripts/` del repo se reutilizan, pero la carga y las consultas del proyecto viven dentro de `PROYECTO/`.

## 8. Estado frente a la guía de la semana 2

| Punto de la lista de verificación | Estado | Dónde está la evidencia |
|---|---|---|
| Problema, preguntas y modelo coherentes entre sí | Cumplido (v0.8) | este documento |
| Datos de prueba sin información personal real | Cumplido: datos agregados de INEGI; los campos de contacto del DENUE no se cargan y el validador los rechaza | `esquema/diccionario_campos.md`, `datos/sinteticos.py` |
| Consultas que representan patrones relevantes | Cumplido: tres patrones con su justificación | `consultas/patrones_de_consulta.md` |
| Medición reproducible antes y después de indexar | Cumplido | `consultas/ejecutar_consultas.py`, `indices/medicion_antes.json`, `indices/medicion_despues.json` |
| Orden de los campos de cada índice justificado | Cumplido | `indices/estrategia_de_indices.md` |
| Las consultas conservan los resultados esperados | Cumplido: hash idéntico en las cinco consultas | `indices/comparacion_antes_despues.md` |
| Interpretación con beneficios, costos y límites | Cumplido | `indices/interpretacion.md` |
| Validador con obligatorios y opcionales, tipos y estructuras | Cumplido | `esquema/validadores.py`, `esquema/diccionario_campos.md` |
| Válidos e inválidos, cada resultado explicado por una regla | Cumplido: 33 válidos y 42 inválidos | `esquema/resultados_validacion.md`, `esquema/decisiones_validacion.md` |
| Todas las personas del equipo pueden ejecutar y explicar el avance | Los pasos están en `README.md` | `PROYECTO/README.md` |

Entorno: las pruebas se hicieron en MongoDB de Atlas (M0, versión 8.0). La guía menciona MongoDB Community en
Academy Learner Lab; se decidió continuar en Atlas. Los planes y las reglas observados aquí no se atribuyen a
otro motor.

## 9. Estado frente a la guía de la semana 3

El componente geoespacial es pertinente (preguntas 1 y 2) y está integrado: cobertura por manzana verificada con `$geoNear`, índice 2dsphere en manzanas, consultas `$near`, `$geoNear` y `$geoWithin` con casos de control y comprobación de regiones. La decisión, la tabla de resultados, los límites y la lista de verificación están en `geoespacial/decision_geoespacial.md` e `geoespacial/interpretacion_s3.md`. La reconstrucción completa desde cero se ejecutó con `ejecutar_todo.py` (29 pasos, sin fallas; `ejecucion/ejecucion_integrada.md`).

## 10. Estado frente a la guía de las semanas 4 y 5

| Punto de la guía | Estado | Dónde está la evidencia |
|---|---|---|
| Análisis temporal: pertinencia | **No pertinente** (abajo) | este documento |
| Búsqueda: `$text` o expresiones regulares, coincidencias y exclusiones | Cumplido: `$text` sobre `nombre_busqueda`, 12 casos, comparación con la referencia local y con `$regex`, caso de control | `busqueda/busqueda_texto.md` |
| Clasificación de datos | Cumplido | `seguridad/clasificacion_y_roles.md` |
| Minimización, exclusión y generalización | Cumplido: campos de contacto no se cargan, vistas sin detalle, centroide a 3 decimales | `seguridad/vistas_creadas.md` |
| Matriz de roles y privilegio mínimo | Cumplido: diseñada y comprobada con tres usuarios de Atlas (10 de 10 en cada rol, con las denegaciones de acción registradas) | `seguridad/verificacion_roles.md` |
| Credenciales fuera del código y cifrado | Cumplido: `.env` ignorado y con permisos 600, sin secretos en archivos versionados, TLS obligatorio. Cifrado en reposo: lo aplica Atlas por defecto con AES-256 y no se puede desactivar (documentación citada en `seguridad/clasificacion_y_roles.md`). Acceso por red: la lista de IP incluye `0.0.0.0/0` (acceso abierto de desarrollo); se retira antes de la entrega. | `seguridad/revision_credenciales.md` |
| Ejecución integrada desde un estado conocido | Cumplido: `ejecutar_todo.py` reconstruye desde cero y comprueba conteos, índices y cifras; 8 cifras idénticas entre corridas | `ejecucion/ejecucion_integrada.md` |
| Reporte PDF de 4 a 6 páginas y exposición de 5 minutos | **Pendiente** | - |

### Componente temporal: por qué no se incorpora

El tiempo no cambia ninguna de las cinco preguntas. El SCINCE es un solo censo (2020) y el DENUE un solo corte (mayo de 2022); no hay series ni eventos con fecha. `fecha_alta` del DENUE (2010-07 a 2022-05) parece la fecha de registro en el directorio y no la de apertura (decisión 6), así que no sirve para contar aperturas ni calcular antigüedad de las escuelas. Las únicas fechas del modelo son de procedencia (`meta.carga`, `meta.corte`), guardadas como `Date`, y no se analizan. El componente especializado queda en lo geoespacial (semana 3), con la búsqueda de texto como apoyo. Mejora posible: con varios cortes del DENUE se podría analizar la apertura y cierre de escuelas por periodo.
