"""
Cleanup — Periodic Expiration Purge for Temporary Upload and Output Files

Overview:
    Deletes stale files from UPLOAD_FOLDER and OUTPUT_FOLDER once they exceed
    the configured retention window (FILE_MAX_AGE) and manages the background daemon.

Public API:
    cleanup_old_files
    cleanup_scheduler
    start_cleanup_scheduler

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

import os                                                                                                                               # Filesystem traversal and stat checks
import threading                                                                                                                        # Background daemon synchronization
import time                                                                                                                             # Epoch timestamp comparisons

from cloudgen.config import DEFAULT_CLEANUP_INTERVAL, DEFAULT_FILE_MAX_AGE                                                              # Fallback retention settings

_cleanup_lock    = threading.Lock()                                                                                                     # Serialize background daemon startup
_cleanup_started = False                                                                                                                # Idempotent guard against duplicate threads


def cleanup_old_files(flask_app) -> None:
    """
    cleanup_old_files
    Delete temporary files older than FILE_MAX_AGE from uploads and output folders.

    Input:
        flask_app     Flask           Configured Flask application instance.

    Output:
        None
    """
    try:                                                                                                                                # Guard filesystem traversal errors
        current_time = time.time()                                                                                                      # Capture current epoch timestamp
        max_age      = int(flask_app.config.get('FILE_MAX_AGE', DEFAULT_FILE_MAX_AGE))                                                  # Read configured retention seconds

        for folder in [flask_app.config['UPLOAD_FOLDER'], flask_app.config['OUTPUT_FOLDER']]:                                           # Scan upload and output folders
            if os.path.exists(folder):                                                                                                  # Skip missing directories
                for filename in os.listdir(folder):                                                                                     # Iterate directory entries
                    if filename.startswith('.'):                                                                                        # Preserve hidden placeholders such as .gitkeep
                        continue                                                                                                        # Skip dotfile
                    file_path = os.path.join(folder, filename)                                                                          # Compose candidate path
                    if os.path.isfile(file_path):                                                                                       # Process regular files only
                        try:                                                                                                            # Guard against multi-worker deletion races
                            file_age = current_time - os.path.getmtime(file_path)                                                       # Compute elapsed file age
                            if file_age > max_age:                                                                                      # Check expiration threshold
                                os.remove(file_path)                                                                                    # Delete expired file
                                flask_app.logger.info(f"File deleted: {file_path}")                                                     # Record cleanup action
                        except FileNotFoundError:                                                                                       # Ignore files already removed concurrently
                            pass                                                                                                        # Continue cleanly
                        except Exception as e:                                                                                          # Log unexpected permission/IO errors
                            flask_app.logger.error(f"Error deleting file {file_path}: {e}")                                             # Emit error log
    except Exception as e:                                                                                                              # Catch top-level listing failures
        flask_app.logger.error(f"Error in cleanup_old_files: {e}")                                                                      # Emit error log


def cleanup_scheduler(flask_app) -> None:
    """
    cleanup_scheduler
    Continuously sleep and run cleanup_old_files for the target application.

    Input:
        flask_app     Flask           Configured Flask application instance.

    Output:
        None
    """
    interval = int(flask_app.config.get('FILE_CLEANUP_INTERVAL', DEFAULT_CLEANUP_INTERVAL))                                             # Read sleep interval seconds
    while True:                                                                                                                         # Run indefinite cleanup loop
        time.sleep(interval)                                                                                                            # Wait until next scheduled pass
        cleanup_old_files(flask_app)                                                                                                    # Purge expired temporary files


def start_cleanup_scheduler(flask_app) -> None:
    """
    start_cleanup_scheduler
    Start the background file cleanup daemon idempotently.

    Input:
        flask_app     Flask           Configured Flask application instance.

    Output:
        None
    """
    global _cleanup_started                                                                                                             # Reference module-level guard flag
    with _cleanup_lock:                                                                                                                 # Serialize startup check across threads
        if _cleanup_started:                                                                                                            # Prevent duplicate daemon threads
            return                                                                                                                      # Exit early if already running
        cleanup_thread   = threading.Thread(target=cleanup_scheduler, args=(flask_app,), daemon=True)                                   # Bind daemon thread to app instance
        cleanup_thread.start()                                                                                                          # Launch background scheduler
        _cleanup_started = True                                                                                                         # Mark daemon active
        flask_app.logger.info("Cleanup scheduler started")                                                                              # Log scheduler activation
