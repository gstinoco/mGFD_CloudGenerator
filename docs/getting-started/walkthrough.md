# Lake Pátzcuaro Walkthrough

This tutorial walks through a complete geometry pipeline from a satellite map of Lake Pátzcuaro (`static/examples/Patzcuaro.png`) to a 7-region neighbor stencil ready for `mGFD`.

<figure class="mgfd-figure" markdown="block">
<div class="mgfd-figure-grid" markdown="block">

![Lake Pátzcuaro source image](../assets/examples/Patzcuaro.png)

![Lake Pátzcuaro generated point cloud](../assets/examples/Patzcuaro_cloud.png)

![Lake Pátzcuaro neighbor connectivity](../assets/examples/Patzcuaro_neighbors.png)

</div>
<figcaption>Source map (left), generated 7-region point cloud (center), and k=9 neighbor graph (right).</figcaption>
</figure>

## Step 1: Extract shorelines in ContourCreator

Open `ContourCreator` and drop `static/examples/Patzcuaro.png` onto the upload card.

1. Click anywhere inside the main water body to run Flood Fill. Adjust the tolerance slider (default `30`) if shoreline inlets need tighter or looser color matching.
2. Select **Add Region** to commit Region 1 (outer boundary).
3. Repeat Flood Fill + **Add Region** on each internal island you want treated as a hole or separate subdomain (Lake Pátzcuaro contains 6 island regions alongside the main shoreline).
4. Set retention to control boundary point density, enable **Normalize Coordinates**, and click **Send to CloudGenerator**.

## Step 2: Generate the point cloud in CloudGenerator

CloudGenerator loads `Patzcuaro_contours.csv` automatically via `/load_existing_csv` and plots all 7 contour loops with 1:1 geometric aspect ratio.

1. Pick **Natural** distribution for Poisson-disk spacing or **Regular** for structured grid spacing.
2. Leave **Density Multiplier** at `1.0x` (accepts `0.05` to `5.0`) for balanced interior coverage.
3. Enable or disable **Interior Point Clouds** depending on whether islands should remain excluded holes or discretized subdomains.
4. Click **Generate Point Cloud**, then click **Inspect in CloudViewer** or **Continue to Neighbors**.

## Step 3: Inspect spacing in CloudViewer

`CloudViewer` opens the generated CSV and reports:

- Total node count (`7,328` nodes in `static/examples/Patzcuaro_cloud.csv`)
- Minimum nearest-neighbor spacing (`Min Dist`) and average spacing (`Avg Dist`) computed via `cKDTree`
- Interactive **Colors** toggle showing Regions 1 through 7 and boundary outlines

If any island boundary needs adjustment, use **Move Point**, **Add Point**, or **Delete Point**, then export the updated CSV or click **Calculate Neighbors**.

## Step 4: Verify neighbor stars in NeighborsCalculator

`NeighborsCalculator` computes `k` nearest neighbors strictly within each region index so no edge crosses a shoreline boundary.

1. Keep `n = 9` (suitable for second-degree polynomials $m = 2$, which require $n \ge 6$) and press **Recalculate** if you want a different stencil size (`1` to `100`).
2. Hover nodes near shorelines and islands to verify that the red central node only connects to emerald neighbors in the same region.
3. Download `neighbors.csv` along with the Matplotlib PNG and SVG connectivity plots.

## Step 5: Load the cloud in mGFD

Read the exported `x,y,region,classification` CSV in Python using the companion [`mGFD`](https://gstinoco.github.io/mGFD/) library:

```python
import numpy as np
from mGFD.oop import Cloud

data = np.genfromtxt("Patzcuaro_cloud.csv", delimiter=",", names=True, dtype=None, encoding="utf-8")
flags = np.where(data["classification"] == "boundary", 1, 0)
cloud = Cloud.from_arrays(x=data["x"], y=data["y"], boundary_flags=flags)
```
