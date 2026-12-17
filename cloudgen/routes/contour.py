"""
Contour — Image Segmentation, Mask Refinement, and Multi-Format Contour Export Routes

Overview:
    Exposes Flask endpoints for image upload, adaptive Flood Fill detection,
    multi-seed segmentation, GrabCut extraction, brush mask refinement, and
    normalized/scaled contour export in CSV, GeoJSON, SVG, and DXF formats.

Public API:
    contour_creator
    upload_file
    uploaded_file
    detect_region
    interactive_segmentation
    grabcut_segmentation
    refine_with_brush
    save_coordinates
    export_single_region
    save_all_coordinates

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

import csv                                                                                                                              # CSV coordinate writing
import os                                                                                                                               # OS path manipulation
import cv2                                                                                                                              # Computer Vision processing
import numpy as np                                                                                                                      # Matrix manipulation

from datetime import datetime                                                                                                           # Date formatting
from flask import current_app, jsonify, render_template, request, send_from_directory, url_for                                          # Flask request handlers
from flask_babel import gettext as _                                                                                                    # Localization helper
from werkzeug.exceptions import HTTPException                                                                                           # Propagate HTTP errors such as 413
from werkzeug.utils import secure_filename                                                                                              # Secure upload naming

from cloudgen.config import ALLOWED_IMAGE_EXTENSIONS                                                                                    # Allowed raster extensions
from cloudgen.services import detection as contour_detection                                                                            # Core vision algorithms
from cloudgen.services.export import (                                                                                                    # Contour export and normalization helpers
    ALLOWED_EXPORT_FORMATS,                                                                                                               # Supported export formats
    contours_to_normalized_points,                                                                                                        # Contour normalization helper
    normalize_regions_coordinates,                                                                                                        # Multi-region collective scaler
    parse_region_number,                                                                                                                  # Region ID parser
    write_contour_export,                                                                                                                 # Format serializer
)
from cloudgen.services.geometry import calculate_export_scale, transform_coordinate                                                       # Coordinate scaling and Y-flip
from cloudgen.services.security import allowed_file, resolve_safe_path                                                                    # Validation and path containment guards

from . import contour_bp                                                                                                                # Import local blueprint


@contour_bp.route('/contour_creator')                                                                                                   # Bind ContourCreator UI route
def contour_creator():
    """
    contour_creator
    Render the ContourCreator page for image processing and region detection.

    Input:
        None

    Output:
        html          str             Rendered HTML template for ContourCreator.
    """
    return render_template('tools/contour_creator.html')                                                                                # Serve ContourCreator view


@contour_bp.route('/upload', methods=['POST'])                                                                                          # Bind image upload endpoint
def upload_file():
    """
    upload_file
    Handle raster image uploads with extension validation and safe disk storage.

    Input:
        None (Uses request.files)

    Output:
        response      tuple           JSON response with status, filename, and serve URL.
    """
    try:                                                                                                                                # Guard upload IO operations
        if 'file' not in request.files:                                                                                                 # Verify file field presence
            return jsonify({'success': False, 'error': _('No file selected')}), 400                                                     # Reject missing file part

        file = request.files['file']                                                                                                    # Retrieve uploaded file wrapper
        if not file or file.filename == '':                                                                                             # Verify non-empty filename
            return jsonify({'success': False, 'error': _('No file selected')}), 400                                                     # Reject empty file selection

        if not allowed_file(file.filename, ALLOWED_IMAGE_EXTENSIONS):                                                                   # Validate against image whitelist
            return jsonify({'success': False, 'error': _('File type not allowed')}), 400                                                # Reject unsupported format

        timestamp         = datetime.now().strftime('%Y%m%d_%H%M%S')                                                                    # Generate unique timestamp suffix
        original_filename = secure_filename(file.filename)                                                                              # Sanitize uploaded filename
        name, ext         = os.path.splitext(original_filename)                                                                         # Split stem and extension
        safe_stem         = name or 'image'                                                                                             # Ensure non-empty filename stem
        filename          = f"{safe_stem}_{timestamp}{ext.lower()}"                                                                     # Compose final safe filename

        filepath          = resolve_safe_path(current_app.config['UPLOAD_FOLDER'], filename)                                            # Resolve canonical destination path
        if not filepath:                                                                                                                # Guard against edge-case unsafe names
            return jsonify({'success': False, 'error': _('Invalid filename')}), 400                                                     # Reject unsafe destination path

        file.save(filepath)                                                                                                             # Write uploaded bytes to disk
        file_url = url_for('contour.uploaded_file', filename=filename)                                                                  # Generate subpath-aware serve URL

        return jsonify({                                                                                                                # Return upload metadata
            'success':  True,
            'filename': filename,
            'url':      file_url,
        }), 200

    except HTTPException:                                                                                                               # Allow Flask errorhandlers (e.g. 413) to respond
        raise                                                                                                                           # Propagate HTTPException
    except Exception as e:                                                                                                              # Catch unexpected upload failures
        current_app.logger.error(f"Error in upload_file: {e}")                                                                          # Log server trace
        return jsonify({'success': False, 'error': _('Internal server error')}), 500                                                    # Return generic error


@contour_bp.route('/uploads/<filename>')                                                                                                # Bind uploaded artifact serving route
def uploaded_file(filename):
    """
    uploaded_file
    Serve safely validated uploaded files from the upload directory.

    Input:
        filename      str             Name of the file to serve.

    Output:
        response      Response        File response or JSON 404 when invalid/missing.
    """
    filepath = resolve_safe_path(current_app.config['UPLOAD_FOLDER'], filename)                                                         # Validate requested filename
    if not filepath or not os.path.isfile(filepath):                                                                                    # Check presence on disk
        return jsonify({'success': False, 'error': _('File not found')}), 404                                                           # Return 404 for missing or unsafe file
    return send_from_directory(current_app.config['UPLOAD_FOLDER'], os.path.basename(filepath))                                         # Stream file to client


@contour_bp.route('/detect_region', methods=['POST'])                                                                                   # Bind single-seed region detection route
def detect_region():
    """
    detect_region
    Detect a connected image region starting from a user click coordinate.

    Input:
        None (Uses request.get_json())

    Output:
        response      tuple           JSON response with normalized contour points and algorithm tag.
    """
    try:                                                                                                                                # Wrap OpenCV detection pipeline
        data = request.get_json(silent=True)                                                                                            # Parse JSON payload safely
        if not data or 'filename' not in data or 'x' not in data or 'y' not in data:                                                    # Validate required fields
            return jsonify({'success': False, 'error': _('Incomplete data')}), 400                                                      # Reject malformed request

        filepath = resolve_safe_path(current_app.config['UPLOAD_FOLDER'], data.get('filename'))                                         # Validate filename against UPLOAD_FOLDER
        if not filepath:                                                                                                                # Reject path traversal attempts
            return jsonify({'success': False, 'error': _('Invalid filename')}), 400                                                     # Return HTTP 400

        if not os.path.isfile(filepath):                                                                                                # Verify source image exists
            return jsonify({'success': False, 'error': _('File not found')}), 404                                                       # Return HTTP 404

        try:                                                                                                                            # Parse numeric parameters
            x         = int(data['x'])                                                                                                  # Seed X pixel coordinate
            y         = int(data['y'])                                                                                                  # Seed Y pixel coordinate
            tolerance = max(1, min(int(data.get('tolerance', 30)), 150))                                                                # Clamp Flood Fill tolerance
        except (TypeError, ValueError):                                                                                                 # Reject non-numeric inputs
            return jsonify({'success': False, 'error': _('Invalid numeric parameters')}), 400                                           # Return HTTP 400

        image = cv2.imread(filepath)                                                                                                    # Load raster image matrix
        if image is None:                                                                                                               # Guard unreadable images
            return jsonify({'success': False, 'error': _('Error loading image')}), 400                                                  # Return HTTP 400

        mask = contour_detection.detect_region_at_point(image, x, y, tolerance)                                                         # Run adaptive Flood Fill segmentation
        if mask is not None:                                                                                                            # Extract external contour vector
            contours, _hierarchy = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)                                     # Trace full-resolution boundary
            if contours:                                                                                                                # Ensure at least one contour was found
                h, w           = image.shape[:2]                                                                                        # Read image dimensions
                contour_points = contours_to_normalized_points(contours, w, h)                                                          # Normalize contour vertices
                return jsonify({                                                                                                        # Dispatch detected contour
                    'success':        True,
                    'contour_points': contour_points,
                    'algorithm':      'floodfill',
                }), 200

        return jsonify({'success': False, 'error': _('Could not detect region')}), 400                                                  # Report empty segmentation result

    except Exception as e:                                                                                                              # Catch unexpected runtime errors
        current_app.logger.error(f"Error in detect_region: {e}")                                                                        # Log error trace
        return jsonify({'success': False, 'error': _('Internal server error')}), 500                                                    # Return generic server failure


@contour_bp.route('/interactive_segmentation', methods=['POST'])                                                                        # Bind multi-seed segmentation route
def interactive_segmentation():
    """
    interactive_segmentation
    Perform interactive segmentation using positive and negative seed markers.

    Input:
        None (Uses request.get_json())

    Output:
        response      tuple           JSON response with normalized contour points and algorithm tag.
    """
    try:                                                                                                                                # Wrap multi-seed Flood Fill workflow
        data = request.get_json(silent=True)                                                                                            # Parse JSON request payload
        if not data or 'filename' not in data:                                                                                          # Validate filename field
            return jsonify({'success': False, 'error': _('Incomplete data')}), 400                                                      # Return HTTP 400

        filepath = resolve_safe_path(current_app.config['UPLOAD_FOLDER'], data.get('filename'))                                         # Validate filename safely
        if not filepath:                                                                                                                # Reject unsafe paths
            return jsonify({'success': False, 'error': _('Invalid filename')}), 400                                                     # Return HTTP 400

        if not os.path.isfile(filepath):                                                                                                # Verify source image exists
            return jsonify({'success': False, 'error': _('File not found')}), 404                                                       # Return HTTP 404

        positive_seeds = data.get('positive_seeds', [])                                                                                 # Foreground seed coordinates
        negative_seeds = data.get('negative_seeds', [])                                                                                 # Background seed coordinates
        try:                                                                                                                            # Validate tolerance parameter
            tolerance = max(1, min(int(data.get('tolerance', 30)), 150))                                                                # Clamp tolerance range
        except (TypeError, ValueError):                                                                                                 # Reject invalid tolerance
            return jsonify({'success': False, 'error': _('Invalid numeric parameters')}), 400                                           # Return HTTP 400

        image = cv2.imread(filepath)                                                                                                    # Load image from disk
        if image is None:                                                                                                               # Guard unreadable images
            return jsonify({'success': False, 'error': _('Error loading image')}), 400                                                  # Return HTTP 400

        h, w         = image.shape[:2]                                                                                                  # Read image dimensions
        pos_seeds_px = [(int(float(seed['x']) * w), int(float(seed['y']) * h)) for seed in positive_seeds]                             # Scale positive seeds to pixels
        neg_seeds_px = [(int(float(seed['x']) * w), int(float(seed['y']) * h)) for seed in negative_seeds]                             # Scale negative seeds to pixels

        mask = contour_detection.interactive_segmentation_with_seeds(image, pos_seeds_px, neg_seeds_px, tolerance)                      # Run combined seed segmentation
        if mask is not None:                                                                                                            # Vectorize non-empty mask
            contours, _hierarchy = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)                                     # Extract external contours
            if contours:                                                                                                                # Check contour presence
                contour_points = contours_to_normalized_points(contours, w, h)                                                          # Normalize contour vertices
                return jsonify({                                                                                                        # Return segmented contour
                    'success':        True,
                    'contour_points': contour_points,
                    'algorithm':      'interactive_seeds',
                }), 200

        return jsonify({'success': False, 'error': _('Could not generate segmentation')}), 400                                          # Report empty segmentation

    except Exception as e:                                                                                                              # Catch unexpected exceptions
        current_app.logger.error(f"Error in interactive_segmentation: {e}")                                                             # Log error trace
        return jsonify({'success': False, 'error': _('Internal server error')}), 500                                                    # Return generic error


@contour_bp.route('/grabcut_segmentation', methods=['POST'])                                                                            # Bind GrabCut segmentation route
def grabcut_segmentation():
    """
    grabcut_segmentation
    Perform interactive segmentation using the GrabCut algorithm.

    Input:
        None (Uses request.get_json())

    Output:
        response      tuple           JSON response with normalized contour points and algorithm tag.
    """
    try:                                                                                                                                # Wrap GrabCut invocation
        data = request.get_json(silent=True)                                                                                            # Parse JSON request payload
        if not data or 'filename' not in data:                                                                                          # Validate required filename
            return jsonify({'success': False, 'error': _('Incomplete data')}), 400                                                      # Return HTTP 400

        filepath = resolve_safe_path(current_app.config['UPLOAD_FOLDER'], data.get('filename'))                                         # Validate filename safely
        if not filepath:                                                                                                                # Reject unsafe paths
            return jsonify({'success': False, 'error': _('Invalid filename')}), 400                                                     # Return HTTP 400

        if not os.path.isfile(filepath):                                                                                                # Verify source image exists
            return jsonify({'success': False, 'error': _('File not found')}), 404                                                       # Return HTTP 404

        rect = data.get('rect')                                                                                                         # Normalized bounding box
        try:                                                                                                                            # Validate iteration count
            iterations = max(1, min(int(data.get('iterations', 5)), 15))                                                                # Clamp GrabCut iterations
        except (TypeError, ValueError):                                                                                                 # Reject invalid numeric values
            return jsonify({'success': False, 'error': _('Invalid numeric parameters')}), 400                                           # Return HTTP 400

        image = cv2.imread(filepath)                                                                                                    # Load raster image
        if image is None:                                                                                                               # Guard unreadable images
            return jsonify({'success': False, 'error': _('Error loading image')}), 400                                                  # Return HTTP 400

        h, w    = image.shape[:2]                                                                                                       # Extract pixel dimensions
        rect_px = None                                                                                                                  # Default rectangle
        if rect:                                                                                                                        # Convert normalized rectangle to pixels
            rect_px = (
                int(float(rect['x']) * w),
                int(float(rect['y']) * h),
                int(float(rect['width']) * w),
                int(float(rect['height']) * h),
            )

        mask = contour_detection.grabcut_interactive(image, rect_px, iterations=iterations)                                             # Execute GrabCut optimization
        if mask is not None:                                                                                                            # Extract external contour vector
            contours, _hierarchy = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)                                     # Trace boundary pixels
            if contours:                                                                                                                # Check contour presence
                contour_points = contours_to_normalized_points(contours, w, h)                                                          # Normalize contour vertices
                return jsonify({                                                                                                        # Return GrabCut contour
                    'success':        True,
                    'contour_points': contour_points,
                    'algorithm':      'grabcut',
                }), 200

        return jsonify({'success': False, 'error': _('Could not generate segmentation')}), 400                                          # Report invalid/empty GrabCut result

    except Exception as e:                                                                                                              # Catch runtime exceptions
        current_app.logger.error(f"Error in grabcut_segmentation: {e}")                                                                 # Log error trace
        return jsonify({'success': False, 'error': _('Internal server error')}), 500                                                    # Return generic server error


@contour_bp.route('/refine_with_brush', methods=['POST'])                                                                               # Bind brush refinement route
def refine_with_brush():
    """
    refine_with_brush
    Refine an existing contour mask using interactive additive or subtractive brush strokes.

    Input:
        None (Uses request.get_json())

    Output:
        response      tuple           JSON response with refined contour points and algorithm tag.
    """
    try:                                                                                                                                # Wrap brush mask refinement
        data = request.get_json(silent=True)                                                                                            # Parse JSON request payload
        if not data or 'filename' not in data or 'current_contour' not in data:                                                         # Validate required keys
            return jsonify({'success': False, 'error': _('Incomplete data')}), 400                                                      # Return HTTP 400

        filepath = resolve_safe_path(current_app.config['UPLOAD_FOLDER'], data.get('filename'))                                         # Validate filename safely
        if not filepath:                                                                                                                # Reject unsafe paths
            return jsonify({'success': False, 'error': _('Invalid filename')}), 400                                                     # Return HTTP 400

        if not os.path.isfile(filepath):                                                                                                # Verify source image exists
            return jsonify({'success': False, 'error': _('File not found')}), 404                                                       # Return HTTP 404

        current_contour = data.get('current_contour') or []                                                                             # Existing normalized contour vertices
        brush_strokes   = data.get('brush_strokes', [])                                                                                 # Recorded brush stroke list

        image = cv2.imread(filepath)                                                                                                    # Load image for pixel dimensions
        if image is None:                                                                                                               # Guard unreadable images
            return jsonify({'success': False, 'error': _('Error loading image')}), 400                                                  # Return HTTP 400

        h, w         = image.shape[:2]                                                                                                  # Read pixel dimensions
        current_mask = np.zeros((h, w), dtype=np.uint8)                                                                                 # Allocate empty mask canvas

        if current_contour:                                                                                                             # Rasterize baseline contour polygon
            contour_px = np.array(
                [[[int(float(pt['x']) * w), int(float(pt['y']) * h)]] for pt in current_contour],
                dtype=np.int32,
            )
            cv2.fillPoly(current_mask, [contour_px], 255)                                                                               # Fill baseline region mask

        brush_strokes_px = []                                                                                                           # Convert strokes to image pixel units
        for stroke in brush_strokes:                                                                                                    # Iterate incoming stroke dicts
            size_val = max(1, min(int(float(stroke.get('size', 10))), 200))                                                             # Clamp stroke diameter
            brush_strokes_px.append({
                'points': [(int(float(pt['x']) * w), int(float(pt['y']) * h)) for pt in stroke.get('points', [])],
                'mode':   stroke.get('mode', 'add'),
                'size':   size_val,
            })

        refined_mask = contour_detection.refine_mask_with_brush(current_mask, brush_strokes_px)                                         # Composite strokes onto mask
        if refined_mask is not None:                                                                                                    # Re-vectorize updated mask
            contours, _hierarchy = cv2.findContours(refined_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)                             # Extract updated boundary
            if contours:                                                                                                                # Verify non-empty mask remained
                contour_points = contours_to_normalized_points(contours, w, h)                                                          # Normalize updated vertices
                return jsonify({                                                                                                        # Return refined contour
                    'success':        True,
                    'contour_points': contour_points,
                    'algorithm':      'brush_refined',
                }), 200

        return jsonify({'success': False, 'error': _('Could not refine mask')}), 400                                                    # Report erased or empty mask

    except Exception as e:                                                                                                              # Catch runtime exceptions
        current_app.logger.error(f"Error in refine_with_brush: {e}")                                                                    # Log server error
        return jsonify({'success': False, 'error': _('Internal server error')}), 500                                                    # Return generic error


@contour_bp.route('/save_coordinates', methods=['POST'])                                                                                # Bind legacy coordinate save route
def save_coordinates():
    """
    save_coordinates
    Save a plain list of contour coordinates to a CSV file inside OUTPUT_FOLDER.

    Input:
        None (Uses request.get_json())

    Output:
        response      tuple           JSON response with status, filename, and download URL.
    """
    try:                                                                                                                                # Wrap coordinate export
        data = request.get_json(silent=True)                                                                                            # Parse JSON request payload
        if not data or 'coordinates' not in data:                                                                                       # Validate coordinates field
            return jsonify({'success': False, 'error': _('No coordinates provided')}), 400                                              # Return HTTP 400

        coordinates      = data['coordinates']                                                                                          # Extract coordinate list
        raw_region_name  = str(data.get('region_name', 'region'))                                                                       # Read optional region label
        safe_region_name = secure_filename(raw_region_name) or 'region'                                                                 # Sanitize label before constructing path
        timestamp        = datetime.now().strftime('%Y%m%d_%H%M%S')                                                                     # Generate timestamp suffix
        filename         = f"{safe_region_name}_{timestamp}.csv"                                                                        # Compose safe output filename

        filepath = resolve_safe_path(current_app.config['OUTPUT_FOLDER'], filename)                                                     # Verify path stays within OUTPUT_FOLDER
        if not filepath:                                                                                                                # Guard against invalid paths
            return jsonify({'success': False, 'error': _('Invalid filename')}), 400                                                     # Return HTTP 400

        with open(filepath, 'w', newline='', encoding='utf-8') as f:                                                                    # Open output CSV file
            writer = csv.writer(f)                                                                                                      # Initialize CSV writer
            writer.writerow(['x', 'y'])                                                                                                 # Write 2-column header
            for coord in coordinates:                                                                                                   # Write each coordinate row
                if isinstance(coord, dict):                                                                                             # Handle dict point format
                    writer.writerow([coord.get('x'), coord.get('y')])                                                                   # Write x, y values
                elif isinstance(coord, (list, tuple)) and len(coord) >= 2:                                                              # Handle sequence point format
                    writer.writerow(coord[:2])                                                                                          # Write first two items

        return jsonify({                                                                                                                # Return subpath-aware download link
            'success':      True,
            'filename':     filename,
            'download_url': url_for('cloud.download_file', filename=filename),
        }), 200

    except Exception as e:                                                                                                              # Catch IO or formatting failures
        current_app.logger.error(f"Error in save_coordinates: {e}")                                                                     # Log error trace
        return jsonify({'success': False, 'error': _('Error saving coordinates')}), 500                                                 # Return generic error


@contour_bp.route('/export_single_region', methods=['POST'])                                                                            # Bind single-region export route
def export_single_region():
    """
    export_single_region
    Export a single detected region to CSV, GeoJSON, SVG, or DXF.

    Input:
        None (Uses request.get_json())

    Output:
        response      tuple           JSON response with filename, download URL, format, and metrics.
    """
    try:                                                                                                                                # Wrap export pipeline
        data = request.get_json(silent=True)                                                                                            # Parse JSON request payload
        if not data or 'contour_points' not in data:                                                                                    # Validate contour payload
            return jsonify({'success': False, 'error': _('No contour points provided')}), 400                                           # Return HTTP 400

        contour_points = data['contour_points']                                                                                         # Extract vertex list
        if not contour_points:                                                                                                          # Reject empty contour
            return jsonify({'success': False, 'error': _('No contour points to export')}), 400                                          # Return HTTP 400

        export_format = str(data.get('format', 'csv')).lower()                                                                          # Read target export format
        if export_format not in ALLOWED_EXPORT_FORMATS:                                                                                 # Validate supported formats
            return jsonify({'success': False, 'error': _('Unsupported export format')}), 400                                            # Reject unsupported format

        region_name    = str(data.get('region_name', f'region_{datetime.now().strftime("%Y%m%d_%H%M%S")}'))                             # Region display label
        filename       = data.get('filename', '')                                                                                       # Optional source image reference
        scaling_config = data.get('scaling_config', {})                                                                                 # Scaling configuration
        normalize      = bool(data.get('normalize', True))                                                                              # Normalization toggle

        scale_x, scale_y = 1.0, 1.0                                                                                                     # Default unit scale factors
        if filename:                                                                                                                    # Resolve optional source image safely
            img_path = resolve_safe_path(current_app.config['UPLOAD_FOLDER'], filename)                                                 # Check filename safety
            if not img_path:                                                                                                            # Reject path traversal in reference name
                return jsonify({'success': False, 'error': _('Invalid filename')}), 400                                                 # Return HTTP 400
            if os.path.isfile(img_path):                                                                                                # Read image dimensions when present
                image = cv2.imread(img_path)                                                                                            # Load image matrix
                if image is not None:                                                                                                   # Guard unreadable files
                    h, w             = image.shape[:2]                                                                                  # Extract dimensions
                    scale_x, scale_y = calculate_export_scale(w, h, scaling_config)                                                     # Compute export scales

        region_number  = parse_region_number(region_name, default_number=1)                                                             # Derive numeric region ID
        pts            = [transform_coordinate(pt, scale_x, scale_y) for pt in contour_points]                                          # Transform all contour vertices
        regions_coords = [(region_number, region_name, pts)]                                                                            # Wrap single region dataset

        if normalize:                                                                                                                   # Apply uniform [0, 1] normalization
            regions_coords = normalize_regions_coordinates(regions_coords)                                                              # Rebase and scale coordinates

        timestamp        = datetime.now().strftime('%Y%m%d_%H%M%S')                                                                     # Generate timestamp suffix
        safe_region_name = secure_filename(region_name) or 'region'                                                                     # Sanitize region label for filename
        output_filename  = f"{safe_region_name}_{timestamp}.{export_format}"                                                            # Compose output filename
        filepath         = resolve_safe_path(current_app.config['OUTPUT_FOLDER'], output_filename)                                      # Verify safe output path
        if not filepath:                                                                                                                # Guard against invalid resolved path
            return jsonify({'success': False, 'error': _('Invalid filename')}), 400                                                     # Return HTTP 400

        metrics = write_contour_export(regions_coords, filepath, export_format)                                                         # Write output artifact and collect metrics

        return jsonify({                                                                                                                # Dispatch export metadata
            'success':      True,
            'filename':     output_filename,
            'format':       export_format,
            'download_url': url_for('cloud.download_file', filename=output_filename),
            'metrics':      metrics,
        }), 200

    except ValueError as e:                                                                                                             # Catch invalid scale or numeric errors
        return jsonify({'success': False, 'error': str(e)}), 400                                                                        # Return HTTP 400
    except Exception as e:                                                                                                              # Catch unexpected runtime errors
        current_app.logger.error(f"Error in export_single_region: {e}")                                                                 # Log error trace
        return jsonify({'success': False, 'error': _('Error exporting region')}), 500                                                   # Return generic failure


@contour_bp.route('/save_all_coordinates', methods=['POST'])                                                                            # Bind multi-region export route
def save_all_coordinates():
    """
    save_all_coordinates
    Export multiple contour regions together to CSV, GeoJSON, SVG, or DXF.

    Input:
        None (Uses request.get_json())

    Output:
        response      tuple           JSON response with filename, download URL, format, and metrics.
    """
    try:                                                                                                                                # Wrap multi-region export pipeline
        data = request.get_json(silent=True)                                                                                            # Parse JSON request payload
        if not data or 'regions' not in data:                                                                                           # Validate regions key
            return jsonify({'success': False, 'error': _('No regions provided')}), 400                                                  # Return HTTP 400

        regions = data['regions']                                                                                                       # Extract region list
        if not regions:                                                                                                                 # Reject empty region array
            return jsonify({'success': False, 'error': _('No regions to save')}), 400                                                   # Return HTTP 400

        export_format = str(data.get('format', 'csv')).lower()                                                                          # Read target export format
        if export_format not in ALLOWED_EXPORT_FORMATS:                                                                                 # Validate supported formats
            return jsonify({'success': False, 'error': _('Unsupported export format')}), 400                                            # Reject unsupported format

        filename       = data.get('filename', '')                                                                                       # Optional source image filename
        scaling_config = data.get('scaling_config', {})                                                                                 # Scaling options
        normalize      = bool(data.get('normalize', True))                                                                              # Normalization flag

        scale_x, scale_y = 1.0, 1.0                                                                                                     # Default unit scale factors
        if filename:                                                                                                                    # Resolve optional source image safely
            img_path = resolve_safe_path(current_app.config['UPLOAD_FOLDER'], filename)                                                 # Check filename safety
            if not img_path:                                                                                                            # Reject traversal attempts
                return jsonify({'success': False, 'error': _('Invalid filename')}), 400                                                 # Return HTTP 400
            if os.path.isfile(img_path):                                                                                                # Read image dimensions when present
                image = cv2.imread(img_path)                                                                                            # Load image matrix
                if image is not None:                                                                                                   # Guard unreadable images
                    h, w             = image.shape[:2]                                                                                  # Extract dimensions
                    scale_x, scale_y = calculate_export_scale(w, h, scaling_config)                                                     # Compute export scales

        regions_coords = []                                                                                                             # Accumulate transformed regions
        for i, region in enumerate(regions):                                                                                            # Process each region entry
            raw_pts = region.get('contour_points')                                                                                      # Extract vertex list
            if raw_pts:                                                                                                                 # Skip empty regions
                region_name   = str(region.get('name') or region.get('region_name') or f'region_{i + 1}')                               # Support both name and region_name keys
                region_number = parse_region_number(region_name, default_number=i + 1)                                                  # Parse numeric region ID
                pts           = [transform_coordinate(pt, scale_x, scale_y) for pt in raw_pts]                                          # Transform coordinates
                regions_coords.append((region_number, region_name, pts))                                                                # Append region tuple

        if not regions_coords:                                                                                                          # Reject when all regions were empty
            return jsonify({'success': False, 'error': _('No coordinates to save')}), 400                                               # Return HTTP 400

        if normalize:                                                                                                                   # Apply collective [0, 1] normalization
            regions_coords = normalize_regions_coordinates(regions_coords)                                                              # Rebase and scale coordinates together

        timestamp       = datetime.now().strftime('%Y%m%d_%H%M%S')                                                                      # Generate timestamp suffix
        safe_filename   = secure_filename(os.path.splitext(filename)[0]) if filename else 'regions'                                     # Sanitize stem for output filename
        safe_stem       = safe_filename or 'regions'                                                                                    # Guard empty stem after sanitization
        output_filename = f"{safe_stem}_all_regions_{timestamp}.{export_format}"                                                        # Compose output filename
        filepath        = resolve_safe_path(current_app.config['OUTPUT_FOLDER'], output_filename)                                       # Verify safe output path
        if not filepath:                                                                                                                # Guard against invalid paths
            return jsonify({'success': False, 'error': _('Invalid filename')}), 400                                                     # Return HTTP 400

        metrics = write_contour_export(regions_coords, filepath, export_format)                                                         # Write output file and compute metrics

        return jsonify({                                                                                                                # Dispatch export metadata
            'success':      True,
            'filename':     output_filename,
            'format':       export_format,
            'download_url': url_for('cloud.download_file', filename=output_filename),
            'metrics':      metrics,
        }), 200

    except ValueError as e:                                                                                                             # Catch invalid scale parameters
        return jsonify({'success': False, 'error': str(e)}), 400                                                                        # Return HTTP 400
    except Exception as e:                                                                                                              # Catch unexpected runtime errors
        current_app.logger.error(f"Error in save_all_coordinates: {e}")                                                                 # Log error trace
        return jsonify({'success': False, 'error': _('Error saving coordinates')}), 500                                                 # Return generic error
