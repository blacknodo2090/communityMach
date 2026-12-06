"""Uso en la copia de despliegue: python servir_demo.py PUERTO [HOST_HTTPS]."""
import os
import sys
from pathlib import Path
from waitress import serve

datos = Path(__file__).resolve().parent.parent / "datos"
for variable in ["DATABASE_URL", "CM_DATABASE_URL", "VERCEL"]:
    os.environ.pop(variable, None)
os.environ.update(DJANGO_SETTINGS_MODULE="community_match.settings_demo",
                  DJANGO_SECRET_KEY=(datos / "django.key").read_text(encoding="ascii"),
                  CM_SQLITE_PATH=str(datos / "db.sqlite3"),
                  DJANGO_ALLOWED_HOSTS=sys.argv[2] if len(sys.argv) > 2 else "")
from community_match.wsgi import application

serve(application, host="127.0.0.1", port=int(sys.argv[1]), threads=4,
      trusted_proxy="127.0.0.1", trusted_proxy_headers={"x-forwarded-proto"},
      max_request_body_size=32768)
