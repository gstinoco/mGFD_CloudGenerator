# Architecture and Tests

mGFD CloudGenerator follows a Flask Application Factory layout paired with a dependency-free Vanilla JavaScript frontend.

## Backend package (`cloudgen/`)

```text
cloudgen/
├── __init__.py            # create_app factory, Blueprint registration, Babel locale selector, 413 JSON handler
├── config.py              # Environment config, upload limits (16 MB), parameter bounds, PLOT_LOCK
├── routes/
│   ├── __init__.py        # Blueprint instances (main, contour, cloud, viewer, neighbors)
│   ├── main.py            # Public pages, /health, /set_language, examples gallery data
│   ├── contour.py         # Image uploads, Flood Fill, GrabCut, brush, multi-format export
│   ├── cloud.py           # Contour CSV ingestion, Regular/Natural generation, /download
│   ├── viewer.py          # Contour/cloud inspection, cKDTree metrics, /load_viewer_file
│   └── neighbors.py       # Regional kNN computation, inline recalculation, PNG/SVG plots
├── services/
│   ├── detection.py       # OpenCV Flood Fill, multi-seed caching, GrabCut, brush mask ops
│   ├── geometry.py        # Polygon resampling, area/perimeter/centroid metrics
│   ├── export.py          # Thread-safe Matplotlib plot rendering, CSV/GeoJSON/SVG/DXF writers
│   ├── neighbors.py       # CSV schema parser, cKDTree density metrics, compute_neighbors_from_file, render_neighbors_graph
│   └── security.py        # resolve_safe_path, resolve_existing_artifact, slug/redirect sanitization
└── tasks/
    └── cleanup.py         # Background daemon thread purging expired uploads and outputs
```

Root `app.py` stays minimal (`app = create_app()`) for Gunicorn WSGI startup and local CLI execution.

## Frontend assets (`templates/` and `static/`)

- **Templates**: organized into `templates/base.html`, `templates/pages/` (`home`, `about`, `examples`, `privacy_notice`), and `templates/tools/` (`contour_creator`, `cloud_generator`, `viewer`, `neighbors`).
- **JavaScript**: modular Vanilla JS split into `static/js/core/` (`theme.js`, `toast.js`, `navbar.js`, `utils.js`) and `static/js/pages/`. Server-translated strings pass into JS safely as JSON inside `<script id="i18n-data" type="application/json">` using `| tojson`.
- **Styles**: Tailwind CSS compiled from `static/css/input.css` into `static/css/output.css` via `npm run build:css`, using class-based Light/Dark themes and `APP_VERSION` query cache-busting.

## Security invariants

- Path lookups pass through `resolve_safe_path` (`os.path.realpath` boundary checks) before reading or writing files.
- Language redirects validate destinations with `is_safe_redirect_url` to block open redirects.
- Matplotlib plotting acquires `PLOT_LOCK` around figure creation and closes figures inside `finally` blocks.
- Client notifications (`window.showToast`) use `textContent` instead of raw HTML string interpolation.

## Automated tests (`tests/`)

Run the full test suite from the project root:

```bash
pytest
```

The `tests/` directory verifies route status codes, security guards, contour segmentation and multi-format export, cloud generation bounds, viewer/neighbors handoffs, region isolation on singleton nodes, Babel `.po` completeness (`0` fuzzy and `0` empty), and cleanup expiration logic.
