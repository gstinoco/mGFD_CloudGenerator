"""
Export — Contour Normalization and Multi-Format Serialization (CSV, GeoJSON, SVG, DXF)

Overview:
    Converts OpenCV boundary arrays into normalized coordinates, parses region
    identifiers, applies collective normalization, and exports contours to CSV,
    GeoJSON, SVG, or ASCII R12 DXF files with per-region geometric metrics.

Public API:
    ALLOWED_EXPORT_FORMATS
    contours_to_normalized_points
    parse_region_number
    normalize_regions_coordinates
    write_contour_export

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

import csv                                                                                                                              # CSV file writing
import json                                                                                                                             # GeoJSON serialization
import re                                                                                                                               # Region identifier parsing
import cv2                                                                                                                              # OpenCV contour area evaluation

from cloudgen.services.geometry import compute_contour_metrics                                                                          # Region geometric summary

ALLOWED_EXPORT_FORMATS = {'csv', 'geojson', 'svg', 'dxf'}                                                                               # Supported contour export formats
_SVG_COLORS            = ['#2563eb', '#10b981', '#f59e0b', '#8b5cf6', '#ef4444', '#06b6d4', '#ec4899', '#64748b']                       # Distinct stroke palette for SVG


def contours_to_normalized_points(contours, width, height):
    """
    contours_to_normalized_points
    Extract the largest external contour and normalize vertices by image dimensions.

    Input:
        contours      list            Contours returned by cv2.findContours.
        width         int             Image width in pixels.
        height        int             Image height in pixels.

    Output:
        points        list            List of {'x': float, 'y': float} normalized dicts.
    """
    best_contour   = max(contours, key=cv2.contourArea)                                                                                 # Isolate dominant contour region
    contour_points = []                                                                                                                 # Accumulate normalized vertices
    for point in best_contour:                                                                                                          # Iterate OpenCV Nx1x2 array
        contour_points.append({                                                                                                         # Normalize pixel coords to [0, 1]
            'x': int(point[0][0]) / width,                                                                                              # Horizontal fraction
            'y': int(point[0][1]) / height,                                                                                             # Vertical fraction
        })
    return contour_points                                                                                                               # Return serialized contour points


def parse_region_number(region_name, default_number=1):
    """
    parse_region_number
    Extract an integer region identifier from a region label when present.

    Input:
        region_name    str            Human-readable region name.
        default_number int            Fallback numeric identifier.

    Output:
        region_id      int            Parsed integer region identifier.
    """
    if region_name and 'region' in region_name.lower():                                                                                 # Match standard region naming pattern
        match = re.search(r'(\d+)', region_name)                                                                                        # Search first integer token
        if match:                                                                                                                       # Return parsed integer when found
            return int(match.group(1))                                                                                                  # Parsed numeric region ID
    return default_number                                                                                                               # Return fallback identifier


def normalize_regions_coordinates(regions_coords):
    """
    normalize_regions_coordinates
    Normalize exported coordinates collectively to [0, 1] preserving aspect ratio.

    Input:
        regions_coords list           List of (region_number, region_name, [(x, y), ...]).

    Output:
        normalized     list           Updated list with uniformly normalized coordinates.
    """
    all_pts = [pt for _, _, pts in regions_coords for pt in pts]                                                                        # Flatten coordinates across all regions
    if not all_pts:                                                                                                                     # Guard empty coordinate list
        return regions_coords                                                                                                           # Return unchanged list

    min_x     = min(pt[0] for pt in all_pts)                                                                                            # Minimum X across regions
    max_x     = max(pt[0] for pt in all_pts)                                                                                            # Maximum X across regions
    min_y     = min(pt[1] for pt in all_pts)                                                                                            # Minimum Y across regions
    max_y     = max(pt[1] for pt in all_pts)                                                                                            # Maximum Y across regions
    max_range = max(max_x - min_x, max_y - min_y) or 1.0                                                                                # Uniform span divisor

    normalized = []                                                                                                                     # Rebuilt region coordinate tuples
    for region_number, region_name, pts in regions_coords:                                                                              # Rebase each region uniformly
        norm_pts = [((pt[0] - min_x) / max_range, (pt[1] - min_y) / max_range) for pt in pts]                                           # Scale and translate to origin
        normalized.append((region_number, region_name, norm_pts))                                                                     # Preserve region metadata
    return normalized                                                                                                                   # Return normalized dataset


def write_contour_export(regions_coords, filepath, export_format):
    """
    write_contour_export
    Write single or multi-region contours to CSV, GeoJSON, SVG, or DXF.

    Input:
        regions_coords list           List of (region_number, region_name, [(x, y), ...]).
        filepath       str            Destination output file path.
        export_format  str            Target format ('csv', 'geojson', 'svg', or 'dxf').

    Output:
        metrics_list   list           Per-region geometric metrics dictionaries.
    """
    metrics_list = []                                                                                                                   # Collect metrics for API response
    for region_number, region_name, pts in regions_coords:                                                                              # Compute geometric summary per region
        metrics           = compute_contour_metrics(pts)                                                                                # Compute area, perimeter, centroid, bbox
        metrics['region'] = region_number                                                                                               # Attach region ID
        metrics['name']   = region_name                                                                                                 # Attach region label
        metrics_list.append(metrics)                                                                                                    # Store summary

    if export_format == 'csv':                                                                                                          # Write standard mGFD CSV format
        with open(filepath, 'w', newline='', encoding='utf-8') as f:                                                                    # Open target CSV stream
            writer = csv.writer(f)                                                                                                      # Create CSV writer
            writer.writerow(['x', 'y', 'region'])                                                                                       # Write canonical header
            for region_number, _, pts in regions_coords:                                                                                # Iterate regions in order
                for x_val, y_val in pts:                                                                                                # Iterate contour vertices
                    writer.writerow([x_val, y_val, region_number])                                                                      # Write coordinate row

    elif export_format == 'geojson':                                                                                                    # Write RFC 7946 FeatureCollection
        features = []                                                                                                                   # Accumulate GeoJSON features
        for idx, (region_number, region_name, pts) in enumerate(regions_coords):                                                        # Convert each region to a Polygon
            ring = [[float(x_val), float(y_val)] for x_val, y_val in pts]                                                               # Build coordinate ring
            if ring and ring[0] != ring[-1]:                                                                                            # Close polygon ring if open
                ring.append(list(ring[0]))                                                                                              # Repeat first coordinate at end
            m = metrics_list[idx]                                                                                                       # Fetch precomputed metrics
            features.append({                                                                                                           # Construct GeoJSON Feature
                'type':       'Feature',                                                                                                # Standard feature type
                'properties': {                                                                                                         # Geometric metadata
                    'region':      region_number,
                    'name':        region_name,
                    'point_count': m['point_count'],
                    'area':        m['area'],
                    'perimeter':   m['perimeter'],
                    'centroid':    m['centroid'],
                },
                'geometry': {                                                                                                           # Polygon geometry block
                    'type':        'Polygon',
                    'coordinates': [ring],
                },
            })
        with open(filepath, 'w', encoding='utf-8') as f:                                                                                # Write formatted GeoJSON file
            json.dump({'type': 'FeatureCollection', 'features': features}, f, indent=2)                                                 # Serialize GeoJSON payload

    elif export_format == 'svg':                                                                                                        # Write standalone vector SVG file
        all_pts  = [pt for _, _, pts in regions_coords for pt in pts]                                                                   # Gather all coordinates for viewBox
        min_x    = min(pt[0] for pt in all_pts)                                                                                         # Global minimum X
        max_x    = max(pt[0] for pt in all_pts)                                                                                         # Global maximum X
        min_y    = min(pt[1] for pt in all_pts)                                                                                         # Global minimum Y
        max_y    = max(pt[1] for pt in all_pts)                                                                                         # Global maximum Y
        span_x   = (max_x - min_x) or 1.0                                                                                               # Horizontal span
        span_y   = (max_y - min_y) or 1.0                                                                                               # Vertical span
        pad_x    = span_x * 0.05                                                                                                        # 5% horizontal padding
        pad_y    = span_y * 0.05                                                                                                        # 5% vertical padding
        vb_min_x = min_x - pad_x                                                                                                        # ViewBox left bound
        vb_min_y = -(max_y + pad_y)                                                                                                     # ViewBox top bound (flipped Y)
        vb_w     = span_x + 2 * pad_x                                                                                                   # ViewBox width
        vb_h     = span_y + 2 * pad_y                                                                                                   # ViewBox height
        stroke_w = max(vb_w, vb_h) * 0.004                                                                                              # Scale stroke relative to geometry

        svg_lines = [                                                                                                                   # Assemble SVG markup lines
            '<?xml version="1.0" encoding="UTF-8"?>',
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb_min_x:.6f} {vb_min_y:.6f} {vb_w:.6f} {vb_h:.6f}">',
        ]
        for idx, (region_number, _, pts) in enumerate(regions_coords):                                                                  # Emit polygon per region
            color      = _SVG_COLORS[idx % len(_SVG_COLORS)]                                                                            # Select region stroke color
            points_str = ' '.join(f'{x_val:.6f},{-y_val:.6f}' for x_val, y_val in pts)                                                  # Flip Y for SVG top-down axes
            svg_lines.append(
                f'  <polygon id="region-{region_number}" points="{points_str}" '
                f'fill="none" stroke="{color}" stroke-width="{stroke_w:.6f}" />'
            )
        svg_lines.append('</svg>')                                                                                                      # Close root SVG element
        with open(filepath, 'w', encoding='utf-8') as f:                                                                                # Write SVG text to disk
            f.write('\n'.join(svg_lines) + '\n')                                                                                        # Persist SVG output

    elif export_format == 'dxf':                                                                                                        # Write ASCII R12 DXF CAD entities
        dxf_lines = ['0', 'SECTION', '2', 'ENTITIES']                                                                                   # Open DXF ENTITIES section
        for region_number, _, pts in regions_coords:                                                                                    # Emit closed POLYLINE per region
            layer = f'REGION_{region_number}'                                                                                           # Assign layer name by region ID
            dxf_lines.extend([
                '0', 'POLYLINE',
                '8', layer,
                '66', '1',
                '70', '1',
            ])
            for x_val, y_val in pts:                                                                                                    # Emit VERTEX records
                dxf_lines.extend([
                    '0', 'VERTEX',
                    '8', layer,
                    '10', f'{x_val:.8f}',
                    '20', f'{y_val:.8f}',
                    '30', '0.0',
                ])
            dxf_lines.extend(['0', 'SEQEND'])                                                                                           # Close current POLYLINE
        dxf_lines.extend(['0', 'ENDSEC', '0', 'EOF'])                                                                                   # Terminate DXF document
        with open(filepath, 'w', encoding='utf-8') as f:                                                                                # Write DXF text to disk
            f.write('\n'.join(dxf_lines) + '\n')                                                                                        # Persist DXF output

    return metrics_list                                                                                                                 # Return per-region metrics
