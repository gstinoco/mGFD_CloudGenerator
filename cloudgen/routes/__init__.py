"""
Init — Core functionality for Init

Overview:
    This module provides functionality related to Init.

Public API:
    main_bp
    cloud_bp
    viewer_bp
    contour_bp
    neighbors_bp
    register_blueprints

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

from flask import Blueprint                                                                                                             # Import Blueprint class for modular routing

main_bp      = Blueprint('main', __name__)                                                                                              # Root-level views blueprint
cloud_bp     = Blueprint('cloud', __name__)                                                                                             # Cloud generation blueprint
viewer_bp    = Blueprint('viewer', __name__)                                                                                            # Cloud viewer blueprint
contour_bp   = Blueprint('contour', __name__)                                                                                           # Image segmentation blueprint
neighbors_bp = Blueprint('neighbors', __name__)                                                                                         # Connectivity analysis blueprint

from . import cloud, contour, main, neighbors, viewer                                                                                   # Bind handlers onto blueprint instances


def register_blueprints(flask_app) -> None:
    """
    register_blueprints
    Register all application Blueprints on the target Flask app instance.

    Input:
        flask_app     Flask           Initialized Flask application instance.

    Output:
        None
    """
    for blueprint in (main_bp, contour_bp, cloud_bp, viewer_bp, neighbors_bp):                                                          # Register blueprints in canonical order
        flask_app.register_blueprint(blueprint)                                                                                         # Attach blueprint routes to app



