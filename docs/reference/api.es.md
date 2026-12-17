# API REST

Todas las rutas se registran mediante Blueprints de Flask dentro de `cloudgen/routes/`. Los endpoints de cómputo reciben `multipart/form-data` o `application/json` y devuelven respuestas JSON (incluidos errores `413` en JSON cuando un archivo rebasa `16 MB`).

## Páginas públicas y estado

| Ruta | Método | Función | Archivo |
|---|---|---|---|
| `/` | `GET` | Página principal | `main.py` |
| `/health` | `GET` | Devuelve `{"status": "ok", "version": "<APP_VERSION>"}` | `main.py` |
| `/set_language/<lang>` | `GET` | Guarda idioma (`en` o `es`) en sesión con redirección segura | `main.py` |
| `/examples` | `GET` | Galería con los 12 estudios geográficos incluidos | `main.py` |
| `/about` | `GET` | Información del equipo, referencias y cita BibTeX | `main.py` |
| `/privacy_notice` | `GET` | Aviso de privacidad y retención temporal de archivos | `main.py` |

## Endpoints de ContourCreator

| Ruta | Método | Entrada | Función |
|---|---|---|---|
| `/contour_creator` | `GET` | Ninguna | Renderiza la interfaz de ContourCreator |
| `/upload` | `POST` | `file` (`PNG/JPG/GIF/BMP/WebP`) | Valida y guarda la imagen en `uploads/` |
| `/uploads/<filename>` | `GET` | Parámetro de ruta | Sirve una imagen validada dentro de `uploads/` |
| `/detect_region` | `POST` | JSON (`filename`, `x`, `y`, `tolerance`, ...) | Detección de región por Flood Fill |
| `/interactive_segmentation` | `POST` | JSON (`filename`, `seeds`, `tolerance`, ...) | Refinamiento con semillas usando caché de imagen filtrada |
| `/grabcut_segmentation` | `POST` | JSON (`filename`, `rect`/`mask`, ...) | Segmentación GrabCut |
| `/refine_with_brush` | `POST` | JSON (`filename`, `strokes`, `brush_size`, ...) | Edición manual de máscara con pincel |
| `/save_coordinates` | `POST` | JSON | Exportación clásica de coordenadas de contorno |
| `/export_single_region` | `POST` | JSON (`region`, `format`, `region_name`, ...) | Exporta una región (`csv`, `geojson`, `svg` o `dxf`) |
| `/save_all_coordinates` | `POST` | JSON (`regions`, `format`, ...) | Exporta múltiples regiones (`csv`, `geojson`, `svg` o `dxf`) |

## Endpoints de CloudGenerator

| Ruta | Método | Entrada | Función |
|---|---|---|---|
| `/cloud_generator` | `GET` | `?csv=` opcional | Renderiza la interfaz de CloudGenerator |
| `/upload_csv` | `POST` | `file` (`CSV`) | Valida CSV de contornos y resume puntos y regiones |
| `/load_existing_csv` | `POST` | JSON (`filename`) | Carga un CSV de `output/` o `uploads/` mediante `resolve_existing_artifact` |
| `/generate_cloud` | `POST` | JSON (`csv_filename`, `density_multiplier`, `regiones_inside`) | Genera nube Regular (densidad `0.05`–`5.0`) |
| `/generate_cloud_natural` | `POST` | JSON (`csv_filename`, `density_multiplier`, `regiones_inside`) | Genera nube Natural de disco de Poisson |
| `/download/<filename>` | `GET` | Parámetro de ruta | Descarga artefactos seguros desde `output/` |

## Endpoints de CloudViewer y NeighborsCalculator

| Ruta | Método | Entrada | Función |
|---|---|---|---|
| `/viewer` | `GET` | `?csv=` o `?example=` opcional | Renderiza la interfaz de CloudViewer |
| `/upload_viewer` | `POST` | `file` (`CSV`) | Lee contorno o nube y calcula métricas `cKDTree` |
| `/load_viewer_file` | `POST` | JSON (`filename`, `source`) | Carga archivo de `output`/`uploads` o `static/examples` |
| `/neighbors` | `GET` | `?csv=` o `?example=` opcional | Renderiza la interfaz de NeighborsCalculator |
| `/upload_neighbors` | `POST` | `file` (`CSV`), form `nvec` (`1`–`100`) | Calcula kNN por región y exporta CSV, PNG y SVG |
| `/recalculate_neighbors` | `POST` | JSON (`filename`, `nvec`, `source`) | Recalcula vecinos sobre un archivo existente o ejemplo sin reenviar el CSV |

## Códigos HTTP de error

- `400`: extensión no admitida, JSON mal formado, parámetros fuera de rango o intento de path traversal.
- `404`: archivo solicitado ausente en el directorio permitido.
- `413`: carga superior a `16 MB` (`MAX_CONTENT_LENGTH`).
- `500`: falla inesperada registrada en el log del servidor.
