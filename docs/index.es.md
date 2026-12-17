---
title: Inicio
hide:
  - navigation
  - toc
---

<div class="mgfd-hero" markdown="block">

![Logotipo de mGFD CloudGenerator](assets/images/logo-light.svg){ .mgfd-wordmark .logo-light-only }
![Logotipo de mGFD CloudGenerator](assets/images/logo-dark.svg){ .mgfd-wordmark .logo-dark-only }

<p class="mgfd-hero-lead">
Extrae contornos geométricos desde imágenes, genera nubes de puntos 2D no estructuradas con huecos interiores, revisa densidades espaciales y calcula vecindades aisladas por región para flujos de Diferencias Finitas Generalizadas sin Malla (mGFD).
</p>

<div class="mgfd-badges">
  <a href="https://malla.umich.mx/CloudGenerator/"><img src="https://img.shields.io/badge/Demo_en_línea-0284C7?style=flat-square" alt="Demo en línea"></a>
  <a href="https://github.com/gstinoco/mGFD_CloudGenerator"><img src="https://img.shields.io/badge/GitHub-v2.4.0-0F172A?style=flat-square&logo=github" alt="GitHub v2.4.0"></a>
  <a href="https://pypi.org/project/mGFD/"><img src="https://img.shields.io/badge/mGFD-0.13.3-0284C7?style=flat-square" alt="mGFD 0.13.3"></a>
  <a href="https://doi.org/10.1016/j.simpa.2024.100721"><img src="https://img.shields.io/badge/Software_Impacts-100721-0369A1?style=flat-square" alt="Software Impacts"></a>
  <a href="https://opensource.org/licenses/MIT"><img src="https://img.shields.io/badge/Licencia-MIT-475569?style=flat-square" alt="Licencia MIT"></a>
</div>

<div class="mgfd-hero-actions" markdown="block">
[Tutorial (Lago de Pátzcuaro)](getting-started/walkthrough.md){ .md-button .md-button--primary }
[Instalación](getting-started/installation.md){ .md-button }
[Guía de uso](guide/contour-creator.md){ .md-button }
[API REST](reference/api.md){ .md-button }
</div>

</div>

<div class="mgfd-stats">
  <div class="mgfd-stat">
    <span class="mgfd-stat-value">ContourCreator</span>
    <span class="mgfd-stat-label">Flood Fill, pincel, GrabCut y exportación a CSV, GeoJSON, SVG y DXF</span>
  </div>
  <div class="mgfd-stat">
    <span class="mgfd-stat-value">CloudGenerator</span>
    <span class="mgfd-stat-label">Nubes regulares o naturales de disco de Poisson con mGFD 0.13.3</span>
  </div>
  <div class="mgfd-stat">
    <span class="mgfd-stat-value">CloudViewer</span>
    <span class="mgfd-stat-label">Edición interactiva, deshacer/rehacer, colores por región y métricas cKDTree</span>
  </div>
  <div class="mgfd-stat">
    <span class="mgfd-stat-value">NeighborsCalculator</span>
    <span class="mgfd-stat-label">Mapas de conectividad por región (1 a 100 vecinos) con salida PNG y SVG</span>
  </div>
</div>

## Cuatro módulos en un mismo flujo

Cada etapa transfiere los archivos CSV validados hacia la herramienta siguiente mediante parámetros URL, o recibe cargas directas desde tu computadora.

```mermaid
flowchart LR
    A["Imagen raster (PNG, JPG, WebP)"] --> B["ContourCreator"]
    B --> C["CSV / GeoJSON / SVG / DXF de contornos"]
    C --> D["CloudGenerator"]
    D --> E["CSV de nube clasificada"]
    E --> F["CloudViewer"]
    E --> G["NeighborsCalculator"]
    F --> G
    G --> H["CSV de vecinos y gráficas"]
```

<div class="mgfd-cards" markdown="block">

<div class="mgfd-card" markdown="block">
<span class="mgfd-card-tag">Etapa 01 · Extracción</span>

### ContourCreator

Selecciona regiones conectadas sobre mapas, micrografías o trazos con un solo clic. Ajusta la tolerancia en vivo, corrige islas con semillas o pincel y exporta polígonos normalizados.

[Abrir guía de ContourCreator &rarr;](guide/contour-creator.md){ .mgfd-card-link }
</div>

<div class="mgfd-card" markdown="block">
<span class="mgfd-card-tag">Etapa 02 · Discretización</span>

### CloudGenerator

Convierte contornos de una o varias regiones en nodos de frontera e interiores. Elige entre malla regular o muestreo natural de disco de Poisson con multiplicador de densidad acotado.

[Abrir guía de CloudGenerator &rarr;](guide/cloud-generator.md){ .mgfd-card-link }
</div>

<div class="mgfd-card" markdown="block">
<span class="mgfd-card-tag">Etapa 03 · Inspección</span>

### CloudViewer

Revisa archivos CSV de contornos o nubes en el navegador, consulta distancias mínima y promedio entre nodos, activa colores por región, edita puntos y descarga capturas para impresión.

[Abrir guía de CloudViewer &rarr;](guide/cloud-viewer.md){ .mgfd-card-link }
</div>

<div class="mgfd-card" markdown="block">
<span class="mgfd-card-tag">Etapa 04 · Vecindades</span>

### NeighborsCalculator

Construye listas de k vecinos cercanos dentro de cada región o isla desconectada. Inspecciona estrellas locales sobre el lienzo antes de llevar la nube a tu solucionador numérico.

[Abrir guía de NeighborsCalculator &rarr;](guide/neighbors-calculator.md){ .mgfd-card-link }
</div>

</div>

## Vista en vivo de la aplicación

<figure class="mgfd-figure mgfd-screenshot" markdown="block">
![Portada de mGFD CloudGenerator](assets/screenshots/home.png)
<figcaption>Pantalla principal de mGFD CloudGenerator 2.4.0 con selector de idioma inglés/español y temas claro/oscuro.</figcaption>
</figure>

<figure class="mgfd-figure mgfd-screenshot" markdown="block">
![Vista de vecinos por región sobre el Lago de Pátzcuaro](assets/screenshots/neighbors_calculator.png)
<figcaption>NeighborsCalculator sobre el Lago de Pátzcuaro (7,328 nodos en 7 regiones) con colores por región y estrella de 9 vecinos.</figcaption>
</figure>

## Respaldo institucional

El desarrollo de mGFD CloudGenerator se realiza en la Universidad Michoacana de San Nicolás de Hidalgo (UMSNH) y SIIIA MATH: Soluciones en Ingeniería, con financiamiento de SECIHTI y Aula CIMNE-Morelia.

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
