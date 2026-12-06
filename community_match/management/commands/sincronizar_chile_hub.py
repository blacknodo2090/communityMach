from django.core.management.base import BaseCommand, CommandError

from community_match.ia import chile_hub


class Command(BaseCommand):
    help = "Instala o reconstruye la instantánea verificada de chile-hub para Smart Match."

    def handle(self, *args, **options):
        try:
            series = chile_hub.actualizar()
        except (OSError, ValueError, KeyError) as exc:
            raise CommandError(f"No se pudo actualizar chile-hub: {exc}") from exc
        self.stdout.write(f"{len(series)} indicadores, {sum(len(s['valores']) for s in series.values())} "
                          f"observaciones. Revisión {chile_hub.REVISION}.")

