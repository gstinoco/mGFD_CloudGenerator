"""
Test Viewer and Neighbors — Tests for CloudViewer Inspection and Regional Neighbor Search

Overview:
    Validates contour and cloud CSV parsing in CloudViewer, output/example handoff
    loading via /load_viewer_file, regional kNN calculation via /upload_neighbors,
    interactive recalculation via /recalculate_neighbors, nvec bounds enforcement,
    and singleton-region safety in compute_neighbors_from_file.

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

import os                                                                                                                               # Filesystem fixture writes
import numpy as np                                                                                                                      # Synthetic multi-region coordinates

from cloudgen.services.neighbors import compute_neighbors_from_file, render_neighbors_graph                                             # Direct service unit targets
from tests.conftest import upload_helper                                                                                                # Multipart upload test helper


def test_upload_viewer_supports_contours_and_clouds(client, sample_contour_csv_bytes, sample_cloud_csv_bytes):
    contour_resp = upload_helper(client, '/upload_viewer', sample_contour_csv_bytes, 'c.csv')                                           # Upload contour CSV to viewer
    assert contour_resp.status_code == 200                                                                                              # Expect HTTP 200
    contour_data = contour_resp.get_json()                                                                                              # Parse viewer JSON payload
    assert contour_data['success'] is True                                                                                              # Verify success flag
    assert contour_data['data_type'] == 'contour'                                                                                       # Verify contour classification
    assert contour_data['total_points'] == 28                                                                                           # Match vertex count
    assert 'avg_dist' in contour_data['metrics']                                                                                        # Verify average spacing metric
    assert 'min_dist' in contour_data['metrics']                                                                                        # Verify minimum spacing metric

    cloud_resp = upload_helper(client, '/upload_viewer', sample_cloud_csv_bytes, 'cloud.csv')                                           # Upload classified cloud CSV
    assert cloud_resp.status_code == 200                                                                                                # Expect HTTP 200
    cloud_data = cloud_resp.get_json()                                                                                                  # Parse viewer JSON payload
    assert cloud_data['success'] is True                                                                                                # Verify success flag
    assert cloud_data['data_type'] == 'cloud'                                                                                           # Verify cloud classification
    assert cloud_data['total_points'] == 25                                                                                             # Match node count


def test_load_viewer_file_output_and_example(client, flask_app, sample_cloud_csv_bytes):
    out_file = os.path.join(flask_app.config['OUTPUT_FOLDER'], 'sample_out.csv')                                                        # Stage generated output cloud
    with open(out_file, 'wb') as f:                                                                                                     # Write sample CSV to OUTPUT_FOLDER
        f.write(sample_cloud_csv_bytes)

    out_resp = client.post('/load_viewer_file', json={'filename': 'sample_out.csv', 'source': 'output'})                                # Load from output directory
    assert out_resp.status_code == 200                                                                                                  # Expect HTTP 200
    assert out_resp.get_json()['total_points'] == 25                                                                                    # Confirm expected node count

    ex_resp = client.post('/load_viewer_file', json={'filename': 'Balkhash_cloud.csv', 'source': 'example'})                            # Load built-in static example
    assert ex_resp.status_code == 200                                                                                                   # Expect HTTP 200
    ex_data = ex_resp.get_json()                                                                                                        # Parse viewer payload
    assert ex_data['success'] is True                                                                                                   # Confirm load succeeded
    assert ex_data['total_points'] > 0                                                                                                  # Confirm non-empty dataset


def test_upload_neighbors_recalculate_and_bounds(client, sample_cloud_csv_bytes):
    resp = upload_helper(client, '/upload_neighbors', sample_cloud_csv_bytes, 'cloud.csv', extra_data={'nvec': '6'})                    # Upload cloud with nvec=6
    assert resp.status_code == 200                                                                                                      # Expect HTTP 200
    data = resp.get_json()                                                                                                              # Parse neighbor results
    assert data['success'] is True                                                                                                      # Verify success flag
    assert data['nvec'] == 6                                                                                                            # Confirm requested neighbor count
    assert data['neighbors_csv_url'].startswith('/download/')                                                                           # Verify download URL prefix
    assert client.get(data['neighbors_csv_url']).status_code == 200                                                                     # Confirm CSV download works

    for key in ('png_url', 'svg_url'):                                                                                                  # Verify generated PNG/SVG figures
        assert key in data, f'Missing {key} from neighbors response'                                                                    # Confirm render_neighbors_graph succeeded
        assert data[key].startswith('/download/')                                                                                       # Verify download URL prefix
        assert client.get(data[key]).status_code == 200                                                                                 # Confirm figure download works

    for bad_nvec in ('0', '101', 'abc'):                                                                                                # Out-of-bounds and invalid nvec values
        bad_resp = upload_helper(
            client,
            '/upload_neighbors',
            sample_cloud_csv_bytes,
            'cloud.csv',
            extra_data={'nvec': bad_nvec},
        )
        assert bad_resp.status_code == 400                                                                                              # Expect HTTP 400

    recalc_resp = client.post(                                                                                                          # Recompute neighbors without re-uploading
        '/recalculate_neighbors',
        json={'filename': data['source_filename'], 'nvec': 4},
    )
    assert recalc_resp.status_code == 200                                                                                               # Expect HTTP 200
    recalc_data = recalc_resp.get_json()                                                                                                # Parse updated neighbor payload
    assert recalc_data['nvec'] == 4                                                                                                     # Confirm updated nvec
    assert recalc_data['stats']['max_neighbors'] == 4                                                                                   # Confirm updated matrix width


def test_compute_neighbors_skips_singleton_region(tmp_path):
    csv_path = tmp_path / 'singleton.csv'                                                                                               # Write CSV with a 1-node island region
    csv_path.write_text(
        'x,y,region,classification\n'
        '0.0,0.0,1,boundary\n'
        '1.0,0.0,1,boundary\n'
        '0.0,1.0,1,boundary\n'
        '1.0,1.0,1,boundary\n'
        '0.5,0.5,2,interior\n',
        encoding='utf-8',
    )
    indices = compute_neighbors_from_file(str(csv_path), nvec=3)                                                                        # Compute neighbors with nvec=3
    assert indices is not None                                                                                                          # Confirm non-None return
    assert indices.shape == (5, 3)                                                                                                      # Confirm expected dimensions
    assert (indices[4] == -1).all()                                                                                                     # Singleton node padded cleanly with -1


def test_neighbors_page_contains_region_color_controls(client):
    resp = client.get('/neighbors')                                                                                                     # Render NeighborsCalculator page
    assert resp.status_code == 200                                                                                                      # Expect HTTP 200
    html = resp.get_data(as_text=True)                                                                                                  # Decode rendered HTML
    assert 'id="toggleColorRegions"' in html                                                                                            # Confirm Colors checkbox toggle
    assert 'id="colorModeBtn"' in html                                                                                                  # Confirm Colors toggle button
    assert 'id="regionLegend"' in html                                                                                                  # Confirm floating region legend
    assert 'id="regionColorSwatch"' in html                                                                                             # Confirm hovered region color swatch


def test_render_neighbors_graph_handles_many_and_string_regions(tmp_path):
    points    = np.array([[float(i), float(i % 3)] for i in range(12)], dtype=float)                                                    # Build 12 nodes across 12 regions
    neighbors = np.array([[(i + 1) % 12] for i in range(12)], dtype=int)                                                                # Connect sequential neighbor pairs
    regions   = ['1', '2', '8', '11', 'island_a', 'island_b', '1', '2', '9', '10', 'island_a', 'island_c']                              # Mix numeric (>7) and string IDs
    out_base  = str(tmp_path / 'multi_region_graph')                                                                                    # Temporary PNG/SVG output prefix

    ok = render_neighbors_graph(points, neighbors, regions, out_base)                                                                   # Render connectivity plots cleanly
    assert ok is True                                                                                                                   # Confirm successful export
    assert os.path.isfile(f'{out_base}.png')                                                                                            # Confirm PNG plot created
    assert os.path.isfile(f'{out_base}.svg')                                                                                            # Confirm SVG plot created


def test_recalculate_neighbors_supports_example_source_and_blocks_traversal(client):
    ex_resp = client.post(                                                                                                              # Compute neighbors directly from gallery example
        '/recalculate_neighbors',
        json={'filename': 'Patzcuaro_cloud.csv', 'nvec': 6, 'source': 'example'},
    )
    assert ex_resp.status_code == 200                                                                                                   # Expect HTTP 200
    ex_data = ex_resp.get_json()                                                                                                        # Parse JSON response
    assert ex_data['success'] is True                                                                                                   # Confirm calculation succeeded
    assert ex_data['source'] == 'example'                                                                                               # Confirm example source echoed
    assert ex_data['stats']['total_regions'] == 7                                                                                       # Confirm all 7 lake regions detected

    bad_resp = client.post(                                                                                                             # Attempt path traversal in example scope
        '/recalculate_neighbors',
        json={'filename': '../app.py', 'nvec': 6, 'source': 'example'},
    )
    assert bad_resp.status_code == 400                                                                                                  # Expect HTTP 400 rejection
