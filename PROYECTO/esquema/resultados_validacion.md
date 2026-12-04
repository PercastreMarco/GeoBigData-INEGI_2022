# Resultados de la prueba de validación

Ejecutada el 2026-12-04 01:25 en la base `proyecto_gto` (colecciones `*_prueba`).

## Documentos correctos (deben aceptarse)

| Colección | Enviados | Aceptados | Resultado |
|---|---|---|---|
| manzanas | 20 | 20 | ok |
| escuelas | 10 | 10 | ok |
| municipios | 3 | 3 | ok |

## Inconsistencias (deben rechazarse)

| Colección | Caso | Resultado | Regla que lo rechazó | Esperado |
|---|---|---|---|---|
| manzanas | _id con 15 dígitos | rechazado | properties (_id) | ok |
| manzanas | _id con letra fuera de la posición del AGEB | rechazado | properties (_id) | ok |
| manzanas | _id con 'a' minúscula en el AGEB | rechazado | properties (_id) | ok |
| manzanas | _id de otra entidad (01) | rechazado | properties (_id) | ok |
| manzanas | municipio fuera de catálogo (099) | rechazado | properties (municipio) | ok |
| manzanas | sin centroide | rechazado | required | ok |
| manzanas | centroide fuera de Guanajuato (lon -110) | rechazado | properties (centroide) | ok |
| manzanas | coordenadas en orden [lat, lon] | rechazado | properties (centroide) | ok |
| manzanas | relativa mayor a 100 (EDU4_R = 140) | rechazado | properties (variables) | ok |
| manzanas | código de supresión en variables (ECO1_R = -6) | rechazado | properties (variables) | ok |
| manzanas | nombre de variable en minúsculas | rechazado | properties (variables) | ok |
| manzanas | promedio de escolaridad imposible (EDU49_R = 75) | rechazado | properties (variables) | ok |
| manzanas | valor de variable como texto | rechazado | properties (variables) | ok |
| manzanas | nivel de cobertura inexistente (posgrado) | rechazado | properties (cobertura_escolar) | ok |
| manzanas | distancia negativa | rechazado | properties (cobertura_escolar) | ok |
| manzanas | mixta con conteo negativo | rechazado | properties (cobertura_escolar) | ok |
| manzanas | mixta sin distancia | rechazado | properties (cobertura_escolar) | ok |
| manzanas | coordenadas como texto | rechazado | properties (centroide) | ok |
| manzanas | coordenadas con tres componentes | rechazado | properties (centroide) | ok |
| manzanas | coordenadas con un solo número | rechazado | properties (centroide) | ok |
| manzanas | longitud fuera de intervalo global (190) | rechazado | properties (centroide) | ok |
| manzanas | latitud fuera de intervalo global (95) | rechazado | properties (centroide) | ok |
| manzanas | componente de riesgo fuera de [0, 1] | rechazado | properties (riesgo) | ok |
| manzanas | componente de riesgo no declarado | rechazado | properties (riesgo) | ok |
| manzanas | índice mínimo del riesgo negativo | rechazado | properties (riesgo) | ok |
| manzanas | índice de riesgo fuera de [0, 1] | rechazado | properties (riesgo) | ok |
| manzanas | campo no declarado | rechazado | additionalProperties | ok |
| manzanas | variable suprimida con nombre inválido (elemento del arreglo) | rechazado | properties (variables_suprimidas) | ok |
| manzanas | variable suprimida repetida (elementos no únicos) | rechazado | properties (variables_suprimidas) | ok |
| manzanas | fecha de carga como texto | rechazado | properties (meta) | ok |
| manzanas | riesgo sin versión (campo obligatorio anidado) | rechazado | properties (riesgo) | ok |
| manzanas | escuela más cercana sin distancia | rechazado | properties (cobertura_escolar) | ok |
| escuelas | clase de otro sector (722511) | rechazado | properties (scian) | ok |
| escuelas | nombre de búsqueda con acento y mayúsculas | rechazado | properties (nombre_busqueda) | ok |
| escuelas | nombre de búsqueda con signos | rechazado | properties (nombre_busqueda) | ok |
| escuelas | nivel inexistente (kinder) | rechazado | properties (nivel) | ok |
| escuelas | sostenimiento inexistente (federal) | rechazado | properties (sostenimiento) | ok |
| escuelas | campo de contacto del DENUE (telefono) | rechazado | additionalProperties | ok |
| escuelas | ubicación que no es un punto | rechazado | properties (ubicacion) | ok |
| escuelas | estrato de personal fuera de catálogo | rechazado | properties (per_ocu) | ok |
| municipios | clave de municipio de 2 dígitos | rechazado | properties (_id) | ok |
| municipios | sin nombre | rechazado | required | ok |

**Resumen:** 33 de 33 documentos correctos aceptados; 42 de 42 inconsistencias rechazadas.

