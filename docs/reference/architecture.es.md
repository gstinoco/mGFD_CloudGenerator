# Arquitectura y pruebas

El backend de mGFD CloudGenerator sigue el patrón Application Factory en Flask y el navegador opera con JavaScript Vanilla sin frameworks externos.

## Paquete de servidor (`cloudgen/`)

```text
cloudgen/
├── __init__.py            # Fábrica create_app, registro de Blueprints, selector de idioma y manejador JSON 413
├── config.py              # Configuración por entorno, límite de 16 MB, rangos numéricos y PLOT_LOCK
├── routes/
│   ├── __init__.py        # Blueprints: main, contour, cloud, viewer y neighbors
│   ├── main.py            # Páginas informativas, /health, /set_language y galería
│   ├── contour.py         # Carga de imágenes, Flood Fill, GrabCut, pincel y exportación múltiple
│   ├── cloud.py           # Carga CSV de contornos, generación Regular/Natural y /download
│   ├── viewer.py          # Inspección de nubes y contornos, métricas cKDTree y /load_viewer_file
│   └── neighbors.py       # Cálculo kNN por región, recálculo directo y figuras PNG/SVG
├── services/
│   ├── detection.py       # Flood Fill, caché multi-semilla, GrabCut y máscara de pincel
│   ├── geometry.py        # Remuestreo de contornos, área, perímetro y centroides
│   ├── export.py          # Gráficas Matplotlib bajo PLOT_LOCK y exportadores CSV/GeoJSON/SVG/DXF
│   ├── neighbors.py       # Lector CSV, métricas cKDTree, compute_neighbors_from_file y render_neighbors_graph
│   └── security.py        # resolve_safe_path, resolve_existing_artifact y validación de redirecciones
└── tasks/
    └── cleanup.py         # Hilo de limpieza periódica para uploads/ y output/
```

El archivo `app.py` en la raíz únicamente instancia la aplicación (`app = create_app()`) para Gunicorn o ejecución directa.

## Interfaz web (`templates/` y `static/`)

- **Plantillas**: divididas en `templates/base.html`, `templates/pages/` (`home`, `about`, `examples`, `privacy_notice`) y `templates/tools/` (`contour_creator`, `cloud_generator`, `viewer`, `neighbors`).
- **JavaScript**: módulos Vanilla JS en `static/js/core/` (`theme.js`, `toast.js`, `navbar.js`, `utils.js`) y `static/js/pages/`. Los textos traducidos se inyectan como JSON dentro de `<script id="i18n-data" type="application/json">` con `| tojson`.
- **Estilos**: Tailwind CSS compilado de `static/css/input.css` a `static/css/output.css` con `npm run build:css`, temas claro/oscuro por clase y versión de caché mediante `APP_VERSION`.

## Reglas de seguridad

- Toda lectura o escritura de archivos de usuario pasa por `resolve_safe_path` (`os.path.realpath`) para bloquear escapes de ruta.
- El cambio de idioma valida la URL de retorno con `is_safe_redirect_url`.
- La generación de gráficas Matplotlib adquiere `PLOT_LOCK` y cierra las figuras dentro de bloques `finally`.
- Las notificaciones en pantalla (`window.showToast`) construyen nodos DOM con `textContent` para impedir inyección HTML.

## Pruebas automatizadas (`tests/`)

Ejecuta la batería completa desde la raíz del proyecto:

```bash
pytest
```

Las pruebas verifican respuestas HTTP de todas las páginas, protección contra path traversal y open redirects, detección y exportación de contornos, generación de nubes, transferencia entre módulos, aislamiento en regiones de un nodo, catálogo completo de Babel (`0` entradas vacías ni difusas) y limpieza por antigüedad.
