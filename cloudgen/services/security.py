"""
Security — File Validation, Path Traversal Guards, and Safe Redirect Helpers

Overview:
    Provides strict input validation utilities for uploaded filenames,
    canonical filesystem path containment, multi-directory artifact lookup,
    and same-origin HTTP redirect verification.

Public API:
    allowed_file
    allowed_csv_file
    resolve_safe_path
    resolve_existing_artifact
    is_safe_redirect_url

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

import os                                                                                                                               # Filesystem path operations

from typing import List, Optional, Set, Tuple                                                                                           # Static type annotations
from urllib.parse import urljoin, urlparse                                                                                              # URL parsing for safe redirects
from werkzeug.utils import secure_filename                                                                                              # Filename sanitization utility

from cloudgen.config import ALLOWED_CSV_EXTENSIONS, ALLOWED_IMAGE_EXTENSIONS                                                            # Extension whitelists


def allowed_file(filename: str, extensions: Set[str] = ALLOWED_IMAGE_EXTENSIONS) -> bool:
    """
    allowed_file
    Check if the uploaded filename has an allowed extension.

    Input:
        filename      str             Name of the file to validate.
        extensions    set             Allowed lowercase file extensions.

    Output:
        allowed       bool            True if extension is allowed, False otherwise.
    """
    if not filename or '.' not in filename:                                                                                             # Reject empty names or missing extensions
        return False                                                                                                                    # Early exit on invalid filename
    return filename.rsplit('.', 1)[1].lower() in extensions                                                                             # Match normalized extension against whitelist


def allowed_csv_file(filename: str) -> bool:
    """
    allowed_csv_file
    Check if the uploaded filename has a CSV extension.

    Input:
        filename      str             Name of the file to validate.

    Output:
        allowed       bool            True if file extension is 'csv', False otherwise.
    """
    return allowed_file(filename, ALLOWED_CSV_EXTENSIONS)                                                                               # Delegate to generic extension validator


def resolve_safe_path(base_dir: str, filename: str) -> Optional[str]:
    """
    resolve_safe_path
    Validate and resolve a filename strictly inside a target base directory.

    Input:
        base_dir      str             Trusted root directory path.
        filename      str             User-supplied single filename without directories.

    Output:
        safe_path     Optional[str]   Canonical path inside base_dir, or None if unsafe.
    """
    if not filename or not isinstance(filename, str) or '\x00' in filename:                                                             # Reject empty, non-string, or null-byte input
        return None                                                                                                                     # Abort unsafe path resolution

    if os.path.basename(filename) != filename or '/' in filename or '\\' in filename or filename in ('.', '..'):                        # Reject directory separators and dot segments
        return None                                                                                                                     # Block traversal attempts before sanitization

    safe_name = secure_filename(filename)                                                                                               # Normalize to safe ASCII filename characters
    if not safe_name or safe_name != filename:                                                                                          # Require exact match to prevent silent aliasing
        return None                                                                                                                     # Reject names altered by secure_filename

    base_real   = os.path.realpath(base_dir)                                                                                            # Canonicalize base directory path
    target_real = os.path.realpath(os.path.join(base_real, safe_name))                                                                  # Canonicalize resolved target path

    if os.path.commonpath([base_real, target_real]) != base_real or target_real == base_real:                                           # Verify containment and non-equality with base
        return None                                                                                                                     # Reject escaped or root-equivalent targets

    return target_real                                                                                                                  # Return verified canonical path


def resolve_existing_artifact(filename: str, search_dirs: List[str]) -> Optional[Tuple[str, str]]:
    """
    resolve_existing_artifact
    Locate an existing safe file across an ordered list of directories.

    Input:
        filename      str             Filename to locate safely.
        search_dirs   List[str]       Ordered directories to search.

    Output:
        found         Optional[tuple] Tuple (resolved_path, matched_dir) or None if not found.
    """
    for directory in search_dirs:                                                                                                       # Inspect candidate directories in priority order
        candidate = resolve_safe_path(directory, filename)                                                                              # Validate filename inside candidate directory
        if candidate and os.path.isfile(candidate):                                                                                     # Confirm target exists and is a regular file
            return candidate, directory                                                                                                 # Return resolved path and owning directory
    return None                                                                                                                         # Return None when artifact is absent


def is_safe_redirect_url(target: Optional[str], host_url: str) -> bool:
    """
    is_safe_redirect_url
    Verify that a redirect target points strictly to the same host and HTTP(S) scheme.

    Input:
        target        Optional[str]   Candidate redirect URL (e.g., request.referrer).
        host_url      str             Application root URL (request.host_url).

    Output:
        safe          bool            True if redirect stays on the same origin, False otherwise.
    """
    if not target or not isinstance(target, str) or '\\' in target or any(ord(ch) < 32 for ch in target):                               # Reject missing, backslash, or control-char URLs
        return False                                                                                                                    # Prevent open redirect bypasses

    ref_url  = urlparse(host_url)                                                                                                       # Parse trusted host URL
    test_url = urlparse(urljoin(host_url, target))                                                                                      # Resolve relative targets against trusted host

    return test_url.scheme in ('http', 'https') and ref_url.netloc == test_url.netloc                                                   # Enforce HTTP(S) and identical host/port
