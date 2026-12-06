"""Configuración de la demo temporal detrás del túnel HTTPS."""
from .settings import *

DEBUG = False
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY")
if not SECRET_KEY or not os.environ.get("CM_SQLITE_PATH"):
    raise ImproperlyConfigured("La demo requiere clave propia y una base SQLite aislada.")
ALLOWED_HOSTS = ["127.0.0.1", *filter(None, os.environ.get("DJANGO_ALLOWED_HOSTS", "").split(","))]
CSRF_TRUSTED_ORIGINS = ["https://" + h for h in ALLOWED_HOSTS if h != "127.0.0.1"]
DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3",
                         "NAME": os.environ["CM_SQLITE_PATH"],
                         "OPTIONS": {"transaction_mode": "IMMEDIATE", "timeout": 10}}}
ROOT_URLCONF = "community_match.demo_publica"
CSRF_COOKIE_SECURE = SESSION_COOKIE_SECURE = True
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
DATA_UPLOAD_MAX_MEMORY_SIZE = 32768
CSRF_FAILURE_VIEW = "django.views.csrf.csrf_failure"

SMART_MATCH_LOCAL = False
