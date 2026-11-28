# Caso Fase 2: municipio de Aguascalientes, salud y acceso a servicios

Análisis propio (no es réplica de ningún notebook): KMeans (k=4) sobre el perfil de derechohabiencia
de las manzanas del municipio 001 (`SALUD2_R` sin afiliación, `SALUD3_R` IMSS, `SALUD4_R` ISSSTE) y
conteo de servicios de salud del DENUE (SCIAN 621 y 622) a 1500 m en línea recta.

## Decisiones de diseño
- **Municipio:** las manzanas se filtran por los dígitos 3 a 5 del CVEGEO (`001`). El DENUE no se
  filtra: los negocios de municipios vecinos dentro del radio cuentan.
- **Variables:** descripciones oficiales en `config/descripciones_variables.yaml` (diccionario SCINCE 2020). `SALUD2_R` es el % de la población total sin afiliación; `SALUD3_R` y `SALUD4_R` son el % **de la población afiliada**, no de la total (denominadores verificados contra los datos).
  Se descartaron `SALUD1_R` (casi `100 - SALUD2_R`) y las instituciones con media menor a 0.5 %.
- **Valores suprimidos:** en el municipio, 1,566 de 11,030 manzanas tienen suprimidas las 5 variables
  de salud evaluadas, con mediana de población total 0 (prácticamente deshabitadas); las suprimidas
  de forma parcial tienen menos población que las completas (mediana 88 con las variables completas,
  74 con una suprimida, 46 con dos). Por eso `tratamiento_suprimidos: excluir_alguna`: el KMeans
  corre solo con manzanas con las tres variables; las demás quedan con cluster -1 y se cuentan sus
  servicios de salud. **Sesgo conocido:** se analizan las manzanas más pobladas.
  El significado exacto de los códigos negativos (-6, -8, -9) no está confirmado con la fuente oficial.
- **Distancia:** exacta (shapely), no el buffer poligonal inscrito del notebook.

## Reproducir (desde la raíz, con `.venv` activo)
```bash
python scripts/03_cargar_mongodb.py --config casos/fase2_aguascalientes_mun/config.yaml --completo --solo manzanas
python scripts/04_analisis.py --config casos/fase2_aguascalientes_mun/config.yaml
python scripts/04_analisis.py --config casos/fase2_aguascalientes_mun/config.yaml --entrada mongo
python scripts/06_mapas.py --config casos/fase2_aguascalientes_mun/config.yaml
```

## Elección de k y estandarización

Con las variables estandarizadas (`config_estandarizado.yaml`: z-score antes del KMeans) se evaluó k de 2 a 8
con `scripts/08_elegir_k.py`:

| k | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|
| Silueta | 0.477 | 0.430 | 0.456 | 0.354 | 0.375 | 0.378 | 0.380 |
| Cluster menor (% de manzanas) | 30.5 | 23.0 | 12.1 | 8.8 | 6.9 | 6.3 | 5.1 |

Se eligió k=4: es un máximo local de la silueta (la mayor caída es de k=4 a k=5), no tiene clusters diminutos
y es comparable con la corrida sin estandarizar. Todas las siluetas son menores a 0.5: la estructura es
moderada, con solapamiento entre grupos.

## Resultados

Corrida principal, estandarizada (`01001_k4_621-622_r1500_dexacta_xa_std_v44f1cb`): 7,205 manzanas en el
KMeans y 3,825 fuera por datos suprimidos. Medias en unidades originales.

| Cluster | Manzanas | Sin afiliación (% pob. total) | IMSS (% afiliados) | ISSSTE (% afiliados) | Mediana de servicios a 1500 m | Manzanas sin ninguno |
|---|---|---|---|---|---|---|
| 0 | 3,456 | 14.3 | 81.6 | 6.2 | 43 | 4.1 % |
| 2 | 1,400 | 16.0 | 63.3 | 29.4 | 67 | 4.5 % |
| 3 | 870 | 19.2 | 49.8 | 4.2 | 38 | 6.0 % |
| 1 | 1,479 | 31.4 | 78.0 | 6.7 | 80 | 3.5 % |
| -1 (fuera del KMeans) | 3,825 | sin dato | sin dato | sin dato | 49 | 6.0 % |

- **Cluster 0**: IMSS dominante y poca población sin afiliación; oferta cercana baja (mediana 43).
- **Cluster 2**: perfil ISSSTE alto (29.4 % de los afiliados).
- **Cluster 3**: menor peso del IMSS (49.8 %), es decir, más peso de otras instituciones; menor oferta cercana
  (mediana 38) y mayor proporción de manzanas sin ningún servicio (6.0 %). En el mapa domina la periferia
  (oriente, sureste y noroeste).
- **Cluster 1**: mayor población sin afiliación (31.4 %) y, a la vez, la mejor oferta cercana (mediana 80).
- Las manzanas fuera del KMeans reúnen 230 de las 538 manzanas sin ningún servicio (43 %).
- La oferta de servicios cae del centro a la periferia (mapa de servicios).

## Sensibilidad: sin estandarizar

Corrida `01001_k4_621-622_r1500_dexacta_xa_v44f1cb` (clusters de 2,448 / 3,110 / 891 / 756 manzanas).
La concordancia con la estandarizada es baja (índice de Rand ajustado 0.257):

- **Estable:** el grupo ISSSTE (872 de 891 manzanas caen en el mismo cluster) y el grupo con menor peso del
  IMSS (654 de 756).
- **Sensible:** cómo se reparte la masa de manzanas con IMSS dominante o mixto. El cluster de 3,110 manzanas
  se divide en cuatro al estandarizar, porque la población sin afiliación pasa a pesar más.
- Por eso no hay base para afirmar que las zonas con más población sin afiliación tengan menos servicios
  cerca: con una especificación el cluster con más población sin afiliación (22 %) tiene oferta baja y con
  la otra (31.4 %) tiene la mejor.

## Limitaciones
- Cuenta establecimientos del DENUE (SCIAN 621 y 622), no capacidad ni calidad, en línea recta.
- Estructura de clusters moderada (siluetas menores a 0.5) y dependiente de la especificación (ver arriba).
- El KMeans usa solo manzanas con las 3 variables completas (65 % del municipio), las más pobladas.
- Entrada desde Atlas: 99.91 % de concordancia con la de Parquet (el KMeans depende del orden de
  las filas); 5 manzanas difieren en +-1 servicio por la reproyección.
