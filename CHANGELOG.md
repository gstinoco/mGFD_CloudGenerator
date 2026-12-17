# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [2.4.0] - 2026-12-16

### Added
- **Shared Core Utilities (`utils.py`)**: Extracted path-traversal protection (`resolve_safe_path`, `resolve_existing_artifact`), redirect validation (`is_safe_redirect_url`), parameter bounds, CSV/contour metrics (`compute_contour_metrics`), and thread-safe Matplotlib plotting (`PLOT_LOCK`) into a single module.
- **Healthcheck & Pipeline Handoff Endpoints**: Added `/health`, `/load_existing_csv` (ContourCreator -> CloudGenerator), `/load_viewer_file` (outputs and gallery examples -> CloudViewer), and `/recalculate_neighbors` (inline `nvec` recalculation without re-uploading).
- **Multi-Format Geometry Exports & Project Persistence**: Added `GeoJSON`, `SVG`, and `DXF` exports alongside `CSV` in ContourCreator, live area/perimeter/centroid metrics per region, tolerance slider, and `.mgfd` JSON project save/load.
- **UI & Visualization Controls**: Added `Send to CloudGenerator`, `Inspect in CloudViewer`, `Continue to Neighbors`, `Export SVG` (CloudViewer), `Colors` per-region node toggle and floating region legend in NeighborsCalculator backed by a shared 10-color palette across CloudViewer, NeighborsCalculator, and Matplotlib PNG/SVG exports, active `#printModeBtn`/`#colorModeBtn` styling, gallery `View` buttons, real upload progress bars, and `build:css` / `watch:css` npm scripts.
- **Automated Test Suite (`tests/`)**: Added a `pytest` test suite and `pyproject.toml` configuration covering path traversal, redirects, upload limits, contour segmentation/export, cloud generation, viewer/neighbors analysis, cleanup scheduler, and Babel `.po` catalog completeness; fixed `.gitignore` (`test_*`) so test modules remain tracked.
- **Repository Packaging (`cloudgen/`)**: Refactored the backend into an Application Factory package (`cloudgen/__init__.py`, `config.py`, `routes/`, `services/{detection,export,geometry,neighbors,security}.py`, `tasks/cleanup.py`) with a thin root `app.py` WSGI entrypoint, organized templates (`pages/`, `tools/`) and JS modules (`core/`, `pages/`), and added `.env.example`.
- **Bilingual Documentation Site (`docs/`, `mkdocs.yml`)**: Built a 16-page English/Spanish MkDocs Material documentation site matching `mGFD`, complete with real application screenshots, custom styles, MathJax support, partner institution cards, Open Graph and Twitter Card overrides (`docs/overrides/main.html`), optional `[docs]` extras in `pyproject.toml`, and a GitHub Pages deployment workflow (`.github/workflows/docs.yml`); completed the `Aula CIMNE-Morelia` partner tile in `templates/base.html`.
- **SEO & Social Metadata (`templates/`, `cloudgen/`, `og-image.png`)**: Added `1200 x 630` PNG social preview cards (`static/images/og-image.png`, `docs/assets/images/og-image.png`), per-page localized `<title>` and `meta description` blocks, dynamic canonical and social URLs resolved from request / `X-Forwarded-*` headers with an optional `SITE_URL` override (`config.py`, `.env.example`, `docker-compose.yml`), Open Graph and `summary_large_image` Twitter Cards, `SoftwareApplication` JSON-LD structured data, `/robots.txt`, and `/sitemap.xml`.
- **UI/UX & Accessibility Controls (`templates/`, `static/`, `translations/`)**: Added `JetBrains Mono` typography (`tailwind.config.js`, `base.html`), semantic `surface` and `brand` slate dark tokens (`#0B1120` / `#0F172A`), skip-to-content landmark (`#main-content`), unified `:focus-visible` outlines, active route pill (`aria-current="page"`) and high-contrast `EN | ES` switcher in `base.html`, `aria-expanded` / `Escape` handling in `navbar.js`, `Documentation` / `View Guide` links, mobile touch pan/pinch/tap star selection in `neighbors.js`, `.example-toggle-btn` and always-visible card action bars in `examples.html`, `<fieldset>` radio semantics in `cloud_generator.html`, and 7 translated Spanish catalog entries (`tests/test_routes_main.py`).

