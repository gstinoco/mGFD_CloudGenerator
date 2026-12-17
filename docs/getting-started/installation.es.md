# Instalación

mGFD CloudGenerator opera sobre Python 3.12+ con Flask 3.1, OpenCV 5.1, Shapely 2.2, SciPy 1.18, Matplotlib 3.11 y mGFD 0.13.3.

## Requisitos del sistema

| Componente | Mínimo | Recomendado |
|---|---|---|
| Python | 3.12 | 3.13 |
| Memoria RAM | 4 GB | 8 GB |
| CPU | 2 núcleos | 4 o más núcleos |
| Disco libre | 1 GB | 5 GB para nubes densas |

## Instalación con Conda

Un entorno dedicado en Conda mantiene las bibliotecas científicas (`numpy`, `scipy`, `shapely`, `opencv-python-headless`) separadas de los paquetes del sistema.

```bash
git clone https://github.com/gstinoco/mGFD_CloudGenerator.git
cd mGFD_CloudGenerator

conda create -n CloudGenerator python=3.13 -y
conda activate CloudGenerator
pip install -r requirements.txt
```

## Instalación con venv

Si prefieres entornos virtuales nativos de Python:

```bash
git clone https://github.com/gstinoco/mGFD_CloudGenerator.git
cd mGFD_CloudGenerator

python3 -m venv .venv
source .venv/bin/activate  # En Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Verificar dependencias y pruebas

Comprueba que los módulos científicos cargan bien y ejecuta la batería de pruebas en `pytest`:

```bash
python -c "import flask, cv2, numpy, scipy, shapely, matplotlib, mGFD; print('OK')"
pytest
```

Las 28 pruebas de `tests/` corren de forma local sin acceso a red ni servicios externos.

## Compilar traducciones y estilos opcionales

Los archivos compilados `.mo` no se versionan en Git (`.gitignore`), por lo que conviene compilar Babel una vez tras clonar el repositorio para habilitar la interfaz en español (en Docker se compilan durante la construcción de la imagen). Los estilos en `static/css/output.css` ya vienen listos; solo recompila Tailwind si editas plantillas o `input.css`.

=== "Compilar traducciones al español"

    ```bash
    pybabel compile -d translations
    ```

=== "Actualizar textos traducidos"

    ```bash
    pybabel extract -F babel.cfg -o /tmp/messages.pot .
    pybabel update -i /tmp/messages.pot -d translations -l es --no-fuzzy-matching
    pybabel compile -d translations
    ```

=== "Recompilar Tailwind CSS"

    ```bash
    npm install
    npm run build:css
    ```

## Iniciar el servidor local

```bash
python app.py
```

El servidor escucha por defecto en `http://127.0.0.1:5000/`. Puedes ajustar el puerto y el modo de depuración con variables de entorno:

```bash
PORT=5050 FLASK_DEBUG=0 python app.py
```
