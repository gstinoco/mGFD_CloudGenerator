# Deployment and Docker

For production hosting, run mGFD CloudGenerator inside Docker with Gunicorn or configure environment variables behind a reverse proxy.

## Environment variables

Copy `.env.example` to `.env` before starting a public instance:

```bash
SECRET_KEY=replace-with-a-long-random-secret
PORT=5000
FLASK_DEBUG=0
SCRIPT_NAME=
FILE_CLEANUP_INTERVAL=1800
FILE_MAX_AGE=3600
```

| Variable | Default | Purpose |
|---|---|---|
| `SECRET_KEY` | Random 32-byte token | Signs Flask session cookies used by language preferences (set a fixed secret in `.env` for multi-worker Gunicorn) |
| `PORT` | `5000` | Port bound by `app.py` (Gunicorn binds internal port `5000` inside Docker, mapped to host `8000` via `8000:5000`) |
| `FLASK_DEBUG` | `0` | Enables Flask debug mode only when set to `1`, `true`, `yes`, or `on` |
| `SCRIPT_NAME` | Empty | Prefix path when mounted under a subpath such as `/CloudGenerator` |
| `FILE_CLEANUP_INTERVAL` | `1800` | Seconds between cleanup sweeps for temporary files |
| `FILE_MAX_AGE` | `3600` | Retention limit in seconds (60 minutes) before deletion |

## Docker Compose

The bundled `Dockerfile` installs system libraries required by headless OpenCV, compiles Spanish Babel catalogs, runs as non-root `appuser`, starts Gunicorn with 4 workers (`--workers 4 --threads 1`), and checks `/health` every 30 seconds. `docker-compose.yml` mounts named Docker volumes (`uploads_data`, `output_data`, `logs_data`) so `appuser` can write runtime files without host `chown` adjustments.

```bash
docker compose up -d --build
```

Check container status and logs:

```bash
docker compose ps
docker compose logs -f
```

Stop the service when finished:

```bash
docker compose down
```

The compose configuration publishes container port `8000` to `http://localhost:8000/`.

## Subpath reverse proxy

When deploying behind Nginx under a subpath such as `https://example.org/CloudGenerator/`, set `SCRIPT_NAME=/CloudGenerator` in `.env` and pass `X-Forwarded-Prefix`:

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

Ensure `client_max_body_size` is at least `16M` to match Flask's `MAX_CONTENT_LENGTH` limit.

## Temporary file cleanup

When `start_cleanup_scheduler` launches at startup, a daemon thread scans `uploads/` and `output/` every `FILE_CLEANUP_INTERVAL` seconds. Files older than `FILE_MAX_AGE` seconds are deleted automatically, while `.gitkeep` placeholders are preserved.