### Changed
- **Backend Architecture & Runtime Configuration**: Read `SECRET_KEY`, `PORT` (default `5000`), `FLASK_DEBUG`, `SCRIPT_NAME`, `FILE_CLEANUP_INTERVAL`, and `FILE_MAX_AGE` from environment variables; updated `Dockerfile` and `docker-compose.yml` to run as non-root `appuser` with named volumes, `FILE_CLEANUP_INTERVAL`, Gunicorn (`--workers 4 --threads 1`), and `/health` check; preserved hidden `.gitkeep` placeholders during `cleanup_old_files`.
- **Performance & Memory Safety**: Replaced `O(N^2)` client-side density calculation in `viewer.js` with spatial hashing and server-side `cKDTree` metrics (`O(N log N)`), eliminated recursive spread `...xs` bounds overflow in `neighbors.js`, cached filtered images across multi-seed strokes in `contour_modules/detection.py`, and paused the `home.html` Three.js animation loop when off-screen or under `prefers-reduced-motion`.
- **Docker & Localization**: Updated `.dockerignore` and `babel.cfg`, normalized multiline `_('...')` strings across Jinja templates, updated all `es` translations, updated `privacy_notice.html` retention terms to reflect the 60-minute cleanup cycle, and updated repository/institution links in `about.html`.
- **Brand Identity & Logo Family**: Replaced the raster `logo.webp` and `favicon.webp` brand assets with a vector SVG set matching the `mGFD` visual system (`icon.svg`, `icon-dark.svg`, `logo-light.svg`, `logo-dark.svg`, and transparent `logo.png` in `static/images/` and `docs/assets/images/`), added native light/dark theme switching in `templates/base.html`, `templates/pages/home.html`, `mkdocs.yml`, `docs/index*.md`, `docs/stylesheets/extra.css`, and `README.md`, rebuilt `static/css/output.css`, and refreshed the documentation screenshots.
- **Dependencies & Compatibility**: Upgraded `mGFD` (`0.13.3`), `Werkzeug` (`3.1.9`), `gunicorn` (`27.0.1`), `opencv-python-headless` (`5.1.0.95`), `numpy` (`2.5.5`), and `shapely` (`2.2.0`), upgraded transitive npm build dependencies in `package-lock.json` (`source-map-js` `1.3.0`, `postcss-selector-parser` `6.1.6`) via `npm audit fix`, and ported `render_neighbors_graph` into `analysis_modules/neighbors.py` for `mGFD 0.13.3` compatibility.

