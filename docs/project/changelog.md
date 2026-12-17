# Release Notes

Notable changes across versions of mGFD CloudGenerator follow Keep a Changelog and Semantic Versioning.

## v2.4.0 (2026-12-16)

### Added

- Shared security, coordinate-metrics, and thread-safe plotting utilities (`resolve_safe_path`, `resolve_existing_artifact`, `is_safe_redirect_url`, `PLOT_LOCK`)
- Healthcheck (`/health`) and pipeline handoff routes (`/load_existing_csv`, `/load_viewer_file`, `/recalculate_neighbors` with `source='example'`)
- Multi-format contour exports (`GeoJSON`, `SVG`, `DXF` alongside `CSV`), per-region geometric metrics, tolerance slider, and `.mgfd` JSON save/load in `ContourCreator`
- Shared 10-color categorical region palette (`Utils.REGION_COLORS`), floating region legend, and active `Colors` toggle in `NeighborsCalculator`
- Application Factory backend package (`cloudgen/`) with thin `app.py`, modular templates/JS, `.env.example`, `pyproject.toml`, 28-test `pytest` suite, and bilingual MkDocs Material documentation

### Changed

- Loaded `SECRET_KEY`, `PORT`, `FLASK_DEBUG`, `SCRIPT_NAME`, `FILE_CLEANUP_INTERVAL`, and `FILE_MAX_AGE` from environment variables, with non-root `appuser` and Gunicorn in Docker
- Replaced `O(N^2)` client spacing metrics in `CloudViewer` with spatial hashing and server `cKDTree` (`O(N log N)`), cached filtered base images across multi-seed strokes, and paused off-screen canvas animations
- Upgraded Python runtime dependencies to `mGFD 0.13.3`, `Werkzeug 3.1.9`, `gunicorn 27.0.1`, `opencv-python-headless 5.1.0.95`, `numpy 2.5.5`, and `shapely 2.2.0`, porting `render_neighbors_graph` into `cloudgen/services/neighbors.py`
- Cleaned prose, semantic HTML headings, emojis, and Spanish Babel translations across templates and docs

### Fixed

- Hardened `showToast` against XSS via DOM `textContent`, blocked path traversal and open redirects, added JSON `413` upload handling, fixed `_` (`gettext`) shadowing in route handlers, and sanitized `region_name` slugs
- Bound `density_multiplier` (`0.05`–`5.0`) and `nvec` (`1`–`100`), prevented duplicate canvas listeners across re-uploads, fixed `#normalizeCoords` and brush stroke scaling, and pinned Chart.js 4.4.7 with 1:1 aspect ratio

### Removed

- Removed dead templates, orphan `.pot` files, duplicated `docs/` team assets, 29 MB of unused `static/examples/*.svg` files, and unused `reduce_points_*` inputs

## v2.3.0 (2026-09-20)

- Added persistent Light/Dark mode toggle, toast notifications, and global loading overlays
- Fixed responsive navigation header overlap and bounding-box density scaling in `CloudGenerator`
- Redesigned Home, About, Examples, and Privacy Notice pages with Tailwind CSS and completed 100% EN/ES localization

## v2.2.0 (2026-09-16)

- Redesigned `CloudGenerator` into a two-step upload and configuration workspace backed by `mGFD` from PyPI
- Added Docker/Gunicorn support and subpath hosting via `SCRIPT_NAME`

## v2.0

- Introduced JSON `#i18n-data` localization, brush refinement over temporary selections, and node-retention controls in `ContourCreator`

## v1.0

- Initial modular Flask release with OpenCV Flood Fill, Vanilla JS interactive canvas, and CSV exports
