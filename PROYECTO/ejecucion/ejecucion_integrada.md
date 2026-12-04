# Corrida integrada

2026-12-04T01:40:41 · **todos los pasos terminaron bien** · 29 pasos · 15.6 min · comando: `python PROYECTO/ejecutar_todo.py`.

## Entorno

| Componente | Versión |
|---|---|
| python | 3.10.12 |
| so | Linux-6.18.33.1-microsoft-standard-WSL2-x86_64-with-glibc2.35 |
| numpy | 1.26.4 |
| pandas | 2.3.3 |
| scipy | 1.15.3 |
| statsmodels | 0.15.0 |
| sklearn | 1.7.2 |
| plotly | 7.2.0 |
| folium | 0.20.0 |
| shapely | 2.1.2 |
| pymongo | 4.18.2 |
| mongodb | 8.0.39-patch-a3d00565977 |

## Pasos

| # | Paso | Estado | Segundos | Comprobaciones |
|---|---|---|---|---|
| 2 | Validadores: 33 válidos y 42 inválidos | OK | 5.5 | — |
| 3 | Carga a proyecto_gto (VACÍA las colecciones) | OK | 138.2 | ✓ manzanas = 58,549 (58,549); ✓ escuelas = 6,119 (6,119); ✓ municipios = 46 (46); ✓ escuelas con nombre_busqueda (6,119) |
| 4 | Quita índices de S2 (línea base) | OK | 1.8 | — |
| 5 | Quita índice 2dsphere (línea base) | OK | 1.8 | — |
| 6 | Quita el índice de prioritarias (línea base) | OK | 1.3 | — |
| 7 | Quita los índices de texto (línea base) | OK | 1.3 | — |
| 8 | Mide consultas antes de indexar | OK | 6.0 | — |
| 9 | Crea índices de S2 | OK | 3.3 | — |
| 10 | Mide consultas después de indexar | OK | 4.8 | — |
| 11 | Compara antes y después | OK | 0.0 | — |
| 12 | Estado previo de S3 | OK | 3.0 | — |
| 13 | Crea el índice 2dsphere | OK | 2.5 | ✓ índice manz_centroide_2dsphere |
| 14 | Calcula la cobertura escolar | OK | 207.4 | ✓ manzanas con cobertura_escolar (58,549 de 58,549) |
| 15 | Verifica la cobertura con $geoNear | OK | 146.0 | — |
| 16 | Consultas espaciales | OK | 10.3 | — |
| 17 | Índice de riesgo v1 (escribe `riesgo`) | OK | 184.9 | ✓ manzanas con riesgo v1 (58,549) |
| 18 | Consulta D: prioritarias por municipio | OK | 3.3 | ✓ índice manz_mun_riesgo_desc_id |
| 19 | Análisis 1: concentración (Gini) | OK | 29.0 | ✓ existe concentracion.json (15,541 bytes) |
| 20 | Análisis 2: entre y dentro de municipios | OK | 20.2 | ✓ existe entre_municipios.json (1,256 bytes) |
| 21 | Análisis 3: distancia a la escuela | OK | 22.6 | ✓ existe distancia_escuela.json (24,460 bytes) |
| 22 | EDA de predictoras | OK | 24.4 | ✓ existe eda_predictoras.json (817 bytes) |
| 23 | Análisis 4: GLM binomial | OK | 20.3 | ✓ existe glm_binomial.json (18,308 bytes) |
| 24 | Sensibilidad: índice v1 contra v2 | OK | 19.1 | ✓ existe comparacion_v1_v2.json (960 bytes) |
| 25 | Análisis 5: perfiles KMeans | OK | 38.4 | ✓ existe clusters_kmeans.json (4,302 bytes) |
| 26 | Búsqueda de texto | OK | 6.8 | ✓ índice esc_nombre_busq_texto |
| 27 | Revisión de credenciales | OK | 7.8 | — |
| 28 | Vistas de seguridad | OK | 2.8 | — |
| 29 | Verificación de roles en Atlas | OK | 6.3 | — |
| 30 | Genera el dashboard | OK | 12.0 | ✓ dashboard.html generado (0.68 MB) |

## Reproducibilidad de los análisis

Cifras clave leídas de los resultados **antes** y **después** de esta corrida (semillas fijas: deberían coincidir; si cambian, el cambio viene de los datos o del código, no del azar).

| Cifra | Antes | Ahora | Coincide |
|---|---|---|---|
| gini_indice_k1 | 0.25411 | 0.25411 | sí |
| gini_indice_k2 | 0.210531 | 0.210531 | sí |
| epsilon2_tasa_k1 | 0.0317492 | 0.0317492 | sí |
| spearman_primaria_k1 | -0.0151876 | -0.0151876 | sí |
| glm_N_primaria_k1 | 21330 | 21330 | sí |
| clusters_k_final | 5 | 5 | sí |
| clusters_grupo1_manzanas | 10477 | 10477 | sí |
| credibilidad_K_k1 | 28.5265 | 28.5265 | sí |

## Notas

- La salida completa de cada paso está en `ejecucion/logs/` (no se versiona).
- Las comprobaciones de conteo son duras (58,549 manzanas, 6,119 escuelas, 46 municipios, riesgo v1 en todas las manzanas); un paso que termina con código 0 pero no las cumple cuenta como falla.
- Si «Antes» está vacío (—) es la primera vez que existen esos resultados.
