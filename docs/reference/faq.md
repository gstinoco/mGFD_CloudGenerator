# FAQ and Troubleshooting

## Which image and data formats are supported?

- **ContourCreator inputs**: `PNG`, `JPG`, `JPEG`, `GIF`, `BMP`, and `WebP` (up to `16 MB`).
- **ContourCreator exports**: `CSV` (`x,y` or `x,y,region`), `GeoJSON`, `SVG`, `DXF`, and `.mgfd` project JSON files.
- **CloudGenerator / NeighborsCalculator inputs**: UTF-8 CSV files with `x,y` or `x,y,region` (for contours) and `x,y,region,classification` (for clouds).

## Why does ContourCreator reject or fail an upload?

Uploads larger than `16 MB` return HTTP `413` JSON. When running behind Nginx or another reverse proxy, check that `client_max_body_size 16M;` (or higher) is configured on the proxy location block.

## How long are uploaded and generated files kept on disk?

By default, the background cleanup scheduler sweeps `uploads/` and `output/` every `1800` seconds and removes artifacts older than `3600` seconds (60 minutes). Adjust `FILE_CLEANUP_INTERVAL` and `FILE_MAX_AGE` in `.env` when running locally.

## How do neighbor indices handle disconnected regions or islands?

`NeighborsCalculator` groups points by `region` before running `compute_neighbors`. A node in Region `1` only connects to other nodes in Region `1`, and single-node regions pad all neighbor columns with `-1`.

## Can I run the web app under a subpath URL?

Yes. Set `SCRIPT_NAME=/CloudGenerator` in `.env` and forward `X-Forwarded-Prefix: /CloudGenerator` from Nginx or Apache. Flask automatically prefixes all generated routes and asset URLs.

## How can I change the UI language or theme?

Use the `EN | ES` toggle and the theme button in the top navigation bar. Preferences persist across visits, and canvas views redraw immediately on theme switches.

## Can I use generated clouds in commercial projects?

Yes. Both the web platform and exported point clouds are governed by the MIT License.
