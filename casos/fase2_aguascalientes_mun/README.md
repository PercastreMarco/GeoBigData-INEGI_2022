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

# Corrida principal (estandarizada), elección de k y gráfico de radar
python scripts/08_elegir_k.py --config casos/fase2_aguascalientes_mun/config_estandarizado.yaml
python scripts/04_analisis.py --config casos/fase2_aguascalientes_mun/config_estandarizado.yaml
python scripts/06_mapas.py --config casos/fase2_aguascalientes_mun/config_estandarizado.yaml
python scripts/09_grafico_radar.py --config casos/fase2_aguascalientes_mun/config_estandarizado.yaml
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

## Interpretación

### Perfil de los clusters

![Comparación de clusters: perfil de derechohabiencia de la corrida estandarizada](radar_config_estandarizado.png)

*Cada eje es una variable y cada línea un cluster; los colores son los del mapa de clusters. Los ejes no
tienen el mismo denominador: sin afiliación es porcentaje de la población total; IMSS e ISSSTE son porcentaje
de la población afiliada. Gráfico generado con `scripts/09_grafico_radar.py`.*

### Lectura técnica

- **Qué se hizo.** KMeans (k=4, semilla 1) sobre tres indicadores relativos del SCINCE 2020 (`SALUD2_R`,
  `SALUD3_R`, `SALUD4_R`), estandarizados con z-score, para las 7,205 manzanas del municipio 001 con las tres
  variables completas. A cada manzana (las 11,030, también las excluidas) se le contó el número de unidades
  económicas del DENUE de los SCIAN 621 y 622 a 1,500 m, por distancia exacta.
- **Denominadores distintos.** `SALUD2_R` es porcentaje de la población total; `SALUD3_R` y `SALUD4_R` son
  porcentaje de la población afiliada (`SALUD1`). No son sumables entre sí, y el gráfico de radar compara
  magnitudes en escalas que no son homogéneas.
- **Calidad de la partición.** La silueta con k=4 es 0.456 (menor a 0.5: estructura moderada, con
  solapamiento entre grupos). El índice de Rand ajustado contra la corrida sin estandarizar es 0.257, de modo
  que la partición es sensible a la escala de las variables. Son estables el cluster ISSSTE (98 % de coincidencia)
  y el de menor peso del IMSS (87 %); no lo es el reparto de la masa de manzanas con IMSS dominante o mixto.
- **Acceso.** El conteo de unidades de salud cae de forma continua del centro a la periferia (de cientos de
  unidades a 1,500 m en el centro hasta valores cercanos a cero en las orillas). Las medianas por cluster
  (38 a 80) son cercanas entre sí frente a ese rango. No se hicieron pruebas de significancia: las diferencias
  entre clusters son descriptivas.
- **Relación entre afiliación y oferta.** No hay base para afirmar que las zonas con más población sin
  afiliación tengan menos oferta cercana: el cluster con 31.4 % sin afiliación tiene la mediana más alta
  (80) y la menor proporción de manzanas sin ninguna unidad (3.5 %).
- **Alcance.** Es un análisis descriptivo y transversal (Censo 2020 y DENUE 05/2022), sin inferencia causal. El
  indicador cuenta establecimientos, no capacidad, calidad ni disponibilidad real, y mide línea recta, no el
  recorrido por calles. Se excluyó el 34.7 % de las manzanas (3,825) por valores suprimidos; son las menos
  pobladas y reúnen 230 de las 538 manzanas sin ninguna unidad, así que la cobertura en zonas poco pobladas
  queda subrepresentada.

### En palabras sencillas

Se agruparon las manzanas del municipio según cómo está atendida su gente en salud y se midió cuántos
consultorios y hospitales hay a menos de 1.5 km de cada una. Salen cuatro tipos de zonas:

1. **Zonas del IMSS (cluster 0, el grupo más grande, 3,456 manzanas).** Casi todos los afiliados están en el IMSS y
   hay pocas personas sin servicio de salud (14 de cada 100). Tienen pocos consultorios y hospitales cerca.
2. **Zonas del ISSSTE (cluster 2).** Cerca de 3 de cada 10 afiliados son trabajadores del Estado (ISSSTE).
3. **Zonas con otras instituciones (cluster 3), sobre todo en las orillas de la ciudad.** Aquí el IMSS pesa menos
   (la mitad de los afiliados) y es donde menos consultorios y hospitales hay cerca: 6 de cada 100 manzanas
   no tienen ninguno.
4. **Zonas con más gente sin servicio de salud (cluster 1).** Unas 31 de cada 100 personas no están afiliadas a
   ninguna institución, pero estas zonas tienen más consultorios y hospitales cerca que las demás.

Lo más claro del estudio es el patrón del mapa: los consultorios y hospitales se concentran en el centro y
disminuyen hacia las orillas, sea cual sea el tipo de zona.

Lo que **no** se puede concluir:
- Que las zonas con más personas sin afiliación estén peor atendidas: en estos datos están mejor servidas en
  cuanto a cercanía.
- Que tener un consultorio cerca signifique poder usarlo: faltan datos de costo, capacidad y afiliación efectiva.
  "Sin afiliación" significa no tener derecho a servicios médicos por ninguna institución, no que no se
  atiendan en consultorios privados.
- Que los resultados valgan para toda la ciudad: una de cada tres manzanas quedó fuera del análisis porque el
  INEGI reserva los datos de manzanas con muy poca población.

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
