"""Preparar una copia nueva e independiente usando el Python del entorno de la demo."""
import os
import secrets
import shutil
import sqlite3
import subprocess
import sys
from pathlib import Path

origen = Path(__file__).resolve().parent
destino = Path(sys.argv[1]).resolve()
destino.mkdir(parents=True, exist_ok=False)
app = destino / "app"
datos = destino / "datos"
datos.mkdir()

def copiar(nombre):
    archivo = app / nombre
    archivo.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(origen / nombre, archivo)

for nombre in ["manage.py", "community_match/templates/index.html", "community_match/seed.json",
               "datos-locales/chile-hub/indicadores.json", "servir_demo.py"]:
    copiar(nombre)
for nombre in ["__init__", "wsgi", "settings", "settings_demo", "demo_publica", "models", "comunas", "services", "storage", "views", "urls"]:
    copiar(f"community_match/{nombre}.py")
for nombre in ["__init__.py", "comparacion.py", "selector_local.py", "clima.py", "chile_hub.py",
               "vectores.py", "harness.py", "diccionario_indicadores.json"]:
    copiar("community_match/ia/" + nombre)
for nombre in ["planes.npz", "indicadores_por_fuente.npz"]:
    copiar("datos-locales/entrenamiento/selector_local/" + nombre)
shutil.copytree(origen / "community_match/migrations", app / "community_match/migrations",
                ignore=shutil.ignore_patterns("__pycache__"))
shutil.copytree(origen / "community_match/static", app / "community_match/static")
base = datos / "db.sqlite3"
clave = secrets.token_urlsafe(64)
(datos / "django.key").write_text(clave, encoding="ascii")
env = dict(os.environ, CM_SQLITE_PATH=str(base), DJANGO_SECRET_KEY=clave,
           DJANGO_SETTINGS_MODULE="community_match.settings")
for variable in ["CM_DATABASE_URL", "DATABASE_URL", "VERCEL"]:
    env.pop(variable, None)
subprocess.run([sys.executable, "manage.py", "migrate", "--skip-checks"], cwd=app, env=env, check=True)
if (origen / "db.sqlite3").is_file():
    with sqlite3.connect(base, uri=True) as db:
        db.execute("ATTACH DATABASE ? AS original", ((origen / "db.sqlite3").as_uri() + "?mode=ro",))
        db.execute("PRAGMA foreign_keys=ON")
        for tabla in ["region", "comuna", "fuente", "dato_comunal"]:
            db.execute(f"INSERT INTO main.{tabla} SELECT * FROM original.{tabla}")
        assert db.execute("SELECT data FROM app_state").fetchall() == [("{}",)]
else:
    subprocess.run([sys.executable, "manage.py", "loaddata", str(origen / "portable/comunas.json.gz"),
                    "--skip-checks"], cwd=app, env=env, check=True)
env["DJANGO_SETTINGS_MODULE"] = "community_match.settings_demo"
subprocess.run([sys.executable, "manage.py", "collectstatic", "--noinput"], cwd=app, env=env, check=True)
subprocess.run([sys.executable, "manage.py", "check", "--deploy"], cwd=app, env=env, check=True)

