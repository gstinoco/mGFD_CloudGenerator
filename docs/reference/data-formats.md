# Data Formats

All tabular exports use UTF-8 text with standard comma delimiters and reject non-finite coordinates (`NaN` or `Inf`) during parsing.

## Contours CSV

Produced by `ContourCreator` and consumed by `CloudGenerator` or `CloudViewer`.

=== "Single Region"

    ```csv
    x,y
    0.4571,0.8178
    0.4559,0.8166
    0.4547,0.8166
    ```

    When the `region` column is omitted, `read_cloud_data` assigns Region `1` and sets `classification = "boundary"`.

=== "Multi-Region (Recommended)"

    ```csv
    x,y,region
    0.4571,0.8178,1
    0.4559,0.8166,1
    0.3120,0.4480,2
    ```

    Region `1` represents the outer domain contour. Regions `2+` describe interior islands or disconnected polygons.

## Classified Cloud CSV

Produced by `CloudGenerator` and consumed by `CloudViewer`, `NeighborsCalculator`, and `mGFD`.

```csv
x,y,region,classification
0.123400,0.567800,1,boundary
0.222200,0.333300,1,interior
0.310500,0.451200,2,boundary
```

| Column | Type | Allowed values |
|---|---|---|
| `x` | float | Horizontal coordinate |
| `y` | float | Vertical coordinate |
| `region` | int or string | Domain partition identifier |
| `classification` | string | `boundary` or `interior` |

## Neighbors CSV

Produced by `NeighborsCalculator` as `<stem>_n<k>_<timestamp>_neighbors.csv`:

```csv
point_idx,neighbor_1,neighbor_2,neighbor_3,neighbor_4,neighbor_5,neighbor_6
0,14,1,28,15,2,29
1,0,15,2,14,16,3
```

Indices are zero-based row positions in the source cloud CSV. Unused slots on sparse or single-node regions are padded with `-1`.

## ContourCreator project and vector formats

- **`.mgfd` project JSON**: stores image metadata, confirmed region polygons, display colors, region names, and export normalization flags so segmentation sessions can resume later.
- **GeoJSON (`.geojson`)**: RFC 7946 `FeatureCollection` containing closed polygon rings and `region` properties.
- **SVG (`.svg`)**: scalable vector document containing `<path>` or `<polygon>` geometry (from `ContourCreator`) or categorical `<circle>` nodes (from `CloudViewer`).
- **DXF (`.dxf`)**: ASCII CAD drawing with closed `LWPOLYLINE` entities per region.
