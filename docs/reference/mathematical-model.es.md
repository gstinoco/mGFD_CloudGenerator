# Modelo matemático

Aunque mGFD CloudGenerator funciona como aplicación web de preprocesamiento, el escalado de coordenadas, la generación de nodos y el cálculo de vecindades siguen reglas numéricas explícitas.

## Normalización y transformación de coordenadas

Los píxeles de imagen tienen origen $(0, 0)$ en la esquina superior izquierda con el eje $Y$ hacia abajo. Para solucionadores de ecuaciones diferenciales, `ContourCreator` transforma $(x, y) \in [0, 1]^2$ al sistema cartesiano $(x', y')$ con origen abajo a la izquierda:

$$x' = \mathrm{clip}(x \cdot s_x, 0, 1), \quad y' = \mathrm{clip}((1 - y) \cdot s_y, 0, 1)$$

Para una imagen de ancho $w$ y alto $h$, los factores $(s_x, s_y)$ cambian según el modo elegido:

| Modo | $s_x$ | $s_y$ | Efecto geométrico |
|---|---|---|---|
| `preserve_aspect_ratio` | $w / \max(w, h)$ | $h / \max(w, h)$ | Conserva la proporción original dentro de $[0, 1]^2$ |
| `stretch` | $1$ | $1$ | Ajusta toda la imagen al cuadrado unitario |
| `custom` | Valor del usuario | Valor del usuario | Aplica factores explícitos de ancho y alto |

## Remuestreo equidistante de contornos

Las máscaras obtenidas con `cv2.CHAIN_APPROX_NONE` conservan saltos escalonados de píxel. Antes de exportar polígonos, `ContourCreator` remuestrea cada lazo cerrado por longitud de arco para mantener espaciamiento uniforme en bordes curvos o diagonales.

## Generación de nubes de puntos

A partir de lazos poligonales $P_1, P_2, \dots, P_r$ validados con `shapely.geometry.Polygon`, `CloudGenerator` llama a `mGFD 0.13.3` según el método seleccionado:

- **Regular (`generate_cloud`)**: construye una malla uniforme acotada a la caja delimitadora y retiene los nodos interiores al polígono.
- **Natural (`generate_natural_cloud`)**: distribuye puntos con criterio de disco de Poisson para reducir sesgos direccionales cerca de fronteras curvas.

La densidad base depende de la caja delimitadora del dominio y no de la cercanía entre vértices del contorno; esto evita nubes excesivamente densas cuando el borde lleva muchos puntos. El parámetro `density_multiplier` escala el tamaño objetivo dentro de `[0.05, 5.0]`. Si una isla interior queda sin nodos por densidad baja, se inserta un punto interior mediante `representative_point()` de Shapely.

## Vecinos cercanos aislados por región

`NeighborsCalculator` agrupa los nodos según su identificador `region` y llama de forma independiente a `mGFD.spatial.neighbors.compute_neighbors` antes de reasignar índices globales. De este modo ninguna arista conecta nodos separados por una frontera física.

En expansiones polinómicas de Taylor 2D de grado $m$, la estabilidad algebraica de la estrella local exige un mínimo de $n$ vecinos por nodo:

$$n \ge \frac{(m+1)(m+2)}{2}$$

Esto equivale a $n \ge 3$ para bases lineales ($m=1$), $n \ge 6$ para cuadráticas ($m=2$) y $n \ge 10$ para cúbicas ($m=3$).
