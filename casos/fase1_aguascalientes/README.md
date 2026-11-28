# Caso Fase 1: réplica del notebook para Aguascalientes

Réplica exacta del análisis del notebook `GeoBigData_INEGI_2022.ipynb` (SCINCE 2020 + DENUE 05/2022):
KMeans (k=5, semilla 1, 250 iteraciones) sobre `ECO1_R`, `EDU46_R`, `VIV82_R`, `VIV83_R`, `VIV84_R`,
y conteo de farmacias (SCIAN 464111 y 464112) a 1500 m de cada manzana. Estado congelado en la
etiqueta de git `fase1-aguascalientes`.

## Archivos
- `config.yaml`: configuración base del caso (hereda de `config/base.yaml`).
- `referencia_notebook.yaml`: valores del notebook contra los que se valida.
- Variantes (heredan de `config.yaml`): `config_bancos.yaml`, `config_farmacias_dexacta.yaml`,
  `config_sin_dato.yaml`, `config_sin_alguna.yaml`.

## Reproducir (desde la raíz del repo, con `.venv` activo)

    python scripts/04_analisis.py --sin-mongo
    python scripts/04_analisis.py --entrada mongo
    python scripts/04_analisis.py --config casos/fase1_aguascalientes/config_sin_dato.yaml
    python scripts/06_mapas.py

Los mapas quedan en `salidas/<id de la corrida>/*.html`.

## Resultados
- Clusters: 2,416 / 2,277 / 5,389 / 3,319 / 2,349 manzanas, idénticos al notebook; 14,645 manzanas con farmacia.
- La entrada desde Atlas reproduce lo mismo; solo una manzana difiere en 1 farmacia (borde del buffer).
- El cluster de menor media agrupa manzanas con datos suprimidos (códigos negativos de INEGI).

Detalle en `docs/VALIDACION_ENTRADA_MONGO.md`.
