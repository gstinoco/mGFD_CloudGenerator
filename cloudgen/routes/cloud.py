"""
Cloud — CSV Upload, Point Cloud Generation, and Artifact Download Routes

Overview:
    Provides Flask endpoints for uploading and summarizing boundary contour CSVs,
    reusing existing pipeline CSV artifacts, generating Regular or Natural (Poisson)
    2D point clouds via the mGFD library, and serving generated artifacts safely.

Public API:
    cloud_generator
    upload_csv
    load_existing_csv
    generate_cloud_api
    generate_cloud_natural_api
    download_file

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

import csv                                                                                                                              # CSV parsing utilities
import math                                                                                                                             # Finiteness validation
import os                                                                                                                               # Filesystem path helpers
import shutil                                                                                                                           # File copying between pipeline folders

from datetime import datetime                                                                                                           # Timestamp generation
from flask import current_app, jsonify, render_template, request, send_from_directory, url_for                                          # Flask core handlers
from flask_babel import gettext as _                                                                                                    # Localization helper
from mGFD.cloud_generator import generate_cloud_natural, generate_cloud_regular                                                         # Official mGFD cloud generators
from werkzeug.exceptions import HTTPException                                                                                           # Propagate HTTP errors such as 413
from werkzeug.utils import secure_filename                                                                                              # Filename sanitization

from cloudgen.config import MAX_DENSITY_MULTIPLIER, MIN_DENSITY_MULTIPLIER, PLOT_LOCK                                                     # Density bounds and plotting lock
from cloudgen.services.security import allowed_csv_file, resolve_existing_artifact, resolve_safe_path                                   # Validation and path containment guards

from . import cloud_bp                                                                                                                  # Module Blueprint


def _analyze_contour_csv(filepath, filename):
    """
    _analyze_contour_csv
    Validate a boundary CSV file and summarize its points and regions.

    Input:
        filepath      str             Absolute path to the CSV file on disk.
        filename      str             Safe basename used to reference the file.

    Output:
        summary       tuple           (payload_dict, status_code) ready for JSON serialization.
    """
    points = []                                                                                                                         # Accumulate parsed coordinate rows
    with open(filepath, 'r', newline='', encoding='utf-8-sig') as f:                                                                    # Open CSV handling UTF-8 BOM
        reader = csv.DictReader(f)                                                                                                      # Initialize dictionary row reader

        if not reader.fieldnames:                                                                                                       # Guard empty files
            return {'success': False, 'error': _('Empty CSV file')}, 400                                                                # Return HTTP 400

        reader.fieldnames = [col.strip() for col in reader.fieldnames]                                                                  # Strip whitespace directly on reader fieldnames
        required_columns  = ['x', 'y']                                                                                                  # Minimum required coordinate columns
        if not all(col in reader.fieldnames for col in required_columns):                                                               # Enforce required header columns
            return {                                                                                                                    # Report missing required columns
                'success': False,
                'error':   _('CSV file must contain columns: %(cols)s', cols=', '.join(required_columns)),
            }, 400

        has_region     = 'region' in reader.fieldnames                                                                                  # Detect optional region column
        unique_regions = set()                                                                                                          # Track distinct region IDs

        for row in reader:                                                                                                              # Parse coordinate rows
            x_val = row['x'].strip() if row.get('x') else ''                                                                            # Extract trimmed X string
            y_val = row['y'].strip() if row.get('y') else ''                                                                            # Extract trimmed Y string
            if not x_val or not y_val:                                                                                                  # Skip blank rows
                continue                                                                                                                # Advance to next CSV row

            try:                                                                                                                        # Convert coordinate strings to floats
                x = float(x_val)                                                                                                        # Parse X coordinate
                y = float(y_val)                                                                                                        # Parse Y coordinate
            except ValueError:                                                                                                          # Reject non-numeric coordinates
                return {'success': False, 'error': _('Columns x and y must contain numeric values')}, 400                               # Return HTTP 400

            if not (math.isfinite(x) and math.isfinite(y)):                                                                             # Reject NaN or infinite coordinates
                return {'success': False, 'error': _('Columns x and y must contain numeric values')}, 400                               # Return HTTP 400

            point = {'x': x, 'y': y}                                                                                                    # Initialize point record
            if has_region and row.get('region'):                                                                                        # Parse optional region ID
                r_val = str(row['region']).strip()                                                                                      # Trim whitespace from region value
                if r_val:                                                                                                               # Store non-empty region identifier
                    try:                                                                                                                # Prefer integer representation when numeric
                        r_int = int(float(r_val))                                                                                       # Convert numeric string to int
                        unique_regions.add(r_int)                                                                                       # Record integer region ID
                        point['region'] = r_int                                                                                         # Attach integer region ID
                    except (ValueError, TypeError):                                                                                     # Keep textual region IDs intact
                        unique_regions.add(r_val)                                                                                       # Record string region ID
                        point['region'] = r_val                                                                                         # Attach string region ID

            points.append(point)                                                                                                        # Append validated point

    if not points:                                                                                                                      # Reject CSVs with zero valid coordinates
        return {'success': False, 'error': _('No valid coordinate points found in CSV file')}, 400                                      # Return HTTP 400

    if has_region and unique_regions:                                                                                                   # Format sorted region list
        total_regions = len(unique_regions)                                                                                             # Count unique regions
        try:                                                                                                                            # Sort numerically when homogeneous
            sorted_regions = sorted(list(unique_regions))                                                                               # Numeric sort
        except TypeError:                                                                                                               # Fallback to lexicographical sort
            sorted_regions = sorted(list(unique_regions), key=str)                                                                      # String sort
        regions_info = [f"Region {r}" for r in sorted_regions]                                                                          # Format region labels
    else:                                                                                                                               # Single default region when column absent
        total_regions = 1                                                                                                               # Default region count
        regions_info  = ["Region 1"]                                                                                                    # Default region label

    return {                                                                                                                            # Return validated dataset summary
        'success':      True,
        'filename':     filename,
        'url':          url_for('contour.uploaded_file', filename=filename),
        'total_points': len(points),
        'regions':      total_regions,
        'region_list':  regions_info,
        'rows':         len(points),
        'preview':      points[:5],
    }, 200


def _handle_generate_cloud(method):
    """
    _handle_generate_cloud
    Validate request parameters and execute Regular or Natural mGFD point cloud generation.

    Input:
        method        str             Generation mode ('regular' or 'natural').

    Output:
        response      tuple           JSON response dictionary and HTTP status code.
    """
    data = request.get_json(silent=True)                                                                                                # Parse JSON request body safely
    if not data:                                                                                                                        # Guard empty or invalid JSON body
        return jsonify({'success': False, 'error': _('Invalid or empty JSON request body')}), 400                                       # Return HTTP 400

    csv_filename = data.get('csv_filename')                                                                                             # Read target contour CSV filename
    if not csv_filename:                                                                                                                # Guard missing filename
        return jsonify({'success': False, 'error': _('No CSV file specified')}), 400                                                    # Return HTTP 400

    filepath = resolve_safe_path(current_app.config['UPLOAD_FOLDER'], csv_filename)                                                     # Validate filename inside UPLOAD_FOLDER
    if not filepath:                                                                                                                    # Reject path traversal attempts
        return jsonify({'success': False, 'error': _('Invalid filename')}), 400                                                         # Return HTTP 400

    if not os.path.isfile(filepath):                                                                                                    # Ensure input CSV exists on disk
        return jsonify({'success': False, 'error': _('CSV file not found')}), 404                                                       # Return HTTP 404

    regiones_inside = bool(data.get('regiones_inside', False))                                                                          # Parse interior region toggle
    try:                                                                                                                                # Validate density multiplier parameter
        density_multiplier = float(data.get('density_multiplier', 1.0))                                                                 # Parse density multiplier float
    except (TypeError, ValueError):                                                                                                     # Reject non-numeric multiplier
        return jsonify({'success': False, 'error': _('Invalid density multiplier')}), 400                                               # Return HTTP 400

    if not math.isfinite(density_multiplier) or not (MIN_DENSITY_MULTIPLIER <= density_multiplier <= MAX_DENSITY_MULTIPLIER):           # Enforce safe density bounds
        return jsonify({                                                                                                                # Return HTTP 400 for out-of-range values
            'success': False,
            'error':   _(
                'Density multiplier must be between %(min_val)s and %(max_val)s.',
                min_val=MIN_DENSITY_MULTIPLIER,
                max_val=MAX_DENSITY_MULTIPLIER,
            ),
        }), 400

    try:                                                                                                                                # Execute mGFD cloud generator
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')                                                                            # Create unique output timestamp
        base_name = os.path.splitext(os.path.basename(filepath))[0]                                                                     # Extract safe file stem
        suffix    = 'cloud_natural' if method == 'natural' else 'cloud'                                                                 # Select suffix by algorithm

        output_filename = f"{base_name}_{suffix}_{timestamp}.csv"                                                                       # Compose output CSV filename
        output_file     = resolve_safe_path(current_app.config['OUTPUT_FOLDER'], output_filename)                                       # Resolve safe destination path
        if not output_file:                                                                                                             # Guard resolved output path
            return jsonify({'success': False, 'error': _('Invalid output filename')}), 400                                              # Return HTTP 400

        generator_fn = generate_cloud_natural if method == 'natural' else generate_cloud_regular                                        # Select mGFD generation strategy
        log_label    = 'Natural Distribution' if method == 'natural' else 'Regular Distribution'                                        # Human-readable label for logs
        current_app.logger.info(f"Starting {log_label} cloud generation for {csv_filename}")                                            # Log generation start

        with PLOT_LOCK:                                                                                                                 # Serialize pyplot figure rendering across threads
            result = generator_fn(
                csv_file           = filepath,
                output_file        = output_file,
                inside_regions     = regiones_inside,
                cloud_size         = None,
                density_multiplier = density_multiplier,
            )

        success = result.get('success', False) if result else False                                                                     # Check mGFD status flag
        if not success:                                                                                                                 # Report algorithm failure
            current_app.logger.error(f"{log_label} cloud generation failed: {result}")                                                  # Log failure details
            error_msg = (                                                                                                               # Select localized failure message
                _('Error in Natural Distribution cloud generation')
                if method == 'natural'
                else _('Error in cloud generation')
            )
            return jsonify({'success': False, 'error': error_msg}), 500                                                                 # Return HTTP 500

        generated_files = []                                                                                                            # Collect generated artifact basenames
        primary_csv     = None                                                                                                          # Track main CSV output filename

        for key in ('output_file', 'visualization_file', 'visualization_svg_file'):                                                     # Inspect generated artifacts
            artifact_path = result.get(key)                                                                                             # Read returned file path
            if artifact_path and os.path.isfile(artifact_path):                                                                         # Verify file exists on disk
                artifact_name = os.path.basename(artifact_path)                                                                         # Extract basename only
                generated_files.append(artifact_name)                                                                                   # Append to downloadable file list
                if key == 'output_file':                                                                                                # Store primary CSV filename
                    primary_csv = artifact_name                                                                                         # Save CSV name for pipeline handoff

        total_nodes = int(result.get('total_nodes', 0) or 0)                                                                            # Extract total generated node count
        regions_gen = int(result.get('regions_generated', 0) or 0)                                                                      # Extract generated region count
        current_app.logger.info(f"{log_label} completed. Files: {generated_files}, Nodes: {total_nodes}, Regions: {regions_gen}")       # Log summary metrics

        success_msg = (                                                                                                                 # Select localized completion message
            _('Cloud with Natural Distribution generated successfully')
            if method == 'natural'
            else _('Cloud generated successfully')
        )
        return jsonify({                                                                                                                # Return generation result payload
            'success':           True,
            'message':           success_msg,
            'files':             generated_files,
            'csv_filename':      primary_csv,
            'total_nodes':       total_nodes,
            'regions_generated': regions_gen,
            'main_region_nodes': int(result.get('main_region_nodes', 0) or 0),
            'cloud_size':        result.get('cloud_size'),
        }), 200

    except Exception as e:                                                                                                              # Catch unexpected generation exceptions
        current_app.logger.error(f"Error in {method} cloud generation: {str(e)}")                                                       # Log exception details
        return jsonify({                                                                                                                # Return failure response
            'success': False,
            'error':   _('Error generating point cloud: %(err)s', err=str(e)),
        }), 500


@cloud_bp.route('/cloud_generator')                                                                                                     # Bind CloudGenerator UI route
def cloud_generator():
    """
    cloud_generator
    Render the CloudGenerator page for point cloud generation from CSV contours.

    Input:
        None

    Output:
        html          str             Rendered HTML template for CloudGenerator.
    """
    return render_template('tools/cloud_generator.html')                                                                                # Serve CloudGenerator view


@cloud_bp.route('/upload_csv', methods=['POST'])                                                                                        # Bind CSV upload endpoint
def upload_csv():
    """
    upload_csv
    Handle contour CSV uploads, validate required columns, and summarize regions.

    Input:
        None (Uses request.files)

    Output:
        response      tuple           JSON summary payload or error response.
    """
    try:                                                                                                                                # Guard upload parsing
        if 'file' not in request.files:                                                                                                 # Verify file part presence
            return jsonify({'success': False, 'error': _('No file selected')}), 400                                                     # Reject missing payload

        file = request.files['file']                                                                                                    # Extract file object
        if not file or file.filename == '':                                                                                             # Verify non-empty filename
            return jsonify({'success': False, 'error': _('No file selected')}), 400                                                     # Reject empty filename

        if not allowed_csv_file(file.filename):                                                                                         # Validate CSV file extension
            return jsonify({'success': False, 'error': _('File type not allowed')}), 400                                                # Reject non-CSV upload

        timestamp         = datetime.now().strftime('%Y%m%d_%H%M%S')                                                                    # Generate timestamp suffix
        original_filename = secure_filename(file.filename)                                                                              # Sanitize uploaded filename
        name, ext         = os.path.splitext(original_filename)                                                                         # Split stem and extension
        safe_stem         = name or 'contours'                                                                                          # Ensure non-empty stem
        filename          = f"{safe_stem}_{timestamp}{ext.lower()}"                                                                     # Compose unique safe filename

        filepath = resolve_safe_path(current_app.config['UPLOAD_FOLDER'], filename)                                                     # Resolve canonical destination path
        if not filepath:                                                                                                                # Guard unsafe target path
            return jsonify({'success': False, 'error': _('Invalid filename')}), 400                                                     # Return HTTP 400

        file.save(filepath)                                                                                                             # Save uploaded CSV to disk

        try:                                                                                                                            # Parse and validate CSV structure
            payload, status_code = _analyze_contour_csv(filepath, filename)                                                             # Run CSV analysis helper
            if status_code != 200 and os.path.exists(filepath):                                                                         # Remove rejected CSV file
                os.remove(filepath)                                                                                                     # Clean invalid upload
            return jsonify(payload), status_code                                                                                        # Return validation result
        except Exception as e:                                                                                                          # Clean up on unexpected parse errors
            if os.path.exists(filepath):                                                                                                # Remove unreadable file
                os.remove(filepath)                                                                                                     # Delete from disk
            return jsonify({                                                                                                            # Return parse failure
                'success': False,
                'error':   _('Error processing CSV file: %(err)s', err=str(e)),
            }), 400

    except HTTPException:                                                                                                               # Allow Flask errorhandlers (e.g. 413) to respond
        raise                                                                                                                           # Propagate HTTPException
    except Exception as e:                                                                                                              # Catch top-level server faults
        current_app.logger.error(f"Error in upload_csv: {e}")                                                                           # Log server error
        return jsonify({'success': False, 'error': _('Internal server error')}), 500                                                    # Return generic server error


@cloud_bp.route('/load_existing_csv', methods=['POST'])                                                                                 # Bind pipeline handoff endpoint
def load_existing_csv():
    """
    load_existing_csv
    Load an existing contour CSV from OUTPUT_FOLDER or UPLOAD_FOLDER into CloudGenerator.

    Input:
        None (Uses request.get_json())

    Output:
        response      tuple           JSON summary identical to /upload_csv.
    """
    try:                                                                                                                                # Wrap artifact resolution and analysis
        data = request.get_json(silent=True)                                                                                            # Parse JSON request body
        if not data or not data.get('filename'):                                                                                        # Validate filename parameter
            return jsonify({'success': False, 'error': _('No CSV file specified')}), 400                                                # Return HTTP 400

        requested_name = str(data['filename'])                                                                                          # Extract target filename
        if not allowed_csv_file(requested_name):                                                                                        # Enforce CSV extension
            return jsonify({'success': False, 'error': _('File type not allowed')}), 400                                                # Reject non-CSV files

        upload_dir = current_app.config['UPLOAD_FOLDER']                                                                                # Target working upload directory
        output_dir = current_app.config['OUTPUT_FOLDER']                                                                                # Export directory from ContourCreator

        if not resolve_safe_path(output_dir, requested_name):                                                                           # Validate filename characters before lookup
            return jsonify({'success': False, 'error': _('Invalid filename')}), 400                                                     # Reject traversal attempts

        found = resolve_existing_artifact(requested_name, [output_dir, upload_dir])                                                     # Search output then upload folders
        if not found:                                                                                                                   # Handle missing artifact
            return jsonify({'success': False, 'error': _('CSV file not found')}), 404                                                   # Return HTTP 404

        found_path, owner_dir = found                                                                                                   # Unpack located file path
        target_name           = os.path.basename(found_path)                                                                            # Safe basename
        working_path          = resolve_safe_path(upload_dir, target_name)                                                              # Destination path in UPLOAD_FOLDER
        if not working_path:                                                                                                            # Guard destination path
            return jsonify({'success': False, 'error': _('Invalid filename')}), 400                                                     # Return HTTP 400

        if os.path.realpath(owner_dir) != os.path.realpath(upload_dir):                                                                 # Copy exported file into UPLOAD_FOLDER
            shutil.copy2(found_path, working_path)                                                                                      # Stage file for CloudGenerator endpoints

        payload, status_code = _analyze_contour_csv(working_path, target_name)                                                          # Validate and summarize CSV
        return jsonify(payload), status_code                                                                                            # Return analysis response

    except Exception as e:                                                                                                              # Catch unexpected handoff errors
        current_app.logger.error(f"Error in load_existing_csv: {e}")                                                                    # Log exception
        return jsonify({'success': False, 'error': _('Internal server error')}), 500                                                    # Return generic error


@cloud_bp.route('/generate_cloud', methods=['POST'])                                                                                    # Bind Regular cloud generation route
def generate_cloud_api():
    """
    generate_cloud_api
    Generate a 2D point cloud using Regular Distribution from an uploaded contour CSV.

    Input:
        None (Uses request.get_json())

    Output:
        response      tuple           JSON response with generated file names and node counts.
    """
    return _handle_generate_cloud('regular')                                                                                            # Delegate to shared generator handler


@cloud_bp.route('/generate_cloud_natural', methods=['POST'])                                                                            # Bind Natural cloud generation route
def generate_cloud_natural_api():
    """
    generate_cloud_natural_api
    Generate a 2D point cloud using Natural (Poisson disk) Distribution from a contour CSV.

    Input:
        None (Uses request.get_json())

    Output:
        response      tuple           JSON response with generated file names and node counts.
    """
    return _handle_generate_cloud('natural')                                                                                            # Delegate to shared generator handler


@cloud_bp.route('/download/<filename>')                                                                                                 # Bind output artifact download route
def download_file(filename):
    """
    download_file
    Serve generated files safely as downloadable attachments from OUTPUT_FOLDER.

    Input:
        filename      str             Name of the output file to download.

    Output:
        response      Response        File attachment response or JSON 404 when invalid/missing.
    """
    filepath = resolve_safe_path(current_app.config['OUTPUT_FOLDER'], filename)                                                         # Validate requested filename safely
    if not filepath or not os.path.isfile(filepath):                                                                                    # Verify file exists inside OUTPUT_FOLDER
        return jsonify({'success': False, 'error': _('File not found')}), 404                                                           # Return HTTP 404 when missing or unsafe
    return send_from_directory(current_app.config['OUTPUT_FOLDER'], os.path.basename(filepath), as_attachment=True)                     # Stream download attachment
