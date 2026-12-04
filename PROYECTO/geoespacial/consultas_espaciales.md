# Consultas espaciales (S3): G1 a G3

2026-12-04 01:33 · MongoDB 8.0.39-patch-a3d00565977 · base `proyecto_gto`. Distancias en metros sobre esfera de 6,378,100 m (la de MongoDB).

## Puntos de referencia

- **Punto cercano P:** centroide de la manzana `1102000011601001` (León); su primaria más cercana está a 500.0 m.
- **Escuela de referencia S:** `1134129` (ESCUELA PRIMARIA CARLOS A CARRILLO TURNO VESPERTINO; publico), en [-101.70830558, 21.13757676].
- **Punto lejano F:** centroide de la manzana `1103100650575016`, a 8,551.2 m de la primaria más cercana.

## G1. `$near` sobre `escuelas` (pregunta 2), radio 1,500 m, referencia P

Se construye por capas: primero solo la relación espacial, luego el filtro temático.

| Capa | Filtro | Plan (índice) | Claves / documentos examinados | Devueltos | Contraste con el cálculo local |
|---|---|---|---|---|---|
| 1. solo espacial | `{}` | **error del servidor: unable to find index for $geoNear query** | - | - | - |
| 2. + nivel | `{"nivel": "primaria"}` | GEO_NEAR_2DSPHERE › FETCH › IXSCAN (esc_nivel_ubic_2dsphere) | 50 / 33 | 21 | sí; orden no decreciente (2 pares con la misma distancia; mismo orden exacto que el local: no) |
| 3. + sostenimiento | `{"nivel": "primaria", "sostenimiento": "publico"}` | FETCH › GEO_NEAR_2DSPHERE › IXSCAN (esc_nivel_ubic_2dsphere) | 50 / 54 | 20 | sí; orden no decreciente (2 pares con la misma distancia; mismo orden exacto que el local: no) |

La capa 1 falla porque el índice `esc_nivel_ubic_2dsphere` tiene `nivel` como prefijo: `$near` y `$geoNear` necesitan que la consulta filtre por `nivel`. Es coherente con la pregunta 2 ("de cada nivel"): se consulta por nivel. No se crea un segundo índice solo sobre `ubicacion` (decisión 27).

**Casos de control G1:**

- Punto sobre la escuela S (100 m): devuelve `['1134129', '1134127']`; la primera es S: **sí**.
- Punto lejano F (1,500 m, primaria): **0** resultados (esperado 0).
- Exclusión temática: 65 escuelas de cualquier nivel cerca de P; 21 con nivel primaria (se excluyen 44 de otros niveles); 20 si además es pública (se excluyen 1 privadas).

## G2. `$geoNear` + `$group` por sostenimiento (pregunta 2), primarias a menos de 1,500 m de P

```
[{"$geoNear": {"near": {"type": "Point", "coordinates": [-101.71264516233698, 21.135629021343316]}, "distanceField": "dist_m", "maxDistance": 1500, "spherical": true, "query": {"nivel": "primaria"}}}, {"$group": {"_id": "$sostenimiento", "n": {"$sum": 1}, "dist_media_m": {"$avg": "$dist_m"}, "dist_min_m": {"$min": "$dist_m"}}}, {"$sort": {"_id": 1}}]
```

| Sostenimiento | Escuelas | Distancia media (m) | Distancia mínima (m) |
|---|---|---|---|
| privado | 1 | 1,103 | 1,103 |
| publico | 20 | 1,012 | 500 |

Control: el total (21) coincide con G1 capa 2 (21); la distancia media global (1,016.7 m) coincide con el cálculo local (1,016.7 m). Plan: GEO_NEAR_2DSPHERE › FETCH › IXSCAN (esc_nivel_ubic_2dsphere) | 50 / 33 | 21.

Interpretación: son **conteos y distancias en línea recta** de establecimientos del DENUE, no capacidad ni tiempo de viaje; dos establecimientos en el mismo domicilio (turnos) cuentan por separado.

## G3. `$geoWithin` sobre `manzanas.centroide` (preguntas 1, 2 y 5), círculo de 1,000 m alrededor de S

Capa 1 (solo selección espacial), sin y con el índice `manz_centroide_2dsphere`:

