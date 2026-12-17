# Despliegue y Docker

Para entornos de producción conviene ejecutar mGFD CloudGenerator dentro de Docker con Gunicorn o definir variables de entorno detrás de un proxy inverso.

## Variables de entorno

Copia `.env.example` hacia `.env` antes de exponer una instancia pública:

```bash
SECRET_KEY=cambia-esta-clave-por-una-cadena-aleatoria
PORT=5000
FLASK_DEBUG=0
SCRIPT_NAME=
FILE_CLEANUP_INTERVAL=1800
FILE_MAX_AGE=3600
```

| Variable | Valor por defecto | Función |
|---|---|---|
| `SECRET_KEY` | Token aleatorio de 32 bytes | Firma las cookies de sesión del idioma (define una clave fija en `.env` cuando corran múltiples trabajadores de Gunicorn) |
| `PORT` | `5000` | Puerto usado por `app.py` (en Docker, Gunicorn escucha en el puerto interno `5000` y Compose lo publica como `8000:5000`) |
| `FLASK_DEBUG` | `0` | Activa modo de depuración solo con `1`, `true`, `yes` u `on` |
| `SCRIPT_NAME` | Vacío | Prefijo URL cuando el servicio vive en una subruta como `/CloudGenerator` |
| `FILE_CLEANUP_INTERVAL` | `1800` | Segundos entre barridos de limpieza de archivos temporales |
| `FILE_MAX_AGE` | `3600` | Tiempo máximo de retención en segundos (60 minutos) |

## Docker Compose

El archivo `Dockerfile` instala las dependencias nativas que requiere OpenCV sin entorno gráfico, compila las traducciones con `pybabel`, corre bajo el usuario sin privilegios `appuser`, arranca Gunicorn con 4 trabajadores (`--workers 4 --threads 1`) y consulta `/health` cada 30 segundos. `docker-compose.yml` usa volúmenes nombrados (`uploads_data`, `output_data`, `logs_data`) para que `appuser` escriba archivos temporales y registros sin cambiar permisos en el servidor.

```bash
docker compose up -d --build
```

Consulta el estado y los registros del contenedor:

```bash
docker compose ps
docker compose logs -f
```

Detén el servicio cuando ya no se utilice:

```bash
docker compose down
```

La configuración de Compose publica el puerto `8000` en `http://localhost:8000/`.

## Proxy inverso bajo subruta

Cuando publiques detrás de Nginx en una ruta como `https://ejemplo.org/CloudGenerator/`, define `SCRIPT_NAME=/CloudGenerator` en `.env` y reenvía `X-Forwarded-Prefix`:

```nginx
location /CloudGenerator/ {
    proxy_pass http://127.0.0.1:8000/;
    proxy_set_header Host $host;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
    proxy_set_header X-Forwarded-Prefix /CloudGenerator;
    client_max_body_size 16M;
}
```

Asegúrate de fijar `client_max_body_size` en `16M` o más para coincidir con `MAX_CONTENT_LENGTH` en Flask.

## Limpieza de archivos temporales

Al iniciar la aplicación, `start_cleanup_scheduler` lanza un hilo en segundo plano que revisa `uploads/` y `output/` cada `FILE_CLEANUP_INTERVAL` segundos. Todo archivo que supere `FILE_MAX_AGE` segundos se borra de forma automática sin tocar los marcadores `.gitkeep`.
