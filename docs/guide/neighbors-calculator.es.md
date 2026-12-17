# NeighborsCalculator

`NeighborsCalculator` calcula los k vecinos más cercanos aislados por región mediante `mGFD.spatial.neighbors.compute_neighbors`; ningún enlace cruza hacia regiones desconectadas o islas.

<figure class="mgfd-figure mgfd-screenshot" markdown="block">
![Espacio de trabajo de NeighborsCalculator](../assets/screenshots/neighbors_calculator.png)
<figcaption>NeighborsCalculator al pasar el cursor sobre el nodo 357 (Región 1) con sus 9 vecinos resaltados en verde y el resto de los nodos atenuados.</figcaption>
</figure>

## Requisitos de entrada

Sube un archivo CSV con columnas `x`, `y`, `region` y `classification`; también puedes continuar directo desde `CloudGenerator` (`?csv=...`) o `CloudViewer` (`?csv=...` / `?example=...`).

## Número de vecinos y grado del polinomio

El parámetro `nvec` admite enteros de `1` a `100` (valor inicial `9`). En diferencias finitas generalizadas con polinomios de Taylor 2D de grado $m$, cada estrella requiere al menos:

$$n \ge \frac{(m+1)(m+2)}{2}$$

| Grado polinómico $m$ | Términos de la base monomial | Vecinos mínimos recomendados $n$ |
|---|---|---|
| $m = 1$ | $1, x, y$ | $n \ge 3$ |
| $m = 2$ | $+ x^2, xy, y^2$ | $n \ge 6$ |
| $m = 3$ | $+ x^3, x^2y, xy^2, y^3$ | $n \ge 10$ |

Ajusta `n =` en la barra de resultados y pulsa **Recalculate** (`/recalculate_neighbors`) para recalcular vecindades sin volver a subir el CSV.

## Colores por región e inspección con el cursor

El lienzo comparte la paleta categórica de `CloudViewer`:

- **Botón Colors** (activo por defecto): asigna un color fijo a cada región, muestra una leyenda flotante con los tonos activos y delimita los nodos de frontera. Si lo desactivas, la nube vuelve a tono monocromático.
- **Inspección de estrella**: al situar el puntero sobre un nodo se atenúa el fondo, el nodo central aparece en rojo, los enlaces y vecinos válidos se dibujan en verde y el panel lateral actualiza `Central Node`, `Region` (con muestra de color) y `Neighbors`.
- **Regiones unitarias**: si una región contiene un solo nodo, sus ranuras quedan rellenas con `-1` sin interrumpir el cálculo global.

## Archivos exportados

Cada cálculo guarda tres archivos en `output/`:

- `<nombre>_n<k>_<marca>_neighbors.csv` con las columnas `point_idx,neighbor_1,...,neighbor_k`
- `<nombre>_n<k>_<marca>.png` y `.svg` con el grafo completo coloreado por región y leyenda lateral

<figure class="mgfd-figure" markdown="block">
![Grafo de conectividad exportado para el Lago de Pátzcuaro](../assets/examples/Patzcuaro_neighbors.png)
<figcaption>Gráfica exportada por render_neighbors_graph para el Lago de Pátzcuaro (7,328 nodos, k = 9).</figcaption>
</figure>
