"""
Neighbors — Point Cloud Parsing, Density Metrics, and Region-Constrained Neighbor Search

Overview:
    Provides CSV ingestion for both boundary contours and classified point clouds,
    O(N log N) spatial spacing metrics via cKDTree, and region-isolated k-nearest
    neighbor computation backed by the mGFD library.

Public API:
    read_cloud_data
    detect_csv_data_type
    compute_density_metrics
    compute_neighbors_from_file
    render_neighbors_graph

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

import csv                                                                                                                              # CSV file parsing module
import logging                                                                                                                          # Error and warning logging
import math                                                                                                                             # Finiteness checks
import os                                                                                                                               # OS path operations
import matplotlib.pyplot as plt                                                                                                            # Connectivity figure exporter
import numpy as np                                                                                                                      # Numerical array manipulation

from matplotlib.collections import LineCollection                                                                                       # Fast neighbor edge segment rendering
from scipy.spatial import cKDTree                                                                                                       # Fast spatial indexing for density metrics
from typing import List                                                                                                                 # Region sequence typing

from cloudgen.config import MAX_NEIGHBORS, MIN_NEIGHBORS                                                                        # Valid neighbor count bounds

logger = logging.getLogger(__name__)                                                                                                    # Module-scoped logger


def detect_csv_data_type(file_path: str) -> str:
    """
    detect_csv_data_type
    Inspect CSV header columns to distinguish a classified cloud from a contour dataset.

    Input:
        file_path       str             Path to the CSV file on disk.

    Output:
        data_type       str             'cloud' when a classification column exists, else 'contour'.
    """
    try:                                                                                                                                # Open header safely
        with open(file_path, 'r', newline='', encoding='utf-8-sig') as f:                                                               # Handle optional UTF-8 BOM
            reader = csv.reader(f)                                                                                                      # Read first row only
            header = next(reader, None)                                                                                                 # Fetch column names
            if header:                                                                                                                  # Check non-empty header
                cols = {col.strip() for col in header}                                                                                  # Normalize column names
                if 'classification' in cols:                                                                                            # Presence of classification marks a point cloud
                    return 'cloud'                                                                                                      # Classified point cloud
    except Exception as e:                                                                                                              # Log unreadable files quietly
        logger.warning(f"Could not inspect CSV header for {file_path}: {e}")                                                            # Emit diagnostic warning
    return 'contour'                                                                                                                    # Default to boundary contour dataset


def read_cloud_data(file_path: str, require_classification: bool = True):
    """
    read_cloud_data
    Read point coordinates, region IDs, and optional node classifications from a CSV file.

    Input:
        file_path              str      Path to the CSV file to be read.
        require_classification bool     Require 'region' and 'classification' columns when True.

    Output:
        points          np.ndarray      m x 2 array with (x, y) coordinates, or None on error.
        regions         np.ndarray      Length-m array of region identifiers, or None on error.
        classifications np.ndarray      Length-m array of classification tags, or None on error.
    """
    points          = []                                                                                                                # Accumulate (x, y) pairs
    regions         = []                                                                                                                # Accumulate region IDs
    classifications = []                                                                                                                # Accumulate node classes

    try:                                                                                                                                # Guard file IO and CSV parsing
        if not os.path.exists(file_path):                                                                                               # Verify file existence
            logger.error(f"File not found: {file_path}")                                                                                # Log missing path
            return None, None, None                                                                                                     # Abort safely

        with open(file_path, 'r', newline='', encoding='utf-8-sig') as f:                                                               # Open CSV with BOM handling
            reader = csv.DictReader(f)                                                                                                  # Initialize dict row reader

            if reader.fieldnames:                                                                                                       # Verify header row exists
                reader.fieldnames = [field.strip() for field in reader.fieldnames]                                                      # Normalize column whitespace
            else:                                                                                                                       # Abort on empty file
                logger.error(f"Empty CSV file: {file_path}")                                                                            # Log empty file
                return None, None, None                                                                                                 # Abort safely

            required_cols = {'x', 'y', 'region', 'classification'} if require_classification else {'x', 'y'}                            # Select required column schema
            field_set     = set(reader.fieldnames)                                                                                      # Convert headers to set for lookup
            if not required_cols.issubset(field_set):                                                                                 # Verify required columns are present
                logger.error(f"Missing required columns in {file_path}. Found: {reader.fieldnames}. Required: {required_cols}")         # Log schema mismatch
                return None, None, None                                                                                                 # Abort safely

            has_region         = 'region' in field_set                                                                                  # Detect optional region column
            has_classification = 'classification' in field_set                                                                          # Detect optional classification column

            for row in reader:                                                                                                          # Parse CSV rows sequentially
                try:                                                                                                                    # Guard per-row numeric conversions
                    x_raw = row.get('x')                                                                                                # Read X cell
                    y_raw = row.get('y')                                                                                                # Read Y cell
                    if x_raw is None or y_raw is None or str(x_raw).strip() == '' or str(y_raw).strip() == '':                          # Skip blank rows
                        continue                                                                                                        # Advance to next row

                    x = float(str(x_raw).strip())                                                                                       # Parse X coordinate
                    y = float(str(y_raw).strip())                                                                                       # Parse Y coordinate
                    if not (math.isfinite(x) and math.isfinite(y)):                                                                     # Reject NaN or infinite coordinates
                        continue                                                                                                        # Skip invalid row

                    if has_region and row.get('region') is not None and str(row.get('region')).strip() != '':                           # Parse region ID when provided
                        region_str = str(row['region']).strip()                                                                         # Clean region token
                        try:                                                                                                            # Prefer integer region IDs
                            region = int(float(region_str))                                                                             # Parse numeric string
                        except (ValueError, TypeError):                                                                                 # Fallback to string identifier
                            region = region_str                                                                                         # Store raw string ID
                    else:                                                                                                               # Default region when omitted in contour CSVs
                        region = 1                                                                                                      # Assign primary region 1

                    if has_classification and row.get('classification') is not None and str(row.get('classification')).strip() != '':   # Parse node class when provided
                        classification = str(row['classification']).strip()                                                               # Clean classification label
                    else:                                                                                                               # Default contour points to boundary
                        classification = 'boundary'                                                                                     # Assign boundary label

                    points.append([x, y])                                                                                               # Store coordinate pair
                    regions.append(region)                                                                                              # Store region ID
                    classifications.append(classification)                                                                              # Store node classification
                except (ValueError, KeyError, TypeError) as e:                                                                          # Skip malformed rows without failing whole file
                    logger.warning(f"Skipping invalid row: {row}. Error: {e}")                                                          # Log skipped row
                    continue                                                                                                            # Continue parsing remaining rows

        if not points:                                                                                                                  # Reject files yielding zero valid points
            logger.warning(f"No valid points found in {file_path}")                                                                     # Log empty point set
            return None, None, None                                                                                                     # Abort safely

        return np.array(points, dtype=float), np.array(regions), np.array(classifications)                                              # Return structured NumPy arrays

    except Exception as e:                                                                                                              # Catch unexpected IO exceptions
        logger.error(f"Error reading {file_path}: {e}")                                                                                 # Log error trace
        return None, None, None                                                                                                         # Abort safely


def compute_density_metrics(points: np.ndarray) -> dict:
    """
    compute_density_metrics
    Compute nearest-neighbor spacing statistics in O(N log N) using scipy.spatial.cKDTree.

    Input:
        points          np.ndarray      m x 2 array of (x, y) coordinates.

    Output:
        metrics         dict            Dictionary containing min_dist, avg_dist, and max_dist floats.
    """
    if points is None or len(points) < 2:                                                                                               # Need at least two points for spacing
        return {'min_dist': 0.0, 'avg_dist': 0.0, 'max_dist': 0.0}                                                                      # Return zeroed metrics

    coords       = np.asarray(points, dtype=np.float64)[:, :2]                                                                          # Extract 2D coordinates
    tree         = cKDTree(coords)                                                                                                      # Build spatial index
    distances, _ = tree.query(coords, k=2)                                                                                              # Query self and closest neighbor
    nn_dists     = distances[:, 1]                                                                                                      # Discard zero self-distance column

    return {                                                                                                                            # Return summary spacing metrics
        'min_dist': float(np.min(nn_dists)),                                                                                            # Minimum inter-node distance
        'avg_dist': float(np.mean(nn_dists)),                                                                                           # Mean nearest-neighbor distance
        'max_dist': float(np.max(nn_dists)),                                                                                            # Maximum nearest-neighbor distance
    }


def compute_neighbors_from_file(file_path: str, nvec: int = 9):
    """
    compute_neighbors_from_file
    Compute region-isolated k-nearest neighbors for a classified point cloud CSV.

    Input:
        file_path       str             Path to the CSV file with the point cloud.
        nvec            int             Target number of neighbors per node (default 9).

    Output:
        all_neighbors   np.ndarray      m x nvec array of global neighbor indices padded with -1.
    """
    try:                                                                                                                                # Validate neighbor count parameter
        nvec = int(nvec)                                                                                                                # Cast to integer
    except (TypeError, ValueError):                                                                                                     # Reject non-integer nvec
        return None                                                                                                                     # Abort safely

    if nvec < MIN_NEIGHBORS or nvec > MAX_NEIGHBORS:                                                                                    # Enforce valid neighbor range
        return None                                                                                                                     # Abort on out-of-range nvec

    points, regions, classifications = read_cloud_data(file_path, require_classification=True)                                          # Load cloud arrays strictly
    if points is None:                                                                                                                  # Abort when loading fails
        return None                                                                                                                     # Return None

    num_points     = len(points)                                                                                                        # Total node count
    all_neighbors  = np.full((num_points, nvec), -1, dtype=int)                                                                         # Initialize padded neighbor matrix
    unique_regions = np.unique(regions)                                                                                                 # Identify distinct region IDs

    try:                                                                                                                                # Import core mGFD neighbor solver
        from mGFD.spatial.neighbors import compute_neighbors                                                                            # Quadrant-balanced neighbor search
    except ImportError:                                                                                                                 # Handle missing library
        logger.error("mGFD package is required but not installed.")                                                                     # Log fatal dependency error
        return None                                                                                                                     # Abort safely

    for region in unique_regions:                                                                                                       # Compute neighbors per region independently
        region_indices = np.where(regions == region)[0]                                                                                 # Locate global indices in current region
        if len(region_indices) < 2:                                                                                                     # Skip isolated single-node regions safely
            continue                                                                                                                    # Leave row padded with -1

        region_points          = points[region_indices]                                                                                 # Slice regional coordinates
        region_classifications = classifications[region_indices]                                                                        # Slice regional classifications

        p                   = np.zeros((len(region_points), 3), dtype=np.float64)                                                       # Build [x, y, boundary_flag] array
        p[:, :2]            = region_points                                                                                             # Populate XY coordinates
        boundary_mask       = (region_classifications == 'boundary')                                                                    # Identify boundary nodes
        p[boundary_mask, 2] = 1.0                                                                                                       # Flag boundary nodes for mGFD

        local_neighbors = compute_neighbors(p, nvec)                                                                                    # Solve local regional neighbor list

        for i, global_idx in enumerate(region_indices):                                                                                 # Map regional indices back to global cloud
            local_row               = local_neighbors[i]                                                                                # Extract node neighbor row
            valid_mask              = local_row >= 0                                                                                    # Ignore -1 padding entries
            valid_local_indices     = local_row[valid_mask]                                                                             # Filter valid local neighbor slots
            global_neighbor_indices = region_indices[valid_local_indices]                                                               # Map to global array indices
            count                   = min(len(global_neighbor_indices), nvec)                                                           # Guard slice length
            all_neighbors[global_idx, :count] = global_neighbor_indices[:count]                                                         # Store mapped global indices

    return all_neighbors                                                                                                                # Return complete neighbor index matrix


def render_neighbors_graph(points: np.ndarray, neighbors_indices: np.ndarray, regions: List[int], output_base: str) -> bool:
    """
    render_neighbors_graph
    Render region-colored node connectivity graphs as PNG and SVG figures.

    Input:
        points              ndarray       Nx2 array of (x, y) node coordinates.
        neighbors_indices   ndarray       NxK array of neighbor indices (-1 denotes padding).
        regions             List[int]     Region identifier per node.
        output_base         str           Output filename prefix without extension.

    Output:
        success             bool          True when PNG and SVG files are written cleanly.
    """
    fig = None                                                                                                                          # Track figure for deterministic cleanup
    try:                                                                                                                                # Protect Matplotlib state during rendering
        points_arr            = np.asarray(points, dtype=np.float64)                                                                    # Convert coordinates array
        regions_arr           = np.asarray(regions)                                                                                     # Convert region IDs array
        neighbors_indices_arr = np.asarray(neighbors_indices)                                                                           # Convert neighbor matrix

        if len(points_arr) == 0:                                                                                                        # Guard empty cloud arrays
            return False                                                                                                                # Abort cleanly on empty input

        fig, ax = plt.subplots(figsize=(10, 8))                                                                                         # Initialize dedicated figure and axes
        ax.set_aspect('equal')                                                                                                          # Preserve physical XY aspect ratio
        ax.grid(True, linestyle=':', alpha=0.6)                                                                                         # Enable light coordinate grid
        ax.set_xlabel('X Coordinate')                                                                                                   # Label horizontal axis
        ax.set_ylabel('Y Coordinate')                                                                                                   # Label vertical axis

        region_colors = [                                                                                                               # Shared categorical region color palette
            '#3399FF', '#22C55E', '#F59E0B', '#A855F7',
            '#EC4899', '#06B6D4', '#64748B', '#F97316',
            '#6366F1', '#EAB308',
        ]

        def _region_sort_key(value):
            try:                                                                                                                        # Sort numeric region IDs before strings
                return (0, int(value), '')                                                                                              # Primary numeric ordering
            except (ValueError, TypeError):                                                                                             # Handle non-numeric region labels
                return (1, 0, str(value))                                                                                               # Lexicographical fallback

        rasterize_pts  = len(points_arr) > 10_000                                                                                       # Rasterize dense SVG scatter clouds
        unique_regions = sorted(set(regions_arr.tolist()), key=_region_sort_key)                                                        # Collect sorted unique region IDs

        for idx, region_id in enumerate(unique_regions):                                                                                # Render edges and nodes per region
            region_mask       = (regions_arr == region_id)                                                                              # Mask nodes belonging to region
            indices_in_region = np.where(region_mask)[0]                                                                                # Locate node indices
            if len(indices_in_region) == 0:                                                                                             # Skip empty region slices
                continue                                                                                                                # Continue to next region

            try:                                                                                                                        # Prefer numeric region-based palette index
                color_idx = abs(int(region_id) - 1) % len(region_colors)                                                                # Select cyclic region color
            except (ValueError, TypeError):                                                                                             # Fallback for non-numeric region labels
                color_idx = idx % len(region_colors)                                                                                    # Select sequential palette color
            base_color = region_colors[color_idx]                                                                                       # Assign hex color string

            segments = []                                                                                                               # Collect directed connectivity edges
            for i in indices_in_region:                                                                                                 # Iterate nodes inside region
                p1 = points_arr[i]                                                                                                      # Central node coordinate
                for j in neighbors_indices_arr[i]:                                                                                      # Iterate neighbor pointers
                    if j >= 0:                                                                                                          # Ignore -1 padding entries
                        segments.append([p1, points_arr[int(j)]])                                                                       # Record neighbor segment

            if segments:                                                                                                                # Draw edge collection when edges exist
                lc = LineCollection(segments, colors=[base_color], linewidths=0.5, alpha=0.6, rasterized=rasterize_pts)                 # Batch edge segments efficiently
                ax.add_collection(lc)                                                                                                   # Attach edges to axes

            ax.scatter(                                                                                                                 # Plot region nodes above edges
                points_arr[indices_in_region, 0],
                points_arr[indices_in_region, 1],
                c=[base_color],
                s=8,
                marker='.',
                edgecolors='none',
                label=f'Region {region_id}',
                zorder=5,
                rasterized=rasterize_pts,
            )

        ax.set_title(f'Connectivity Graph\n{len(points_arr)} Total Nodes', fontsize=14)                                                 # Add node-count title
        ax.legend(bbox_to_anchor=(1.05, 1), loc='upper left', borderaxespad=0.0, fontsize='small')                                      # Place legend outside canvas

        fig.savefig(f"{output_base}.png", format='png', bbox_inches='tight', dpi=300)                                                   # Export PNG figure
        fig.savefig(f"{output_base}.svg", format='svg', bbox_inches='tight')                                                            # Export SVG vector figure
        return True                                                                                                                     # Signal successful export

    except Exception as e:                                                                                                              # Log unexpected rendering failures
        logger.error(f"Error rendering neighbors graph: {e}")                                                                           # Record failure details
        return False                                                                                                                    # Return failure flag
    finally:                                                                                                                            # Guarantee figure memory release
        if fig is not None:                                                                                                             # Check figure allocation
            plt.close(fig)                                                                                                              # Close Matplotlib figure
