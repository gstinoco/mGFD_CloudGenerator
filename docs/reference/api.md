# REST API

All backend routes are registered via Flask Blueprints inside `cloudgen/routes/`. Computational endpoints accept `multipart/form-data` or `application/json` and return structured JSON payloads (including JSON `413` errors when uploads exceed `16 MB`).

## Pages and health

| Endpoint | Method | Purpose | Source |
|---|---|---|---|
| `/` | `GET` | Render landing page | `main.py` |
| `/health` | `GET` | Return `{"status": "ok", "version": "<APP_VERSION>"}` | `main.py` |
| `/set_language/<lang>` | `GET` | Set UI locale cookie (`en` or `es`) and redirect safely | `main.py` |
| `/examples` | `GET` | Render 12 built-in geographical study cases | `main.py` |
| `/about` | `GET` | Render research team, publications, and BibTeX card | `main.py` |
| `/privacy_notice` | `GET` | Render data handling and retention notice | `main.py` |

## ContourCreator endpoints

| Endpoint | Method | Input | Purpose |
|---|---|---|---|
| `/contour_creator` | `GET` | Query/none | Render ContourCreator UI |
| `/upload` | `POST` | `file` (`PNG/JPG/GIF/BMP/WebP`) | Store validated image in `uploads/` |
| `/uploads/<filename>` | `GET` | Path param | Serve safe uploaded file inside `uploads/` |
| `/detect_region` | `POST` | JSON (`filename`, `x`, `y`, `tolerance`, ...) | Single-click Flood Fill boundary extraction |
| `/interactive_segmentation` | `POST` | JSON (`filename`, `seeds`, `tolerance`, ...) | Multi-seed add/subtract segmentation with cached filtered base |
| `/grabcut_segmentation` | `POST` | JSON (`filename`, `rect`/`mask`, ...) | GrabCut foreground segmentation |
| `/refine_with_brush` | `POST` | JSON (`filename`, `strokes`, `brush_size`, ...) | Manual brush mask editing |
| `/save_coordinates` | `POST` | JSON | Legacy contour coordinate export |
| `/export_single_region` | `POST` | JSON (`region`, `format`, `region_name`, ...) | Export single region (`csv`, `geojson`, `svg`, or `dxf`) |
| `/save_all_coordinates` | `POST` | JSON (`regions`, `format`, ...) | Export multi-region contour (`csv`, `geojson`, `svg`, or `dxf`) |

## CloudGenerator endpoints

| Endpoint | Method | Input | Purpose |
|---|---|---|---|
| `/cloud_generator` | `GET` | Optional `?csv=` | Render CloudGenerator UI |
| `/upload_csv` | `POST` | `file` (`CSV`) | Validate contour CSV and return point/region summary |
| `/load_existing_csv` | `POST` | JSON (`filename`) | Load an output/upload contour CSV via `resolve_existing_artifact` |
| `/generate_cloud` | `POST` | JSON (`csv_filename`, `density_multiplier`, `regiones_inside`) | Run Regular point-cloud generation (`0.05`–`5.0` density) |
| `/generate_cloud_natural` | `POST` | JSON (`csv_filename`, `density_multiplier`, `regiones_inside`) | Run Natural Poisson-disk point-cloud generation |
| `/download/<filename>` | `GET` | Path param | Download generated artifact safely inside `output/` |

## CloudViewer and NeighborsCalculator endpoints

| Endpoint | Method | Input | Purpose |
|---|---|---|---|
| `/viewer` | `GET` | Optional `?csv=` or `?example=` | Render CloudViewer UI |
| `/upload_viewer` | `POST` | `file` (`CSV`) | Parse contour/cloud CSV and compute `cKDTree` metrics |
| `/load_viewer_file` | `POST` | JSON (`filename`, `source`) | Load `output`/`upload` artifact or `static/examples` dataset |
| `/neighbors` | `GET` | Optional `?csv=` or `?example=` | Render NeighborsCalculator UI |
| `/upload_neighbors` | `POST` | `file` (`CSV`), form `nvec` (`1`–`100`) | Compute regional kNN and generate CSV/PNG/SVG outputs |
| `/recalculate_neighbors` | `POST` | JSON (`filename`, `nvec`, `source`) | Recompute neighbors on an existing output, upload, or example CSV without re-uploading |

## Error codes

- `400`: invalid extension, malformed JSON, out-of-range parameter, or unsafe path traversal attempt.
- `404`: missing uploaded, generated, or example artifact.
- `413`: payload exceeds `16 MB` (`MAX_CONTENT_LENGTH`).
- `500`: unhandled processing failure logged cleanly on the server.