### Fixed
- **XSS, Path Traversal, and Upload Handling**: Switched `showToast` to DOM `textContent` construction, enforced `resolve_safe_path` on uploads/downloads and viewer/neighbors endpoints, sanitized exported `region_name` slugs, added JSON 413 error handling with `HTTPException` pass-through on upload routes, fixed `_` (`gettext`) shadowing in `contour.py` and `neighbors.py`, and fixed `.checkbox-modern` `peer-checked` state in `cloud_generator.html`.
- **Navigation, Canvas, and Theme Sync**: Fixed `navbar.js` outside-click detection inside nested menus, protected Matplotlib figure generation with `PLOT_LOCK`, bounded `density_multiplier` (`0.05`–`5.0`) and `nvec` (`1`–`100`), prevented duplicate canvas event listeners across re-uploads in `viewer.js` and `neighbors.js`, propagated `?example=` across `CloudViewer` -> `NeighborsCalculator` (`source='example'` in `/recalculate_neighbors`), and wired `themechange` events to canvas redraws and BibTeX copy feedback.
- **Responsive Layout & Mobile Workspace Fixes**: Added `scroll-mt-28` to `#resultSection` and upload sections so the fixed floating navbar no longer obscures toolbars or KPI cards on auto-scroll; added `.tooltip-bottom` and removed card-level `overflow-hidden` so `CloudViewer` toolbar tooltips stay unclipped; separated `NeighborsCalculator` region legend and metrics HUD above `#canvasContainer` on mobile with `whitespace-nowrap` on `n =`; fixed `NeighborsCalculator` Bento row clipping on mobile (`auto-rows-auto md:auto-rows-[320px]`) and stretched-link card targets; compacted tool and informational page headers so upload zones appear above the fold on desktop; and aligned `Participating Institutions` cards in `about.html` with footer sponsor cards.
- **Editorial Prose, Heading Semantics, and Localization**: Replaced flagged marketing terms across `README.md`, `CHANGELOG.md`, and Jinja templates, fixed semantic HTML heading hierarchies (`h1` through `h4`) with matching JS error-heading selectors, removed decorative emojis and repeated horizontal dividers from `README.md`, and updated the Spanish Babel catalog in `translations/es/LC_MESSAGES/messages.po`.
- **Contour & Cloud Generation Edge Cases**: Restored `#normalizeCoords` toggle wiring in `contour_creator.js`, fixed single-point brush strokes and brush stroke scaling, stripped whitespace on CSV headers in `_analyze_contour_csv`, and pinned Chart.js to `4.4.7` with dynamic bounding-box aspect preservation.

### Removed
- **Dead Files & Unused Code**: Removed unused `templates/test_jinja.py`, `static/js/examples.js`, orphan root `messages.pot`, and unused `reduce_points_*` form inputs and server flags.
- **Duplicate & Unused Assets**: Removed duplicated `docs/` brand/team images (pointing README directly to `static/images/`), unused images (`favicon.png`, `logo_w.webp`, `siiia.webp`, `siiia_b.webp`, `logo.webp`, `favicon.webp`, empty SVG placeholders), and 29 MB of unused `static/examples/*_cloud.svg` files.

## [2.3.0] - 2026-09-20

### Added
- **Native Light/Dark Mode:** Introduced a persistent and interactive theme toggle allowing users to switch between a premium dark aesthetic and a clean, "Apple Minimalist" light mode.
- **Modern Notification System:** Replaced intrusive browser alerts with sleek, non-blocking Toast notifications across all core tools.
- **Asynchronous Feedback:** Added global loading overlays and spinners to provide immediate, clear visual feedback during computationally heavy operations.

### Fixed
- **Responsive Header Layout:** Fixed an issue where navigation links overlapped the brand logo between 1024px and 1460px by switching to a fluid layout, adapting font sizes, and adjusting the hamburger menu breakpoint to `1280px` (`xl`).
- **CloudGenerator Node Density:** Resolved a severe logic flaw where generated clouds were always extremely dense. The `cloud_size` is now computed explicitly based on the domain's bounding box instead of the proximity of contour pixels, correctly respecting the "Node density" user preference.

### Changed
- **Global UI/UX Overhaul:** Re-engineered the entire application interface (Home, ContourCreator, CloudGenerator, CloudViewer, and NeighborsCalculator) using Tailwind CSS to deliver a cohesive, modern, and responsive user experience.
- **Informational Pages Redesign:** Rebuilt the About, Examples, and Privacy Notice pages using a glassmorphic aesthetic and responsive grid layouts, adapting them perfectly to both light and dark themes.
- **Privacy & Compliance:** Substantially updated the Privacy Notice to explicitly outline compliance with international data protection frameworks (LFPDPPP, GDPR, ARCO rights) and AI model usage policies.
- **Internationalization (i18n):** Achieved 100% translation coverage for English and Spanish, resolving missing text nodes and modernizing the language selection dropdown.

