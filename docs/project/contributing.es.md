# Contribuir y citar

Las aportaciones, reportes de error y colaboraciones académicas se reciben en [GitHub](https://github.com/gstinoco/mGFD_CloudGenerator).

## Flujo de desarrollo

1. Haz un fork y clona el repositorio:

```bash
git clone https://github.com/gstinoco/mGFD_CloudGenerator.git
cd mGFD_CloudGenerator
conda create -n CloudGenerator python=3.13 -y
conda activate CloudGenerator
pip install -r requirements.txt
pip install ".[dev,docs]"
```

2. Crea una rama de trabajo y valida las comprobaciones antes de abrir un pull request:

```bash
pytest
ruff check cloudgen tests app.py
node --check static/js/core/utils.js static/js/pages/*.js
mkdocs build --strict
```

3. Si modificas textos de interfaz o clases CSS, recompila los catálogos `.mo` (`pybabel compile -d translations`), reconstruye `static/css/output.css` (`npm run build:css`) y registra tus cambios en `CHANGELOG.md`.

## Reporte de fallas y propuestas

Abre un ticket en [GitHub Issues](https://github.com/gstinoco/mGFD_CloudGenerator/issues) con:

- Versión de Python, sistema operativo y navegador
- Pasos para reproducir el problema junto con los parámetros usados (`tolerance`, `density_multiplier`, `nvec`)
- Resultado esperado frente al observado en consola o interfaz

## Cómo citar este software

Si mGFD CloudGenerator apoya tu trabajo académico, cita el artículo publicado en *Software Impacts* y el repositorio:

```bibtex
@article{pedraza2025mgfd_cloudgenerator,
  title = {mGFD: CloudGenerator},
  author = {Pedraza-Jiménez, Gabriela and Tinoco-Guerrero, Gerardo and Domínguez-Mota, Francisco Javier and Guzmán-Torres, José Alberto and Tinoco-Ruiz, José Gerardo},
  journal = {Software Impacts},
  volume = {23},
  pages = {100721},
  year = {2025},
  doi = {10.1016/j.simpa.2024.100721}
}
```

## Equipo e instituciones

Desarrollado por **Gerardo Tinoco-Guerrero**, **Francisco Javier Domínguez-Mota**, **José Alberto Guzmán-Torres** y colaboradores en la **Universidad Michoacana de San Nicolás de Hidalgo (UMSNH)** y **SIIIA MATH: Soluciones en Ingeniería**, con apoyo de **SECIHTI**, **CIC-UMSNH** y **Aula CIMNE-Morelia**.

<div class="mgfd-partners" markdown="block">

<div class="mgfd-partner-card" markdown="block">
[![UMSNH](../assets/images/umsnh.webp)](https://www.umich.mx/)

[UMSNH](https://www.umich.mx/)
</div>

<div class="mgfd-partner-card" markdown="block">
[![SECIHTI](../assets/images/secihti.webp)](https://secihti.mx/)

[SECIHTI](https://secihti.mx/)
</div>

<div class="mgfd-partner-card" markdown="block">
[![SIIIA MATH](../assets/images/siiia_vertical.png)](https://www.siiia.com.mx/)

[SIIIA MATH](https://www.siiia.com.mx/)
</div>

<div class="mgfd-partner-card" markdown="block">
[![Aula CIMNE-Morelia](../assets/images/cimne.webp)](https://aulas.cimne.com/aula/aula-morelia/)

[Aula CIMNE-Morelia](https://aulas.cimne.com/aula/aula-morelia/)
</div>

</div>

## Licencia

Distribuido bajo la [Licencia MIT](https://opensource.org/licenses/MIT).
