# informe/

Informe final del proyecto (PDF, 5 páginas: portada y 4 de contenido, con 4 figuras y 3 tablas):
[`Informe_Inasistencia_Escolar_Guanajuato.pdf`](Informe_Inasistencia_Escolar_Guanajuato.pdf).

Cubre el problema y los datos, el modelo, el índice de prioridad, los cinco análisis estadísticos (concentración, municipios,
distancia a la escuela, modelo binomial y perfiles por KMeans), la seguridad, la reproducibilidad y las limitaciones.

## Contenido

| Archivo | Qué es |
|---|---|
| `Informe_Inasistencia_Escolar_Guanajuato.pdf` | El informe entregado. |
| `generar_figuras.py` | Genera las cuatro figuras a partir de los JSON de `../analisis/` (`concentracion`, `distancia_escuela`, `glm_binomial`, `clusters_kmeans`). Escribe en `figuras/` (no se versiona). |
| `generar_informe.py` | Maqueta el PDF con `reportlab` usando esas figuras. |

## Regenerar

Desde la raíz del repositorio, con el entorno `.venv` activo (`pip install matplotlib reportlab`):

```bash
python PROYECTO/informe/generar_figuras.py
python PROYECTO/informe/generar_informe.py
```

No necesita conexión a MongoDB: solo lee los archivos ya generados en `analisis/`.

## Qué se calcula y qué se escribió a mano

- **Figuras:** se calculan siempre desde los JSON, así que cambian si se repiten los análisis.
- **Texto, tablas y cifras del cuerpo:** están redactados en `generar_informe.py` a partir de esos mismos resultados (valor suprimido = 1 y = 2,
  semillas fijas). **No se actualizan solos.** Si se vuelven a correr los análisis con otros datos o semillas, hay que revisar las cifras del texto contra
  `../analisis/*.md` y `../ejecucion/ejecucion_integrada.md`.
- Las etiquetas de las variables del modelo binomial (EDU40, EDU43, ECO28, VIV82, VIV83) están escritas en `generar_figuras.py`; la fuente de verdad es el
  catálogo de variables (`../datos/catalogo_variables_gto.md`).

## Fuente tipográfica

El PDF entregado usa Carlito. Si no está instalada (`sudo apt install fonts-crosextra-carlito`), el script usa DejaVu Sans, que es más ancha: el contenido
se ve igual, pero la paginación puede cambiar un poco. Las figuras usan DejaVu Sans, por lo que se ven algo distintas de las del PDF entregado.
