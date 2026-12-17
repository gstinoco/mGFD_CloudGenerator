# Contributing and Citation

Contributions, bug reports, and scientific collaborations are welcome on [GitHub](https://github.com/gstinoco/mGFD_CloudGenerator).

## Development workflow

1. Fork and clone the repository:

```bash
git clone https://github.com/gstinoco/mGFD_CloudGenerator.git
cd mGFD_CloudGenerator
conda create -n CloudGenerator python=3.13 -y
conda activate CloudGenerator
pip install -r requirements.txt
pip install ".[dev,docs]"
```

2. Create a topic branch and verify all automated checks before opening a pull request:

```bash
pytest
ruff check cloudgen tests app.py
node --check static/js/core/utils.js static/js/pages/*.js
mkdocs build --strict
```

3. When modifying translated UI strings or Tailwind classes, recompile `.mo` catalogs (`pybabel compile -d translations`) and rebuild `static/css/output.css` (`npm run build:css`), and record user-facing updates in `CHANGELOG.md`.

## Reporting bugs and proposing features

Open an issue at [GitHub Issues](https://github.com/gstinoco/mGFD_CloudGenerator/issues) including:

- Python version, OS, and browser version
- Steps to reproduce and sample CSV or image parameters (`tolerance`, `density_multiplier`, `nvec`)
- Expected versus observed response or UI behavior

## Citing this software

If mGFD CloudGenerator supports your research, cite the *Software Impacts* paper and repository:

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

## Research team and acknowledgments

Developed by **Gerardo Tinoco-Guerrero**, **Francisco Javier Domínguez-Mota**, **José Alberto Guzmán-Torres**, and collaborators at **Universidad Michoacana de San Nicolás de Hidalgo (UMSNH)** and **SIIIA MATH: Soluciones en Ingeniería**, with funding from **SECIHTI**, **CIC-UMSNH**, and **Aula CIMNE-Morelia**.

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

## License

Released under the [MIT License](https://opensource.org/licenses/MIT).
