from django.core.management.base import BaseCommand, CommandError
from django.db import connection

from ...comunas import cambiar_adhesion


class Command(BaseCommand):
    help = "Marca una comuna como adherida a Community Match, o la retira con --retirar."

    def add_arguments(self, parser):
        parser.add_argument("comuna", help="Nombre de la comuna; no importan mayúsculas ni tildes")
        parser.add_argument("--region", help="Región, solo si hay varias comunas con el mismo nombre")
        parser.add_argument("--retirar", action="store_true", help="Retira la comuna en vez de adherirla")

    def handle(self, *args, **options):
        if connection.vendor != "sqlite":
            raise CommandError("Por ahora los perfiles de comunas solo existen en la base local (SQLite).")
        try:
            comuna = cambiar_adhesion(options["comuna"], not options["retirar"], options["region"])
        except ValueError as error:
            raise CommandError(str(error)) from error
        estado = "adherida" if comuna.adherida else "retirada"
        self.stdout.write(self.style.SUCCESS(f"{comuna.nombre} ({comuna.region.nombre}) quedó {estado}."))
