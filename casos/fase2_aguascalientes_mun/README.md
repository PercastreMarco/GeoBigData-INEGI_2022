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

## Resultados (corrida `01001_k4_621-622_r1500_dexacta_xa_v44f1cb`)

| Cluster | Manzanas | Sin afiliación (% pob. total) | IMSS (% afiliados) | ISSSTE (% afiliados) | Mediana de servicios a 1500 m | Manzanas sin ninguno |
|---|---|---|---|---|---|---|
| 2 | 891 | 16.9 | 58.9 | 34.2 | 64 | 4.5 % |
| 1 | 3,110 | 18.5 | 73.0 | 10.9 | 69 | 3.3 % |
| 0 | 2,448 | 18.7 | 87.7 | 3.5 | 40 | 4.4 % |
| 3 | 756 | 22.0 | 46.8 | 4.1 | 34 | 7.4 % |
| -1 (fuera del KMeans) | 3,825 | sin dato | sin dato | sin dato | 49 | 6.0 % |

- **Cluster 3**: mayor población sin afiliación y menor peso del IMSS; menor oferta cercana y mayor
  proporción de manzanas sin ningún servicio. En el mapa se concentra en la periferia (noroeste,
  oriente y sureste).
- **Cluster 0**: cobertura casi toda del IMSS, con oferta cercana baja (mediana 40).
- **Cluster 2**: perfil ISSSTE alto, en parches pequeños. **Cluster 1**: perfil mixto, el más grande.
- Las manzanas fuera del KMeans reúnen 230 de las 538 manzanas sin ningún servicio (43 %).
- La oferta de servicios cae del centro a la periferia (mapa de servicios).

## Limitaciones
- Cuenta establecimientos del DENUE (SCIAN 621 y 622), no capacidad ni calidad, en línea recta.
- Variables sin estandarizar (como el notebook): el IMSS y el ISSSTE pesan más en el KMeans que la
  afiliación; las diferencias en "sin afiliación" entre clusters son modestas (16.9 a 22.0 %).
- k=4 sin criterio de ajuste (no se calculó silueta).
- El KMeans usa solo manzanas con las 3 variables completas (65 % del municipio), las más pobladas.
- Entrada desde Atlas: 99.91 % de concordancia con la de Parquet (el KMeans depende del orden de
  las filas); 5 manzanas difieren en +-1 servicio por la reproyección.
