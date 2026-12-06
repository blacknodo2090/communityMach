"""Reconstruye claves y coberturas desde SQLite y conserva la edición del diccionario."""
import json
import tempfile
from collections import defaultdict
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.db import connection

from ...models import DatoComunal


DESTINO = Path(__file__).resolve().parents[2] / "ia" / "diccionario_indicadores.json"
EDITORIALES = ("descripcion", "unidad", "anio", "mejor_si", "revision")


def construir(filas, anteriores):
    fichas = {}
    niveles = defaultdict(set)
    for numero, nivel, datos in filas:
        for clave, valor in datos.items():
            if clave.startswith("_"):
                continue
            par = numero, clave
            if par not in fichas:
                ficha = dict(fuente=numero, clave=clave, descripcion=clave.replace("_", " "),
                             unidad=None, anio=None, mejor_si="depende", revision="pendiente",
                             cobertura=0)
                for campo in EDITORIALES:
                    if campo in anteriores.get(par, {}):
                        ficha[campo] = anteriores[par][campo]
                fichas[par] = ficha
            if valor is not None and valor != "":
                fichas[par]["cobertura"] += 1
            if nivel:
                niveles[par].add(nivel)
    return [dict(fichas[par], nivel=", ".join(sorted(niveles[par]))) for par in sorted(fichas)]


class Command(BaseCommand):
    help = "Actualiza el vocabulario y cuenta comunas con valor, incluidos cero y falso."

    def add_arguments(self, parser):
        parser.add_argument("--salida", type=Path, default=DESTINO)

    def handle(self, *args, **options):
        if connection.vendor != "sqlite":
            raise CommandError("El diccionario requiere la base comunal SQLite.")
        ruta = options["salida"]
        base = ruta if ruta.exists() else DESTINO
        previas = json.loads(base.read_text(encoding="utf-8")) if base.exists() else []
        anteriores = {(f["fuente"], f["clave"]): f for f in previas}
        filas = DatoComunal.objects.filter(estado=DatoComunal.Estado.CARGADO).values_list(
            "fuente__numero", "nivel", "datos"
        )
        fichas = construir(filas.iterator(), anteriores)
        if not fichas:
            raise CommandError("La base no contiene indicadores cargados.")
        ruta.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=ruta.parent, delete=False) as archivo:
            temporal = Path(archivo.name)
        try:
            temporal.write_bytes((json.dumps(fichas, ensure_ascii=False, indent=2) + "\n").encode())
            temporal.replace(ruta)
        finally:
            temporal.unlink(missing_ok=True)
        self.stdout.write(f"{len(fichas)} indicadores de {len({f['fuente'] for f in fichas})} fuentes.")

