"""
Config — Central Application Constants and Runtime Configuration Builders

Overview:
    Centralizes application-wide constants, upload and numerical bounds,
    thread synchronization locks, and runtime Flask configuration assembly
    read from environment variables.

Public API:
    APP_VERSION
    BASE_DIR
    PLOT_LOCK
    build_runtime_config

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

import os                                                                                                                               # Filesystem paths and environment variables
import threading                                                                                                                        # Thread synchronization primitives

from typing import Any, Dict, Optional                                                                                                  # Static type annotations

BASE_DIR                 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))                                                  # Repository root directory
APP_VERSION              = '2.4.0'                                                                                                      # Current platform release version
MAX_UPLOAD_MB            = 16                                                                                                           # Maximum request payload size in megabytes
MAX_UPLOAD_SIZE_BYTES    = MAX_UPLOAD_MB * 1024 * 1024                                                                                  # Maximum request payload size in bytes
ALLOWED_IMAGE_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp'}                                                                 # Supported raster image formats
ALLOWED_CSV_EXTENSIONS   = {'csv'}                                                                                                      # Supported tabular coordinate format
MIN_DENSITY_MULTIPLIER   = 0.05                                                                                                         # Lower bound for point cloud density multiplier
MAX_DENSITY_MULTIPLIER   = 5.0                                                                                                          # Upper bound for point cloud density multiplier
MIN_NEIGHBORS            = 1                                                                                                            # Minimum allowed nearest neighbors count
MAX_NEIGHBORS            = 100                                                                                                          # Maximum allowed nearest neighbors count
SUPPORTED_LANGUAGES      = ('en', 'es')                                                                                                 # Supported UI localization codes
CURRENT_YEAR             = 2026                                                                                                         # Active citation and footer year
DEFAULT_CLEANUP_INTERVAL = 600                                                                                                          # Default cleanup interval in seconds
DEFAULT_FILE_MAX_AGE     = 3600                                                                                                         # Default file retention window in seconds
PLOT_LOCK                = threading.Lock()                                                                                             # Guards matplotlib pyplot state across threads


def build_runtime_config(overrides: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """
    build_runtime_config
    Build Flask configuration dictionary from environment variables and optional overrides.

    Input:
        overrides     Optional[dict]  Explicit configuration keys for testing or embedding.

    Output:
        config        dict            Resolved runtime configuration dictionary.
    """
    config: Dict[str, Any] = {                                                                                                          # Assemble runtime Flask settings
        'APP_VERSION':                   APP_VERSION,
        'MAX_CONTENT_LENGTH':            MAX_UPLOAD_SIZE_BYTES,
        'SECRET_KEY':                    os.environ.get('SECRET_KEY') or 'dev-secret-change-in-production',
        'UPLOAD_FOLDER':                 os.environ.get('UPLOAD_FOLDER', os.path.join(BASE_DIR, 'uploads')),
        'OUTPUT_FOLDER':                 os.environ.get('OUTPUT_FOLDER', os.path.join(BASE_DIR, 'output')),
        'LOG_DIR':                       os.environ.get('LOG_DIR', os.path.join(BASE_DIR, 'logs')),
        'FILE_CLEANUP_INTERVAL':         int(os.environ.get('FILE_CLEANUP_INTERVAL', DEFAULT_CLEANUP_INTERVAL)),
        'FILE_MAX_AGE':                  int(os.environ.get('FILE_MAX_AGE', DEFAULT_FILE_MAX_AGE)),
        'BABEL_TRANSLATION_DIRECTORIES': os.path.join(BASE_DIR, 'translations'),
        'TESTING':                       os.environ.get('TESTING') == '1',
    }
    if overrides:                                                                                                                       # Merge caller overrides cleanly
        config.update(overrides)                                                                                                        # Apply explicit test or host values
    return config                                                                                                                       # Return finalized configuration mapping
