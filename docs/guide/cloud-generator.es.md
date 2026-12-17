# CloudGenerator

`CloudGenerator` discretiza contornos poligonales 2D en nubes clasificadas de frontera e interiores mediante `mGFD 0.13.3` y Shapely 2.2.

<figure class="mgfd-figure mgfd-screenshot" markdown="block">
![Espacio de trabajo de CloudGenerator](../assets/screenshots/cloud_generator.png)
<figcaption>CloudGenerator analizando un archivo de contornos de 7 regiones del Lago de Pátzcuaro con vista previa 1:1 en Chart.js.</figcaption>
</figure>

## Esquema CSV de entrada

Sube un archivo de contornos con columnas `x` y `y`, o ábrelo directamente desde `ContourCreator`:

```csv
x,y,region
0.4571,0.8178,1
0.4559,0.8166,1
```

Si falta la columna `region`, todos los vértices se asignan a la Región `1`.

## Métodos de generación

=== "Distribución Regular"

    Usa `mGFD.cloud_generator.regular_generator` (`generate_cloud`) para colocar nodos interiores sobre una retícula cartesiana recortada al polígono, combinada con los nodos ordenados de frontera.

    Resulta práctica cuando buscas filas y columnas uniformes en geometrías simples.

=== "Distribución Natural"

    Usa `mGFD.cloud_generator.natural_generator` (`generate_natural_cloud`) para distribuir puntos con separación tipo disco de Poisson sin alineaciones rectangulares.

    Conviene sobre costas curvas, islas y contornos irregulares.

<figure class="mgfd-figure" markdown="block">
<div class="mgfd-figure-grid-2" markdown="block">

![Nube generada del Lago Balkhash](../assets/examples/Balkhash_cloud.png)

![Nube generada del Lago Titicaca](../assets/examples/Titicaca_cloud.png)

</div>
<figcaption>Nubes clasificadas de múltiples regiones para los lagos Balkhash (6 regiones) y Titicaca (11 regiones).</figcaption>
</figure>

## Parámetros de configuración

### Multiplicador de densidad

Regula el espaciamiento objetivo en función de la caja delimitadora del dominio. El servidor acepta valores entre `0.05` y `5.0` (los atajos del formulario cubren desde `0.25x` hasta `3.0x`, con `1.0x` por defecto).

### Regiones interiores (huecos o subdominios)

La Región `1` define el contorno exterior; las regiones `2+` representan islas o cavidades internas.

- **Desactivado**: las regiones secundarias quedan como huecos vacíos rodeados por nodos de frontera.
- **Activado**: también se generan puntos interiores dentro de cada región secundaria con su etiqueta correspondiente; si una isla es muy pequeña, se inserta un nodo de respaldo mediante `representative_point()`.

## Salidas y envío al siguiente módulo

Cada ejecución guarda tres archivos descargables en `output/`:

- `<nombre>_cloud_<metodo>_<marca>.csv` con columnas `x,y,region,classification`
- `<nombre>_cloud_<metodo>_<marca>.png` (gráfica Matplotlib a 300 DPI)
- `<nombre>_cloud_<metodo>_<marca>.svg` (cuando supera 10,000 nodos, la capa de dispersión se rasteriza dentro del SVG)

Al terminar, pulsa **Inspect in CloudViewer** (`/viewer?csv=...`) o **Continue to Neighbors** (`/neighbors?csv=...`) sin descargar ni volver a cargar archivos.
