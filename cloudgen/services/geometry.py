"""
Geometry — Coordinate Export Scaling, Axis Transformation, and Contour Metrics

Overview:
    Provides image-to-Cartesian coordinate transformations and geometric property
    calculations (point count, area, perimeter, centroid, bounding box).

Public API:
    calculate_export_scale
    transform_coordinate
    compute_contour_metrics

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

import math                                                                                                                             # Mathematical functions and finiteness checks

from typing import Any, Dict, List, Optional, Tuple                                                                                     # Static type annotations


def calculate_export_scale(w: int, h: int, config: Optional[Dict[str, Any]] = None) -> Tuple[float, float]:
    """
    calculate_export_scale
    Calculate coordinate scaling factors from image dimensions and export settings.

    Input:
        w             int             Image width in pixels.
        h             int             Image height in pixels.
        config        Optional[dict]  Scaling configuration dictionary.

    Output:
        scales        tuple           (scale_x, scale_y) floating-point multipliers.
    """
    if config is None:                                                                                                                  # Normalize missing config dictionary
        config = {}                                                                                                                     # Use empty defaults

    method = config.get('method', 'preserve_aspect_ratio')                                                                              # Read requested scaling strategy

    if method == 'custom':                                                                                                              # Handle explicit user-supplied scale multipliers
        scale_x = float(config.get('custom_x', 1.0))                                                                                    # Parse X multiplier
        scale_y = float(config.get('custom_y', 1.0))                                                                                    # Parse Y multiplier
        if not (math.isfinite(scale_x) and math.isfinite(scale_y)) or scale_x <= 0.0 or scale_y <= 0.0:                                 # Validate finite positive scales
            raise ValueError('Custom scaling factors must be finite positive numbers.')                                                 # Reject non-positive or NaN scales
        return scale_x, scale_y                                                                                                         # Return validated custom multipliers

    if method == 'stretch':                                                                                                             # Stretch coordinates to full unit square
        return 1.0, 1.0                                                                                                                 # Return unit scales for both axes

    max_dim = max(w, h)                                                                                                                 # Determine dominant image dimension
    if max_dim > 0:                                                                                                                     # Guard against zero-sized images
        return w / max_dim, h / max_dim                                                                                                 # Preserve source aspect ratio inside [0, 1]

    return 1.0, 1.0                                                                                                                     # Safe fallback when dimensions are zero


def transform_coordinate(point: Dict[str, Any], scale_x: float, scale_y: float) -> Tuple[float, float]:
    """
    transform_coordinate
    Clamp normalized [0, 1] image coordinates, invert Y, and apply export scaling.

    Input:
        point         dict            Point mapping with 'x' and 'y' normalized coordinates.
        scale_x       float           Horizontal scaling factor.
        scale_y       float           Vertical scaling factor.

    Output:
        coords        tuple           (final_x, inverted_y) scaled Cartesian coordinates.
    """
    norm_x     = max(0.0, min(1.0, float(point['x'])))                                                                                  # Clamp normalized X input to [0, 1]
    norm_y     = max(0.0, min(1.0, float(point['y'])))                                                                                  # Clamp normalized Y input to [0, 1]

    final_x    = norm_x * scale_x                                                                                                       # Apply horizontal export scaling
    inverted_y = (1.0 - norm_y) * scale_y                                                                                               # Flip Y axis to Cartesian up and scale

    return final_x, inverted_y                                                                                                          # Return scaled Cartesian coordinate pair


def compute_contour_metrics(points: List[Tuple[float, float]]) -> Dict[str, Any]:
    """
    compute_contour_metrics
    Compute point count, polygon area, perimeter, centroid, and bounding box.

    Input:
        points        List[tuple]     Ordered sequence of (x, y) contour vertices.

    Output:
        metrics       dict            Dictionary with point_count, area, perimeter, centroid, bbox.
    """
    count = len(points)                                                                                                                 # Total vertices in contour
    if count == 0:                                                                                                                      # Handle empty point sequence
        return {                                                                                                                        # Return zeroed metrics payload
            'point_count': 0,                                                                                                           # Zero vertices
            'area':        0.0,                                                                                                         # Zero area
            'perimeter':   0.0,                                                                                                         # Zero perimeter
            'centroid':    {'x': 0.0, 'y': 0.0},                                                                                        # Origin fallback centroid
            'bbox':        {'min_x': 0.0, 'max_x': 0.0, 'min_y': 0.0, 'max_y': 0.0},                                                    # Zero bounding box
        }

    xs    = [float(p[0]) for p in points]                                                                                               # Extract X coordinate sequence
    ys    = [float(p[1]) for p in points]                                                                                               # Extract Y coordinate sequence
    min_x = min(xs)                                                                                                                     # Minimum X extent
    max_x = max(xs)                                                                                                                     # Maximum X extent
    min_y = min(ys)                                                                                                                     # Minimum Y extent
    max_y = max(ys)                                                                                                                     # Maximum Y extent

    perimeter  = 0.0                                                                                                                    # Accumulator for closed perimeter length
    signed_sum = 0.0                                                                                                                    # Accumulator for signed shoelace sum
    cx_sum     = 0.0                                                                                                                    # Accumulator for centroid X numerator
    cy_sum     = 0.0                                                                                                                    # Accumulator for centroid Y numerator

    for i in range(count):                                                                                                              # Iterate over closed polygon edges
        x0, y0 = xs[i], ys[i]                                                                                                           # Current vertex
        j      = (i + 1) % count                                                                                                        # Next vertex wrapping back to start
        x1, y1 = xs[j], ys[j]                                                                                                           # Closing vertex for edge

        perimeter  += math.hypot(x1 - x0, y1 - y0)                                                                                      # Accumulate Euclidean segment length
        cross       = x0 * y1 - x1 * y0                                                                                                 # Shoelace cross product term
        signed_sum += cross                                                                                                             # Accumulate signed area twice
        cx_sum     += (x0 + x1) * cross                                                                                                 # Accumulate weighted X moment
        cy_sum     += (y0 + y1) * cross                                                                                                 # Accumulate weighted Y moment

    area = abs(signed_sum) * 0.5                                                                                                        # Compute unsigned polygon area
    if abs(signed_sum) > 1e-12:                                                                                                         # Use polygon centroid when area is non-degenerate
        cx = cx_sum / (3.0 * signed_sum)                                                                                                # Centroid X coordinate
        cy = cy_sum / (3.0 * signed_sum)                                                                                                # Centroid Y coordinate
    else:                                                                                                                               # Fallback to vertex average for collinear contours
        cx = sum(xs) / count                                                                                                            # Mean X coordinate
        cy = sum(ys) / count                                                                                                            # Mean Y coordinate

    return {                                                                                                                            # Return rounded geometric metrics
        'point_count': count,                                                                                                           # Vertex count
        'area':        area,                                                                                                            # Enclosed polygon area
        'perimeter':   perimeter,                                                                                                       # Closed boundary perimeter
        'centroid':    {'x': cx, 'y': cy},                                                                                              # Geometric centroid coordinates
        'bbox':        {'min_x': min_x, 'max_x': max_x, 'min_y': min_y, 'max_y': max_y},                                                # Axis-aligned bounding box
    }
