"""
Neighbors — Nearest-Neighbor Computation, Recalculation, and Export Routes

Overview:
    Provides Flask endpoints for uploading classified point clouds, computing
    region-isolated k-nearest neighbors via mGFD, recalculating neighbors with
    different k values without re-uploading, and exporting neighbor lists and plots
    safely inside OUTPUT_FOLDER.

Public API:
    neighbors
    upload_neighbors
    recalculate_neighbors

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
    March, 2026.
Last Modification:
    December, 2026.
"""

import csv                                                                                                                              # CSV serialization
import os                                                                                                                               # Filesystem path operations
import numpy as np                                                                                                                      # Numerical arrays

from datetime import datetime                                                                                                           # Timestamp generation
from flask import current_app, jsonify, render_template, request, url_for                                                               # Flask handlers
from flask_babel import gettext as _                                                                                                    # Localization helper
from werkzeug.exceptions import HTTPException                                                                                           # Propagate HTTP errors such as 413
from werkzeug.utils import secure_filename                                                                                              # Filename sanitization

from cloudgen.config import MAX_NEIGHBORS, MIN_NEIGHBORS, PLOT_LOCK                                                                       # Neighbor bounds and plotting lock
from cloudgen.services.neighbors import compute_neighbors_from_file, read_cloud_data, render_neighbors_graph                           # Regional neighbor engine and plotter
from cloudgen.services.security import allowed_csv_file, resolve_existing_artifact, resolve_safe_path                                   # Validation and path containment guards

from . import neighbors_bp                                                                                                              # Module Blueprint


def _parse_valid_nvec(raw_value):
    """
    _parse_valid_nvec
    Parse and validate the requested neighbor count against safe operational bounds.

    Input:
        raw_value     Any             Raw nvec value from form data or JSON payload.

    Output:
        nvec          Optional[int]   Validated integer in [MIN_NEIGHBORS, MAX_NEIGHBORS] or None.
    """
    try:                                                                                                                                # Cast incoming value to integer
        val = int(raw_value)                                                                                                            # Parse integer
    except (TypeError, ValueError):                                                                                                     # Reject non-numeric input
        return None                                                                                                                     # Signal invalid input
    if val < MIN_NEIGHBORS or val > MAX_NEIGHBORS:                                                                                      # Enforce inclusive range bounds
        return None                                                                                                                     # Signal out-of-range input
    return val                                                                                                                          # Return validated neighbor count


def _compute_and_package_neighbors(input_path, source_filename, nvec, source='output'):
    """
    _compute_and_package_neighbors
    Compute regional neighbors, write CSV/PNG/SVG outputs into OUTPUT_FOLDER, and package JSON.

    Input:
        input_path      str           Path to the input classified point cloud CSV.
        source_filename str           Safe filename identifier for subsequent recalculation.
        nvec            int           Validated target number of nearest neighbors.
        source          str           Origin scope ('output' or 'example') for subsequent lookups.

    Output:
        result          tuple         (payload_dict, status_code) for JSON response.
    """
    neighbors_indices = compute_neighbors_from_file(input_path, nvec=nvec)                                                              # Compute region-isolated neighbors
    if neighbors_indices is None:                                                                                                       # Abort if CSV lacks required columns or failed
        return {'success': False, 'error': _('Failed to compute neighbors. Ensure CSV contains x, y, region, and classification.')}, 400 # Return HTTP 400

    points, regions, classifications = read_cloud_data(input_path, require_classification=True)                                         # Reload parsed arrays for stats and rendering
    if points is None:                                                                                                                  # Guard inconsistent read
        return {'success': False, 'error': _('Failed to read point cloud data')}, 400                                                   # Return HTTP 400

    output_dir    = current_app.config['OUTPUT_FOLDER']                                                                                 # Target directory for generated outputs
    stem          = secure_filename(os.path.splitext(source_filename)[0]) or 'cloud'                                                    # Sanitize base stem
    timestamp     = datetime.now().strftime("%Y%m%d_%H%M%S")                                                                            # Unique run timestamp
    output_stem   = f"{stem}_n{nvec}_{timestamp}"                                                                                       # Compose output basename
    csv_filename  = f"{output_stem}_neighbors.csv"                                                                                      # Neighbors matrix CSV filename
    csv_out_path  = resolve_safe_path(output_dir, csv_filename)                                                                         # Verify safe output CSV path
    graph_base    = os.path.join(os.path.realpath(output_dir), output_stem)                                                             # Output base path for PNG/SVG plots

    if not csv_out_path:                                                                                                                # Guard resolved output path
        return {'success': False, 'error': _('Invalid output filename')}, 400                                                           # Return HTTP 400

    with open(csv_out_path, 'w', newline='', encoding='utf-8') as f:                                                                    # Write neighbor index matrix CSV
        writer = csv.writer(f)                                                                                                          # Initialize CSV writer
        header = ['point_idx'] + [f'neighbor_{i + 1}' for i in range(neighbors_indices.shape[1])]                                       # Build dynamic neighbor header
        writer.writerow(header)                                                                                                         # Write header row
        for i, row in enumerate(neighbors_indices):                                                                                     # Write one row per point
            writer.writerow([i] + row.tolist())                                                                                         # Write point index and neighbor IDs

    total_points    = len(points)                                                                                                       # Total nodes in cloud
    unique_regions  = len(np.unique(regions))                                                                                           # Unique region count
    neighbors_found = int(np.sum(neighbors_indices != -1))                                                                              # Count valid non-padded neighbors
    avg_neighbors   = (neighbors_found / total_points) if total_points > 0 else 0.0                                                     # Average neighbors per node

    with PLOT_LOCK:                                                                                                                     # Serialize pyplot rendering across threads
        graph_generated = render_neighbors_graph(points, neighbors_indices, regions, graph_base)                                        # Render PNG and SVG connectivity plots

    response_data = {                                                                                                                   # Assemble JSON payload
        'success':           True,
        'source_filename':   source_filename,
        'source':            source,
        'nvec':              nvec,
        'neighbors_csv_url': url_for('cloud.download_file', filename=csv_filename),
        'points':            points.tolist() if isinstance(points, np.ndarray) else points,
        'regions':           regions.tolist() if isinstance(regions, np.ndarray) else regions,
        'classifications':   classifications.tolist() if isinstance(classifications, np.ndarray) else classifications,
        'neighbors_indices': neighbors_indices.tolist() if isinstance(neighbors_indices, np.ndarray) else neighbors_indices,
        'stats': {
            'total_points':  total_points,
            'total_regions': unique_regions,
            'avg_neighbors': round(avg_neighbors, 2),
            'max_neighbors': int(neighbors_indices.shape[1]),
        },
    }

    if graph_generated:                                                                                                                 # Attach downloadable plot links when rendered
        png_name = f"{output_stem}.png"                                                                                                 # PNG plot filename
        svg_name = f"{output_stem}.svg"                                                                                                 # SVG plot filename
        if os.path.isfile(os.path.join(output_dir, png_name)):                                                                          # Confirm PNG exists on disk
            response_data['png_url'] = url_for('cloud.download_file', filename=png_name)                                                # Expose download URL
        if os.path.isfile(os.path.join(output_dir, svg_name)):                                                                          # Confirm SVG exists on disk
            response_data['svg_url'] = url_for('cloud.download_file', filename=svg_name)                                                # Expose download URL

    return response_data, 200                                                                                                           # Return computed neighbor payload


