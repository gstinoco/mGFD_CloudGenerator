"""
Cloudgen — Flask Application Factory for mGFD CloudGenerator

Overview:
    Provides the create_app factory initializing Flask, configuration settings,
    rotating file logging, Flask-Babel localization, error handlers, modular
    Blueprints, and optional background file cleanup.

Public API:
    create_app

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

import logging                                                                                                                          # Standard logging tools
import os                                                                                                                               # OS filesystem paths and environment variables
import matplotlib                                                                                                                       # Headless plotting setup

matplotlib.use('Agg')                                                                                                                   # Force non-interactive backend before pyplot imports

from logging.handlers import RotatingFileHandler                                                                                        # Log rotation handler
from typing import Any, Dict, Optional                                                                                                  # Static type annotations
from flask import Flask, jsonify, request                                                                                               # Flask core components
from flask_babel import Babel, gettext as _                                                                                             # Localization helper

from cloudgen.config import (                                                                                                           # Central constants and config builder
    APP_VERSION,                                                                                                                        # Active platform version string
    BASE_DIR,                                                                                                                           # Repository root path
    CURRENT_YEAR,                                                                                                                       # Citation and footer year
    MAX_UPLOAD_MB,                                                                                                                      # Upload limit in megabytes
    SUPPORTED_LANGUAGES,                                                                                                                # Allowed UI language codes
    build_runtime_config,                                                                                                               # Runtime config factory
    resolve_public_base_url,                                                                                                            # Canonical external URL resolver
)
from cloudgen.routes import register_blueprints                                                                                         # Blueprint registrar
from cloudgen.tasks.cleanup import start_cleanup_scheduler                                                                              # Periodic artifact cleanup launcher


def _is_debug_enabled() -> bool:
    """
    _is_debug_enabled
    Determine whether Flask debug logging/mode is enabled in the environment.

    Input:
        None

    Output:
        debug         bool            True when FLASK_DEBUG or development FLASK_ENV is active.
    """
    return (                                                                                                                            # Evaluate debug flags from environment
        os.environ.get('FLASK_DEBUG', '0').lower() in ('1', 'true', 'yes')
        or os.environ.get('FLASK_ENV') == 'development'
    )


def _configure_logging(flask_app: Flask, is_debug: bool) -> None:
    """
    _configure_logging
    Attach a rotating file logger when not already configured on the Flask app.

    Input:
        flask_app     Flask           Flask application instance.
        is_debug      bool            Whether debug-level logging should be enabled.

    Output:
        None
    """
    if any(isinstance(handler, RotatingFileHandler) for handler in flask_app.logger.handlers):                                          # Avoid duplicate log handlers
        return                                                                                                                          # Skip if already registered

    log_dir      = flask_app.config['LOG_DIR']                                                                                          # Resolved log directory path
    log_filename = 'mGFD_CloudGenerator_debug.log' if is_debug else 'mGFD_CloudGenerator.log'                                           # Select log filename by mode
    file_handler = RotatingFileHandler(                                                                                                 # Configure rolling log writer
        os.path.join(log_dir, log_filename),                                                                                            # Log file destination
        maxBytes    = 10240000,                                                                                                         # Rotate after 10 MB
        backupCount = 5 if is_debug else 10,                                                                                            # Retain archived log files
    )
    file_handler.setFormatter(logging.Formatter('%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'))                 # Standard log format
    file_handler.setLevel(logging.DEBUG if is_debug else logging.INFO)                                                                  # Set file log severity
    flask_app.logger.addHandler(file_handler)                                                                                           # Register rotating file handler
    flask_app.logger.setLevel(logging.DEBUG if is_debug else logging.INFO)                                                              # Align app logger severity


def create_app(
    config_overrides: Optional[Dict[str, Any]] = None,
    start_background_tasks: Optional[bool] = None,
) -> Flask:
    """
    create_app
    Create and configure a Flask application instance for mGFD CloudGenerator.

    Input:
        config_overrides       Optional[dict]   Optional settings overriding environment defaults.
        start_background_tasks Optional[bool]   Force or suppress background cleanup daemon.

    Output:
        flask_app              Flask            Configured Flask WSGI application.
    """
    flask_app = Flask(                                                                                                                  # Initialize Flask with explicit root folders
        __name__,
        static_folder   = os.path.join(BASE_DIR, 'static'),
        template_folder = os.path.join(BASE_DIR, 'templates'),
        static_url_path = '/assets',
    )

    runtime_cfg = build_runtime_config(config_overrides)                                                                                # Resolve effective configuration values
    flask_app.config.from_mapping(runtime_cfg)                                                                                          # Apply mapping onto Flask config
    flask_app.secret_key = runtime_cfg['SECRET_KEY']                                                                                    # Bind session signing key

    for folder_key in ('UPLOAD_FOLDER', 'OUTPUT_FOLDER', 'LOG_DIR'):                                                                    # Ensure runtime directories exist
        os.makedirs(flask_app.config[folder_key], exist_ok=True)                                                                        # Create directory safely when missing

    is_debug = _is_debug_enabled()                                                                                                      # Inspect active debug flag
    _configure_logging(flask_app, is_debug)                                                                                             # Attach rotating file logger

    if os.environ.get('FLASK_ENV') == 'production' and not os.environ.get('SECRET_KEY'):                                                # Warn when running production with fallback key
        flask_app.logger.warning("SECRET_KEY is not set in production environment; using fallback development key.")                    # Log security warning

    def get_locale() -> str:
        """
        get_locale
        Retrieve the active UI locale code from the request 'lang' cookie.

        Input:
            None

        Output:
            locale    str             Supported locale code ('en' or 'es').
        """
        lang = request.cookies.get('lang', 'en')                                                                                        # Read requested locale cookie
        return lang if lang in SUPPORTED_LANGUAGES else 'en'                                                                            # Enforce supported language whitelist

    Babel(flask_app, locale_selector=get_locale)                                                                                        # Bind Flask-Babel translations manager

    @flask_app.context_processor
    def inject_globals() -> Dict[str, Any]:
        """
        inject_globals
        Inject shared cache-busting, upload limit, year, and locale variables into Jinja2.

        Input:
            None

        Output:
            context   dict            Global template context dictionary.
        """
        site_url = resolve_public_base_url(request, flask_app.config.get('SITE_URL', ''))                                               # Resolve canonical public base URL
        canonical_url = f'{site_url}/' if request.path == '/' else f'{site_url}{request.path}'                                          # Canonical URL for current route
        static_prefix = flask_app.static_url_path.rstrip('/')                                                                           # Static assets mount path
        og_image_url  = f'{site_url}{static_prefix}/images/og-image.png'                                                                # Absolute social preview card URL
        return {                                                                                                                        # Expose globals across every template
            'APP_VERSION':   flask_app.config.get('APP_VERSION', APP_VERSION),
            'MAX_UPLOAD_MB': MAX_UPLOAD_MB,
            'CURRENT_YEAR':  CURRENT_YEAR,
            'CURRENT_LANG':  get_locale(),
            'SITE_URL':      site_url,
            'CANONICAL_URL': canonical_url,
            'OG_IMAGE_URL':  og_image_url,
        }

    @flask_app.errorhandler(413)
    def request_entity_too_large(error):
        """
        request_entity_too_large
        Return a localized JSON error response when an upload exceeds MAX_CONTENT_LENGTH.

        Input:
            error     RequestEntityTooLarge   Werkzeug 413 exception instance.

        Output:
            response  tuple                   JSON payload and HTTP 413 status code.
        """
        return jsonify({                                                                                                                # Return structured JSON 413 error
            'success': False,
            'error':   _('File exceeds the maximum allowed size (%(max_mb)d MB).', max_mb=MAX_UPLOAD_MB),
        }), 413

    register_blueprints(flask_app)                                                                                                      # Register all HTTP route Blueprints

    should_start_cleanup = (                                                                                                            # Determine background cleanup activation
        start_background_tasks
        if start_background_tasks is not None
        else (not flask_app.config.get('TESTING') and (not is_debug or os.environ.get('WERKZEUG_RUN_MAIN') == 'true'))
    )
    if should_start_cleanup:                                                                                                            # Launch cleanup daemon when appropriate
        start_cleanup_scheduler(flask_app)                                                                                              # Start periodic artifact purge thread

    flask_app.logger.info(f"App started. BASE_DIR: {BASE_DIR}")                                                                         # Record startup directory
    return flask_app                                                                                                                    # Return configured Flask instance
