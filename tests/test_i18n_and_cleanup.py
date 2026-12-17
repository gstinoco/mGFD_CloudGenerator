"""
Test i18n and Cleanup — Tests for Babel Translations, Expiration Purge, and Contour Metrics

Overview:
    Verifies Spanish .po/.mo catalog completeness and placeholder consistency,
    validates age-based cleanup in cleanup_old_files, and checks exact geometric
    metrics computed by compute_contour_metrics.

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

import os                                                                                                                               # File timestamps and path checks
import re                                                                                                                               # Placeholder extraction patterns
import time                                                                                                                             # Epoch offset calculations
import pytest                                                                                                                           # Floating-point approx assertions

from babel.messages.pofile import read_po                                                                                               # Babel catalog reader

from cloudgen.config import BASE_DIR                                                                                                    # Repository root directory
from cloudgen.services.geometry import compute_contour_metrics                                                                          # Geometric calculation target
from cloudgen.tasks.cleanup import cleanup_old_files                                                                                    # Cleanup worker target


def test_spanish_po_catalog_complete_and_compiled():
    po_path = os.path.join(BASE_DIR, 'translations', 'es', 'LC_MESSAGES', 'messages.po')                                                # Spanish source catalog path
    mo_path = os.path.join(BASE_DIR, 'translations', 'es', 'LC_MESSAGES', 'messages.mo')                                                # Compiled binary catalog path
    assert os.path.isfile(po_path)                                                                                                      # Confirm .po exists
    assert os.path.isfile(mo_path)                                                                                                      # Confirm compiled .mo exists
    assert os.path.getmtime(mo_path) >= os.path.getmtime(po_path)                                                                       # Ensure .mo is up to date

    with open(po_path, 'rb') as f:                                                                                                      # Parse Spanish PO catalog
        cat = read_po(f)

    fuzzy = [m.id for m in cat if m.id and m.fuzzy]                                                                                     # Collect any leftover fuzzy flags
    empty = [m.id for m in cat if m.id and not m.string]                                                                                # Collect any missing translations
    assert not fuzzy, f'Fuzzy entries found: {fuzzy[:5]}'                                                                               # Require zero fuzzy messages
    assert not empty, f'Empty entries found: {empty[:5]}'                                                                               # Require zero empty translations

    py_fmt_re    = re.compile(r'%\([^)]+\)[sdfr]')                                                                                      # Python %-style placeholders
    brace_fmt_re = re.compile(r'\{[a-zA-Z0-9_]+\}')                                                                                     # Python brace-style placeholders
    for msg in cat:                                                                                                                     # Verify placeholders preserved identically
        if not msg.id:
            continue
        if 'python-format' in msg.flags:
            assert set(py_fmt_re.findall(msg.id)) == set(py_fmt_re.findall(msg.string)), msg.id                                         # Match %-placeholders
        if 'python-brace-format' in msg.flags:
            assert set(brace_fmt_re.findall(msg.id)) == set(brace_fmt_re.findall(msg.string)), msg.id                                   # Match brace placeholders


def test_cleanup_old_files_purges_only_expired_files(flask_app, monkeypatch):
    upload_dir = flask_app.config['UPLOAD_FOLDER']                                                                                      # Temporary upload folder
    output_dir = flask_app.config['OUTPUT_FOLDER']                                                                                      # Temporary output folder

    old_upload   = os.path.join(upload_dir, 'old.png')                                                                                  # Expired upload fixture
    fresh_upload = os.path.join(upload_dir, 'fresh.png')                                                                                # Fresh upload fixture
    keep_upload  = os.path.join(upload_dir, '.gitkeep')                                                                                 # Hidden folder placeholder
    old_output   = os.path.join(output_dir, 'old.csv')                                                                                  # Expired output fixture
    fresh_output = os.path.join(output_dir, 'fresh.csv')                                                                                # Fresh output fixture

    for path in (old_upload, fresh_upload, keep_upload, old_output, fresh_output):                                                      # Create empty test files
        with open(path, 'w', encoding='utf-8') as f:
            f.write('test')

    expired_ts = time.time() - 7200                                                                                                     # Two hours old (beyond 3600s limit)
    os.utime(old_upload, (expired_ts, expired_ts))                                                                                      # Age upload artifact
    os.utime(keep_upload, (expired_ts, expired_ts))                                                                                     # Age .gitkeep placeholder
    os.utime(old_output, (expired_ts, expired_ts))                                                                                      # Age output artifact

    monkeypatch.setitem(flask_app.config, 'FILE_MAX_AGE', 3600)                                                                         # Enforce 60-minute max retention
    cleanup_old_files(flask_app)                                                                                                        # Trigger cleanup pass

    assert not os.path.exists(old_upload)                                                                                               # Confirm expired upload removed
    assert not os.path.exists(old_output)                                                                                               # Confirm expired output removed
    assert os.path.exists(fresh_upload)                                                                                                 # Confirm fresh upload preserved
    assert os.path.exists(fresh_output)                                                                                                 # Confirm fresh output preserved
    assert os.path.exists(keep_upload)                                                                                                  # Confirm hidden placeholder preserved


def test_compute_contour_metrics_unit_square():
    square = [                                                                                                                          # Exact unit square vertices
        (0.0, 0.0),
        (1.0, 0.0),
        (1.0, 1.0),
        (0.0, 1.0),
    ]
    metrics = compute_contour_metrics(square)                                                                                           # Compute area, perimeter, centroid
    assert metrics['area'] == pytest.approx(1.0)                                                                                        # Area must equal 1.0
    assert metrics['perimeter'] == pytest.approx(4.0)                                                                                   # Perimeter must equal 4.0
    assert metrics['centroid']['x'] == pytest.approx(0.5)                                                                               # Centroid X must equal 0.5
    assert metrics['centroid']['y'] == pytest.approx(0.5)                                                                               # Centroid Y must equal 0.5
    assert metrics['point_count'] == 4                                                                                                  # Point count must equal 4
