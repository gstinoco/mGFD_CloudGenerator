"""
Detection — Image Segmentation and Mask Refinement Engine

Overview:
    Provides computer vision routines for extracting and refining 2D region masks
    from raster images using OpenCV Flood Fill, edge-preserving bilateral filtering,
    GrabCut graph optimization, and interactive brush strokes.

Public API:
    detect_region_at_point
    interactive_segmentation_with_seeds
    grabcut_interactive
    refine_mask_with_brush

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

import logging                                                                                                                          # Standard logging module
import cv2                                                                                                                              # OpenCV computer vision primitives
import numpy as np                                                                                                                      # Numerical array operations

logger = logging.getLogger(__name__)                                                                                                    # Acquire module-scoped logger


def _preprocess_for_floodfill(image):
    """
    _preprocess_for_floodfill
    Apply bilateral smoothing and derive grayscale intensities for texture analysis.

    Input:
        image         np.ndarray      Input BGR or grayscale image array.

    Output:
        preprocessed  tuple           (work_image, gray) filtered image and grayscale copy.
    """
    if len(image.shape) == 3:                                                                                                           # Handle multi-channel color images
        work_image = cv2.bilateralFilter(image, d=9, sigmaColor=75, sigmaSpace=75)                                                      # Smooth flat regions while preserving edges
        gray       = cv2.cvtColor(work_image, cv2.COLOR_BGR2GRAY)                                                                       # Convert to grayscale for local std calculation
    else:                                                                                                                               # Handle single-channel grayscale images
        work_image = cv2.bilateralFilter(image, d=9, sigmaColor=75, sigmaSpace=75)                                                      # Smooth grayscale intensities
        gray       = work_image.copy()                                                                                                  # Reuse smoothed grayscale array
    return work_image, gray                                                                                                             # Return preprocessed pair


def detect_region_at_point(image, click_x, click_y, tolerance=30, preprocessed=None):
    """
    detect_region_at_point
    Detect a single connected region starting from a seed point using adaptive Flood Fill.

    Input:
        image         np.ndarray      Input image array (BGR or grayscale).
        click_x       int             X pixel coordinate of the seed point.
        click_y       int             Y pixel coordinate of the seed point.
        tolerance     int             Base similarity tolerance (default 30).
        preprocessed  tuple           Optional (work_image, gray) pair to avoid redundant filtering.

    Output:
        result_mask   np.ndarray      Binary mask (uint8) where 255 marks the detected region.
    """
    try:                                                                                                                                # Guard OpenCV calls against invalid dimensions
        if preprocessed is None:                                                                                                        # Run bilateral filter when not cached
            work_image, gray = _preprocess_for_floodfill(image)                                                                         # Preprocess input image
        else:                                                                                                                           # Reuse caller-provided filtered buffers
            work_image, gray = preprocessed                                                                                             # Unpack cached pair

        h, w      = work_image.shape[:2]                                                                                                # Extract spatial dimensions
        mask      = np.zeros((h + 2, w + 2), np.uint8)                                                                                  # Allocate +2 padded mask required by OpenCV
        channels  = 3 if len(work_image.shape) == 3 else 1                                                                              # Match diff tuple length to image channels

        click_x   = max(0, min(int(click_x), w - 1))                                                                                    # Clamp seed X inside image bounds
        click_y   = max(0, min(int(click_y), h - 1))                                                                                    # Clamp seed Y inside image bounds
        tolerance = max(1, int(tolerance))                                                                                              # Ensure positive base tolerance

        window_size  = 9                                                                                                                # Local neighborhood half-width
        x1           = max(0, click_x - window_size)                                                                                    # Neighborhood left bound
        y1           = max(0, click_y - window_size)                                                                                    # Neighborhood top bound
        x2           = min(w, click_x + window_size + 1)                                                                                # Neighborhood right bound
        y2           = min(h, click_y + window_size + 1)                                                                                # Neighborhood bottom bound
        local_region = gray[y1:y2, x1:x2]                                                                                               # Slice local texture patch
        local_std    = float(np.std(local_region)) if local_region.size > 0 else 0.0                                                    # Measure local intensity spread

        if local_std < 5.0:                                                                                                             # Flat region uses tight tolerance
            adj = max(tolerance, 10)                                                                                                    # Floor tolerance at 10 for stability
        elif local_std < 15.0:                                                                                                          # Lightly textured region expands moderately
            adj = int(tolerance + local_std * 0.5)                                                                                      # Scale tolerance with half local std
        else:                                                                                                                           # Textured region expands fully
            adj = int(tolerance + local_std)                                                                                            # Add full local std to tolerance

        diff  = (adj,) * channels                                                                                                       # Build per-channel tolerance tuple
        flags = 4 | (255 << 8) | cv2.FLOODFILL_FIXED_RANGE | cv2.FLOODFILL_MASK_ONLY                                                    # Configure 4-connected mask-only flood fill

        cv2.floodFill(work_image, mask, (click_x, click_y), (255,) * channels, diff, diff, flags)                                       # Execute flood fill into mask

        result_mask = mask[1:-1, 1:-1]                                                                                                  # Strip 1px padding border
        kernel      = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))                                                              # Build elliptical closing kernel
        result_mask = cv2.morphologyEx(result_mask, cv2.MORPH_CLOSE, kernel)                                                            # Close small interior gaps

        return result_mask                                                                                                              # Return polished binary mask

    except Exception as e:                                                                                                              # Handle unexpected OpenCV failures
        logger.error(f"Error in detect_region_at_point: {str(e)}")                                                                      # Log diagnostic error
        return np.zeros(image.shape[:2], dtype=np.uint8)                                                                                # Return empty mask on failure


def interactive_segmentation_with_seeds(image, positive_seeds, negative_seeds, tolerance=30):
    """
    interactive_segmentation_with_seeds
    Combine positive and negative Flood Fill seeds into a single foreground mask.

    Input:
        image          np.ndarray     Input BGR or grayscale image array.
        positive_seeds list           List of (x, y) coordinates marking foreground regions.
        negative_seeds list           List of (x, y) coordinates marking background regions.
        tolerance      int            Base tolerance for Flood Fill region growing.

    Output:
        final_mask     np.ndarray     Combined binary mask representing the segmented foreground.
    """
    h, w       = image.shape[:2]                                                                                                        # Extract image dimensions
    final_mask = np.zeros((h, w), dtype=np.uint8)                                                                                       # Initialize empty foreground mask

    if not positive_seeds:                                                                                                              # Abort early when no foreground seeds exist
        return final_mask                                                                                                               # Return blank mask

    preprocessed = _preprocess_for_floodfill(image)                                                                                     # Filter image once for all seed evaluations

    for px, py in positive_seeds:                                                                                                       # Union masks from all positive seeds
        region_mask = detect_region_at_point(image, px, py, tolerance, preprocessed=preprocessed)                                       # Segment region at foreground seed
        final_mask  = cv2.bitwise_or(final_mask, region_mask)                                                                           # Merge into cumulative mask

    for nx, ny in negative_seeds:                                                                                                       # Subtract masks from all negative seeds
        neg_region_mask = detect_region_at_point(image, nx, ny, tolerance, preprocessed=preprocessed)                                   # Segment region at background seed
        cv2.circle(neg_region_mask, (int(nx), int(ny)), 5, 255, -1)                                                                     # Guarantee removal around exact click point
        final_mask = cv2.bitwise_and(final_mask, cv2.bitwise_not(neg_region_mask))                                                      # Subtract background region

    return final_mask                                                                                                                   # Return combined binary mask


def grabcut_interactive(image, rect=None, mask=None, iterations=5):
    """
    grabcut_interactive
    Perform interactive foreground extraction using OpenCV GrabCut.

    Input:
        image         np.ndarray      Input BGR image array.
        rect          tuple           Optional bounding rectangle (x, y, width, height).
        mask          np.ndarray      Optional pre-initialized GrabCut mask.
        iterations    int             Number of GrabCut refinement iterations (default 5).

    Output:
        mask2         np.ndarray      Binary mask (0 or 255), or None on invalid input or failure.
    """
    if rect is None and mask is None:                                                                                                   # Require at least one initialization source
        return None                                                                                                                     # Abort without initialization

    h, w       = image.shape[:2]                                                                                                        # Extract image dimensions
    iterations = max(1, min(int(iterations), 15))                                                                                       # Bound iteration count for responsiveness

    if rect is not None:                                                                                                                # Validate and clamp rectangle bounds
        rx, ry, rw, rh = [int(v) for v in rect]                                                                                         # Unpack integer rectangle values
        rx             = max(0, min(rx, w - 2))                                                                                         # Clamp left edge inside image
        ry             = max(0, min(ry, h - 2))                                                                                         # Clamp top edge inside image
        rw             = min(rw, w - rx)                                                                                                # Clamp width to remaining span
        rh             = min(rh, h - ry)                                                                                                # Clamp height to remaining span
        if rw < 2 or rh < 2:                                                                                                            # Require non-degenerate rectangle dimensions
            return None                                                                                                                 # Reject invalid bounding box
        rect = (rx, ry, rw, rh)                                                                                                         # Store validated rectangle tuple
        if mask is None:                                                                                                                # Allocate working mask for rect init
            mask = np.zeros((h, w), np.uint8)                                                                                           # Initialize empty GrabCut mask

    bgd_model = np.zeros((1, 65), np.float64)                                                                                           # Allocate background GMM state
    fgd_model = np.zeros((1, 65), np.float64)                                                                                           # Allocate foreground GMM state

    try:                                                                                                                                # Guard GrabCut min-cut solver
        if rect is not None:                                                                                                            # Initialize from bounding rectangle
            cv2.grabCut(image, mask, rect, bgd_model, fgd_model, iterations, cv2.GC_INIT_WITH_RECT)                                     # Execute GrabCut rectangle pass
        else:                                                                                                                           # Initialize from explicit mask labels
            cv2.grabCut(image, mask, None, bgd_model, fgd_model, iterations, cv2.GC_INIT_WITH_MASK)                                     # Execute GrabCut mask pass

        mask2 = np.where((mask == 2) | (mask == 0), 0, 1).astype('uint8')                                                               # Convert GrabCut labels to binary mask
        return mask2 * 255                                                                                                              # Scale mask to 0/255

    except Exception as e:                                                                                                              # Catch OpenCV min-cut exceptions
        logger.error(f"Error in GrabCut segmentation: {str(e)}")                                                                        # Log failure reason
        return None                                                                                                                     # Return None on failure


def refine_mask_with_brush(current_mask, brush_strokes):
    """
    refine_mask_with_brush
    Refine a binary segmentation mask by rasterizing additive or subtractive brush strokes.

    Input:
        current_mask  np.ndarray      Current binary segmentation mask.
        brush_strokes list            List of stroke dicts with points, mode, and size.

    Output:
        refined_mask  np.ndarray      Updated binary segmentation mask, or None if input is None.
    """
    if current_mask is None:                                                                                                            # Guard against missing base mask
        return None                                                                                                                     # Abort gracefully

    refined_mask = current_mask.copy()                                                                                                  # Copy mask to avoid mutating caller buffer

    for stroke in brush_strokes:                                                                                                        # Process each recorded brush stroke
        points = stroke.get('points', [])                                                                                               # Extract stroke polyline vertices
        mode   = stroke.get('mode', 'add')                                                                                              # Read stroke operation ('add' or 'remove')
        size   = max(1, min(int(stroke.get('size', 10)), 200))                                                                          # Clamp brush diameter in pixels

        if not points:                                                                                                                  # Skip empty strokes
            continue                                                                                                                    # Advance to next stroke

        stroke_mask = np.zeros_like(refined_mask)                                                                                       # Allocate stroke scratch mask

        if len(points) == 1:                                                                                                            # Rasterize single-click dot
            pt = (int(points[0][0]), int(points[0][1]))                                                                                 # Convert point to integer pixel tuple
            cv2.circle(stroke_mask, pt, max(1, size // 2), 255, -1)                                                                     # Draw filled circle
        else:                                                                                                                           # Rasterize continuous polyline stroke
            for i in range(len(points) - 1):                                                                                            # Iterate consecutive point segments
                pt1 = (int(points[i][0]), int(points[i][1]))                                                                            # Segment start pixel
                pt2 = (int(points[i + 1][0]), int(points[i + 1][1]))                                                                    # Segment end pixel
                cv2.line(stroke_mask, pt1, pt2, 255, size)                                                                              # Draw thick segment

        if mode == 'add':                                                                                                               # Apply additive stroke
            refined_mask = cv2.bitwise_or(refined_mask, stroke_mask)                                                                    # Union stroke with base mask
        elif mode == 'remove':                                                                                                          # Apply subtractive stroke
            refined_mask = cv2.bitwise_and(refined_mask, cv2.bitwise_not(stroke_mask))                                                  # Subtract stroke from base mask

    return refined_mask                                                                                                                 # Return refined binary mask
