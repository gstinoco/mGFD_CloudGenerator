"""
Conftest — Shared Pytest Fixtures and Synthetic Geometry Data Builders

Overview:
    Provides isolated Flask application and client fixtures backed by the
    cloudgen.create_app factory, alongside deterministic raster images, contour
    CSVs, and classified point clouds for automated integration tests.

Public API:
    flask_app
    client
    sample_square_image_bytes
    sample_webp_bytes
    sample_contour_csv_bytes
    sample_cloud_csv_bytes
    upload_helper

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

import io                                                                                                                               # In-memory binary file wrappers
import os                                                                                                                               # Runtime testing flags
import cv2                                                                                                                              # Synthetic image encoding
import numpy as np                                                                                                                      # Synthetic coordinate generation
import pytest                                                                                                                           # Test fixture decorator

os.environ.setdefault('TESTING', '1')                                                                                                   # Disable production cleanup thread on import

from cloudgen import create_app                                                                                                         # Application Factory entrypoint


@pytest.fixture
def flask_app(tmp_path):
    """
    flask_app
    Create an isolated Flask test application bound to temporary runtime folders.

    Input:
        tmp_path      Path            Pytest temporary directory fixture.

    Output:
        app_instance  Flask           Configured Flask instance in TESTING mode.
    """
    upload_dir = tmp_path / 'uploads'                                                                                                   # Temporary upload directory
    output_dir = tmp_path / 'output'                                                                                                    # Temporary output directory
    log_dir    = tmp_path / 'logs'                                                                                                      # Temporary log directory
    for directory in (upload_dir, output_dir, log_dir):                                                                                 # Ensure clean test folders exist
        directory.mkdir(parents=True, exist_ok=True)                                                                                    # Create directory tree

    return create_app(                                                                                                                  # Build isolated app via factory
        config_overrides={
            'TESTING':       True,
            'UPLOAD_FOLDER': str(upload_dir),
            'OUTPUT_FOLDER': str(output_dir),
            'LOG_DIR':       str(log_dir),
        },
        start_background_tasks=False,
    )


@pytest.fixture
def client(flask_app):
    """
    client
    Return a Flask test client connected to the isolated test application.

    Input:
        flask_app     Flask           Isolated Flask application fixture.

    Output:
        test_client   FlaskClient     HTTP client for endpoint assertions.
    """
    return flask_app.test_client()                                                                                                      # Instantiate Flask test client


@pytest.fixture
def sample_square_image_bytes():
    """
    sample_square_image_bytes
    Encode a 120x120 PNG containing a solid colored square on a white background.

    Input:
        None

    Output:
        png_bytes     bytes           Encoded PNG byte payload.
    """
    img         = np.full((120, 120, 3), 255, dtype=np.uint8)                                                                           # White background canvas
    img[30:90, 30:90] = (200, 80, 30)                                                                                                   # Centered solid square region
    ok, buf     = cv2.imencode('.png', img)                                                                                             # Encode matrix to PNG bytes
    assert ok                                                                                                                           # Guarantee valid encoder output
    return buf.tobytes()                                                                                                                # Return PNG binary payload


@pytest.fixture
def sample_webp_bytes():
    """
    sample_webp_bytes
    Encode a 100x100 WebP image containing a centered dark square on white.

    Input:
        None

    Output:
        webp_bytes    bytes           Encoded WebP byte payload.
    """
    img         = np.full((100, 100, 3), 255, dtype=np.uint8)                                                                           # White background canvas
    img[20:80, 20:80] = (40, 120, 220)                                                                                                  # Centered square region
    ok, buf     = cv2.imencode('.webp', img)                                                                                            # Encode matrix to WebP bytes
    assert ok                                                                                                                           # Guarantee valid encoder output
    return buf.tobytes()                                                                                                                # Return WebP binary payload


@pytest.fixture
def sample_contour_csv_bytes():
    """
    sample_contour_csv_bytes
    Build a 28-vertex square contour CSV covering [0.1, 0.9]^2 in region 1.

    Input:
        None

    Output:
        csv_bytes     bytes           UTF-8 encoded x,y,region contour CSV.
    """
    pts = []                                                                                                                            # Ordered boundary vertex list
    n   = 7                                                                                                                             # Points per side
    for i in range(n):                                                                                                                  # Bottom edge
        pts.append((0.1 + 0.8 * (i / n), 0.1))
    for i in range(n):                                                                                                                  # Right edge
        pts.append((0.9, 0.1 + 0.8 * (i / n)))
    for i in range(n):                                                                                                                  # Top edge
        pts.append((0.9 - 0.8 * (i / n), 0.9))
    for i in range(n):                                                                                                                  # Left edge
        pts.append((0.1, 0.9 - 0.8 * (i / n)))

    lines = ['x,y,region'] + [f'{x:.4f},{y:.4f},1' for x, y in pts]                                                                     # Format CSV rows
    return ('\n'.join(lines) + '\n').encode('utf-8')                                                                                    # Encode as UTF-8 bytes


@pytest.fixture
def sample_cloud_csv_bytes():
    """
    sample_cloud_csv_bytes
    Build a 25-node classified point cloud CSV with boundary and interior labels.

    Input:
        None

    Output:
        csv_bytes     bytes           UTF-8 encoded x,y,region,classification CSV.
    """
    lines = ['x,y,region,classification']                                                                                               # Canonical cloud CSV header
    for ix in range(5):                                                                                                                 # 5x5 regular node grid
        for iy in range(5):
            x   = 0.1 + 0.2 * ix                                                                                                        # Node X coordinate
            y   = 0.1 + 0.2 * iy                                                                                                        # Node Y coordinate
            cls = 'boundary' if (ix in (0, 4) or iy in (0, 4)) else 'interior'                                                          # Assign boundary vs interior class
            lines.append(f'{x:.4f},{y:.4f},1,{cls}')                                                                                    # Append formatted node record
    return ('\n'.join(lines) + '\n').encode('utf-8')                                                                                    # Encode as UTF-8 bytes


def upload_helper(client, endpoint, content_bytes, filename, extra_data=None):
    """
    upload_helper
    POST a multipart file payload to a Flask upload endpoint.

    Input:
        client        FlaskClient     Active Flask test client.
        endpoint      str             Target URL path.
        content_bytes bytes           Raw file byte contents.
        filename      str             Submitted upload filename.
        extra_data    Optional[dict]  Additional form fields to submit.

    Output:
        response      TestResponse    Flask HTTP response object.
    """
    data = {'file': (io.BytesIO(content_bytes), filename)}                                                                             # Build multipart file tuple
    if extra_data:                                                                                                                      # Attach optional form fields
        data.update(extra_data)                                                                                                         # Merge extra fields into payload
    return client.post(endpoint, data=data, content_type='multipart/form-data')                                                         # Dispatch multipart POST request
