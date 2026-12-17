---
title: Home
hide:
  - navigation
  - toc
---

<div class="mgfd-hero" markdown="block">

![mGFD CloudGenerator logo](assets/images/logo-light.svg){ .mgfd-wordmark .logo-light-only }
![mGFD CloudGenerator logo](assets/images/logo-dark.svg){ .mgfd-wordmark .logo-dark-only }

<p class="mgfd-hero-lead">
Extract geometric contours from images, generate 2D unstructured point clouds with interior holes, inspect spatial density, and compute region-isolated neighbor stencils for meshless Generalized Finite Difference (mGFD) workflows.
</p>

<div class="mgfd-badges">
  <a href="https://malla.umich.mx/CloudGenerator/"><img src="https://img.shields.io/badge/Live_Demo-0284C7?style=flat-square" alt="Live Demo"></a>
  <a href="https://github.com/gstinoco/mGFD_CloudGenerator"><img src="https://img.shields.io/badge/GitHub-v2.4.0-0F172A?style=flat-square&logo=github" alt="GitHub v2.4.0"></a>
  <a href="https://pypi.org/project/mGFD/"><img src="https://img.shields.io/badge/mGFD-0.13.3-0284C7?style=flat-square" alt="mGFD 0.13.3"></a>
  <a href="https://doi.org/10.1016/j.simpa.2024.100721"><img src="https://img.shields.io/badge/Software_Impacts-100721-0369A1?style=flat-square" alt="Software Impacts"></a>
  <a href="https://opensource.org/licenses/MIT"><img src="https://img.shields.io/badge/License-MIT-475569?style=flat-square" alt="MIT License"></a>
</div>

<div class="mgfd-hero-actions" markdown="block">
[Lake Pátzcuaro Walkthrough](getting-started/walkthrough.md){ .md-button .md-button--primary }
[Installation](getting-started/installation.md){ .md-button }
[User Guide](guide/contour-creator.md){ .md-button }
[REST API](reference/api.md){ .md-button }
</div>

</div>

<div class="mgfd-stats">
  <div class="mgfd-stat">
    <span class="mgfd-stat-value">ContourCreator</span>
    <span class="mgfd-stat-label">Flood Fill, brush refinement, GrabCut, and CSV / GeoJSON / SVG / DXF export</span>
  </div>
  <div class="mgfd-stat">
    <span class="mgfd-stat-value">CloudGenerator</span>
    <span class="mgfd-stat-label">Regular grid and Natural Poisson-disk clouds backed by mGFD 0.13.3</span>
  </div>
  <div class="mgfd-stat">
    <span class="mgfd-stat-value">CloudViewer</span>
    <span class="mgfd-stat-label">Interactive point editing, Undo/Redo, region colors, and cKDTree spacing metrics</span>
  </div>
  <div class="mgfd-stat">
    <span class="mgfd-stat-value">NeighborsCalculator</span>
    <span class="mgfd-stat-label">Region-isolated kNN connectivity maps (1 to 100 neighbors) with PNG/SVG export</span>
  </div>
</div>

## Four modules in one preprocessing pipeline

Each stage passes validated CSV artifacts forward through URL parameters, or accepts direct uploads from your computer.

```mermaid
flowchart LR
    A["Raster Image (PNG, JPG, WebP)"] --> B["ContourCreator"]
    B --> C["Contours CSV / GeoJSON / SVG / DXF"]
    C --> D["CloudGenerator"]
    D --> E["Classified Cloud CSV"]
    E --> F["CloudViewer"]
    E --> G["NeighborsCalculator"]
    F --> G
    G --> H["Neighbors CSV + Connectivity Plots"]
```

<div class="mgfd-cards" markdown="block">

<div class="mgfd-card" markdown="block">
<span class="mgfd-card-tag">Stage 01 · Extraction</span>

### ContourCreator

Select connected domains on maps, micrographs, or CAD renders with a single click. Adjust color tolerance interactively, refine islands with seeds or the brush tool, and export normalized polygons.

[Open ContourCreator guide &rarr;](guide/contour-creator.md){ .mgfd-card-link }
</div>

<div class="mgfd-card" markdown="block">
<span class="mgfd-card-tag">Stage 02 · Discretization</span>

### CloudGenerator

Turn single or multi-region contours into boundary and interior nodes. Pick Regular grids or Natural Poisson-disk sampling with bounded density scaling and automatic interior island handling.

[Open CloudGenerator guide &rarr;](guide/cloud-generator.md){ .mgfd-card-link }
</div>

<div class="mgfd-card" markdown="block">
<span class="mgfd-card-tag">Stage 03 · Inspection</span>

### CloudViewer

Inspect contour or cloud CSVs directly in the browser, check minimum and average nearest-neighbor distances, toggle per-region colors, move or add points, and export Print-Mode snapshots.

[Open CloudViewer guide &rarr;](guide/cloud-viewer.md){ .mgfd-card-link }
</div>

<div class="mgfd-card" markdown="block">
<span class="mgfd-card-tag">Stage 04 · Stencils</span>

### NeighborsCalculator

Build k-nearest neighbor lists strictly inside each disconnected domain or island. Inspect local stars interactively on the color-coded canvas before loading clouds into your solver.

[Open NeighborsCalculator guide &rarr;](guide/neighbors-calculator.md){ .mgfd-card-link }
</div>

</div>

## Live application preview

<figure class="mgfd-figure mgfd-screenshot" markdown="block">
![mGFD CloudGenerator home interface](assets/screenshots/home.png)
<figcaption>Landing interface of mGFD CloudGenerator 2.4.0 with English/Spanish switcher and Light/Dark themes.</figcaption>
</figure>

<figure class="mgfd-figure mgfd-screenshot" markdown="block">
![NeighborsCalculator per-region view on Lake Pátzcuaro](assets/screenshots/neighbors_calculator.png)
<figcaption>NeighborsCalculator inspecting Lake Pátzcuaro (7,328 nodes across 7 regions) with per-region colors and hovered 9-neighbor connectivity.</figcaption>
</figure>

## Institutional support

mGFD CloudGenerator is developed at Universidad Michoacana de San Nicolás de Hidalgo (UMSNH) and SIIIA MATH: Soluciones en Ingeniería, with support from SECIHTI and Aula CIMNE-Morelia.

<div class="mgfd-partners" markdown="block">

<div class="mgfd-partner-card" markdown="block">
[![UMSNH](assets/images/umsnh.webp)](https://www.umich.mx/)

[UMSNH](https://www.umich.mx/)
</div>

<div class="mgfd-partner-card" markdown="block">
[![SECIHTI](assets/images/secihti.webp)](https://secihti.mx/)

[SECIHTI](https://secihti.mx/)
</div>

<div class="mgfd-partner-card" markdown="block">
[![SIIIA MATH](assets/images/siiia_vertical.png)](https://www.siiia.com.mx/)

[SIIIA MATH](https://www.siiia.com.mx/)
</div>

<div class="mgfd-partner-card" markdown="block">
[![Aula CIMNE-Morelia](assets/images/cimne.webp)](https://aulas.cimne.com/aula/aula-morelia/)

[Aula CIMNE-Morelia](https://aulas.cimne.com/aula/aula-morelia/)
</div>

</div>
