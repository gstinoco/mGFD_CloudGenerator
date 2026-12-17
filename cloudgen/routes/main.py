"""
Main — Core Public Pages, Language Switching, and Health Endpoint

Overview:
    Provides the root views (home, examples, about, privacy notice), safe
    cookie-based language selection, and a lightweight health check endpoint.

Public API:
    home
    health
    robots_txt
    sitemap_xml
    set_language
    examples
    about
    privacy_notice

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

from xml.sax.saxutils import escape as xml_escape                                                                                     # Safe XML character escaping
from flask import Response, current_app, jsonify, make_response, redirect, render_template, request, url_for                            # Flask core components
from flask_babel import gettext as _                                                                                                    # Localization helper

from cloudgen.config import resolve_public_base_url                                                                                     # Canonical external URL resolver
from cloudgen.services.security import is_safe_redirect_url                                                                               # Open redirect guard

from . import main_bp                                                                                                                   # Import main Blueprint


@main_bp.route('/')                                                                                                                     # Bind home endpoint
def home():
    """
    home
    Render the main homepage of the application.

    Input:
        None

    Output:
        html          str             Rendered HTML template for the home page.
    """
    return render_template('pages/home.html')                                                                                           # Render and return home template


@main_bp.route('/health')                                                                                                               # Bind healthcheck endpoint
def health():
    """
    health
    Report service availability and active application version.

    Input:
        None

    Output:
        response      tuple           JSON health status and HTTP 200 code.
    """
    return jsonify({                                                                                                                    # Return health payload
        'status':  'ok',                                                                                                                # Service healthy flag
        'version': current_app.config.get('APP_VERSION', '2.4.0'),                                                                      # Active release version
    }), 200


@main_bp.route('/set_language/<lang>')                                                                                                  # Bind language switcher endpoint
def set_language(lang):
    """
    set_language
    Set the language cookie securely and redirect back to the originating same-origin page.

    Input:
        lang          str             Language code ('en' or 'es').

    Output:
        response      Response        Redirect response with updated language cookie.
    """
    if lang not in ['en', 'es']:                                                                                                        # Validate supported language
        lang = 'en'                                                                                                                     # Fallback to English

    target = request.referrer if is_safe_redirect_url(request.referrer, request.host_url) else url_for('main.home')                     # Restrict redirect to same origin
    resp   = make_response(redirect(target))                                                                                            # Build redirect response
    resp.set_cookie(                                                                                                                    # Set hardened language cookie
        'lang',                                                                                                                         # Cookie key
        lang,                                                                                                                           # Selected locale
        max_age  = 60 * 60 * 24 * 365,                                                                                                  # Persist for 1 year
        samesite = 'Lax',                                                                                                               # Protect against CSRF
        httponly = True,                                                                                                                # Restrict client script access
        secure   = request.is_secure,                                                                                                   # Set Secure flag over HTTPS
    )
    return resp                                                                                                                         # Dispatch redirect response


@main_bp.route('/examples')                                                                                                             # Bind examples gallery endpoint
def examples():
    """
    examples
    Render the Examples page with benchmark case studies.

    Input:
        None

    Output:
        html          str             Rendered HTML template for the examples page.
    """
    examples_list = [                                                                                                                   # Define static case studies catalog
        {
            'name':         'Balkhash',
            'title':        _('Lake Balkhash'),
            'description':  _('One of the largest lakes in Asia, located in southeastern Kazakhstan. Uniquely, its western part is fresh water while the eastern part is saline.'),
            'image':        'Balkhash.png',
            'cloud_image':  'Balkhash_cloud.png',
            'contours_csv': 'Balkhash_contours.csv',
            'cloud_csv':    'Balkhash_cloud.csv',
        },
        {
            'name':         'Caspio',
            'title':        _('Caspian Sea'),
            'description':  _("The world's largest inland body of water, often described as the world's largest lake or a full-fledged sea. It lies between Europe and Asia."),
            'image':        'Caspio.png',
            'cloud_image':  'Caspio_cloud.png',
            'contours_csv': 'Caspio_contours.csv',
            'cloud_csv':    'Caspio_cloud.csv',
        },
        {
            'name':         'Catemaco',
            'title':        _('Lake Catemaco'),
            'description':  _('A freshwater lake located in south-central Veracruz, Mexico, formed by natural damming of volcanic origin.'),
            'image':        'Catemaco.png',
            'cloud_image':  'Catemaco_cloud.png',
            'contours_csv': 'Catemaco_contours.csv',
            'cloud_csv':    'Catemaco_cloud.csv',
        },
        {
            'name':         'Huron',
            'title':        _('Lake Huron'),
            'description':  _('One of the five Great Lakes of North America, connecting to Lake Michigan by the Straits of Mackinac.'),
            'image':        'Huron.png',
            'cloud_image':  'Huron_cloud.png',
            'contours_csv': 'Huron_contours.csv',
            'cloud_csv':    'Huron_cloud.csv',
        },
        {
            'name':         'Malawi',
            'title':        _('Lake Malawi'),
            'description':  _('An African Great Lake and the southernmost lake in the East African Rift system, located between Malawi, Mozambique and Tanzania.'),
            'image':        'Malawi.png',
            'cloud_image':  'Malawi_cloud.png',
            'contours_csv': 'Malawi_contours.csv',
            'cloud_csv':    'Malawi_cloud.csv',
        },
        {
            'name':         'Patzcuaro',
            'title':        _('Lake Pátzcuaro'),
            'description':  _('A lake in Michoacán, Mexico, famous for its cultural significance, islands, and traditional fishing.'),
            'image':        'Patzcuaro.png',
            'cloud_image':  'Patzcuaro_cloud.png',
            'contours_csv': 'Patzcuaro_contours.csv',
            'cloud_csv':    'Patzcuaro_cloud.csv',
        },
        {
            'name':         'Poopo',
            'title':        _('Lake Poopó'),
            'description':  _('A large saline lake in a shallow depression in the Altiplano Mountains in Bolivia, known for its fluctuating water levels.'),
            'image':        'Poopo.png',
            'cloud_image':  'Poopo_cloud.png',
            'contours_csv': 'Poopo_contours.csv',
            'cloud_csv':    'Poopo_cloud.csv',
        },
        {
            'name':         'Santa_Maria_del_Oro',
            'title':        _('Santa María del Oro'),
            'description':  _('A crater lake located in the crater of a volcano in the state of Nayarit, Mexico.'),
            'image':        'Santa_Maria_del_Oro.png',
            'cloud_image':  'Santa_Maria_del_Oro_cloud.png',
            'contours_csv': 'Santa_Maria_del_Oro_contours.csv',
            'cloud_csv':    'Santa_Maria_del_Oro_cloud.csv',
        },
        {
            'name':         'Titicaca',
            'title':        _('Lake Titicaca'),
            'description':  _('A large, deep, freshwater lake in the Andes on the border of Bolivia and Peru, often called the highest navigable lake in the world.'),
            'image':        'Titicaca.png',
            'cloud_image':  'Titicaca_cloud.png',
            'contours_csv': 'Titicaca_contours.csv',
            'cloud_csv':    'Titicaca_cloud.csv',
        },
        {
            'name':         'Yuriria',
            'title':        _('Lake Yuriria'),
            'description':  _('A man-made lake in Guanajuato, Mexico, constructed in the 16th century, representing the first hydraulic work of the colonial period in America.'),
            'image':        'Yuriria.png',
            'cloud_image':  'Yuriria_cloud.png',
            'contours_csv': 'Yuriria_contours.csv',
            'cloud_csv':    'Yuriria_cloud.csv',
        },
        {
            'name':         'Zirahuen',
            'title':        _('Lake Zirahuén'),
            'description':  _('A deep, endorheic basin lake in Michoacán, Mexico, known for its clear blue waters.'),
            'image':        'Zirahuen.png',
            'cloud_image':  'Zirahuen_cloud.png',
            'contours_csv': 'Zirahuen_contours.csv',
            'cloud_csv':    'Zirahuen_cloud.csv',
        },
        {
            'name':         'Ladoga',
            'title':        _('Lake Ladoga'),
            'description':  _('A freshwater lake located in the Republic of Karelia and Leningrad Oblast in northwestern Russia.'),
            'image':        'Ladoga.png',
            'cloud_image':  'Ladoga_cloud.png',
            'contours_csv': 'Ladoga_contours.csv',
            'cloud_csv':    'Ladoga_cloud.csv',
        },
    ]

    examples_list.sort(key=lambda x: x['name'])                                                                                         # Sort alphabetically for neutral ordering

    return render_template('pages/examples.html', examples=examples_list)                                                               # Render and return examples template


@main_bp.route('/about')                                                                                                                # Bind about page endpoint
def about():
    """
    about
    Render the about page with project overview, team, and citation metadata.

    Input:
        None

    Output:
        html          str             Rendered HTML template for the about page.
    """
    return render_template('pages/about.html')                                                                                          # Render and return about template


@main_bp.route('/privacy_notice')                                                                                                       # Bind privacy notice endpoint
def privacy_notice():
    """
    privacy_notice
    Render the privacy notice page compliant with LFPDPPP and GDPR standards.

    Input:
        None

    Output:
        html          str             Rendered HTML template for the privacy notice page.
    """
    return render_template('pages/privacy_notice.html')                                                                                 # Render and return privacy template


def _resolve_site_url() -> str:
    """
    _resolve_site_url
    Return the resolved public base URL for the active request without a trailing slash.

    Input:
        None

    Output:
        base_url      str             Normalized canonical root URL.
    """
    return resolve_public_base_url(request, current_app.config.get('SITE_URL', ''))                                                     # Resolve dynamic or explicit base URL


@main_bp.route('/robots.txt')                                                                                                           # Bind crawler policy endpoint
def robots_txt():
    """
    robots_txt
    Serve crawler directives and sitemap location for search engines.

    Input:
        None

    Output:
        response      Response        Plain-text robots.txt directives.
    """
    base_url = _resolve_site_url()                                                                                                      # Resolve canonical base URL
    lines    = [                                                                                                                        # Build crawler rules
        'User-agent: *',
        'Allow: /',
        'Disallow: /uploads/',
        'Disallow: /output/',
        'Disallow: /download_',
        'Disallow: /health',
        '',
        f'Sitemap: {base_url}/sitemap.xml',
        '',
    ]
    return Response('\n'.join(lines), mimetype='text/plain; charset=utf-8')                                                             # Return plain text response


@main_bp.route('/sitemap.xml')                                                                                                          # Bind XML sitemap endpoint
def sitemap_xml():
    """
    sitemap_xml
    Serve an XML sitemap covering every public HTML page of the application.

    Input:
        None

    Output:
        response      Response        UTF-8 XML sitemap document.
    """
    base_url = _resolve_site_url()                                                                                                      # Resolve canonical base URL
    entries  = [                                                                                                                        # Public crawlable routes
        ('/',                'weekly',  '1.0'),
        ('/contour_creator', 'monthly', '0.9'),
        ('/cloud_generator', 'monthly', '0.9'),
        ('/viewer',          'monthly', '0.8'),
        ('/neighbors',       'monthly', '0.8'),
        ('/examples',        'monthly', '0.8'),
        ('/about',           'monthly', '0.7'),
        ('/privacy_notice',  'yearly',  '0.4'),
    ]
    url_blocks = []                                                                                                                     # Collect <url> elements
    for path, changefreq, priority in entries:
        loc = xml_escape(f'{base_url}/' if path == '/' else f'{base_url}{path}')                                                        # Build canonical URL safely
        url_blocks.append(
            f'  <url>\n'
            f'    <loc>{loc}</loc>\n'
            f'    <changefreq>{changefreq}</changefreq>\n'
            f'    <priority>{priority}</priority>\n'
            f'  </url>'
        )

    xml_doc = (                                                                                                                         # Assemble valid sitemap XML
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + '\n'.join(url_blocks)
        + '\n</urlset>\n'
    )
    return Response(xml_doc, mimetype='application/xml; charset=utf-8')                                                                 # Return XML sitemap response
