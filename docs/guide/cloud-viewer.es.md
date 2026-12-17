# CloudViewer

`CloudViewer` inspecciona contornos (`x,y` o `x,y,region`) y nubes clasificadas (`x,y,region,classification`) con acercamiento, edición directa de nodos, métricas espaciales y exportación vectorial.

<figure class="mgfd-figure mgfd-screenshot" markdown="block">
![Espacio de trabajo de CloudViewer](../assets/screenshots/cloud_viewer.png)
<figcaption>CloudViewer mostrando los 7,328 puntos del Lago de Pátzcuaro con colores por región activos.</figcaption>
</figure>

## Cómo cargar datos

Puedes abrir un conjunto en CloudViewer desde tres entradas:

1. Arrastra un archivo CSV local en `/viewer` (hasta `16 MB`).
2. Pulsa **Inspect in CloudViewer** al terminar en `CloudGenerator` (`/viewer?csv=<archivo>`).
3. Elige **Ver** en cualquiera de los casos de la galería de ejemplos (`/viewer?example=<nombre>`).

## Controles de barra y lienzo

- **Desplazar (Pan)**: arrastra el lienzo para mover la vista y usa la rueda del ratón para acercar hacia el cursor.
- **Mover punto**: arrastra cualquier nodo existente para ajustar sus coordenadas `(x, y)`.
- **Agregar punto**: haz clic en espacio libre para insertar un nodo `interior` asignado a la región más cercana.
- **Borrar punto**: haz clic sobre un nodo para eliminarlo de la nube.
- **Deshacer / Rehacer**: revierte o repite hasta 20 pasos de edición (`Ctrl+Z` / `Ctrl+Y`).
- **Restablecer vista**: ajusta toda la nube dentro del lienzo con 40 px de margen.

## Modos visuales y métricas de densidad

El panel superior derecho actualiza en vivo **Total Points**, **Min Dist** y **Avg Dist**:

- Al cargar o recibir un archivo, el servidor calcula distancias exactas en $O(N \log N)$ mediante `scipy.spatial.cKDTree`.
- Durante ediciones en el navegador, una rejilla espacial hash recalcula `Min Dist` y `Avg Dist` al instante.

En la barra inferior dispones de dos interruptores:

- **Print Mode**: cambia el fondo del lienzo a blanco puro y refuerza el trazo de fronteras para figuras de artículos.
- **Colors**: colorea los nodos interiores con la paleta categórica compartida de 10 tonos (`Utils.REGION_COLORS`) conservando el contorno de frontera.

## Exportación y paso a vecinos

Descarga la nube editada con **Export CSV**, **Export SVG** o **Export PNG**. Si el archivo cargado contiene nubes clasificadas (`data_type === "cloud"`), el botón **Calculate Neighbors** conserva tanto salidas generadas (`?csv=`) como ejemplos (`?example=`) al abrir `NeighborsCalculator`.
