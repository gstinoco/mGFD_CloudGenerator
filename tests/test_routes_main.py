"""
Test Routes Main — Smoke Tests for Public Pages, Healthcheck, WSGI Entrypoint, and i18n

Overview:
    Validates HTTP 200 rendering across all HTML routes, JSON /health responses,
    about-page links and BibTeX metadata, gallery links, WSGI compatibility, and
    locale switching via cookies.

Public API:
    None (pytest test suite)

Credits:
    All the codes presented below were developed by:
        Dr. Gerardo Tinoco-Guerrero
        Dr. Francisco Javier Domínguez-Mota
        Dr. José Alberto Guzmán-Torres
        Universidad Michoacana de San Nicolás de Hidalgo
        gerardo.tinoco@umich.mx

    With the funding of:
        Secretary of Science, Humanities, Technology and Innovation, SECIHTI (Secretaria de Ciencia, Humanidades, Tecnología e Innovación). México.
        Coordination of Scientific Research, CIC-UMSNH (Coordinación de la Investigación Científica de la Universidad Michoacana de San Nicolás de Hidalgo, CIC-UMSNH). México.
        Aula CIMNE-Morelia. México.
        SIIIA MATH: Soluciones en Ingeniería. México.

Date:
    December, 2026.
Last Modification:
    December, 2026.
"""

from cloudgen.config import APP_VERSION                                                                                                 # Active platform version string


def test_all_public_pages_return_200(client):
    routes = [                                                                                                                          # Public GET routes
        '/',
        '/about',
        '/examples',
        '/privacy_notice',
        '/contour_creator',
        '/cloud_generator',
        '/viewer',
        '/neighbors',
    ]
    for path in routes:                                                                                                                 # Verify every template renders without error
        resp = client.get(path)                                                                                                         # Perform GET request
        assert resp.status_code == 200, f'{path} returned {resp.status_code}'                                                           # Assert HTTP 200 status


def test_health_and_root_wsgi_entrypoint(client):
    resp = client.get('/health')                                                                                                        # Query health endpoint
    assert resp.status_code == 200                                                                                                      # Expect HTTP 200
    payload = resp.get_json()                                                                                                           # Parse JSON health payload
    assert payload['status'] == 'ok'                                                                                                    # Verify ok status field
    assert payload['version'] == APP_VERSION                                                                                            # Verify version matches config

    from app import app as wsgi_app                                                                                                     # Import thin WSGI root entrypoint

    wsgi_client = wsgi_app.test_client()                                                                                                # Instantiate client against root app
    assert wsgi_client.get('/health').status_code == 200                                                                                # Verify root app responds cleanly


def test_about_page_links_and_bibtex(client):
    resp = client.get('/about')                                                                                                         # Load about view
    assert resp.status_code == 200                                                                                                      # Expect HTTP 200
    html = resp.get_data(as_text=True)                                                                                                  # Decode rendered HTML body

    assert 'https://github.com/gstinoco/mGFD_CloudGenerator' in html                                                                    # Verify canonical repository URL
    assert 'gstinoco/CloudGen"' not in html                                                                                             # Ensure legacy repo link is absent
    assert 'https://aulas.cimne.com/aula/aula-morelia/' in html                                                                         # Verify updated CIMNE URL
    assert 'year={2026},' in html                                                                                                       # Verify BibTeX year without stray braces whitespace
    assert f'version={{{APP_VERSION}}}' in html                                                                                         # Verify BibTeX version string


def test_examples_page_links_to_viewer(client):
    resp = client.get('/examples')                                                                                                      # Load examples gallery view
    assert resp.status_code == 200                                                                                                      # Expect HTTP 200
    html = resp.get_data(as_text=True)                                                                                                  # Decode rendered HTML body
    assert '/viewer?example=' in html                                                                                                   # Confirm CloudViewer handoff links exist


def test_set_language_switches_locale_and_html_lang(client):
    resp = client.get('/set_language/es')                                                                                               # Switch locale to Spanish
    assert resp.status_code == 302                                                                                                      # Expect redirect response
    assert 'lang=es' in resp.headers.get('Set-Cookie', '')                                                                              # Verify Spanish cookie assignment

    home_resp = client.get('/')                                                                                                         # Request home page under Spanish locale
    assert home_resp.status_code == 200                                                                                                 # Expect HTTP 200
    html = home_resp.get_data(as_text=True)                                                                                             # Decode localized HTML
    assert '<html lang="es"' in html                                                                                                    # Verify <html lang="es"> attribute

    client.get('/set_language/invalid_code')                                                                                            # Submit unsupported language code
    fallback_home = client.get('/')                                                                                                     # Reload home page
    assert '<html lang="en"' in fallback_home.get_data(as_text=True)                                                                    # Confirm safe fallback to English
