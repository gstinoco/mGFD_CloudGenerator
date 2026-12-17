"""
Viewer — Point Cloud and Contour Inspection Routes

Overview:
    Handles CloudViewer page rendering, CSV uploads for both boundary contours
    and classified point clouds, loading existing pipeline or example CSV files,
    and returning coordinates alongside O(N log N) spacing metrics.

Public API:
    viewer
    upload_viewer
    load_viewer_file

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

import os                                                                                                                               # Filesystem path operations

from datetime import datetime                                                                                                           # Timestamp formatting
from flask import current_app, jsonify, render_template, request                                                                        # Flask handlers
from flask_babel import gettext as _                                                                                                    # Localization helper
from werkzeug.exceptions import HTTPException                                                                                           # Propagate HTTP errors such as 413
from werkzeug.utils import secure_filename                                                                                              # Filename sanitization

from cloudgen.services.neighbors import compute_density_metrics, detect_csv_data_type, read_cloud_data                                  # CSV parsing and spacing metrics
from cloudgen.services.security import allowed_csv_file, resolve_existing_artifact, resolve_safe_path                                   # Validation and path security helpers

from . import viewer_bp                                                                                                                 # Module Blueprint


def _build_viewer_payload(filepath, display_filename):
    """
    _build_viewer_payload
    Read a contour or cloud CSV file and package coordinates, metadata, and metrics.

    Input:
        filepath         str          Absolute path to the CSV file on disk.
        display_filename str          Safe filename returned to the frontend.

    Output:
        result           tuple        (payload_dict, status_code) for JSON serialization.
    """
    points, regions, classifications = read_cloud_data(filepath, require_classification=False)                                          # Parse contours or clouds uniformly
    if points is None or len(points) == 0:                                                                                              # Guard empty or invalid CSV datasets
        return {'success': False, 'error': _('Failed to load points from CSV or file is empty')}, 400                                   # Return HTTP 400

    data_type = detect_csv_data_type(filepath)                                                                                          # Distinguish contour vs classified cloud
    metrics   = compute_density_metrics(points)                                                                                         # Compute O(N log N) spacing summary

    return {                                                                                                                            # Package viewer state payload
        'success':         True,
        'filename':        display_filename,
        'data_type':       data_type,
        'points':          points.tolist() if hasattr(points, 'tolist') else points,
        'regions':         regions.tolist() if hasattr(regions, 'tolist') else regions,
        'classifications': classifications.tolist() if hasattr(classifications, 'tolist') else classifications,
        'total_points':    len(points),
        'metrics':         metrics,
    }, 200


@viewer_bp.route('/viewer')                                                                                                             # Bind CloudViewer page route
def viewer():
    """
    viewer
    Render the CloudViewer page for interactive contour and point cloud inspection.

    Input:
        None

    Output:
        html          str             Rendered HTML template for CloudViewer.
    """
    return render_template('tools/viewer.html')                                                                                         # Serve viewer template


@viewer_bp.route('/upload_viewer', methods=['POST'])                                                                                    # Bind viewer CSV upload endpoint
def upload_viewer():
    """
    upload_viewer
    Handle CSV file uploads (contours or clouds) and return parsed data for CloudViewer.

    Input:
        None (Uses request.files)

    Output:
        response      tuple           JSON response with coordinates, regions, classes, and metrics.
    """
    try:                                                                                                                                # Guard upload and parsing pipeline
        if 'file' not in request.files:                                                                                                 # Verify file field presence
            return jsonify({'success': False, 'error': _('No file selected')}), 400                                                     # Reject missing file

        file = request.files['file']                                                                                                    # Extract file wrapper
        if not file or file.filename == '':                                                                                             # Verify non-empty filename
            return jsonify({'success': False, 'error': _('No file selected')}), 400                                                     # Reject empty name

        if not allowed_csv_file(file.filename):                                                                                         # Enforce CSV extension
            return jsonify({'success': False, 'error': _('Invalid file type. Please upload a CSV file.')}), 400                         # Reject invalid extension

        filename        = secure_filename(file.filename)                                                                                # Sanitize filename
        stem, ext       = os.path.splitext(filename)                                                                                    # Split stem and extension
        safe_stem       = stem or 'viewer'                                                                                              # Ensure non-empty stem
        timestamp       = datetime.now().strftime("%Y%m%d_%H%M%S")                                                                      # Generate timestamp suffix
        unique_filename = f"viewer_{timestamp}_{safe_stem}{ext.lower()}"                                                                # Compose unique safe filename
        input_path      = resolve_safe_path(current_app.config['UPLOAD_FOLDER'], unique_filename)                                       # Resolve canonical destination path
        if not input_path:                                                                                                              # Reject invalid paths
            return jsonify({'success': False, 'error': _('Invalid filename')}), 400                                                     # Return HTTP 400

        file.save(input_path)                                                                                                           # Save uploaded CSV to disk
        payload, status_code = _build_viewer_payload(input_path, unique_filename)                                                       # Parse coordinates and spacing metrics
        if status_code != 200 and os.path.exists(input_path):                                                                           # Remove rejected CSV file
            os.remove(input_path)                                                                                                       # Clean disk
        return jsonify(payload), status_code                                                                                            # Return viewer payload

    except HTTPException:                                                                                                               # Allow Flask errorhandlers (e.g. 413) to respond
        raise                                                                                                                           # Propagate HTTPException
    except Exception as e:                                                                                                              # Catch unexpected exceptions
        current_app.logger.error(f"Error in upload_viewer: {str(e)}")                                                                   # Log server error
        return jsonify({'success': False, 'error': _('Error loading viewer data: %(err)s', err=str(e))}), 500                           # Return HTTP 500


@viewer_bp.route('/load_viewer_file', methods=['POST'])                                                                                 # Bind pipeline/example loader route
def load_viewer_file():
    """
    load_viewer_file
    Load an existing CSV artifact from OUTPUT_FOLDER, UPLOAD_FOLDER, or static/examples.

    Input:
        None (Uses request.get_json())

    Output:
        response      tuple           JSON response matching /upload_viewer payload.
    """
    try:                                                                                                                                # Wrap artifact resolution and parsing
        data = request.get_json(silent=True)                                                                                            # Parse JSON request payload
        if not data or not data.get('filename'):                                                                                        # Validate filename parameter
            return jsonify({'success': False, 'error': _('No CSV file specified')}), 400                                                # Return HTTP 400

        requested_name = str(data['filename'])                                                                                          # Extract target filename
        source         = str(data.get('source', 'output')).lower()                                                                      # Determine search scope
        if not allowed_csv_file(requested_name):                                                                                        # Enforce CSV extension
            return jsonify({'success': False, 'error': _('Invalid file type. Please upload a CSV file.')}), 400                         # Return HTTP 400

        if source == 'example':                                                                                                         # Load built-in gallery example CSV
            examples_dir = os.path.join(current_app.static_folder, 'examples')                                                          # Locate examples directory
            target_path  = resolve_safe_path(examples_dir, requested_name)                                                              # Guard against traversal
            if not target_path:                                                                                                         # Reject unsafe filenames
                return jsonify({'success': False, 'error': _('Invalid filename')}), 400                                                 # Return HTTP 400
            if not os.path.isfile(target_path):                                                                                         # Check example presence
                return jsonify({'success': False, 'error': _('File not found')}), 404                                                   # Return HTTP 404
        else:                                                                                                                           # Load generated or uploaded artifact
            output_dir = current_app.config['OUTPUT_FOLDER']                                                                            # Primary output directory
            upload_dir = current_app.config['UPLOAD_FOLDER']                                                                            # Secondary upload directory
            if not resolve_safe_path(output_dir, requested_name):                                                                       # Reject traversal before searching
                return jsonify({'success': False, 'error': _('Invalid filename')}), 400                                                 # Return HTTP 400
            found = resolve_existing_artifact(requested_name, [output_dir, upload_dir])                                                 # Locate file safely
            if not found:                                                                                                               # Report missing artifact
                return jsonify({'success': False, 'error': _('File not found')}), 404                                                   # Return HTTP 404
            target_path = found[0]                                                                                                      # Use resolved artifact path

        payload, status_code = _build_viewer_payload(target_path, os.path.basename(target_path))                                        # Parse CSV and compute spacing metrics
        return jsonify(payload), status_code                                                                                            # Return viewer payload

    except Exception as e:                                                                                                              # Catch unexpected runtime errors
        current_app.logger.error(f"Error in load_viewer_file: {str(e)}")                                                                # Log error trace
        return jsonify({'success': False, 'error': _('Internal server error')}), 500                                                    # Return HTTP 500
