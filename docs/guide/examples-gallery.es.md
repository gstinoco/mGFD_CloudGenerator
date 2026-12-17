# Galería de ejemplos

La ruta `/examples` incluye 12 cuerpos de agua geográficos con imagen fuente, contornos CSV, nubes generadas CSV y vistas previas PNG dentro de `static/examples/`.

<figure class="mgfd-figure mgfd-screenshot" markdown="block">
![Galería de ejemplos](../assets/screenshots/examples_gallery.png)
<figcaption>Galería de casos geográficos con descargas directas y botones de inspección.</figcaption>
</figure>

## Conjuntos incluidos

| Lago o mar | Regiones | Nodos de nube | Archivos en `static/examples/` |
|---|---:|---:|---|
| Lago Balkhash | 6 | 7,495 | `Balkhash.png`, `Balkhash_contours.csv`, `Balkhash_cloud.csv` |
| Mar Caspio | 1 | 18,116 | `Caspio.png`, `Caspio_contours.csv`, `Caspio_cloud.csv` |
| Lago de Catemaco | 3 | 27,136 | `Catemaco.png`, `Catemaco_contours.csv`, `Catemaco_cloud.csv` |
| Lago Hurón | 8 | 10,665 | `Huron.png`, `Huron_contours.csv`, `Huron_cloud.csv` |
| Lago Ladoga | 1 | 19,792 | `Ladoga.png`, `Ladoga_contours.csv`, `Ladoga_cloud.csv` |
| Lago Malaui | 2 | 10,707 | `Malawi.png`, `Malawi_contours.csv`, `Malawi_cloud.csv` |
| Lago de Pátzcuaro | 7 | 7,328 | `Patzcuaro.png`, `Patzcuaro_contours.csv`, `Patzcuaro_cloud.csv` |
| Lago Poopó | 2 | 8,765 | `Poopo.png`, `Poopo_contours.csv`, `Poopo_cloud.csv` |
| Santa María del Oro | 1 | 9,091 | `Santa_Maria_del_Oro.png`, `Santa_Maria_del_Oro_contours.csv`, `Santa_Maria_del_Oro_cloud.csv` |
| Lago Titicaca | 11 | 15,368 | `Titicaca.png`, `Titicaca_contours.csv`, `Titicaca_cloud.csv` |
| Laguna de Yuriria | 4 | 8,740 | `Yuriria.png`, `Yuriria_contours.csv`, `Yuriria_cloud.csv` |
| Lago de Zirahuén | 2 | 7,096 | `Zirahuen.png`, `Zirahuen_contours.csv`, `Zirahuen_cloud.csv` |

También se incluye un contorno mínimo (`example_1_contour.csv`) para pruebas rápidas en `CloudGenerator`.

## Inspección directa por URL

Cada tarjeta cuenta con un botón hacia `/viewer?example=<nombre>_cloud.csv`. Desde `CloudViewer`, al pulsar **Calculate Neighbors** se conserva el mismo parámetro `?example=` rumbo a `/neighbors?example=<nombre>_cloud.csv`, de modo que puedes inspeccionar vecindades de ejemplo sin subir archivos locales.
