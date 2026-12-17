# Installation

mGFD CloudGenerator runs on Python 3.12+ with Flask 3.1, OpenCV 5.1, Shapely 2.2, SciPy 1.18, Matplotlib 3.11, and mGFD 0.13.3.

## System requirements

| Component | Minimum | Recommended |
|---|---|---|
| Python | 3.12 | 3.13 |
| RAM | 4 GB | 8 GB |
| CPU | 2 cores | 4+ cores |
| Free disk | 1 GB | 5 GB for large clouds |

## Install with Conda

Using a dedicated Conda environment keeps scientific binaries (`numpy`, `scipy`, `shapely`, `opencv-python-headless`) isolated from system packages.

```bash
git clone https://github.com/gstinoco/mGFD_CloudGenerator.git
cd mGFD_CloudGenerator

conda create -n CloudGenerator python=3.13 -y
conda activate CloudGenerator
pip install -r requirements.txt
```

## Install with venv

If you prefer Python's built-in virtual environments:

```bash
git clone https://github.com/gstinoco/mGFD_CloudGenerator.git
cd mGFD_CloudGenerator

python3 -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Verify dependencies and tests

Confirm that core scientific modules load and run the `pytest` suite:

```bash
python -c "import flask, cv2, numpy, scipy, shapely, matplotlib, mGFD; print('OK')"
pytest
```

All 28 tests in `tests/` execute without network access or external services.

## Build translations and optional styles

Compiled `.mo` translation files are excluded from Git (`.gitignore`), so run Babel once on a fresh clone to enable Spanish interface strings (Docker builds them automatically). CSS output in `static/css/output.css` is already committed; only rebuild Tailwind when editing templates or `input.css`.

=== "Compile Spanish translations"

    ```bash
    pybabel compile -d translations
    ```

=== "Update translation strings"

    ```bash
    pybabel extract -F babel.cfg -o /tmp/messages.pot .
    pybabel update -i /tmp/messages.pot -d translations -l es --no-fuzzy-matching
    pybabel compile -d translations
    ```

=== "Rebuild Tailwind CSS"

    ```bash
    npm install
    npm run build:css
    ```

## Run the development server

```bash
python app.py
```

By default the server binds to `http://127.0.0.1:5000/`. Set `PORT` and `FLASK_DEBUG` via environment variables when needed:

```bash
PORT=5050 FLASK_DEBUG=0 python app.py
```