@neighbors_bp.route('/neighbors')                                                                                                       # Bind NeighborsCalculator UI route
def neighbors():
    """
    neighbors
    Render the NeighborsCalculator page.

    Input:
        None

    Output:
        html          str             Rendered HTML template for NeighborsCalculator.
    """
    return render_template('tools/neighbors.html')                                                                                      # Serve neighbors template


@neighbors_bp.route('/upload_neighbors', methods=['POST'])                                                                              # Bind neighbors upload endpoint
def upload_neighbors():
    """
    upload_neighbors
    Handle point cloud CSV upload, compute regional neighbors, and export artifacts to OUTPUT_FOLDER.

    Input:
        None (Uses request.files and request.form)

    Output:
        response      tuple           JSON response with neighbor indices, stats, and download URLs.
    """
    try:                                                                                                                                # Wrap upload and neighbor workflow
        if 'file' not in request.files:                                                                                                 # Verify file field presence
            return jsonify({'success': False, 'error': _('No file selected')}), 400                                                     # Reject missing file

        file = request.files['file']                                                                                                    # Extract file wrapper
        if not file or file.filename == '':                                                                                             # Verify non-empty filename
            return jsonify({'success': False, 'error': _('No file selected')}), 400                                                     # Reject empty name

        if not allowed_csv_file(file.filename):                                                                                         # Enforce CSV extension
            return jsonify({'success': False, 'error': _('Invalid file type. Please upload a CSV file.')}), 400                         # Reject non-CSV files

        nvec = _parse_valid_nvec(request.form.get('nvec', '9'))                                                                         # Validate requested neighbor count
        if nvec is None:                                                                                                                # Reject invalid or out-of-range nvec
            return jsonify({                                                                                                            # Return HTTP 400
                'success': False,
                'error':   _(
                    'Number of neighbors must be an integer between %(min_val)d and %(max_val)d.',
                    min_val=MIN_NEIGHBORS,
                    max_val=MAX_NEIGHBORS,
                ),
            }), 400

        filename        = secure_filename(file.filename)                                                                                # Sanitize uploaded filename
        stem, ext       = os.path.splitext(filename)                                                                                    # Split stem and extension
        safe_stem       = stem or 'cloud'                                                                                               # Ensure non-empty stem
        timestamp       = datetime.now().strftime("%Y%m%d_%H%M%S")                                                                      # Generate timestamp suffix
        unique_filename = f"neighbors_{timestamp}_{safe_stem}{ext.lower()}"                                                             # Compose unique filename
        input_path      = resolve_safe_path(current_app.config['UPLOAD_FOLDER'], unique_filename)                                       # Resolve canonical upload path
        if not input_path:                                                                                                              # Reject invalid path
            return jsonify({'success': False, 'error': _('Invalid filename')}), 400                                                     # Return HTTP 400

        file.save(input_path)                                                                                                           # Save uploaded CSV into UPLOAD_FOLDER
        payload, status_code = _compute_and_package_neighbors(input_path, unique_filename, nvec)                                        # Compute neighbors and write outputs
        if status_code != 200 and os.path.exists(input_path):                                                                           # Remove rejected CSV file
            os.remove(input_path)                                                                                                       # Clean disk
        return jsonify(payload), status_code                                                                                            # Return JSON payload

    except HTTPException:                                                                                                               # Allow Flask errorhandlers (e.g. 413) to respond
        raise                                                                                                                           # Propagate HTTPException
    except Exception as e:                                                                                                              # Catch unexpected exceptions
        current_app.logger.error(f"Error in upload_neighbors: {str(e)}")                                                                # Log server error
        return jsonify({'success': False, 'error': _('Error computing neighbors: %(err)s', err=str(e))}), 500                           # Return HTTP 500


