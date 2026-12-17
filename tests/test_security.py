"""
Test Security — Security Guards for Path Traversal, Open Redirects, Uploads, and JSON Validation

Overview:
    Verifies filesystem containment (resolve_safe_path), same-origin redirect checks
    (is_safe_redirect_url), HTTP traversal rejection, cookie hardening, JSON 413 handling,
    malformed JSON guards, and filename sanitization on export endpoints.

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

import os                                                                                                                               # Filesystem path verification

from urllib.parse import urlparse                                                                                                       # Redirect target URL parsing

from cloudgen.services.security import is_safe_redirect_url, resolve_safe_path                                                          # Security helper unit targets
from tests.conftest import upload_helper                                                                                                # Multipart upload test helper


def test_resolve_safe_path_blocks_traversal(tmp_path):
    base  = str(tmp_path)                                                                                                               # Isolated root directory
    valid = resolve_safe_path(base, 'region_1.csv')                                                                                     # Valid single filename
    assert valid == os.path.join(os.path.realpath(base), 'region_1.csv')                                                                # Confirm canonical resolution

    for bad in ('../etc/passwd', '../../app.py', 'sub/dir/file.csv', 'bad\x00.csv', '', None):                                          # Traversal and malformed inputs
        assert resolve_safe_path(base, bad) is None                                                                                     # Reject every unsafe path


def test_is_safe_redirect_url():
    host = 'http://localhost/'                                                                                                          # Trusted application origin
    assert is_safe_redirect_url('/cloud_generator', host) is True                                                                       # Allow same-origin relative path
    assert is_safe_redirect_url('http://localhost/about', host) is True                                                                 # Allow identical host URL

    for bad in ('https://evil.com/phish', '//evil.com/phish', 'javascript:alert(1)', ''):                                               # Untrusted or dangerous targets
        assert is_safe_redirect_url(bad, host) is False                                                                                 # Block external or script redirects


def test_http_endpoints_reject_path_traversal(client):
    assert client.get('/uploads/..%2Fapp.py').status_code in (400, 404)                                                                 # Block traversal on /uploads
    assert client.get('/download/..%2Fapp.py').status_code in (400, 404)                                                                # Block traversal on /download

    traversal_cases = [                                                                                                                 # JSON endpoints accepting filenames
        ('/detect_region', {'filename': '../app.py', 'x': 10, 'y': 10}),
        ('/generate_cloud', {'csv_filename': '../../etc/passwd'}),
        ('/load_existing_csv', {'filename': '../requirements.txt'}),
        ('/load_viewer_file', {'filename': '../requirements.csv', 'source': 'output'}),
        ('/load_viewer_file', {'filename': '../../app.csv', 'source': 'example'}),
        ('/recalculate_neighbors', {'filename': '../secrets.csv', 'nvec': 5}),
    ]
    for endpoint, body in traversal_cases:                                                                                              # Dispatch traversal probes
        resp = client.post(endpoint, json=body)                                                                                         # Send POST request
        assert resp.status_code == 400, f'{endpoint} returned {resp.status_code}'                                                       # Expect HTTP 400 rejection
        assert resp.get_json()['success'] is False                                                                                      # Confirm failure flag


def test_set_language_blocks_open_redirect_and_hardens_cookie(client):
    resp = client.get('/set_language/es', headers={'Referer': 'https://evil.com/phish'})                                                # Forge external Referer header
    assert resp.status_code == 302                                                                                                      # Expect redirect response
    loc = urlparse(resp.headers['Location'])                                                                                            # Parse Location header
    assert loc.netloc in ('', 'localhost')                                                                                              # Ensure redirect never leaves origin
    assert loc.path == '/'                                                                                                              # Fallback safely to root path

    cookie_hdr = resp.headers.get('Set-Cookie', '')                                                                                     # Read response Set-Cookie header
    assert 'HttpOnly' in cookie_hdr                                                                                                     # Enforce HttpOnly cookie flag
    assert 'SameSite=Lax' in cookie_hdr                                                                                                 # Enforce SameSite=Lax cookie policy


def test_oversized_upload_returns_json_413(client, flask_app, monkeypatch):
    monkeypatch.setitem(flask_app.config, 'MAX_CONTENT_LENGTH', 128)                                                                    # Temporarily cap upload size to 128 bytes
    resp = upload_helper(client, '/upload', b'A' * 512, 'big.png')                                                                      # Upload oversized payload
    assert resp.status_code == 413                                                                                                      # Expect HTTP 413 status
    payload = resp.get_json()                                                                                                           # Parse JSON error response
    assert payload is not None                                                                                                          # Guarantee JSON body instead of HTML
    assert payload['success'] is False                                                                                                  # Confirm failure flag


def test_malformed_or_missing_json_returns_400(client):
    endpoints = (                                                                                                                       # JSON API endpoints
        '/detect_region',
        '/interactive_segmentation',
        '/refine_with_brush',
        '/export_single_region',
        '/save_all_coordinates',
        '/generate_cloud',
        '/load_existing_csv',
        '/load_viewer_file',
        '/recalculate_neighbors',
    )
    for endpoint in endpoints:                                                                                                          # Send malformed JSON payload
        resp = client.post(endpoint, data='{not-json', content_type='application/json')                                                 # Dispatch raw broken JSON
        assert resp.status_code == 400, f'{endpoint} returned {resp.status_code}'                                                       # Expect HTTP 400
        assert resp.get_json()['success'] is False                                                                                      # Confirm structured error JSON


def test_save_coordinates_sanitizes_region_name(client, flask_app):
    resp = client.post(                                                                                                                 # Submit traversal-like region label
        '/save_coordinates',
        json={'coordinates': [{'x': 0.1, 'y': 0.2}, {'x': 0.8, 'y': 0.2}], 'region_name': '../../evil'},
    )
    assert resp.status_code == 200                                                                                                      # Expect sanitized save success
    payload = resp.get_json()                                                                                                           # Parse response metadata
    assert '/' not in payload['filename']                                                                                               # Confirm slashes stripped
    assert '..' not in payload['filename']                                                                                              # Confirm parent segments stripped
    out_path = os.path.join(flask_app.config['OUTPUT_FOLDER'], payload['filename'])                                                     # Compose path inside OUTPUT_FOLDER
    assert os.path.isfile(out_path)                                                                                                     # Confirm file saved safely inside output dir
