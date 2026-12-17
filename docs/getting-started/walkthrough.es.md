# Tutorial: Lago de Pátzcuaro

Este recorrido sigue el flujo completo desde una imagen satelital del Lago de Pátzcuaro (`static/examples/Patzcuaro.png`) hasta una lista de vecindades de 7 regiones lista para `mGFD`.

<figure class="mgfd-figure" markdown="block">
<div class="mgfd-figure-grid" markdown="block">

![Imagen original del Lago de Pátzcuaro](../assets/examples/Patzcuaro.png)

![Nube de puntos generada del Lago de Pátzcuaro](../assets/examples/Patzcuaro_cloud.png)

![Grafo de vecinos del Lago de Pátzcuaro](../assets/examples/Patzcuaro_neighbors.png)

</div>
<figcaption>Imagen fuente (izquierda), nube generada de 7 regiones (centro) y conectividad k=9 (derecha).</figcaption>
</figure>

## Paso 1: extraer la línea de costa en ContourCreator

Abre `ContourCreator` y arrastra `static/examples/Patzcuaro.png` al área de carga.

1. Haz clic dentro del cuerpo de agua principal para ejecutar Flood Fill. Ajusta el control de tolerancia (valor inicial `30`) si las bahías requieren mayor o menor margen de color.
2. Pulsa **Add Region** para guardar la Región 1 (frontera exterior).
3. Repite Flood Fill y **Add Region** sobre cada isla interna que deba quedar como hueco o subdominio independiente (el Lago de Pátzcuaro incluye 6 islas además del contorno principal).
4. Configura la retención de puntos de frontera, marca **Normalize Coordinates** y pulsa **Send to CloudGenerator**.

## Paso 2: generar la nube en CloudGenerator

CloudGenerator carga `Patzcuaro_contours.csv` de inmediato mediante `/load_existing_csv` y grafica los 7 lazos conservando la proporción geométrica 1:1.

1. Elige **Natural** para muestreo de disco de Poisson o **Regular** para malla estructurada.
2. Deja el multiplicador de densidad en `1.0x` (admite valores de `0.05` a `5.0`) para obtener una distribución equilibrada.
3. Activa o desactiva **Interior Point Clouds** según quieras excluir las islas como huecos o discretizar su interior.
4. Pulsa **Generate Point Cloud** y continúa con **Inspect in CloudViewer** o **Continue to Neighbors**.

## Paso 3: revisar el espaciamiento en CloudViewer

`CloudViewer` abre la nube generada y calcula:

- Total de nodos (`7,328` nodos en `static/examples/Patzcuaro_cloud.csv`)
- Distancia mínima al vecino más cercano (`Min Dist`) y distancia media (`Avg Dist`) calculadas con `cKDTree`
- Botón **Colors** para distinguir las regiones 1 a 7 y los nodos de frontera

Si alguna isla requiere ajuste manual, usa **Move Point**, **Add Point** o **Delete Point** y luego pulsa **Calculate Neighbors**.

## Paso 4: comprobar estrellas locales en NeighborsCalculator

`NeighborsCalculator` busca `k` vecinos más cercanos dentro de cada región para evitar enlaces que crucen costas o islas.

1. Mantén `n = 9` (suficiente para polinomios cuadráticos $m = 2$, que exigen $n \ge 6$) y pulsa **Recalculate** si quieres probar otro tamaño entre `1` y `100`.
2. Pasa el cursor sobre nodos cercanos a la orilla y a las islas para confirmar que el nodo central rojo solo se conecta con vecinos verdes de su misma región.
3. Descarga `neighbors.csv` junto con las figuras PNG y SVG de conectividad.

## Paso 5: cargar la nube en mGFD

Lee el archivo `x,y,region,classification` en Python desde la biblioteca [`mGFD`](https://gstinoco.github.io/mGFD/es/):

```python
import numpy as np
from mGFD.oop import Cloud

data = np.genfromtxt("Patzcuaro_cloud.csv", delimiter=",", names=True, dtype=None, encoding="utf-8")
flags = np.where(data["classification"] == "boundary", 1, 0)
cloud = Cloud.from_arrays(x=data["x"], y=data["y"], boundary_flags=flags)
```
