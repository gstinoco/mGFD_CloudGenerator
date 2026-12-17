# ContourCreator

`ContourCreator` convierte imágenes raster en polígonos 2D ordenados que se exportan como archivos CSV, GeoJSON, SVG o DXF.

<figure class="mgfd-figure mgfd-screenshot" markdown="block">
![Espacio de trabajo de ContourCreator](../assets/screenshots/contour_creator.png)
<figcaption>ContourCreator sobre la imagen del Lago de Pátzcuaro con tolerancia de color en 30.</figcaption>
</figure>

## Formatos de entrada compatibles

- Imágenes admitidas: `PNG`, `JPG`, `JPEG`, `GIF`, `BMP` y `WebP`
- Tamaño máximo permitido: `16 MB`

## Herramientas de segmentación

### Flood Fill con un clic

Haz clic dentro de una zona uniforme del lienzo para ejecutar `cv2.floodFill` en el servidor (`/detect_region`). El deslizador de **Tolerance** (`0` a `100`, inicial `30`) controla qué tan amplio es el rango de color agrupado.

### Refinamiento con semillas positivas y negativas

Cambia a **Refine Selection** para colocar semillas positivas (agregar zonas faltantes) y semillas negativas (bloquear fugas a través de bordes delgados). El servidor reutiliza en caché la imagen base filtrada entre trazos (`/interactive_segmentation`) para responder sin retrasos.

### Segmentación con GrabCut

Cuando los bordes presentan gradientes suaves o ruido de textura, ejecuta GrabCut (`/grabcut_segmentation`) a partir de tu caja o trazos de primer plano y fondo.

### Edición manual con pincel

Pinta o borra píxeles de la máscara directamente con el pincel circular (`/refine_with_brush`). El diámetro y las coordenadas se escalan desde el lienzo visual hasta la resolución original de la imagen, incluyendo clics aislados de un punto.

## Regiones, métricas geométricas y proyectos

Pulsa **Add Region** para fijar la selección temporal en la lista de **Detected Regions**. Cada región confirmada calcula métricas sobre su contorno muestreado:

- Área encerrada y longitud del perímetro
- Centroide geométrico `(cx, cy)`
- Color asignado e identificador de región (`1`, `2`, `3`, ...)

Usa **Save Project** para descargar un archivo JSON `.mgfd` con polígonos, nombres de región y opciones de normalización. Luego puedes reabrir el trabajo con **Load Project**.

## Formatos de exportación y envío directo

| Opción de salida | Extensión | Contenido |
|---|---|---|
| Región individual o todas las regiones | `.csv` | `x,y` (una región) o `x,y,region` (múltiples regiones) |
| GeoJSON | `.geojson` | `FeatureCollection` con anillos cerrados por región |
| Gráfico vectorial | `.svg` | Elementos `<polygon>` o `<path>` escalados |
| Intercambio CAD | `.dxf` | Entidades `LWPOLYLINE` cerradas por región |

Marca **Normalize Coordinates** para escalar los vértices a `[0, 1] x [0, 1]` con el eje Y hacia arriba, y pulsa **Send to CloudGenerator** para continuar sin volver a subir el archivo.
