# ContourCreator

`ContourCreator` converts raster images into ordered 2D boundary polygons stored as normalized CSV, GeoJSON, SVG, or DXF files.

<figure class="mgfd-figure mgfd-screenshot" markdown="block">
![ContourCreator workspace](../assets/screenshots/contour_creator.png)
<figcaption>ContourCreator extracting the outer shoreline of Lake Pátzcuaro with tolerance 30.</figcaption>
</figure>

## Supported input images

- Accepted formats: `PNG`, `JPG`, `JPEG`, `GIF`, `BMP`, and `WebP`
- Maximum upload size: `16 MB`

## Segmentation tools

### One-click Flood Fill

Click inside any uniform region on the canvas to run `cv2.floodFill` on the server (`/detect_region`). Adjust the **Tolerance** slider (`0` to `100`, default `30`) to control how aggressively neighboring color intensities merge into the selection.

### Positive and negative seed refinement

Switch to **Refine Selection** to place positive seeds (include missed patches) and negative seeds (exclude leakage across thin boundaries). The backend caches the filtered base image across strokes (`/interactive_segmentation`) to keep refinement responsive.

### GrabCut segmentation

When edges have soft gradients or textured transitions, trigger GrabCut (`/grabcut_segmentation`) using your bounding box or positive/negative strokes to separate foreground geometry from background pixels.

### Manual brush editing

Paint or erase mask pixels directly with the circular brush (`/refine_with_brush`). Brush coordinates scale automatically from display canvas pixels to native image dimensions, including single-point clicks.

## Regions, metrics, and project persistence

Click **Add Region** to lock the temporary selection into the **Detected Regions** list. Each confirmed region tracks live geometric metrics computed from its sampled boundary:

- Enclosed area and perimeter length
- Geometric centroid `(cx, cy)`
- Color assignment and region ID (`1`, `2`, `3`, ...)

Save work-in-progress sessions with **Save Project** to download a `.mgfd` JSON project file containing region polygons, names, and normalization settings. Reload any saved `.mgfd` file later via **Load Project**.

## Export formats and handoff

| Export Option | Format | Contents |
|---|---|---|
| Single Region or All Regions CSV | `.csv` | `x,y` (single) or `x,y,region` (multi-region) |
| GeoJSON | `.geojson` | `FeatureCollection` of closed polygons per region |
| Vector Graphic | `.svg` | Scaled `<polygon>` or `<path>` elements |
| CAD Exchange | `.dxf` | Closed `LWPOLYLINE` entities per region |

When exporting for discretization, enable **Normalize Coordinates** to map pixel coordinates into `[0, 1] x [0, 1]` with Cartesian upward Y-axis orientation, then click **Send to CloudGenerator** to continue without re-uploading.
