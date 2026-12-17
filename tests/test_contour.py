"""
Test Contour — End-to-End Tests for Image Upload, Segmentation, Refinement, and Exports

Overview:
    Exercises ContourCreator endpoints covering PNG/WebP upload validation,
    Flood Fill detection, multi-seed segmentation, single- and multi-point
    brush refinement, and CSV/GeoJSON/SVG/DXF export serialization.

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

import json                                                                                                                             # GeoJSON output verification
import os                                                                                                                               # Output artifact checks

from tests.conftest import upload_helper                                                                                                # Multipart upload test helper


def test_upload_png_and_webp_and_reject_invalid(client, sample_square_image_bytes, sample_webp_bytes):
    png_resp = upload_helper(client, '/upload', sample_square_image_bytes, 'square.png')                                                # Upload PNG test image
    assert png_resp.status_code == 200                                                                                                  # Expect HTTP 200
    png_data = png_resp.get_json()                                                                                                      # Parse upload metadata
    assert png_data['success'] is True                                                                                                  # Verify success flag
    assert png_data['url'].startswith('/uploads/')                                                                                      # Verify serve URL prefix
    assert png_data['filename'].endswith('.png')                                                                                        # Preserve .png extension
    assert client.get(png_data['url']).status_code == 200                                                                               # Confirm uploaded image is servable

    webp_resp = upload_helper(client, '/upload', sample_webp_bytes, 'square.webp')                                                      # Upload WebP test image
    assert webp_resp.status_code == 200                                                                                                 # Expect HTTP 200
    webp_data = webp_resp.get_json()                                                                                                    # Parse upload metadata
    assert webp_data['success'] is True                                                                                                 # Verify success flag
    assert webp_data['filename'].endswith('.webp')                                                                                      # Preserve .webp extension

    bad_resp = upload_helper(client, '/upload', b'hello', 'notes.txt')                                                                  # Attempt unsupported .txt upload
    assert bad_resp.status_code == 400                                                                                                  # Expect HTTP 400 rejection


def test_detect_interactive_and_brush_refinement(client, sample_square_image_bytes):
    up       = upload_helper(client, '/upload', sample_square_image_bytes, 'square.png').get_json()                                     # Upload test square image
    filename = up['filename']                                                                                                           # Extract stored filename

    detect_resp = client.post(                                                                                                          # Run single-click Flood Fill inside square
        '/detect_region',
        json={'filename': filename, 'x': 60, 'y': 60, 'tolerance': 30},
    )
    assert detect_resp.status_code == 200                                                                                               # Expect HTTP 200
    detect_data = detect_resp.get_json()                                                                                                # Parse contour response
    assert detect_data['success'] is True                                                                                               # Confirm detection succeeded
    assert len(detect_data['contour_points']) >= 4                                                                                      # Verify valid boundary polygon

    inter_resp = client.post(                                                                                                           # Run positive + negative seed segmentation
        '/interactive_segmentation',
        json={
            'filename':       filename,
            'positive_seeds': [{'x': 0.5, 'y': 0.5}],
            'negative_seeds': [{'x': 0.05, 'y': 0.05}],
            'tolerance':      30,
        },
    )
    assert inter_resp.status_code == 200                                                                                                # Expect HTTP 200
    assert len(inter_resp.get_json()['contour_points']) >= 4                                                                            # Confirm segmented polygon output

    single_pt_resp = client.post(                                                                                                       # Apply single-point brush dab
        '/refine_with_brush',
        json={
            'filename':        filename,
            'current_contour': detect_data['contour_points'],
            'brush_strokes':   [{'points': [{'x': 0.5, 'y': 0.5}], 'mode': 'add', 'size': 8}],
        },
    )
    assert single_pt_resp.status_code == 200                                                                                            # Expect HTTP 200
    assert single_pt_resp.get_json()['success'] is True                                                                                 # Confirm refinement succeeded

    multi_pt_resp = client.post(                                                                                                        # Apply multi-point brush stroke
        '/refine_with_brush',
        json={
            'filename':        filename,
            'current_contour': detect_data['contour_points'],
            'brush_strokes':   [
                {
                    'points': [{'x': 0.45, 'y': 0.5}, {'x': 0.55, 'y': 0.5}],
                    'mode':   'add',
                    'size':   8,
                }
            ],
        },
    )
    assert multi_pt_resp.status_code == 200                                                                                             # Expect HTTP 200
    assert len(multi_pt_resp.get_json()['contour_points']) >= 4                                                                         # Confirm refined boundary points


def test_export_single_and_all_formats(client, flask_app):
    pts = [                                                                                                                             # Unit-square sample normalized polygon
        {'x': 0.1, 'y': 0.1},
        {'x': 0.9, 'y': 0.1},
        {'x': 0.9, 'y': 0.9},
        {'x': 0.1, 'y': 0.9},
    ]

    for fmt in ('csv', 'geojson', 'svg', 'dxf'):                                                                                        # Test all supported single-region formats
        resp = client.post(
            '/export_single_region',
            json={
                'contour_points': pts,
                'region_name':    'Region 1',
                'format':         fmt,
                'normalize':      True,
            },
        )
        assert resp.status_code == 200, f'single export {fmt} failed: {resp.get_json()}'                                               # Expect HTTP 200
        payload = resp.get_json()                                                                                                       # Parse export response
        assert payload['format'] == fmt                                                                                                 # Verify echo format
        assert 'metrics' in payload and payload['metrics']                                                                              # Verify geometric metrics attached
        out_path = os.path.join(flask_app.config['OUTPUT_FOLDER'], payload['filename'])                                                 # Locate written file
        assert os.path.isfile(out_path)                                                                                                 # Confirm artifact exists on disk

        content = open(out_path, encoding='utf-8').read()                                                                               # Read exported file contents
        if fmt == 'csv':
            assert 'x,y,region' in content                                                                                              # Verify CSV header
        elif fmt == 'geojson':
            parsed = json.loads(content)                                                                                                # Parse JSON output
            assert parsed['type'] == 'FeatureCollection'                                                                                # Verify RFC 7946 FeatureCollection
            assert len(parsed['features']) == 1                                                                                         # Expect one polygon feature
        elif fmt == 'svg':
            assert '<svg' in content                                                                                                    # Verify XML SVG root element
        elif fmt == 'dxf':
            assert 'EOF' in content                                                                                                     # Verify ASCII DXF trailer

    bad_resp = client.post(                                                                                                             # Reject unknown export extension
        '/export_single_region',
        json={'contour_points': pts, 'region_name': 'Region 1', 'format': 'xyz'},
    )
    assert bad_resp.status_code == 400                                                                                                  # Expect HTTP 400

    all_resp = client.post(                                                                                                             # Export two regions together as GeoJSON
        '/save_all_coordinates',
        json={
            'regions': [
                {'name': 'Region 1', 'contour_points': pts},
                {
                    'region_name':    'Region 2',
                    'contour_points': [{'x': 0.3, 'y': 0.3}, {'x': 0.6, 'y': 0.3}, {'x': 0.6, 'y': 0.6}, {'x': 0.3, 'y': 0.6}],
                },
            ],
            'format':    'geojson',
            'normalize': True,
        },
    )
    assert all_resp.status_code == 200                                                                                                  # Expect HTTP 200
    all_payload = all_resp.get_json()                                                                                                   # Parse multi-region export metadata
    dl_resp     = client.get(all_payload['download_url'])                                                                               # Fetch via generated download URL
    assert dl_resp.status_code == 200                                                                                                   # Expect HTTP 200 download
    assert len(json.loads(dl_resp.get_data(as_text=True))['features']) == 2                                                             # Confirm two exported features