| Variante | Plan (índice) | Claves / documentos examinados | Devueltos |
|---|---|---|---|
| Con índice | FETCH › IXSCAN (manz_centroide_2dsphere) | 510 / 481 | 390 |
| Sin índice (`hint $natural`) | COLLSCAN (sin índice) | 0 / 58,549 | 390 |

Selección: **390** manzanas. Cálculo local independiente (haversine sobre los 58,549 centroides): **390**; incluidas por el servidor y no por el cálculo local: 0; al revés: 0.

Capa 2 (análisis sobre la selección): población de 6 a 11 años que no asiste (`EDU10` sobre `EDU7 + EDU10`).

| Concepto | Valor |
|---|---|
| Manzanas en el círculo | 390 |
| Población total (`POB1`) | 43,888 |
| Manzanas con `EDU7` y `EDU10` publicados | 226 |
| Manzanas con `EDU10` suprimido (y `EDU7` publicado) | 131 |
| Manzanas con `EDU7` suprimido (no entran) | 33 |
| Niños de 6 a 11 en manzanas completas | 2,321 |
| De ellos, no asisten (publicados) | 72 |
| **Tasa agrupada de inasistencia, solo datos publicados** | **3.10%** |
| Tasa si cada `EDU10` suprimido valiera 1 | 5.06% |
| Tasa si cada `EDU10` suprimido valiera 2 | 8.06% |

Interpretación: es una **tasa** (hay denominador: la población del grupo de edad) pero solo sobre las manzanas con ambos datos publicados; el dato suprimido no es cero, por eso se reporta el rango con 1 y 2. Describe la zona, no demuestra que la distancia a S cause la inasistencia ni refleja tiempo de viaje.

- Borde: manzana `110200001036A019` a 599.771 m de S (haversine local). `$geoWithin` con radio cada vez menor:
  - radio 599.771 m (+0.000 m): **incluida**
  - radio 599.770 m (-0.001 m): **incluida**
  - radio 599.761 m (-0.010 m): **excluida**
  - radio 599.671 m (-0.100 m): **excluida**
  - radio 598.771 m (-1.000 m): **excluida**
  Lo observado describe a este motor, esta manzana y esta precisión de coma flotante; no se generaliza.

### G3 con región poligonal

Cuadrado de 2 km de lado centrado en S: **471** manzanas; comprobación local con shapely (aristas planas): 471; diferencias 0 (las aristas del servidor son geodésicas y las de shapely planas, así que una manzana junto al borde puede diferir). Plan: FETCH › IXSCAN (manz_centroide_2dsphere) | 604 / 580 | 471.

- Vértice: con S como vértice suroeste del cuadrado, `$geoWithin` sobre `escuelas` la **incluye** (observado en este caso; no se generaliza).

### Regiones inválidas

| Caso | Constructor local (`region.py`) | Respuesta del servidor al enviarla igualmente |
|---|---|---|
| type que no corresponde | rechazado: type debe ser 'Polygon', no 'LineString' | error: $within not supported with provided geometry: { $geoWithin: { $geometry: { type: "LineStri |
| anidamiento incorrecto (un nivel de más) | rechazado: anidamiento incorrecto: se espera una lista de posiciones [lon, lat] (un anillo) | error: Point must only contain numeric elements, instead got type array |
| coordenadas como texto | rechazado: coordenada no numérica: ['-101.7', '21.1'] | error: Point must only contain numeric elements, instead got type string |
| longitud fuera de intervalo (190) | rechazado: longitud fuera de [-180, 180]: 190 | error: Longitude/latitude is out of bounds, lng: 190 lat: 21.1 |
| latitud fuera de intervalo (95) | rechazado: latitud fuera de [-90, 90]: 95 | error: Longitude/latitude is out of bounds, lng: -101.7 lat: 95 |
| polígono sin cierre | rechazado: el anillo no está cerrado: la primera posición no coincide con la última | error: Loop is not closed, first vertex does not equal last vertex: [ [ -101.7179368000747, 21.12 |

El constructor local evita enviar regiones mal formadas; la respuesta del servidor se registra solo como contraste: el índice no corrige una geometría de entrada incorrecta.
