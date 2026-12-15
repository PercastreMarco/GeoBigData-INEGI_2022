# Análisis

Todos los scripts leen de MongoDB (`proyecto_gto`) y se ejecutan desde la raíz del repositorio. Los análisis 1 a 5 usan el índice v1 y calculan todo
con cada dato suprimido valiendo 1 y valiendo 2 (k = 1, k = 2). Las semillas son fijas.

| Script | Qué hace | Salidas |
|---|---|---|
| `01_indice_riesgo.py` | Índice de riesgo v1 por manzana (exposición, frecuencia suavizada por credibilidad, lejanía, vulnerabilidad); escribe `riesgo` | `riesgo_v1_reporte.md`, `riesgo_v1_parametros.json` |
| `02_prioritarias.py` | Consulta D: 50 manzanas prioritarias por municipio, con índice y medición | `prioritarias.md/.json` |
| `03_concentracion.py` | Análisis 1: curva de concentración y Gini, IC por bootstrap | `concentracion.md/.json` |
| `04_entre_municipios.py` | Análisis 2: Kruskal–Wallis y ε² entre municipios | `entre_municipios.md/.json/_tabla.csv` |
| `05_distancia_escuela.py` | Análisis 3: tasa por banda de distancia, IC de Wilson y bootstrap, Spearman, terciles de vulnerabilidad | `distancia_escuela.md/.json` |
| `06_eda_variables.py` | EDA de predictoras (Spearman, Benjamini–Hochberg, colinealidad, VIF) y propuesta para el GLM | `eda_variables.md`, `eda_predictoras.json`, `eda_*.html` |
| `07_glm_binomial.py` | Análisis 4: GLM binomial por nivel, errores robustos por municipio, calibración | `glm_binomial.md/.json`, `glm_forest.html` |
| `08_comparar_v2.py` | Sensibilidad: índice v1 contra una v2 sin `ECO25_R` ni `ECO7_R` (no modifica la base) | `comparacion_v1_v2.md/.json` |
| `09_clusters_kmeans.py` | Análisis 5: perfiles de manzana con KMeans y su estabilidad | `clusters_kmeans.md/.json/.html`, `clusters_v1.csv.gz` |
| `10_verificar_union_imu.py` | Contexto: une manzanas con marginación (CONAPO) y rezago social (CONEVAL) por clave de AGEB y mide la cobertura. Solo lee | `union_imu.md` |
| `11_eda_contexto_ageb.py` | Contexto: EDA por AGEB (≥30 niños), validación de la tasa contra el porcentaje de 6 a 14 años que no asiste del CONAPO, y circularidad | `eda_contexto_ageb.md/.json/.png/_tabla.csv` |
| `12_glm_sensibilidad_contexto.py` | Sensibilidad del análisis 4: GLM oficial contra ampliado con 10 indicadores no educativos de la AGEB (VIF ≤ 5) | `glm_sensibilidad_contexto.md/.json/.png` |

`comun.py` reúne las utilidades compartidas. Orden: el 06 debe correr antes que el 07. Los resultados son de **asociación**, no causales.

**Contexto por AGEB (scripts 10 a 12, opcionales).** Usan dos archivos que no se versionan y deben estar en `data/raw/`: `imu_2020.csv` (CONAPO, Índice de marginación urbana por AGEB 2020) y `grs_ageb_2020.csv` (CONEVAL, Grado de rezago social por AGEB urbana 2020), ambos de datos.gob.mx, descargados el 15 de diciembre de 2026. No cambian el índice ni los análisis 1 a 5: el 12 solo prueba si agregar contexto altera las conclusiones del modelo binomial. Los índices completos (`IM_2020`, `GM_2020`, `grs`) no se usan como predictoras porque incluyen la inasistencia de 6 a 14 años (circularidad).
