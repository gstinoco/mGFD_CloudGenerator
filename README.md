# mGFD CloudGenerator 2.4

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="static/images/logo-dark.svg">
  <img src="static/images/logo-light.svg" alt="mGFD CloudGenerator logo" width="520" style="margin: 20px 0;">
</picture>

[![GitHub](https://img.shields.io/badge/GitHub-Repository-black.svg?style=for-the-badge&logo=github)](https://github.com/gstinoco/mGFD_CloudGenerator) [![Documentation](https://img.shields.io/badge/Docs-GitHub_Pages-0284C7?style=for-the-badge&logo=materialformkdocs&logoColor=white)](https://gstinoco.github.io/mGFD_CloudGenerator/) [![Docker](https://img.shields.io/badge/Docker-Ready-2496ED.svg?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com/) [![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-38B2AC?style=for-the-badge&logo=tailwind-css&logoColor=white)](https://tailwindcss.com/) [![Python](https://img.shields.io/badge/Python-3.12+-blue.svg?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/downloads/) [![Flask](https://img.shields.io/badge/Flask-3.1.3-000000.svg?style=for-the-badge&logo=flask)](https://flask.palletsprojects.com/) [![OpenCV](https://img.shields.io/badge/OpenCV-5.1.0-red.svg?style=for-the-badge&logo=opencv)](https://opencv.org/) [![NumPy](https://img.shields.io/badge/NumPy-2.5.5-013243.svg?style=for-the-badge&logo=numpy)](https://numpy.org/) [![SciPy](https://img.shields.io/badge/SciPy-1.18.1-8CAAE6.svg?style=for-the-badge&logo=scipy)](https://scipy.org/) [![mGFD](https://img.shields.io/badge/mGFD-0.13.3-8A2BE2.svg?style=for-the-badge)](https://pypi.org/project/mGFD/) [![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](https://opensource.org/licenses/MIT)

**Web platform for generating 2D unstructured point clouds for meshless mGFD workflows**

*From images to contours to classified point clouds, with visualization and neighbor analysis*

> **New in v2.4**: Pipeline handoffs between modules (`ContourCreator` -> `CloudGenerator` -> `CloudViewer` -> `NeighborsCalculator`), multi-format contour export (`CSV`, `GeoJSON`, `SVG`, `DXF`), interactive `CloudViewer` with density metrics and SVG download, JSON project save/load in `ContourCreator`, WebP image support, path-traversal and JSON hardening, `/health` endpoint, and an automated `pytest` suite.

</div>

## Quick Navigation

<div align="center">
  <a href="https://malla.umich.mx/CloudGenerator/"><img src="https://img.shields.io/badge/Live_Demo-brightgreen?style=for-the-badge" alt="Live Demo" style="margin: 4px;"></a>
  <a href="https://gstinoco.github.io/mGFD_CloudGenerator/"><img src="https://img.shields.io/badge/Documentation-0284C7?style=for-the-badge" alt="Documentation" style="margin: 4px;"></a>
  <a href="CHANGELOG.md"><img src="https://img.shields.io/badge/Changelog-gray?style=for-the-badge" alt="Changelog" style="margin: 4px;"></a>
  <a href="#quick-start--usage-workflows"><img src="https://img.shields.io/badge/Quick_Start-green?style=for-the-badge" alt="Quick Start" style="margin: 4px;"></a>
  <a href="#installation--setup"><img src="https://img.shields.io/badge/Install-blue?style=for-the-badge" alt="Install" style="margin: 4px;"></a>
  <a href="#project-architecture--data-storage"><img src="https://img.shields.io/badge/Architecture_&_Data-blue?style=for-the-badge" alt="Architecture" style="margin: 4px;"></a>
  <a href="#mathematical-model"><img src="https://img.shields.io/badge/Mathematical_Model-purple?style=for-the-badge" alt="Model" style="margin: 4px;"></a>
  <a href="#performance-benchmarks"><img src="https://img.shields.io/badge/Benchmarks-purple?style=for-the-badge" alt="Benchmarks" style="margin: 4px;"></a>
  <a href="#visualizations"><img src="https://img.shields.io/badge/Visualizations-purple?style=for-the-badge" alt="Visualizations" style="margin: 4px;"></a>
</div>

## Table of Contents
- [Overview](#overview)
- [Features](#features)
- [Installation & Setup](#installation--setup)
- [Quick Start & Usage Workflows](#quick-start--usage-workflows)
- [Visualizations](#visualizations)
- [API Documentation](#api-documentation)
- [Data Formats](#data-formats)
- [Project Architecture & Data Storage](#project-architecture--data-storage)
- [Mathematical Model](#mathematical-model)
- [Performance Benchmarks](#performance-benchmarks)
- [Contributing](#contributing)
- [Research Team](#research-team)
- [Institutional Partners & Acknowledgments](#institutional-partners--acknowledgments)
- [Scientific References](#scientific-references)
- [Citation & License](#citation--license)
- [Contact & Support](#contact--support)
- [FAQ](#faq)

## Overview

**mGFD CloudGenerator 2.4** is a Flask-based web platform that converts **images -> contours -> classified point clouds** designed for **meshless Generalized Finite Differences (mGFD)** workflows. It supports Light/Dark themes, English/Spanish localization, contour extraction, multi-region management, point cloud generation, interactive node inspection, and neighbor analysis.

> **Live demo:** **https://malla.umich.mx/CloudGenerator/**

### Key Capabilities
- **ContourCreator**: Single-click region detection (Flood Fill), interactive refinement, brush editing, and optional GrabCut.
- **CloudGenerator**: Regular (grid-like) and Natural (Poisson disk sampling) distributions, adaptive density multiplier, and multi-region hole support.
- **CloudViewer**: Upload a CSV (contours or clouds) or open generated datasets directly, inspect spatial density metrics, and download SVG plots or CSV exports.
- **NeighborsCalculator**: Compute k-nearest neighbors constrained by region boundaries (cKDTree-based).
- **Export & Reproducibility**: Standardized CSV formats + verification on export for integrity.
- **UI & UX**: Native Light/Dark Mode toggle, asynchronous Toast notifications, Cache-Busting mechanism, and global loading overlays.
- **Production-Ready**: Fully Dockerized to ensure consistent execution environments and bypass complex OS-level scientific dependencies.

### Typical Applications

| Field | Application | Use Case |
|-------|-------------|----------|
| **Computational Fluid Dynamics** | Irregular domains | Node generation for complex geometries |
| **Structural Engineering** | Stress analysis | Point sets for meshless discretization |
| **Heat Transfer** | Interface problems | Multi-region clouds with internal boundaries |
| **Environmental Modeling** | Geography-driven domains | Contour-driven discretization from maps |
| **Biomedical Engineering** | Organ shapes | Point cloud generation from silhouettes |

## Features

### ContourCreator
- **One-click region detection** based on `cv2.floodFill` (fast and interactive).
- **Adaptive tolerance** using local texture statistics for consistent segmentation.
- **Positive/negative seed refinement** for add/subtract workflows.
- **Brush editing** to manually correct masks and boundaries.
- **Equidistant Contour Sampling**: Uniform node spacing along complex boundaries with real-time area, perimeter, and centroid metrics.
- **Project save/load & Multi-format Export**: Save/reload `.mgfd` JSON projects and export single or multi-region contours as CSV, GeoJSON, SVG, or DXF.

### CloudGenerator
- **Regular Distribution**: uniform grid-style generation inside polygonal regions.
- **Natural Distribution**: Poisson disk sampling for organic point spacing.
- **Adaptive Density**: dynamic bounding-box scaling with bounded density multiplier (`0.05`–`5.0`).
- **Topological Fallbacks**: guaranteed interior node placement via representative points to prevent mathematically empty sub-domains.
- **Pipeline Handoff**: load contour outputs directly from `ContourCreator`, inspect clouds in `CloudViewer`, or jump straight to `NeighborsCalculator`.
- **Multi-region support**: main region + interior regions (holes) handled explicitly.
- **Node classification** written to CSV (`boundary`, `interior`, and region-aware classes).

### CloudViewer
- **Contour & Cloud CSVs**: Supports both contour (`x,y` / `x,y,region`) and classified cloud CSVs, plus direct inspection from gallery examples and `CloudGenerator`.
- **Interactive Canvas & Spatial Metrics**: Zoom, pan, node inspection, SVG export, and $O(N \log N)$ nearest-neighbor density metrics.

### NeighborsCalculator
- **Region-constrained neighbor search** (no cross-region connections).
- **Efficient KD-tree implementation** via `scipy.spatial.cKDTree`.

## Installation & Setup

### System Requirements

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| **Python** | 3.12+ | 3.13+ |
| **RAM** | 4 GB | 8 GB+ |
| **CPU** | 2 cores | 4+ cores |
| **Storage** | 1 GB | 5 GB+ (if generating large datasets) |
| **OS** | Windows/Linux/macOS | Linux (recommended for deployments) |

### Dependencies

```python
# Web framework
Flask==3.1.3
Werkzeug==3.1.9

# Computer vision / geometry
opencv-python-headless==5.1.0.95
shapely==2.2.0

# Scientific computing
numpy==2.5.5
scipy==1.18.1
matplotlib==3.11.2

# Mathematical algorithms for generating clouds
mGFD==0.13.3
```

### Quick Installation

```bash
# Method 1: Direct installation
git clone https://github.com/gstinoco/mGFD_CloudGenerator.git
cd mGFD_CloudGenerator
pip install -r requirements.txt

# Method 2: Virtual environment (recommended)
python -m venv cloudgen_env
source cloudgen_env/bin/activate  # On Windows: cloudgen_env\Scripts\activate
pip install -r requirements.txt
```

### Docker Deployment (Production)

For a production-ready environment avoiding OS-level dependency conflicts (especially with OpenCV and PyVista/VTK), use Docker:

```bash
git clone https://github.com/gstinoco/mGFD_CloudGenerator.git
cd mGFD_CloudGenerator

# Build and start the container in detached mode
docker compose up -d --build

# The application will be available at http://localhost:8000
# To view logs: docker compose logs -f
# To stop the application: docker compose down
```

### Installation Verification & Tests

```bash
python -c "import flask, cv2, numpy, scipy, shapely, matplotlib; print('Installation OK')"
python app.py

# Run automated test suite
pip install pytest
pytest -v
```

Configuration environment variables:
- `PORT` (default `5000`), `SECRET_KEY`, `FLASK_DEBUG`, `SCRIPT_NAME` (subpath deployments), `FILE_CLEANUP_INTERVAL`, `FILE_MAX_AGE`.

Local server default:
- `http://127.0.0.1:5000/`

## Quick Start & Usage Workflows

<div align="center">

*Practical workflows for the mGFD CloudGenerator toolset.*

</div>

### Getting Started
1. **Run the server**: 
   - **Local**: `python app.py` (opens at `http://127.0.0.1:5000/`)
   - **Docker**: `docker compose up -d` (opens at `http://localhost:8000/`)
2. **General Workflow**: **ContourCreator** -> export contours CSV -> **CloudGenerator** -> export cloud CSV + PNG/SVG -> optional **NeighborsCalculator**.

### ContourCreator (Image -> Contours)
- **1) Upload**: Upload an image (`PNG`, `JPG`, `JPEG`, `GIF`, `BMP`, `WebP`). Max request size is **16 MB**.
- **2) Detect**: Click inside a region to extract it with Flood Fill (adjustable tolerance slider).
- **3) Refine**: Use positive/negative seeds and brush tools to add/remove pixels from the mask.
- **4) Export or Continue**: Save `.mgfd` projects, export to CSV/GeoJSON/SVG/DXF, or send contours straight to **CloudGenerator**.

### CloudGenerator (Contours CSV -> Classified Cloud)
- **1) Upload CSV**: Upload a contour CSV (`x,y,region` recommended for multi-region) or continue from ContourCreator.
- **2) Choose method**: **Regular** (grid-like) or **Natural** (Poisson disk sampling) with adjustable density multiplier.
- **3) Options**: Toggle interior point generation inside internal regions (holes).
- **4) Outputs**: Download **CSV** (`x,y,region,classification`), **Images** (`.png` and `.svg`), or open in **CloudViewer** / **NeighborsCalculator**.

### CloudViewer (CSV -> Visualization)
- **1) Upload CSV**: Upload a contour or cloud CSV, or open one from **Examples** or **CloudGenerator**.
- **2) Inspect**: View point counts, spatial density metrics, and download SVG/CSV exports.

### NeighborsCalculator (Cloud CSV -> Neighbors)
- **1) Upload Cloud CSV**: Upload a cloud CSV containing `x,y,region,classification` or continue from **CloudGenerator**.
- **2) Set k**: Select the number of neighbors (`nvec`, `1`–`100`, default `9`) and recalculate interactively.
- **3) Compute**: Neighbors are computed within each region only (no cross-region links), producing CSV, PNG, and SVG outputs.

## Visualizations

### Examples Gallery

The repository includes sample inputs and outputs under [static/examples/](static/examples/).

<div align="center">

<div align="center">
  <b>Balkhash</b><br/>
  <img src="static/examples/Balkhash.png" alt="Balkhash input" width="250" style="margin-right: 10px;">
  <img src="static/examples/Balkhash_cloud.png" alt="Balkhash cloud" width="250"><br/>
  <a href="static/examples/Balkhash_contours.csv"><code>Balkhash_contours.csv</code></a> • <a href="static/examples/Balkhash_cloud.csv"><code>Balkhash_cloud.csv</code></a>
  <br/><br/><br/>
  
  <b>Caspio</b><br/>
  <img src="static/examples/Caspio.png" alt="Caspio input" width="250" style="margin-right: 10px;">
  <img src="static/examples/Caspio_cloud.png" alt="Caspio cloud" width="250"><br/>
  <a href="static/examples/Caspio_contours.csv"><code>Caspio_contours.csv</code></a> • <a href="static/examples/Caspio_cloud.csv"><code>Caspio_cloud.csv</code></a>
  <br/><br/><br/>

  <b>Titicaca</b><br/>
  <img src="static/examples/Titicaca.png" alt="Titicaca input" width="250" style="margin-right: 10px;">
  <img src="static/examples/Titicaca_cloud.png" alt="Titicaca cloud" width="250"><br/>
  <a href="static/examples/Titicaca_contours.csv"><code>Titicaca_contours.csv</code></a> • <a href="static/examples/Titicaca_cloud.csv"><code>Titicaca_cloud.csv</code></a>
</div>

</div>

> Tip: Use these CSV files in CloudViewer/CloudGenerator to reproduce the example outputs.

## API Documentation

The application exposes REST endpoints used by the web UI. All endpoints return JSON (except file downloads).

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/health` | GET | Healthcheck status (`status`, `version`) |
| `/upload` | POST | Upload an image (`PNG/JPG/GIF/BMP/WebP`) for ContourCreator |
| `/detect_region` | POST | One-click region detection (Flood Fill) |
| `/interactive_segmentation` | POST | Multi-seed segmentation (add/subtract) |
| `/grabcut_segmentation` | POST | Optional GrabCut segmentation |
| `/refine_with_brush` | POST | Apply brush strokes to refine the mask |
| `/export_single_region` | POST | Export one region (`csv`, `geojson`, `svg`, or `dxf`) |
| `/save_all_coordinates` | POST | Export multiple regions (`csv`, `geojson`, `svg`, or `dxf`) |
| `/upload_csv` | POST | Upload contour CSV for CloudGenerator |
| `/load_existing_csv` | POST | Load a generated contour CSV into CloudGenerator |
| `/generate_cloud` | POST | Generate cloud (Regular distribution) |
| `/generate_cloud_natural` | POST | Generate cloud (Natural distribution) |
| `/upload_viewer` | POST | Upload contour or cloud CSV for CloudViewer |
| `/load_viewer_file` | POST | Load an output or gallery example CSV in CloudViewer |
| `/upload_neighbors` | POST | Upload cloud CSV and compute neighbors (`CSV`, `PNG`, `SVG`) |
| `/recalculate_neighbors` | POST | Recompute neighbors on an uploaded cloud with a new `nvec` |
| `/download/<filename>` | GET | Download generated files from the output folder |

## Data Formats

### Contours CSV (exported by ContourCreator)

Minimal format (single region):

```csv
x,y
0.1234,0.5678
0.1240,0.5681
...
```

Recommended format (multi-region / holes):

```csv
x,y,region
0.1234,0.5678,1
0.1240,0.5681,1
...
```

All coordinates are normalized to the `[0,1] × [0,1]` range (with Y-axis inversion from image coordinates to Cartesian coordinates).

### Cloud CSV (exported by CloudGenerator)

```csv
x,y,region,classification
0.1234,0.5678,1,boundary
0.2222,0.3333,1,interior
...
```

## Project Architecture & Data Storage

```
mGFD_CloudGenerator/
├── app.py                                  # Thin WSGI/CLI entrypoint (create_app)
├── pyproject.toml                          # Project metadata, pytest & ruff config
├── requirements.txt                        # Python runtime dependencies
├── .env.example                            # Environment variable template
│
├── cloudgen/                               # Core Flask application package
│   ├── __init__.py                         # Application Factory (create_app)
│   ├── config.py                           # Runtime config & parameter bounds
│   ├── routes/                             # Modular HTTP Blueprints
│   ├── services/                           # Detection, geometry, export, neighbors, security
│   └── tasks/                              # Background upload/output cleanup scheduler
│
├── templates/                              # Jinja2 HTML (base.html, pages/, tools/)
├── static/                                 # Tailwind CSS, js/{core,pages}, images/, examples/
├── translations/                           # Flask-Babel i18n catalogs (en/es)
└── tests/                                  # Automated pytest test suite
```

### Runtime Directories (Local Mode)

The server automatically creates these folders to manage data during operation:
- `uploads/`: Temporary uploaded images and CSV files.
- `output/`: Generated CSV, PNG, and SVG artifacts.

**Typical Output Artifacts**:
- Contours: `<region_name>_<timestamp>.csv`
- Clouds: `<input>_cloud_<timestamp>.csv`

> **Note**: The server periodically runs automatic cleanup on `uploads/` and `output/` to prevent disk growth.

## Mathematical Model

mGFD CloudGenerator is a preprocessing tool, but several steps are driven by simple, explicit mathematical mappings and geometric algorithms.

### Coordinate System & Normalization

ContourCreator works in **normalized coordinates** and exports points to the Cartesian-like convention used by mGFD workflows.

| Concept | UI / Image Space | Exported Space |
|--------|-------------------|----------------|
| Range | $[0,1] \times [0,1]$ (normalized canvas) | $[0,1] \times [0,1]$ |
| Origin | top-left | bottom-left |
| Y axis | downwards | upwards (inverted) |

The export transformation applied to each point is:

$$x' = \mathrm{clip}(x \cdot s_x, 0, 1), \quad y' = \mathrm{clip}((1 - y) \cdot s_y, 0, 1)$$

Where $(s_x, s_y)$ are scaling factors derived from the source image size:

| Scaling method | $s_x$ | $s_y$ | Notes |
|---------------|------:|------:|------|
| preserve_aspect_ratio (default) | $w/\\max(w,h)$ | $h/\\max(w,h)$ | Preserves aspect ratio in a unit square |
| stretch | $1$ | $1$ | Stretches to fill the unit square |
| custom | user-defined | user-defined | Direct overrides |

### Point-Cloud Generation (Regular vs Natural)

Given a set of polygonal contours (optionally multiple regions), CloudGenerator produces boundary and interior nodes:

| Method | Strategy | Typical use |
|--------|----------|-------------|
| Regular Distribution | grid-like sampling inside the polygon | structured clouds, fast generation |
| Natural Distribution | Poisson disk sampling (minimum-distance constraint) | more organic spacing, avoids grid artifacts |

Nodes are exported with metadata:
- `region`: integer region ID (Region 1 is the outer domain; Regions 2+ are interior holes when enabled).
- `classification`: `boundary` or `interior` (used by downstream mGFD pipelines).

### Neighbor Model (Region-Constrained kNN)

Neighbor computation is performed **per region** using a KD-tree search. This prevents cross-region connectivity that would be invalid for disconnected domains or holes.



## Performance Benchmarks

The application is designed for interactive workloads and scales well for typical mGFD preprocessing sizes. Exact runtimes depend on hardware, point counts, and geometry complexity.

### Scaling Overview

| Stage | Core operation | Typical scaling |
|-------|----------------|-----------------|
| Segmentation | Flood Fill / interactive refinement | ~ proportional to affected pixels |
| Cloud generation (Regular) | grid sampling + polygon checks | ~ proportional to generated points |
| Cloud generation (Natural) | Poisson disk sampling | ~ proportional to generated points (higher constant) |
| Neighbors | KD-tree kNN per region | ~ $O(n \log n)$ per region |
| Visualization/Export | CSV + PNG/SVG | ~ proportional to points |

## Contributing

<div align="center">

### Contribute to the Project
*Bug reports, feature requests, and pull requests are welcome*

[![Issues](https://img.shields.io/github/issues/gstinoco/mGFD_CloudGenerator?style=flat-square)](https://github.com/gstinoco/mGFD_CloudGenerator/issues)
[![Pull Requests](https://img.shields.io/github/issues-pr/gstinoco/mGFD_CloudGenerator?style=flat-square)](https://github.com/gstinoco/mGFD_CloudGenerator/pulls)

</div>

### Bug Reports
1. **Search existing issues**: Check if the bug has already been reported
2. **Create a detailed report**: Include steps to reproduce and expected vs actual behavior
3. **Provide context**: Operating system, Python version, browser, and relevant parameters (image size, regions, method)

### Feature Requests
1. **Describe the feature**: Clear and concise description of the proposed functionality
2. **Justify the need**: Explain how it benefits research, reproducibility, or usability
3. **Provide examples**: Use cases, expected inputs/outputs, and acceptance criteria

### Code Contributions

```bash
git clone https://github.com/gstinoco/mGFD_CloudGenerator.git
cd mGFD_CloudGenerator

python -m venv dev_env
source dev_env/bin/activate  # On Windows: dev_env\Scripts\activate
pip install -r requirements.txt

git checkout -b feature/your-feature-name
```

## Research Team

<div align="center">

### Meet the Team
*Researchers, students, and collaborators advancing meshless computational methods*

<br>

</div>

### Core Researchers

<table align="center" width="100%" cellspacing="0" cellpadding="8">
  <thead>
    <tr>
      <th align="center" width="140"></th>
      <th align="left">Researcher</th>
      <th align="left">Affiliation</th>
      <th align="left">Contact</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td align="center" width="140">
        <img src="static/images/team/gtinoco.webp" alt="Dr. Gerardo Tinoco-Guerrero" width="100" height="100" style="border-radius: 50%; border: 3px solid #38B2AC;">
      </td>
      <td>
        <b>Dr. Gerardo Tinoco-Guerrero</b><br/>
        <sub>Ph.D. in Physical Engineering Sciences</sub>
      </td>
      <td>
        <a href="http://www.siiia.com.mx"><img alt="SIIIA MATH" src="https://img.shields.io/badge/SIIIA_MATH-0B1B3A?style=for-the-badge"></a><br/>
        <a href="http://www.umich.mx"><img alt="UMSNH" src="https://img.shields.io/badge/UMSNH-1A3A6B?style=for-the-badge"></a>
      </td>
      <td>
        <a href="mailto:gerardo.tinoco@umich.mx"><img alt="Email" src="https://img.shields.io/badge/Email-blue?style=for-the-badge"></a><br/>
        <a href="https://orcid.org/0000-0003-3119-770X"><img alt="ORCID" src="https://img.shields.io/badge/ORCID-0000--0003--3119--770X-green?style=for-the-badge&logo=orcid"></a><br/>
        <a href="https://www.researchgate.net/profile/Gerardo-Tinoco-Guerrero"><img alt="ResearchGate" src="https://img.shields.io/badge/ResearchGate-teal?style=for-the-badge&logo=researchgate"></a>
      </td>
    </tr>
    <tr>
      <td align="center" width="140">
        <img src="static/images/team/jagt.webp" alt="Dr. J. Alberto Guzmán-Torres" width="100" height="100" style="border-radius: 50%; border: 3px solid #38B2AC;">
      </td>
      <td>
        <b>Dr. J. Alberto Guzmán-Torres</b><br/>
        <sub>Ph.D. in Physical Engineering Sciences</sub>
      </td>
      <td>
        <a href="http://www.siiia.com.mx"><img alt="SIIIA MATH" src="https://img.shields.io/badge/SIIIA_MATH-0B1B3A?style=for-the-badge"></a><br/>
        <a href="http://www.umich.mx"><img alt="UMSNH" src="https://img.shields.io/badge/UMSNH-1A3A6B?style=for-the-badge"></a>
      </td>
      <td>
        <a href="mailto:jose.alberto.guzman@umich.mx"><img alt="Email" src="https://img.shields.io/badge/Email-blue?style=for-the-badge"></a><br/>
        <a href="https://orcid.org/0000-0002-9309-9390"><img alt="ORCID" src="https://img.shields.io/badge/ORCID-0000--0002--9309--9390-green?style=for-the-badge&logo=orcid"></a><br/>
        <a href="https://www.researchgate.net/profile/Jose-Guzman-Torres"><img alt="ResearchGate" src="https://img.shields.io/badge/ResearchGate-teal?style=for-the-badge&logo=researchgate"></a>
      </td>
    </tr>
    <tr>
      <td align="center" width="140">
        <img src="static/images/team/dmota.webp" alt="Dr. Francisco J. Domínguez-Mota" width="100" height="100" style="border-radius: 50%; border: 3px solid #38B2AC;">
      </td>
      <td>
        <b>Dr. Francisco J. Domínguez-Mota</b><br/>
        <sub>Ph.D. in Mathematical Sciences</sub>
      </td>
      <td>
        <a href="http://www.siiia.com.mx"><img alt="SIIIA MATH" src="https://img.shields.io/badge/SIIIA_MATH-0B1B3A?style=for-the-badge"></a><br/>
        <a href="http://www.umich.mx"><img alt="UMSNH" src="https://img.shields.io/badge/UMSNH-1A3A6B?style=for-the-badge"></a>
      </td>
      <td>
        <a href="mailto:francisco.mota@umich.mx"><img alt="Email" src="https://img.shields.io/badge/Email-blue?style=for-the-badge"></a><br/>
        <a href="https://orcid.org/0000-0001-6837-172X"><img alt="ORCID" src="https://img.shields.io/badge/ORCID-0000--0001--6837--172X-green?style=for-the-badge&logo=orcid"></a><br/>
        <a href="https://www.researchgate.net/profile/Francisco-Dominguez-Mota"><img alt="ResearchGate" src="https://img.shields.io/badge/ResearchGate-teal?style=for-the-badge&logo=researchgate"></a>
      </td>
    </tr>
  </tbody>
</table>

### Collaborators & Alumni

<table align="center" width="100%" cellspacing="0" cellpadding="8">
  <thead>
    <tr>
      <th align="center" width="140"></th>
      <th align="left">Researcher</th>
      <th align="left">Contact & Profiles</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td align="center" width="140">
        <img src="static/images/team/harias.webp" alt="Dr. Heriberto Arias-Rojas" width="100" height="100" style="border-radius: 50%; border: 3px solid #CA6702;">
      </td>
      <td>
        <b>Dr. Heriberto Arias-Rojas</b><br/>
        <sub>Ph.D. in Physical Engineering Sciences</sub><br/>
        <br/>
        <img alt="Collaborator" src="https://img.shields.io/badge/Collaborator-CA6702?style=for-the-badge">
      </td>
      <td>
        <a href="mailto:heriberto.arias@umich.mx"><img alt="Email" src="https://img.shields.io/badge/Email-blue?style=for-the-badge"></a><br/>
        <a href="https://orcid.org/0000-0002-7641-8310"><img alt="ORCID" src="https://img.shields.io/badge/ORCID-0000--0002--7641--8310-green?style=for-the-badge&logo=orcid"></a>
      </td>
    </tr>
    <tr>
      <td align="center" width="140">
        <img src="static/images/team/gpj.webp" alt="Gabriela Pedraza-Jimenez" width="100" height="100" style="border-radius: 50%; border: 3px solid #2E8B57;">
      </td>
      <td>
        <b>Gabriela Pedraza-Jimenez</b><br/>
        <sub>Ph.D. in Physical Engineering Sciences</sub><br/>
        <br/>
        <img alt="Alumni" src="https://img.shields.io/badge/Alumni-2E8B57?style=for-the-badge">
      </td>
      <td>
        <a href="mailto:2220157h@umich.mx"><img alt="Email" src="https://img.shields.io/badge/Email-blue?style=for-the-badge"></a>
      </td>
    </tr>
  </tbody>
</table>

### Students

<table align="center" width="100%" cellspacing="0" cellpadding="8">
  <thead>
    <tr>
      <th align="center" width="120"></th>
      <th align="left">Student</th>
      <th align="left">Program</th>
      <th align="left">Contact</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td align="center" width="120">
        <img src="static/images/team/eci.webp" alt="Eli Chagolla-Inzunza" width="80" height="80" style="border-radius: 50%; border: 2px solid #8CAAE6;">
      </td>
      <td><b>Eli Chagolla-Inzunza</b></td>
      <td><img alt="Ph.D. Candidate" src="https://img.shields.io/badge/Ph.D._Candidate-8CAAE6?style=for-the-badge"></td>
      <td><a href="mailto:1137626b@umich.mx"><img alt="Email" src="https://img.shields.io/badge/Email-blue?style=for-the-badge"></a></td>
    </tr>
    <tr>
      <td align="center" width="120">
        <img src="static/images/team/jlgf.webp" alt="Jorge L. González-Figueroa" width="80" height="80" style="border-radius: 50%; border: 2px solid #38B2AC;">
      </td>
      <td><b>Jorge L. González-Figueroa</b></td>
      <td><img alt="M.Sc. Student" src="https://img.shields.io/badge/M.Sc._Student-38B2AC?style=for-the-badge"></td>
      <td><a href="mailto:1718717h@umich.mx"><img alt="Email" src="https://img.shields.io/badge/Email-blue?style=for-the-badge"></a></td>
    </tr>
    <tr>
      <td align="center" width="120">
        <img src="static/images/team/cnmb.webp" alt="C. Nolan Magaña-Barocio" width="80" height="80" style="border-radius: 50%; border: 2px solid #38B2AC;">
      </td>
      <td><b>C. Nolan Magaña-Barocio</b></td>
      <td><img alt="M.Sc. Student" src="https://img.shields.io/badge/M.Sc._Student-38B2AC?style=for-the-badge"></td>
      <td><a href="mailto:1339846k@umich.mx"><img alt="Email" src="https://img.shields.io/badge/Email-blue?style=for-the-badge"></a></td>
    </tr>
    <tr>
      <td align="center" width="120">
        <img src="static/images/team/mgfl.webp" alt="Maria Goretti Fraga-Lopez" width="80" height="80" style="border-radius: 50%; border: 2px solid #2E8B57;">
      </td>
      <td><b>Maria Goretti Fraga-Lopez</b></td>
      <td><img alt="Undergraduate" src="https://img.shields.io/badge/Undergraduate-2E8B57?style=for-the-badge"></td>
      <td><a href="mailto:1702174b@umich.mx"><img alt="Email" src="https://img.shields.io/badge/Email-blue?style=for-the-badge"></a></td>
    </tr>
  </tbody>
</table>

## Institutional Partners & Acknowledgments

<div align="center">

*We extend our gratitude to the institutions, companies, and government entities supporting this research and open-source development.*

<br/>

<table align="center" width="100%" cellspacing="0" cellpadding="8">
  <thead>
    <tr>
      <th align="center" width="25%">Institution</th>
      <th align="left" width="25%">Type</th>
      <th align="left" width="50%">Key Support & Collaboration</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td align="center">
        <img src="static/images/umsnh.webp" alt="UMSNH Logo" height="60"><br/>
        <br/>
        <a href="http://www.umich.mx"><img alt="Website" src="https://img.shields.io/badge/Website-darkred?style=for-the-badge"></a>
      </td>
      <td>
        <img alt="University" src="https://img.shields.io/badge/University-1A3A6B?style=for-the-badge"><br/>
        <br/>
        <sub>Michoacán, Mexico</sub>
      </td>
      <td>
        • Academic foundation and research infrastructure<br/>
        • Scientific training and graduate supervision
      </td>
    </tr>
    <tr>
      <td align="center">
        <img src="static/images/secihti.webp" alt="SECIHTI Logo" height="50"><br/>
        <br/>
        <a href="https://secihti.mx/"><img alt="Website" src="https://img.shields.io/badge/Website-darkgreen?style=for-the-badge"></a>
      </td>
      <td>
        <img alt="Government" src="https://img.shields.io/badge/Government-2D6A4F?style=for-the-badge"><br/>
        <br/>
        <sub>Federal, Mexico</sub>
      </td>
      <td>
        • Support for science and technology initiatives<br/>
        • Research funding and innovation promotion
      </td>
    </tr>
    <tr>
      <td align="center">
        <img src="static/images/siiia_vertical.png" alt="SIIIA MATH Logo" height="60"><br/>
        <br/>
        <a href="http://www.siiia.com.mx"><img alt="Website" src="https://img.shields.io/badge/Website-blue?style=for-the-badge"></a>
      </td>
      <td>
        <img alt="Industry R&D" src="https://img.shields.io/badge/Industry_R&D-0B1B3A?style=for-the-badge"><br/>
        <br/>
        <sub>Morelia, Mexico</sub>
      </td>
      <td>
        • Mathematical modeling, AI/ML engineering<br/>
        • Technology transfer and applied R&D
      </td>
    </tr>
    <tr>
      <td align="center">
        <img src="static/images/cimne.webp" alt="CIMNE Logo" height="60"><br/>
        <br/>
        <a href="https://aulas.cimne.com/aula/aula-morelia/"><img alt="Website" src="https://img.shields.io/badge/Website-orange?style=for-the-badge"></a>
      </td>
      <td>
        <img alt="Research Center" src="https://img.shields.io/badge/Research_Center-EE9B00?style=for-the-badge"><br/>
        <br/>
        <sub>Spain / Mexico</sub>
      </td>
      <td>
        • International collaboration in numerical methods<br/>
        • Computational engineering research environment
      </td>
    </tr>
  </tbody>
</table>

</div>

## Scientific References

### Core Publications (GFD / mGFD Background)

1. **Tinoco-Guerrero, G.**, Domínguez-Mota, F. J., Guzmán-Torres, J. A., Pedraza-Jiménez, G., & Tinoco-Ruiz, J. G. (2025). *"mGFD: A meshless generalized finite difference method."* **Computers & Mathematics with Applications**.  
   **[View on ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0898122125003232)**

2. Pedraza-Jiménez, G., **Tinoco-Guerrero, G.**, Domínguez-Mota, F. J., Guzmán-Torres, J. A., & Tinoco-Ruiz, J. G. (2025). *"mGFD: CloudGenerator."* **Software Impacts**.  
   **[View on ScienceDirect](https://www.sciencedirect.com/science/article/pii/S266596382400109X)**

3. **Tinoco-Guerrero, G.**, Domínguez-Mota, F. J., Guzmán-Torres, J. A., & Tinoco-Ruiz, J. G. (2022). *"Numerical Solution of Diffusion Equation using a Method of Lines and Generalized Finite Differences."* **Revista Internacional de Métodos Numéricos para Cálculo y Diseño en Ingeniería**, 38(2).  
   **[DOI: 10.23967/j.rimni.2022.06.003](http://dx.doi.org/10.23967/j.rimni.2022.06.003)**

### Key Results

- **Contour-to-cloud pipeline**: interactive image-based contour extraction and multi-region management
- **Cloud generation methods**: Regular (grid-like) and Natural (Poisson disk sampling) distributions
- **Region-aware analysis**: neighbor computation constrained by region labels for disconnected domains and holes

## Citation & License

If you use this software in your research, please cite:

```bibtex
@software{tinoco2026mGFD_cloudgenerator,
  title={mGFD CloudGenerator 2.4: Web platform for generating 2D unstructured point clouds},
  author={Tinoco-Guerrero, Gerardo and 
          Domínguez-Mota, Francisco Javier and 
          Guzmán-Torres, José Alberto and
          Arias-Rojas, Heriberto},
  year={2026},
  institution={Universidad Michoacana de San Nicolás de Hidalgo},
  organization={SIIIA MATH: Soluciones en Ingeniería},
  url={https://github.com/gstinoco/mGFD_CloudGenerator},
  version={2.4},
  note={Web-based preprocessing tool for meshless mGFD workflows: image-to-contour extraction, multi-region handling, point-cloud generation (regular/Poisson), node classification, and region-constrained neighbor analysis}
}
```

### License

This project is licensed under the **MIT License** - see the full license text below:

```
MIT License

Copyright (c) 2025 Gerardo Tinoco-Guerrero, Francisco Javier Domínguez-Mota, 
                   José Alberto Guzmán-Torres, Heriberto Árias Rojas

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

**Academic Use:** This software is developed for research and educational purposes. Commercial use is permitted under the MIT License terms.

## Contact & Support

<div align="center">

*Contact channels, technical support, and collaboration opportunities*

[![Issues](https://img.shields.io/badge/GitHub%20Issues-24292f?style=flat-square&logo=github)](https://github.com/gstinoco/mGFD_CloudGenerator/issues)
[![Email](https://img.shields.io/badge/Email%20Support-blue?style=flat-square)](mailto:gerardo.tinoco@umich.mx)
[![Collaboration](https://img.shields.io/badge/Request%20Collaboration-2E8B57?style=flat-square)](mailto:gerardo.tinoco@umich.mx?subject=mGFD%20CloudGenerator%20Collaboration)

</div>

**Dr. Gerardo Tinoco Guerrero** (Primary Contact)  
*Morelia, Michoacán, México*

- **Bug Reports & Feature Requests**: Please use the [GitHub Issues](https://github.com/gstinoco/mGFD_CloudGenerator/issues) tab.
- **Technical Support & Questions**: Reach out via [email](mailto:gerardo.tinoco@umich.mx).
- **Research Collaboration**: We are open to partnerships in Meshless Methods, Computational Geometry, and Scientific Web Tools.

*Affiliations*: [SIIIA MATH](http://www.siiia.com.mx) • [UMSNH](http://www.umich.mx)

## FAQ

<details>
  <summary><b>Which image formats are supported?</b></summary>
  <br/>
  PNG, JPG/JPEG, GIF, and BMP. Maximum request size is <b>16 MB</b>.
</details>

<details>
  <summary><b>Where are outputs saved when running locally?</b></summary>
  <br/>
  Generated files are written to <code>output/</code>. Uploaded files are stored in <code>uploads/</code>. Both folders are created automatically on startup.
</details>

<details>
  <summary><b>What is the expected CSV format for CloudGenerator?</b></summary>
  <br/>
  Contours: <code>x,y,region</code> (region is optional, but recommended for multi-region). Clouds: <code>x,y,region,classification</code>.
</details>

<details>
  <summary><b>Can I use this in commercial projects?</b></summary>
  <br/>
  Yes. The project is released under the MIT License.
</details>

<details>
  <summary><b>How should I cite this work?</b></summary>
  <br/>
  Use the BibTeX entry in the Citation section and the referenced DOI in Scientific References.
</details>

<div align="center">

*Advancing meshless methods through open-source collaboration*

[![GitHub stars](https://img.shields.io/github/stars/gstinoco/mGFD_CloudGenerator?style=social)](https://github.com/gstinoco/mGFD_CloudGenerator/stargazers) [![GitHub forks](https://img.shields.io/github/forks/gstinoco/mGFD_CloudGenerator?style=social)](https://github.com/gstinoco/mGFD_CloudGenerator/network/members) [![GitHub watchers](https://img.shields.io/github/watchers/gstinoco/mGFD_CloudGenerator?style=social)](https://github.com/gstinoco/mGFD_CloudGenerator/watchers)

<br/>

<b>If this project helps your research, please consider giving it a star.</b>

</div>
