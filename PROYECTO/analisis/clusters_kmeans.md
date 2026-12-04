# Análisis 5: perfiles de manzanas con KMeans

Calculado el 2026-12-03 23:36 · 52,111 manzanas agrupadas (excluidas: 6,154 sin datos educativos publicados y 284 sin componente de vulnerabilidad) · semilla 2022.

## Método

KMeans sobre los cuatro componentes percentil del índice v1 (0 a 1, promedio de k = 1 y k = 2). Al ser todos percentiles tienen la misma escala; no se estandarizan. **Silhouette** (muestra de 10,000): cercanía a su grupo frente al más próximo, de −1 a 1; valores de 0.25 a 0.5 indican estructura débil a moderada, menores de 0.25 casi ninguna. **Davies–Bouldin**: menor es mejor. **ARI entre semillas**: 1 = misma partición con otra semilla. **ARI k=1 contra k=2**: cuánto cambia la partición según lo supuesto sobre los datos suprimidos.

## Elección de K

| K | Silhouette | Davies–Bouldin | Inercia | ARI mín. entre semillas | ARI k=1 vs k=2 |
|---|---|---|---|---|---|
| 2 | 0.230 | 1.67 | 12,477 | 0.98 | 0.71 |
| 3 | 0.217 | 1.53 | 10,372 | 0.47 | 0.70 |
| 4 | 0.218 | 1.36 | 8,913 | 0.36 | 0.63 |
| 5 ← | 0.225 | 1.32 | 7,725 | 0.98 | 0.57 |
| 6 | 0.220 | 1.31 | 7,047 | 0.55 | 0.41 |
| 7 | 0.226 | 1.24 | 6,394 | 0.49 | 0.40 |
| 8 | 0.227 | 1.22 | 5,862 | 0.96 | 0.44 |

K final = **5** (mayor silhouette entre 3 y 6).

## Perfiles (grupo 1 = mayor índice medio)

| Grupo | Manzanas | % niños | % casos | Tasa | Índice | Exposición | Frecuencia | Lejanía | Vulnerabilidad | Perfil |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 10,477 (20%) | 15.7% | 22.1% | 21.9% | 0.67 | 0.49 | 0.67 | 0.76 | 0.74 | frecuencia alta, lejania alta, vulnerabilidad alta |
| 2 | 10,183 (20%) | 31.1% | 45.1% | 22.6% | 0.63 | 0.75 | 0.79 | 0.30 | 0.70 | exposicion alta, frecuencia alta, vulnerabilidad alta, lejania baja |
| 3 | 10,707 (21%) | 31.9% | 16.8% | 8.2% | 0.47 | 0.75 | 0.20 | 0.37 | 0.57 | exposicion alta, frecuencia baja |
| 4 | 10,171 (20%) | 12.9% | 8.4% | 10.1% | 0.45 | 0.44 | 0.37 | 0.77 | 0.20 | lejania alta, vulnerabilidad baja |
| 5 | 10,573 (20%) | 8.4% | 7.6% | 14.2% | 0.34 | 0.34 | 0.47 | 0.24 | 0.30 | exposicion baja, lejania baja, vulnerabilidad baja |

Componentes: promedio del percentil en el grupo. «Alta» ≥ 0.65, «baja» ≤ 0.35.

## Cómo leerlo

- Los grupos son una **descripción**, no una clasificación con significado propio: si el silhouette es bajo, la partición corta un continuo y el número de grupos es una conveniencia de lectura.
- Un grupo es útil si tiene un perfil distinto y un peso relevante en niños o casos (columnas «% niños» y «% casos»); un grupo de pocas manzanas pero con casos desproporcionados es una pista de focalización.
- Si el ARI k=1 contra k=2 es bajo, los grupos dependen de cómo se trate la supresión y deben presentarse con cautela.
- Las manzanas excluidas no tienen grupo: no se infiere nada de ellas.
