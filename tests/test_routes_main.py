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

import xml.etree.ElementTree as ET                                                                                                    # XML sitemap parser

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


def test_seo_open_graph_and_structured_data(client, flask_app, monkeypatch):
    home_resp    = client.get('/')                                                                                                      # Request homepage HTML
    contour_resp = client.get('/contour_creator')                                                                                       # Request ContourCreator HTML
    assert home_resp.status_code == 200                                                                                                 # Expect HTTP 200
    assert contour_resp.status_code == 200                                                                                              # Expect HTTP 200

    home_html    = home_resp.get_data(as_text=True)                                                                                     # Decode homepage HTML
    contour_html = contour_resp.get_data(as_text=True)                                                                                  # Decode ContourCreator HTML

    assert 'malla.umich.mx' not in home_html                                                                                            # Guard against hardcoded server URL
    assert '<link rel="canonical" href="http://localhost/">' in home_html                                                               # Verify dynamic home canonical URL
    assert '<link rel="canonical" href="http://localhost/contour_creator">' in contour_html                                             # Verify dynamic tool canonical URL
    assert '<title>ContourCreator | mGFD CloudGenerator' in contour_html                                                                # Verify per-page title
    assert '<meta name="description"' in contour_html                                                                                   # Verify meta description presence
    assert '<meta property="og:image" content="http://localhost/assets/images/og-image.png">' in home_html                              # Verify dynamic OG image URL
    assert '<meta property="og:image:width" content="1200">' in home_html                                                               # Verify OG image width
    assert '<meta property="og:image:height" content="630">' in home_html                                                               # Verify OG image height
    assert '<meta name="twitter:card" content="summary_large_image">' in home_html                                                       # Verify Twitter card type
    assert '"@type": "SoftwareApplication"' in home_html                                                                                # Verify JSON-LD schema
    assert '<meta property="og:locale" content="en_US">' in home_html                                                                   # Verify English OG locale

    proxy_headers = {                                                                                                                   # Simulate HTTPS reverse proxy with subpath
        'X-Forwarded-Proto':  'https',
        'X-Forwarded-Host':   'server2.example.edu',
        'X-Forwarded-Prefix': '/cg',
    }
    proxy_html = client.get('/contour_creator', headers=proxy_headers).get_data(as_text=True)                                           # Request through proxy headers
    assert '<link rel="canonical" href="https://server2.example.edu/cg/contour_creator">' in proxy_html                                 # Verify proxied canonical URL
    assert '<meta property="og:image" content="https://server2.example.edu/cg/assets/images/og-image.png">' in proxy_html               # Verify proxied OG image URL

    bad_host_html = client.get('/', headers={'X-Forwarded-Host': 'evil.com/bad'}).get_data(as_text=True)                                # Reject malformed host header
    assert 'evil.com' not in bad_host_html                                                                                              # Guard against injected host
    assert '<link rel="canonical" href="http://localhost/">' in bad_host_html                                                           # Fallback cleanly to request.host

    monkeypatch.setitem(flask_app.config, 'SITE_URL', 'https://custom.example.org/app/')                                                # Test explicit SITE_URL override
    override_html = client.get('/about').get_data(as_text=True)                                                                         # Load about page with override
    assert '<link rel="canonical" href="https://custom.example.org/app/about">' in override_html                                        # Verify explicit SITE_URL applied

    client.get('/set_language/es')                                                                                                      # Switch locale to Spanish
    es_html = client.get('/viewer').get_data(as_text=True)                                                                              # Load CloudViewer in Spanish
    assert '<meta property="og:locale" content="es_MX">' in es_html                                                                     # Verify Spanish OG locale


