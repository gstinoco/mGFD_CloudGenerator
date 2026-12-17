# CloudViewer

`CloudViewer` inspects both boundary contours (`x,y` or `x,y,region`) and classified point clouds (`x,y,region,classification`) with interactive pan/zoom, live editing, density statistics, and export tools.

<figure class="mgfd-figure mgfd-screenshot" markdown="block">
![CloudViewer workspace](../assets/screenshots/cloud_viewer.png)
<figcaption>CloudViewer displaying Lake Pátzcuaro (7,328 points) with categorical region colors enabled.</figcaption>
</figure>

## Loading datasets

You can load data into CloudViewer in three ways:

1. Drag and drop any local contour or cloud CSV onto `/viewer` (up to `16 MB`).
2. Follow **Inspect in CloudViewer** from `CloudGenerator` (`/viewer?csv=<artifact>`).
3. Click **Inspect** on any case study in the Examples Gallery (`/viewer?example=<name>`).

## Interactive toolbar and canvas controls

- **Pan**: Drag the canvas to translate the viewport; scroll the mouse wheel to zoom toward the cursor.
- **Move Point**: Drag any existing node to reposition its `(x, y)` coordinates manually.
- **Add Point**: Click empty space inside the canvas to insert an `interior` node assigned to the nearest region.
- **Delete Point**: Click an existing node to remove it from the dataset.
- **Undo / Redo**: Step backward or forward up to 20 edit states (`Ctrl+Z` / `Ctrl+Y`).
- **Reset View**: Refit all coordinates inside the canvas viewport with 40 px padding.

## Display modes and spacing metrics

The top-right overlay shows live **Total Points**, **Min Dist**, and **Avg Dist**:

- Initial uploads and loaded files receive exact $O(N \log N)$ metrics from `scipy.spatial.cKDTree` on the server.
- Interactive edits (adding, moving, or deleting points) recompute `Min Dist` and `Avg Dist` immediately in the browser using a spatial hash grid.

At the bottom bar, two toggles adjust rendering:

- **Print Mode**: Switches to a white canvas background with high-contrast boundary strokes for figures and papers.
- **Colors**: Colors interior nodes across the shared 10-color categorical palette (`Utils.REGION_COLORS`) while keeping boundary nodes outlined.

## Export and next step

Download your edited geometry via **Export CSV**, **Export SVG**, or **Export PNG**. When inspecting a classified cloud (`data_type === "cloud"`), **Calculate Neighbors** forwards either the generated output (`?csv=`) or gallery dataset (`?example=`) straight into `NeighborsCalculator`.
