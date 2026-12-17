"""
App — Thin WSGI and CLI Entrypoint for mGFD CloudGenerator

Overview:
    Instantiates the Flask application from the cloudgen factory so WSGI servers
    (such as Gunicorn via `app:app`) and direct local CLI runs (`python app.py`)
    continue working without configuration changes.

Public API:
    app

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

import os                                                                                                                               # Read runtime server port and debug flag

from cloudgen import create_app                                                                                                         # Application Factory entrypoint

app = create_app()                                                                                                                      # Export WSGI callable for Gunicorn and Flask CLI

if __name__ == '__main__':                                                                                                              # Direct local development server launch
    port  = int(os.environ.get('PORT', 5000))                                                                                           # Read bind port from environment
    debug = os.environ.get('FLASK_DEBUG', '1').lower() in ('1', 'true', 'yes')                                                          # Default debug mode for local CLI run
    app.run(host='0.0.0.0', port=port, debug=debug)                                                                                     # Start Flask development server