def test_robots_txt_and_sitemap_xml(client):
    proxy_headers = {                                                                                                                   # Simulate reverse proxy deployment
        'X-Forwarded-Proto':  'https',
        'X-Forwarded-Host':   'server2.example.edu',
        'X-Forwarded-Prefix': '/cg',
    }
    robots_resp = client.get('/robots.txt', headers=proxy_headers)                                                                      # Request robots.txt behind proxy
    assert robots_resp.status_code == 200                                                                                               # Expect HTTP 200
    assert robots_resp.mimetype == 'text/plain'                                                                                         # Expect plain-text content type
    robots_body = robots_resp.get_data(as_text=True)                                                                                    # Decode robots directives
    assert 'Allow: /' in robots_body                                                                                                    # Confirm crawling permitted
    assert 'Disallow: /uploads/' in robots_body                                                                                         # Confirm upload dir disallowed
    assert 'Sitemap: https://server2.example.edu/cg/sitemap.xml' in robots_body                                                         # Confirm dynamic proxied sitemap pointer

    sitemap_resp = client.get('/sitemap.xml', headers=proxy_headers)                                                                    # Request XML sitemap behind proxy
    assert sitemap_resp.status_code == 200                                                                                              # Expect HTTP 200
    assert sitemap_resp.mimetype == 'application/xml'                                                                                   # Expect XML content type
    sitemap_body = sitemap_resp.get_data(as_text=True)                                                                                  # Decode XML payload
    assert '/cg/cg' not in sitemap_body                                                                                                 # Guard against duplicate subpath

    root = ET.fromstring(sitemap_body)                                                                                                  # Parse XML sitemap strictly
    ns   = {'sm': 'http://www.sitemaps.org/schemas/sitemap/0.9'}                                                                        # Standard sitemap namespace
    locs = {elem.text for elem in root.findall('sm:url/sm:loc', ns)}                                                                    # Collect every indexed URL
    expected_paths = (                                                                                                                  # Expected public routes
        '/',
        '/contour_creator',
        '/cloud_generator',
        '/viewer',
        '/neighbors',
        '/examples',
        '/about',
        '/privacy_notice',
    )
    for suffix in expected_paths:                                                                                                       # Verify all public routes present
        assert f'https://server2.example.edu/cg{suffix}' in locs


def test_ui_ux_accessibility_and_layout_contract(client):
    home_html = client.get('/').get_data(as_text=True)                                                                                  # Load home page HTML
    assert 'href="#main-content"' in home_html                                                                                          # Verify skip-to-content link
    assert 'id="main-content"' in home_html                                                                                             # Verify main landmark target
    assert 'aria-expanded="false"' in home_html                                                                                         # Verify mobile menu ARIA state
    assert 'JetBrains+Mono' in home_html                                                                                                # Verify monospace webfont loaded
    assert 'https://gstinoco.github.io/mGFD_CloudGenerator/' in home_html                                                               # Verify documentation footer link
    assert 'md:auto-rows-[320px]' in home_html                                                                                         # Verify mobile Bento row fix

    ex_html = client.get('/examples').get_data(as_text=True)                                                                            # Load examples gallery HTML
    assert 'aria-current="page"' in ex_html                                                                                             # Verify active route highlight
    assert 'example-toggle-btn' in ex_html                                                                                              # Verify accessible preview toggle
    assert 'example-overlay' not in ex_html                                                                                             # Ensure hover-only blocker removed
    assert 'min-h-screen flex items-center' not in ex_html                                                                              # Ensure compact gallery header

    for tool_path in ('/contour_creator', '/cloud_generator', '/viewer', '/neighbors'):
        tool_html = client.get(tool_path).get_data(as_text=True)                                                                        # Load each tool page
        assert 'min-h-screen flex items-center' not in tool_html, tool_path                                                             # Ensure dropzones appear above fold

    cloud_html     = client.get('/cloud_generator').get_data(as_text=True)                                                              # Load CloudGenerator page
    viewer_html    = client.get('/viewer').get_data(as_text=True)                                                                       # Load CloudViewer page
    neighbors_html = client.get('/neighbors').get_data(as_text=True)                                                                    # Load NeighborsCalculator page

    assert '<fieldset' in cloud_html                                                                                                    # Verify radio group fieldset landmark
    assert 'id="resultSection" class="scroll-mt-28' in viewer_html                                                                      # Verify Viewer scroll margin
    assert 'tooltip-bottom' in viewer_html                                                                                              # Verify downward toolbar tooltips
    assert 'id="resultSection" class="scroll-mt-28' in neighbors_html                                                                   # Verify Neighbors scroll margin
    assert 'whitespace-nowrap' in neighbors_html                                                                                        # Verify single-line "n =" labels
