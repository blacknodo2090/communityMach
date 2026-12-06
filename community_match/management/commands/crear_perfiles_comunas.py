from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.db import connection

from ...comunas import CATALOGO, LISTA_COMUNAS, crear_perfiles


class Command(BaseCommand):
    help = ("Crea los perfiles vacíos de las comunas de Chile y la lista de fuentes del catálogo. "
            "Se puede correr varias veces: solo agrega lo que falta.")

    def add_arguments(self, parser):
        parser.add_argument("--comunas", type=Path, default=LISTA_COMUNAS,
                            help="Lista de comunas en markdown (por defecto, la incluida en el proyecto)")
        parser.add_argument("--catalogo", type=Path, default=CATALOGO,
                            help="Catálogo de fuentes en markdown (por defecto, el incluido en el proyecto)")

    def handle(self, *args, **options):
        if connection.vendor != "sqlite":
            raise CommandError("Por ahora los perfiles de comunas solo existen en la base local (SQLite).")
        try:
            resumen = crear_perfiles(options["comunas"], options["catalogo"])
        except (OSError, ValueError) as error:
            raise CommandError(str(error)) from error
        nuevas = resumen["nuevas"]
        self.stdout.write(self.style.SUCCESS(
            f"{resumen['regiones']} regiones, {resumen['comunas']} comunas y {resumen['fuentes']} fuentes "
            f"(nuevas: {nuevas['regiones']} regiones, {nuevas['comunas']} comunas, {nuevas['fuentes']} fuentes)."
        ))
