# Volumen de Guanajuato (11_GTO)

Generado por `PROYECTO/scripts/00_medir_volumen.py`. Parquet SCINCE: 57 MB; Parquet DENUE: 28 MB (en disco, comprimido).

## SCINCE 2020 (manzanas)

- Manzanas: **65,945**; columnas: 620
- Columnas que no son variables (identificadores, geometría, nombres): `CVEGEO, OID, geometry`
- Población total (suma de `POB1`): **4,454,382**; manzanas con `POB1` > 0: **58,549**

Cobertura de las variables del proyecto, solo en manzanas con `POB1` > 0 (con dato = valor ≥ 0; suprimido = valor negativo; nulo = sin valor):

| Variable | con dato | suprimido | nulo | códigos negativos (valor: manzanas) | suma publicada |
|---|---|---|---|---|---|
| `POB1` | 100.0% | 0.0% | 0.0% | - | 4,454,382 |
| `EDU1` | 56.0% | 44.0% | 0.0% | -7: 11, -6: 25,750 | 114,369 |
| `EDU4` | 55.4% | 44.6% | 0.0% | -7: 11, -6: 26,131 | 59,890 |
| `EDU7` | 74.9% | 25.1% | 0.0% | -7: 11, -6: 14,670 | 414,269 |
| `EDU10` | 72.3% | 27.7% | 0.0% | -7: 11, -6: 16,211 | 8,261 |
| `EDU13` | 61.8% | 38.2% | 0.0% | -7: 11, -6: 22,361 | 178,154 |
| `EDU16` | 69.4% | 30.6% | 0.0% | -7: 11, -6: 17,922 | 8,373 |
| `EDU1_R` | 56.0% | 44.0% | 0.0% | -7: 11, -6: 25,750 |  |
| `EDU4_R` | 55.4% | 44.6% | 0.0% | -7: 11, -6: 26,131 |  |
| `EDU7_R` | 74.9% | 25.1% | 0.0% | -7: 11, -6: 14,670 |  |
| `EDU10_R` | 72.3% | 27.7% | 0.0% | -7: 11, -6: 16,211 |  |
| `EDU13_R` | 61.8% | 38.2% | 0.0% | -7: 11, -6: 22,361 |  |
| `EDU16_R` | 69.4% | 30.6% | 0.0% | -7: 11, -6: 17,922 |  |
| `EDU40_R` | 86.6% | 13.4% | 0.0% | -7: 11, -6: 7,837 |  |
| `EDU49_R` | 91.3% | 8.7% | 0.0% | -7: 11, -6: 5,060 |  |
| `ECO1_R` | 91.0% | 9.0% | 0.0% | -7: 11, -6: 5,230 |  |
| `ECO7_R` | 64.3% | 35.7% | 0.0% | -7: 11, -6: 20,911 |  |
| `ECO25_R` | 64.3% | 35.7% | 0.0% | -7: 11, -6: 20,884 |  |
| `ECO28_R` | 88.1% | 11.9% | 0.0% | -7: 11, -6: 6,936 |  |
| `VIV82_R` | 79.1% | 20.9% | 0.0% | -7: 11, -6: 12,216 |  |

## DENUE mayo 2022

- Establecimientos: **272,543**; columnas: 43
- Columnas: `id, clee, nom_estab, raz_social, codigo_act, nombre_act, per_ocu, tipo_vial, nom_vial, tipo_v_e_1, nom_v_e_1, tipo_v_e_2, nom_v_e_2, tipo_v_e_3, nom_v_e_3, numero_ext, letra_ext, edificio, edificio_e, numero_int, letra_int, tipo_asent, nomb_asent, tipoCenCom, nom_CenCom, num_local, cod_postal, cve_ent, entidad, cve_mun, municipio, cve_loc, localidad, ageb, manzana, telefono, correoelec, www, tipoUniEco, latitud, longitud, fecha_alta, geometry`
- Columna de clase SCIAN detectada: `codigo_act`; de estrato de personal: `per_ocu`; columnas de fecha: `fecha_alta`
- Establecimientos del sector 61 (servicios educativos): **6,122**