### Technical & Architecture
- **CSS Architecture:** Migrated from monolithic, hardcoded legacy CSS files to a utility-first architecture utilizing semantic design tokens.
- **Cache-Busting Mechanism:** Implemented a global versioning strategy (`APP_VERSION`) to automatically invalidate stale browser caches for static assets upon new releases.
## [2.2.0] - 2026-09-16
### Changed
- **CloudGenerator UI Redesign**: Completely overhauled the workspace layout to match the ContourCreator workflow. Implemented a two-step process: Upload/Format card first, followed by a full-width Configuration Workspace upon successful upload.
- **CloudGenerator Forms Fix**: Reverted generic generated options form to match the actual original backend variables (`regionesInsideOption`, `generationMethodOption`, `densityMultiplierOption`) maintaining the new Bento-grid UI.
- **CloudGenerator State Fix**: Fixed bug preventing the transition from Upload state to Options state by using correct IDs and classes instead of deprecated inline styles.


### Added
- Integration with the core `mGFD` library for mathematical algorithms and spatial data structures.
- Interactive cloud visualization canvas and expanded region management UI.
- Localized UI strings (i18n support) with translation templates.
- Personal ROADMAP and local CHANGELOG.
- Custom agent rules, documentation, and core design/UI skills configured in `.agents`.
- Proper registration of `main` module within `routes/__init__.py` to handle root level endpoints correctly.

### Changed
- Implemented modular blueprints and introduced base template inheritance for the Flask application.
- Upgraded contour smoothing to support precise point-count control.
- Improved contour accuracy using `CHAIN_APPROX_NONE` and replaced Douglas-Peucker with equidistant sampling.
- Reduced cloud data storage size and regenerated visualization assets for all examples.
- Refactored `cloud_modules/` logic into separated and specialized directories (`analysis_modules/` and `contour_modules/`).
- Standardized inline comments in all `routes/` modules (`cloud.py`, `contour.py`, `main.py`, `neighbors.py`, `viewer.py`) with highly descriptive and meaningful messages.
- Updated file clean-up daemon and logging definitions in `app.py` to match the project's new commenting conventions.
- Improved serialization process in `routes/viewer.py` and `routes/neighbors.py` to safely handle JSON serialization of `numpy.ndarray` objects by converting them to native python lists (`.tolist()`).

### Removed
- Removed the deprecated `cloud_modules/` directory completely from the repository root.
- Cleaned up obsolete temporary scratch and formatting scripts (e.g., `format_all.py`, `check_comments.py`, `fix_syntax.py`) from the workspace.
- Removed deprecated region card rendering logic and placeholder scripts.
- Removed `vercel.json`, `.vercelignore`, and all Vercel serverless environment bindings in `app.py`, as the project exceeds AWS Lambda limits and is moving to containerized PaaS/VPS hosting.

### Fixed
- Fixed `ModuleNotFoundError: No module named 'cloud_modules.data_processing'` in `routes/viewer.py` by pointing to the newly refactored `read_cloud_data` function in `analysis_modules.neighbors`.
- Fixed `ValueError: The truth value of an array with more than one element is ambiguous` in `routes/viewer.py` when verifying NumPy arrays in boolean logic statements (now checks `if points is None or len(points) == 0`).
- Fixed HTTP 404 error on the homepage (`/`) by correcting the empty `main_bp` blueprint registration in `routes/__init__.py`.

### Security
- Upgraded `Werkzeug` to `3.1.8` to patch a Dependabot security alert (`safe_join()` vulnerability on Windows).

### Dependencies
- Upgraded `Flask` to `3.1.3`.
- Upgraded `opencv-python-headless` to `5.0.0.93`.
- Upgraded `numpy` to `2.5.3`.
- Upgraded `scipy` to `1.18.1`.
- Upgraded `matplotlib` to `3.11.2`.
