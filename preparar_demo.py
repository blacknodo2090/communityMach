"""Prepara una instancia portátil de Community Match en un directorio nuevo."""
import argparse
from contextlib import closing
import os
import secrets
import shutil
import sqlite3
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory


ORIGEN = Path(__file__).resolve().parent
TABLAS = ("region", "comuna", "fuente", "dato_comunal")


def copiar_aplicacion(app):
    archivos = ["manage.py", "servir_demo.py", "community_match/templates/index.html", "community_match/templates/bitcommunty.html",
                "community_match/ia/evaluacion/prioridades_2000.npz", "community_match/templates/meteorologia.html", "community_match/datos/puntos_meteo.json",
                "community_match/seed.json", "datos-locales/chile-hub/indicadores.json",
                "community_match/datos/comunas_de_chile.md", "community_match/ia/evaluacion/clima_v2.jsonl",
                "datos-locales/entrenamiento/community_match_5000_completo.jsonl",
                "datos-locales/entrenamiento/pruebas_15_vectores.jsonl"]
    modelo_individual = "community_match/ia/evaluacion/prioridades_codex_individuales.npz"
    if (ORIGEN / modelo_individual).is_file():
        archivos.append(modelo_individual)
    for nombre in ("__init__", "wsgi", "settings", "settings_demo", "demo_publica", "models",
                   "comunas", "meteo", "services", "storage", "views", "urls"):
        archivos.append(f"community_match/{nombre}.py")
    for nombre in ("__init__.py", "comparacion.py", "meteo_match.py", "priorizador_proyectos.py", "selector_local.py", "clima.py", "chile_hub.py",
                   "vectores.py", "harness.py", "diccionario_indicadores.json", "indicadores_v2.py",
                   "recomendador.py", "catalogo_chile.md"):
        archivos.append("community_match/ia/" + nombre)
    for nombre in ("planes.npz", "indicadores_por_fuente.npz"):
        archivos.append("datos-locales/entrenamiento/selector_local/" + nombre)
    for relativo in archivos:
        destino = app / relativo
        destino.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ORIGEN / relativo, destino)
    for carpeta in ("migrations", "static"):
        relativo = Path("community_match") / carpeta
        shutil.copytree(ORIGEN / relativo, app / relativo, ignore=shutil.ignore_patterns("__pycache__"))


def importar_tablas(base, original):
    with closing(sqlite3.connect(base, uri=True)) as db, db:
        db.execute("ATTACH DATABASE ? AS original", (original.as_uri() + "?mode=ro",))
        db.execute("PRAGMA foreign_keys=ON")
        for tabla in TABLAS:
            db.execute(f"INSERT INTO main.{tabla} SELECT * FROM original.{tabla}")


def preparar(destino):
    if destino.exists():
        raise FileExistsError(f"El destino ya existe: {destino}")
    destino.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".instancia-preparando-", dir=destino.parent) as temporal:
        instancia = Path(temporal) / "instancia"
        app = instancia / "app"
        datos = instancia / "datos"
        datos.mkdir(parents=True)
        copiar_aplicacion(app)
        base = datos / "db.sqlite3"
        clave = secrets.token_urlsafe(64)
        (datos / "django.key").write_text(clave, encoding="ascii")
        env = dict(os.environ, CM_SQLITE_PATH=str(base), DJANGO_SECRET_KEY=clave,
                   DJANGO_SETTINGS_MODULE="community_match.settings")
        for variable in ("CM_DATABASE_URL", "DATABASE_URL", "VERCEL"):
            env.pop(variable, None)

        def administrar(*argumentos):
            subprocess.run([sys.executable, "manage.py", *argumentos], cwd=app, env=env, check=True)

        administrar("migrate", "--skip-checks")
        original = ORIGEN / "db.sqlite3"
        if original.is_file():
            importar_tablas(base, original)
        else:
            administrar("loaddata", str(ORIGEN / "portable/comunas.json.gz"), "--skip-checks")
        env["DJANGO_SETTINGS_MODULE"] = "community_match.settings_demo"
        administrar("collectstatic", "--noinput")
        administrar("check", "--deploy")
        instancia.rename(destino)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destino", type=Path)
    preparar(parser.parse_args().destino.resolve())