@neighbors_bp.route('/recalculate_neighbors', methods=['POST'])                                                                         # Bind recalculation endpoint
def recalculate_neighbors():
    """
    recalculate_neighbors
    Recompute neighbors for an already uploaded or generated cloud CSV with a new nvec.

    Input:
        None (Uses request.get_json())

    Output:
        response      tuple           JSON response matching /upload_neighbors payload.
    """
    try:                                                                                                                                # Wrap recalculation workflow
        data = request.get_json(silent=True)                                                                                            # Parse JSON request payload
        if not data or not data.get('filename'):                                                                                        # Validate filename field
            return jsonify({'success': False, 'error': _('No CSV file specified')}), 400                                                # Return HTTP 400

        requested_name = str(data['filename'])                                                                                          # Extract target filename
        if not allowed_csv_file(requested_name):                                                                                        # Enforce CSV extension
            return jsonify({'success': False, 'error': _('Invalid file type. Please upload a CSV file.')}), 400                         # Return HTTP 400

        nvec = _parse_valid_nvec(data.get('nvec', 9))                                                                                   # Validate requested neighbor count
        if nvec is None:                                                                                                                # Reject invalid nvec
            return jsonify({                                                                                                            # Return HTTP 400
                'success': False,
                'error':   _(
                    'Number of neighbors must be an integer between %(min_val)d and %(max_val)d.',
                    min_val=MIN_NEIGHBORS,
                    max_val=MAX_NEIGHBORS,
                ),
            }), 400

        source = str(data.get('source', 'output')).lower()                                                                              # Determine file lookup scope
        if source == 'example':                                                                                                         # Load built-in gallery example CSV
            examples_dir = os.path.join(current_app.static_folder, 'examples')                                                          # Locate static examples directory
            target_path  = resolve_safe_path(examples_dir, requested_name)                                                              # Guard against path traversal
            if not target_path:                                                                                                         # Reject unsafe filenames
                return jsonify({'success': False, 'error': _('Invalid filename')}), 400                                                 # Return HTTP 400
            if not os.path.isfile(target_path):                                                                                         # Confirm example file exists
                return jsonify({'success': False, 'error': _('CSV file not found')}), 404                                               # Return HTTP 404
            payload, status_code = _compute_and_package_neighbors(                                                                      # Compute neighbors from example cloud
                target_path, os.path.basename(target_path), nvec, source='example'
            )
            return jsonify(payload), status_code                                                                                        # Return JSON payload

        upload_dir = current_app.config['UPLOAD_FOLDER']                                                                                # Uploaded clouds directory
        output_dir = current_app.config['OUTPUT_FOLDER']                                                                                # Generated clouds directory
        if not resolve_safe_path(upload_dir, requested_name):                                                                           # Reject traversal before searching
            return jsonify({'success': False, 'error': _('Invalid filename')}), 400                                                     # Return HTTP 400

        found = resolve_existing_artifact(requested_name, [upload_dir, output_dir])                                                     # Locate existing cloud CSV
        if not found:                                                                                                                   # Handle missing file
            return jsonify({'success': False, 'error': _('CSV file not found')}), 404                                                   # Return HTTP 404

        target_path, _owner_dir = found                                                                                                   # Unpack resolved path
        payload, status_code = _compute_and_package_neighbors(                                                                          # Recompute neighbors and regenerate outputs
            target_path, os.path.basename(target_path), nvec, source='output'
        )
        return jsonify(payload), status_code                                                                                            # Return JSON payload

    except HTTPException:                                                                                                               # Allow Flask errorhandlers (e.g. 413) to respond
        raise                                                                                                                           # Propagate HTTPException
    except Exception as e:                                                                                                              # Catch unexpected exceptions
        current_app.logger.error(f"Error in recalculate_neighbors: {str(e)}")                                                           # Log error trace
        return jsonify({'success': False, 'error': _('Error computing neighbors: %(err)s', err=str(e))}), 500                           # Return HTTP 500
