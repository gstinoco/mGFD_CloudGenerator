# Preguntas frecuentes

## ¿Qué formatos de imagen y archivos admite la aplicación?

- **Entradas de ContourCreator**: `PNG`, `JPG`, `JPEG`, `GIF`, `BMP` y `WebP` (hasta `16 MB`).
- **Salidas de ContourCreator**: `CSV` (`x,y` o `x,y,region`), `GeoJSON`, `SVG`, `DXF` y proyectos JSON `.mgfd`.
- **Entradas de CloudGenerator y NeighborsCalculator**: archivos CSV en UTF-8 con `x,y` o `x,y,region` (contornos) y `x,y,region,classification` (nubes).

## ¿Por qué falla una carga grande o devuelve estado 413?

El servidor limita las cargas a `16 MB` y responde con JSON `413` si el archivo supera ese límite. En despliegues detrás de Nginx, verifica también la directiva `client_max_body_size 16M;`.

## ¿Cuánto tiempo permanecen los archivos en el servidor?

Por defecto, el proceso en segundo plano revisa `uploads/` y `output/` cada `1800` segundos y elimina archivos con más de `3600` segundos (60 minutos). Puedes cambiar `FILE_CLEANUP_INTERVAL` y `FILE_MAX_AGE` en `.env`.

## ¿Cómo maneja NeighborsCalculator las regiones desconectadas o islas?

Agrupa los puntos por `region` antes de llamar a `compute_neighbors`. Ningún nodo de la Región `1` se enlaza con nodos de otras regiones; si una región contiene un solo punto, sus columnas quedan con `-1`.

## ¿Se puede montar la aplicación bajo una subruta URL?

Sí. Define `SCRIPT_NAME=/CloudGenerator` en `.env` y reenvía `X-Forwarded-Prefix: /CloudGenerator` desde Nginx o Apache para que Flask anteponga el prefijo en todas las rutas y recursos estáticos.

## ¿Cómo cambio entre inglés y español o entre tema claro y oscuro?

Usa el selector `EN | ES` y el botón de tema en la barra superior. Ambas preferencias se conservan en el navegador y los lienzos se redibujan al instante al cambiar de tema.

## ¿Puedo usar las nubes generadas en proyectos comerciales?

Sí. Tanto el código fuente de la aplicación como los archivos exportados se rigen por la licencia MIT.
