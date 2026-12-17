"""
Test Cloud — Tests for CloudGenerator CSV Ingestion, Handoff, Cloud Synthesis, and Downloads

Overview:
    Validates header whitespace normalization, malformed CSV rejection,
    pipeline handoff via /load_existing_csv, Regular and Natural mGFD point cloud
    generation, density bounds checking, and /download serving.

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

import os                                                                                                                               # File path assembly for handoff fixture

from tests.conftest import upload_helper                                                                                                # Multipart upload test helper


def test_upload_csv_handles_whitespace_headers_and_rejects_bad_inputs(client, sample_contour_csv_bytes):
    spaced_csv = sample_contour_csv_bytes.decode('utf-8').replace('x,y,region', ' x , y , region ').encode('utf-8')                     # Add spaces around CSV headers
    resp       = upload_helper(client, '/upload_csv', spaced_csv, 'spaced.csv')                                                         # Upload spaced CSV
    assert resp.status_code == 200                                                                                                      # Expect HTTP 200
    data = resp.get_json()                                                                                                              # Parse analysis payload
    assert data['success'] is True                                                                                                      # Confirm analysis passed
    assert data['regions'] == 1                                                                                                         # Expect 1 detected region
    assert data['region_list'] == ['Region 1']                                                                                          # Expect formatted region label
    assert data['total_points'] == 28                                                                                                   # Verify row count matches input

    bad_cols = upload_helper(client, '/upload_csv', b'a,b\n1,2\n', 'bad.csv')                                                           # Submit CSV missing x/y headers
    assert bad_cols.status_code == 400                                                                                                  # Expect HTTP 400

    bad_num = upload_helper(client, '/upload_csv', b'x,y\nfoo,bar\n', 'nan.csv')                                                        # Submit non-numeric coordinates
    assert bad_num.status_code == 400                                                                                                   # Expect HTTP 400

    bad_ext = upload_helper(client, '/upload_csv', b'x,y\n0,0\n', 'wrong.txt')                                                          # Submit non-CSV extension
    assert bad_ext.status_code == 400                                                                                                   # Expect HTTP 400


def test_load_existing_csv_and_generate_clouds_and_download(client, flask_app, sample_contour_csv_bytes):
    out_csv = os.path.join(flask_app.config['OUTPUT_FOLDER'], 'from_contour.csv')                                                       # Stage exported contour CSV
    with open(out_csv, 'wb') as f:                                                                                                      # Write contour bytes to OUTPUT_FOLDER
        f.write(sample_contour_csv_bytes)

    handoff_resp = client.post('/load_existing_csv', json={'filename': 'from_contour.csv'})                                             # Load contour directly into CloudGenerator
    assert handoff_resp.status_code == 200                                                                                              # Expect HTTP 200
    handoff_data = handoff_resp.get_json()                                                                                              # Parse handoff response
    assert handoff_data['success'] is True                                                                                              # Confirm load succeeded
    assert handoff_data['filename'] == 'from_contour.csv'                                                                               # Confirm filename returned

    for endpoint in ('/generate_cloud', '/generate_cloud_natural'):                                                                     # Run both Regular and Natural pipelines
        gen_resp = client.post(
            endpoint,
            json={
                'csv_filename':       'from_contour.csv',
                'regiones_inside':    False,
                'density_multiplier': 1.0,
            },
        )
        assert gen_resp.status_code == 200, f'{endpoint} failed: {gen_resp.get_json()}'                                                 # Expect HTTP 200
        gen_data = gen_resp.get_json()                                                                                                  # Parse generation metadata
        assert gen_data['success'] is True                                                                                              # Confirm success flag
        assert gen_data['total_nodes'] > 0                                                                                              # Confirm generated nodes exist
        assert gen_data['csv_filename'].endswith('.csv')                                                                                # Verify output CSV filename
        assert len(gen_data['files']) >= 1                                                                                              # Verify artifact list populated

        dl_csv = client.get(f"/download/{gen_data['csv_filename']}")                                                                    # Download generated cloud CSV
        assert dl_csv.status_code == 200                                                                                                # Expect HTTP 200

    missing_dl = client.get('/download/does_not_exist.csv')                                                                             # Request nonexistent output file
    assert missing_dl.status_code == 404                                                                                                # Expect HTTP 404


def test_generate_cloud_rejects_invalid_density_multiplier(client, sample_contour_csv_bytes):
    up       = upload_helper(client, '/upload_csv', sample_contour_csv_bytes, 'contour.csv').get_json()                                 # Upload valid contour CSV
    filename = up['filename']                                                                                                           # Extract stored filename

    for bad_density in (0.01, 10.0, 'abc'):                                                                                             # Out-of-bounds and non-numeric values
        resp = client.post(
            '/generate_cloud',
            json={'csv_filename': filename, 'density_multiplier': bad_density},
        )
        assert resp.status_code == 400                                                                                                  # Expect HTTP 400
        assert resp.get_json()['success'] is False                                                                                      # Confirm failure flag
