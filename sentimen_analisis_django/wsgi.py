"""
WSGI config for sentimen_analisis_django project.
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'sentimen_analisis_django.settings')

application = get_wsgi_application()