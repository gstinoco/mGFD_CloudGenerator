# Mathematical Model

Although mGFD CloudGenerator is a preprocessing web application, coordinate mapping, domain discretization, and neighbor selection follow explicit numerical rules.

## Coordinate normalization and scaling

Image pixel indices have origin $(0, 0)$ at the top-left corner with $Y$ pointing downward. For PDE solvers, `ContourCreator` maps canvas coordinates $(x, y) \in [0, 1]^2$ into Cartesian coordinates $(x', y')$ with origin at the bottom-left corner:

$$x' = \mathrm{clip}(x \cdot s_x, 0, 1), \quad y' = \mathrm{clip}((1 - y) \cdot s_y, 0, 1)$$

For an image of width $w$ and height $h$, scale factors $(s_x, s_y)$ depend on the selected mode:

| Mode | $s_x$ | $s_y$ | Geometric effect |
|---|---|---|---|
| `preserve_aspect_ratio` | $w / \max(w, h)$ | $h / \max(w, h)$ | Preserves image proportions inside $[0, 1]^2$ |
| `stretch` | $1$ | $1$ | Fills the full unit square |
| `custom` | User value | User value | Applies explicit width/height scaling |

## Equidistant contour resampling

Raw OpenCV masks contain staircase pixel edges (`cv2.CHAIN_APPROX_NONE`). Before exporting polygons, `ContourCreator` resamples each closed loop by arc length so boundary nodes stay evenly spaced along diagonal and curved segments.

## Point cloud generation

Given ordered polygonal loops $P_1, P_2, \dots, P_r$ (modeled with `shapely.geometry.Polygon`), `CloudGenerator` delegates interior point placement to `mGFD 0.13.3`:

- **Regular (`generate_cloud`)**: creates a uniform lattice scaled to the domain bounding box and keeps points lying inside valid regions.
- **Natural (`generate_natural_cloud`)**: distributes points through Poisson-disk spacing to reduce directional bias near irregular shorelines.

Node spacing is governed by the domain's bounding box rather than boundary vertex proximity, preventing over-dense clouds on finely sampled contours. The `density_multiplier` parameter scales target resolution inside `[0.05, 5.0]`. When interior islands lack generated points due to coarse density, a Shapely `representative_point()` fallback guarantees topological non-emptiness.

## Region-isolated k-nearest neighbors

`NeighborsCalculator` partitions nodes by unique `region` identifier and runs `mGFD.spatial.neighbors.compute_neighbors` independently per region before mapping local indices back to global row numbers. No connection edge can cross into another region.

Using two-dimensional Taylor expansions up to polynomial degree $m$, local algebraic stability requires at least $n$ neighbors per node:

$$n \ge \frac{(m+1)(m+2)}{2}$$

This yields $n \ge 3$ for linear bases ($m=1$), $n \ge 6$ for quadratic bases ($m=2$), and $n \ge 10$ for cubic bases ($m=3$).