Clases SCIAN del sector 61 (las 40 con más establecimientos):

| Clase | Nombre | Establecimientos |
|---|---|---|
| 611122 | Escuelas de educación primaria del sector público | 1,429 |
| 611112 | Escuelas de educación preescolar del sector público | 1,065 |
| 611111 | Escuelas de educación preescolar del sector privado | 414 |
| 611132 | Escuelas de educación secundaria general del sector público | 410 |
| 611621 | Escuelas de deporte del sector privado | 368 |
| 611171 | Escuelas del sector privado que combinan diversos niveles de educación | 344 |
| 611311 | Escuelas de educación superior del sector privado | 268 |
| 611162 | Escuelas de educación media superior del sector público | 266 |
| 611611 | Escuelas de arte del sector privado | 206 |
| 611161 | Escuelas de educación media superior del sector privado | 170 |
| 611511 | Escuelas del sector privado dedicadas a la enseñanza de oficios | 161 |
| 611631 | Escuelas de idiomas del sector privado | 152 |
| 611182 | Escuelas del sector público de educación para necesidades especiales | 134 |
| 611312 | Escuelas de educación superior del sector público | 134 |
| 611691 | Servicios de profesores particulares | 103 |
| 611121 | Escuelas de educación primaria del sector privado | 102 |
| 611172 | Escuelas del sector público que combinan diversos niveles de educación | 83 |
| 611142 | Escuelas de educación secundaria técnica del sector público | 63 |
| 611698 | Otros servicios educativos proporcionados por el sector privado | 49 |
| 611512 | Escuelas del sector público dedicadas a la enseñanza de oficios | 43 |
| 611131 | Escuelas de educación secundaria general del sector privado | 32 |
| 611421 | Escuelas de computación del sector privado | 21 |
| 611699 | Otros servicios educativos proporcionados por el sector público | 20 |
| 611211 | Escuelas de educación técnica superior del sector privado | 16 |
| 611181 | Escuelas del sector privado de educación para necesidades especiales | 15 |
| 611151 | Escuelas de educación media técnica terminal del sector privado | 15 |
| 611411 | Escuelas comerciales y secretariales del sector privado | 8 |
| 611431 | Escuelas para la capacitación de ejecutivos del sector privado | 6 |
| 611622 | Escuelas de deporte del sector público | 6 |
| 611212 | Escuelas de educación técnica superior del sector público | 5 |
| 611612 | Escuelas de arte del sector público | 4 |
| 611710 | Servicios de apoyo a la educación | 3 |
| 611632 | Escuelas de idiomas del sector público | 3 |
| 611152 | Escuelas de educación media técnica terminal del sector público | 2 |
| 611141 | Escuelas de educación secundaria técnica del sector privado | 1 |
| 611422 | Escuelas de computación del sector público | 1 |

Estratos de personal ocupado en el sector 61:

- 11 a 30 personas: 2,035
- 0 a 5 personas: 1,901
- 6 a 10 personas: 1,494
- 31 a 50 personas: 305
- 51 a 100 personas: 292
- 101 a 250 personas: 71
- 251 y más personas: 24

`fecha_alta`: mínimo `2010-07`, máximo `2022-05`, nulos 0 (sobre todo el DENUE).

## Estimación para el M0 (512 MB compartidos por todas las bases del clúster)

Supuestos (a validar con una carga de prueba): 1200 bytes por documento de manzana y 450 por escuela, sin contar índices.

- `manzanas`: 65,945 × 1200 B ≈ **79 MB**
- `escuelas`: 6,122 × 450 B ≈ **3 MB**
- Total sin índices ≈ **82 MB** de 512 MB (16% del cupo, antes de sumar las bases de los casos y los índices).
