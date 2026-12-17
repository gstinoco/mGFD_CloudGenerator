# Historial de versiones

Los cambios relevantes del proyecto siguen el formato Keep a Changelog y Versionado Semántico.

## v2.4.0 (2026-12-16)

### Agregado

- Módulo compartido de seguridad, métricas geométricas y graficación segura (`resolve_safe_path`, `resolve_existing_artifact`, `is_safe_redirect_url`, `PLOT_LOCK`)
- Endpoint de salud (`/health`) y rutas de continuidad entre módulos (`/load_existing_csv`, `/load_viewer_file`, `/recalculate_neighbors` con `source='example'`)
- Exportación de contornos a `GeoJSON`, `SVG` y `DXF` además de `CSV`, métricas por región, control de tolerancia y guardado/carga `.mgfd` en `ContourCreator`
- Paleta compartida de 10 colores por región (`Utils.REGION_COLORS`), leyenda flotante y botón `Colors` activo por defecto en `NeighborsCalculator`
- Paquete `cloudgen/` con fábrica `create_app`, `app.py` ligero, `.env.example`, `pyproject.toml`, suite de 28 pruebas en `pytest` y documentación bilingüe con MkDocs Material

### Cambiado

- Lectura de `SECRET_KEY`, `PORT`, `FLASK_DEBUG`, `SCRIPT_NAME`, `FILE_CLEANUP_INTERVAL` y `FILE_MAX_AGE` desde variables de entorno, más ejecución con `appuser` y Gunicorn en Docker
- Reemplazo del cálculo $O(N^2)$ en `CloudViewer` por hash espacial en navegador y `cKDTree` en servidor ($O(N \log N)$), caché de imagen filtrada entre trazos y pausa de animaciones fuera de pantalla
- Actualización de dependencias a `mGFD 0.13.3`, `Werkzeug 3.1.9`, `gunicorn 27.0.1`, `opencv-python-headless 5.1.0.95`, `numpy 2.5.5` y `shapely 2.2.0`, integrando `render_neighbors_graph` en `cloudgen/services/neighbors.py`
- Revisión de redacción, jerarquía semántica de encabezados HTML, retiro de emojis decorativos y actualización completa de `translations/es/LC_MESSAGES/messages.po`

### Corregido

- Construcción segura con `textContent` en `showToast`, bloqueo de path traversal y open redirects, respuesta JSON `413`, corrección de `_` (`gettext`) sombreado en rutas y saneamiento de `region_name`
- Límites válidos en `density_multiplier` (`0.05`–`5.0`) y `nvec` (`1`–`100`), prevención de listeners duplicados al recargar lienzos, cableado de `#normalizeCoords` y escalado de pincel

### Eliminado

- Retiro de plantillas sin uso, archivo huérfano `messages.pot`, copias duplicadas de imágenes en `docs/`, 29 MB de SVGs sin uso en `static/examples/` y controles obsoletos `reduce_points_*`

## v2.3.0 (2026-09-20)

- Tema claro/oscuro persistente, notificaciones toast y pantallas de carga globales
- Ajuste de barra de navegación responsiva y densidad basada en la caja delimitadora en `CloudGenerator`
- Rediseño con Tailwind CSS en páginas informativas y traducciones al 100 % en inglés y español

## v2.2.0 (2026-09-16)

- Rediseño en dos pasos de `CloudGenerator` conectado directamente al paquete `mGFD` de PyPI
- Soporte inicial para Docker/Gunicorn y subrutas con `SCRIPT_NAME`

## v2.0

- Localización en JavaScript mediante bloque JSON `#i18n-data`, pincel sobre selecciones temporales y control de retención en `ContourCreator`

## v1.0

- Primera versión modular en Flask con Flood Fill en OpenCV, lienzo en Vanilla JS y exportación CSV
