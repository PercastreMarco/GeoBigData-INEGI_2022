# Dashboard

`generar_dashboard.py` crea `dashboard.html`, un solo archivo con las gráficas de los análisis 1 a 5 y un mapa de las manzanas de mayor índice.

```bash
python PROYECTO/dashboard/generar_dashboard.py [--top 500]
```

- Lee los JSON y CSV de `analisis/`. Solo al generar consulta MongoDB: nombres de municipio y las manzanas del mapa. El HTML no contiene credenciales.
- Se abre con doble clic; necesita internet para cargar Plotly, Leaflet y el mapa base de Esri.
- Las gráficas son de Plotly; el mapa es de Folium (Leaflet), que no depende de WebGL.
- Para verlo desde WSL: `cp PROYECTO/dashboard/dashboard.html /mnt/c/Users/<usuario>/Downloads/`.
