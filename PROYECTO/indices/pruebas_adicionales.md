# Pruebas adicionales de índices (decisión 22)

Ejecutadas el 2026-11-30 01:05 · MongoDB 8.0.39-patch-a3d00565977.

Municipios usados: más pequeño: Atarjea (006, 21 manzanas); mediano: Apaseo el Alto (004, 688 manzanas); más grande: León (020, 16,826 manzanas).

**Control:** la línea base forzada con `hint` en León da 58,549 documentos (A) y 58,549 (C); medición inicial: 58,549 y 58,549. Coinciden.

## 1. Municipios de distinto tamaño

Línea base forzada (A: COLLSCAN con SORT; C: índice `_id`) frente al plan que elige el planificador con los índices.

| Municipio | Manzanas | Consulta | Base: claves / docs | Con índices: plan | claves / docs | Devueltos | Resultados |
|---|---|---|---|---|---|---|---|
| Atarjea (más pequeño) | 21 | A | 0 / 58,549 | IXSCAN (manz_mun_edu4R_desc_id_pob1) | 10 / 1 | 1 → 1 | idénticos |
| Atarjea (más pequeño) | 21 | C | 58,549 / 58,549 | IXSCAN (manz_mun_suprimidas_id) | 9 / 9 | 9 → 9 | idénticos |
| Apaseo el Alto (mediano) | 688 | A | 0 / 58,549 | IXSCAN (manz_mun_edu4R_desc_id_pob1) | 58 / 50 | 50 → 50 | idénticos |
| Apaseo el Alto (mediano) | 688 | C | 58,549 / 58,549 | IXSCAN (manz_mun_suprimidas_id) | 200 / 200 | 200 → 200 | idénticos |
| León (más grande) | 16,826 | A | 0 / 58,549 | IXSCAN (manz_mun_edu4R_desc_id_pob1) | 63 / 50 | 50 → 50 | idénticos |
| León (más grande) | 16,826 | C | 58,549 / 58,549 | IXSCAN (manz_mun_suprimidas_id) | 4,944 / 4,944 | 4,944 → 4,944 | idénticos |

## 2. Índice 1 con y sin `variables.POB1` al final

Misma consulta A; se fuerza cada índice con `hint`. La variante se crea y se borra al terminar.

| Municipio | Índice | Claves | Documentos | Devueltos | Resultados |
|---|---|---|---|---|---|
| Atarjea (más pequeño) | con POB1 | 10 | 1 | 1 | idénticos |
| Atarjea (más pequeño) | sin POB1 | 9 | 9 | 1 | idénticos |
| Apaseo el Alto (mediano) | con POB1 | 58 | 50 | 50 | idénticos |
| Apaseo el Alto (mediano) | sin POB1 | 58 | 58 | 50 | idénticos |
| León (más grande) | con POB1 | 63 | 50 | 50 | idénticos |
| León (más grande) | sin POB1 | 63 | 63 | 50 | idénticos |

Tamaño: con `POB1` 1.15 MB; sin `POB1` 1.01 MB.

## 3. Costo de escritura (3 repeticiones)

Inserción por lotes de 2,000 de los documentos reales en una colección temporal con el mismo validador. Incluye la latencia de red hacia Atlas, que no se separó.

| Colección | Documentos | Sin índices (s) | Con índices ya creados (s) | Crear índices después (s) | Sin + crear después (s) |
|---|---|---|---|---|---|
| manzanas | 58,549 | 109.9 (107.8–114.8) | 107.8 (105.9–114.8) | 1.2 (1.1–1.2) | 111.1 |
| escuelas | 6,119 | 12.7 (8.7–12.9) | 10.5 (9.5–10.6) | 0.2 (0.2–2.1) | 12.9 |

Cada celda: mediana (mínimo–máximo).
