# CloudGenerator

`CloudGenerator` discretizes 2D polygonal contours into classified interior and boundary point clouds via `mGFD 0.13.3` and Shapely 2.2.

<figure class="mgfd-figure mgfd-screenshot" markdown="block">
![CloudGenerator workspace](../assets/screenshots/cloud_generator.png)
<figcaption>CloudGenerator analyzing a 7-region Patzcuaro contour CSV with Chart.js 1:1 domain preview.</figcaption>
</figure>

## Input contour schema

Upload a contour CSV with at least `x` and `y` columns, or open one directly from `ContourCreator`:

```csv
x,y,region
0.4571,0.8178,1
0.4559,0.8166,1
```

If the `region` column is omitted, all vertices are assigned to Region `1`.

## Generation methods

=== "Regular Distribution"

    Uses `mGFD.cloud_generator.regular_generator` (`generate_cloud`) to place interior nodes on a structured Cartesian lattice trimmed to the polygonal domain, merged with ordered boundary nodes.

    Best when uniform row/column spacing is desired on smooth domains.

=== "Natural Distribution"

    Uses `mGFD.cloud_generator.natural_generator` (`generate_natural_cloud`) to generate Poisson-disk-like isotropic node distributions inside the domain without axis-aligned grid artifacts.

    Best when working with curved shorelines, islands, and anisotropic boundaries.

<figure class="mgfd-figure" markdown="block">
<div class="mgfd-figure-grid-2" markdown="block">

![Lake Balkhash generated point cloud](../assets/examples/Balkhash_cloud.png)

![Lake Titicaca generated point cloud](../assets/examples/Titicaca_cloud.png)

</div>
<figcaption>Classified multi-region clouds generated from Lake Balkhash (6 regions) and Lake Titicaca (11 regions).</figcaption>
</figure>

## Configuration parameters

### Density multiplier

Controls target node density relative to the domain bounding box span. Valid server bounds are `0.05` to `5.0` (preset options run from `0.25x` Sparse to `3.0x` Ultra Fine, default `1.0x`).

### Interior regions (holes vs subdomains)

Region `1` defines the outer domain contour; Regions `2+` define internal islands or holes.

- **Unchecked**: internal regions are excluded as geometric holes with boundary nodes placed along their perimeters.
- **Checked**: interior nodes are also generated inside each secondary region with its corresponding `region` label and fallback `representative_point()` placement so tiny islands never end up empty.

## Outputs and pipeline handoff

Generating a cloud produces three downloadable artifacts stored in `output/`:

- `<stem>_cloud_<method>_<timestamp>.csv` with columns `x,y,region,classification`
- `<stem>_cloud_<method>_<timestamp>.png` (300 DPI Matplotlib scatter plot)
- `<stem>_cloud_<method>_<timestamp>.svg` (vector plot; dense scatter layers above 10,000 points are rasterized cleanly)

Once generation completes, use **Inspect in CloudViewer** (`/viewer?csv=...`) or **Continue to Neighbors** (`/neighbors?csv=...`) directly from the workspace.
