import time

from django.core.management.base import BaseCommand, CommandError
from django.db import connection

from ...carga.fuentes import REGISTRO, cargar_modulos
from ...carga.fuentes.tablas import codigos_cut_ine
from ...carga.guardar import guardar_resultado
from ...carga.territorio import IndiceComunas
from ...models import Comuna, Fuente


class Command(BaseCommand):
    help = ("Descarga fuentes oficiales y guarda sus indicadores por comuna en dato_comunal. "
            "Sin argumentos carga todas las fuentes registradas; con N° carga solo esas.")

    def add_arguments(self, parser):
        parser.add_argument("numeros", nargs="*", type=int, help="N° de las fuentes en el catálogo")
        parser.add_argument("--listar", action="store_true", help="Solo muestra las fuentes registradas")
        parser.add_argument("--resumen", action="store_true", help="Solo muestra la cobertura de lo ya cargado")

    def handle(self, *args, **options):
        if connection.vendor != "sqlite":
            raise CommandError("Por ahora los datos comunales solo existen en la base local (SQLite).")
        cargar_modulos()
        if options["listar"]:
            for numero, (nombre, _) in sorted(REGISTRO.items()):
                self.stdout.write(f"N°{numero:<4} {nombre}")
            return
        if options["resumen"]:
            return self.resumen()
        if not Comuna.objects.exists() or not Fuente.objects.exists():
            raise CommandError("Primero corre: manage.py crear_perfiles_comunas")
        if Comuna.objects.filter(codigo_cut="").exists():
            cut = codigos_cut_ine()
            self.stdout.write(f"Códigos CUT: {cut['con_codigo']} comunas con código ({cut['nuevos']} nuevos). "
                              f"Sin código: {cut['comunas_sin_codigo'] or 'ninguna'}")
        numeros = options["numeros"] or sorted(REGISTRO)
        desconocidos = [n for n in numeros if n not in REGISTRO]
        if desconocidos:
            raise CommandError(f"No hay cargador para: {desconocidos}. Usa --listar.")

        indice, errores = IndiceComunas(), []
        for numero in numeros:
            nombre, cargar = REGISTRO[numero]
            inicio = time.time()
            try:
                resumen = guardar_resultado(numero, cargar(indice))
            except Exception as error:  # una fuente caída no detiene a las demás
                errores.append(numero)
                self.stdout.write(self.style.ERROR(f"N°{numero:<4} ERROR {type(error).__name__}: {str(error)[:300]}"))
                continue
            linea = f"N°{numero:<4} {resumen['cargadas']:>3}/{resumen['total']} comunas  ({time.time() - inicio:.0f} s)  {nombre[:60]}"
            self.stdout.write(self.style.SUCCESS(linea) if resumen["cargadas"] else self.style.WARNING(linea))
            if resumen["sin_asignar"]:
                self.stdout.write(f"      sin asignar ({len(resumen['sin_asignar'])}): {resumen['sin_asignar'][:8]}")
        if errores:
            raise CommandError(f"Fuentes con error: {errores}")

    def resumen(self):
        from django.db.models import Count, Q

        from ...models import DatoComunal

        cargado = Q(datos__estado=DatoComunal.Estado.CARGADO)
        fuentes = (Fuente.objects.annotate(cargadas=Count("datos", filter=cargado), registros=Count("datos"))
                   .filter(registros__gt=0).order_by("numero"))
        total_comunas = Comuna.objects.count()
        for f in fuentes:
            self.stdout.write(f"N°{f.numero:<4} {f.cargadas:>3}/{total_comunas}  {f.nombre[:70]}")
        por_comuna = Comuna.objects.annotate(n=Count("datos", filter=cargado)).order_by("n", "nombre")
        conteos = [c.n for c in por_comuna]
        self.stdout.write(f"\n{fuentes.count()} fuentes cargadas. Fuentes con datos por comuna: mínimo {min(conteos)}, "
                          f"promedio {sum(conteos) / len(conteos):.1f}, máximo {max(conteos)}.")
        self.stdout.write("Comunas con menos fuentes: " + ", ".join(f"{c.nombre} ({c.n})" for c in por_comuna[:6]))
