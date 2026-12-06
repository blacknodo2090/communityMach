import json
from collections import Counter
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError

from ...ia.pruebas_vectores import VECTORES_MD, generar, leer_vectores, validar

SALIDA = Path(__file__).resolve().parents[3] / "datos-locales" / "entrenamiento" / "pruebas_15_vectores.jsonl"
MUESTRA = Path(__file__).resolve().parents[2] / "ia" / "evaluacion" / "pruebas_15_vectores_muestra.jsonl"


class Command(BaseCommand):
    help = ("Genera pruebas de Smart Match: descripción de un proyecto -> 15 vectores de referencia "
            "(fuente, indicador, dirección y peso). Las referencias son sintéticas, por reglas.")

    def add_arguments(self, parser):
        parser.add_argument("--cantidad", type=int, default=5000)
        parser.add_argument("--semilla", type=int, default=2026)
        parser.add_argument("--vectores", type=Path, default=VECTORES_MD, help="Archivo VECTORES_BASE_DE_DATOS.md")
        parser.add_argument("--salida", type=Path, default=SALIDA)

    def handle(self, *args, **op):
        if op["cantidad"] < 1:
            raise CommandError("La cantidad debe ser positiva.")
        fuentes = leer_vectores(op["vectores"])
        casos = generar(op["cantidad"], op["semilla"], op["vectores"])
        for caso in casos:
            validar(caso, fuentes)
        descripciones = {c["inputs"]["descripcion_proyecto"] for c in casos}
        if len(descripciones) != len(casos):
            raise CommandError("Hay descripciones repetidas.")
        op["salida"].parent.mkdir(parents=True, exist_ok=True)
        with op["salida"].open("w", encoding="utf-8") as archivo:
            for caso in casos:
                archivo.write(json.dumps(caso, ensure_ascii=False) + "\n")
        MUESTRA.parent.mkdir(parents=True, exist_ok=True)
        MUESTRA.write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in casos[:25]), encoding="utf-8")

        splits = Counter(c["metadata"]["split"] for c in casos)
        familias = {s: {c["metadata"]["familia"] for c in casos if c["metadata"]["split"] == s} for s in splits}
        cruzadas = (familias.get("entrenamiento", set()) & (familias.get("validacion", set()) | familias.get("test", set())))
        uso = Counter(v["numero"] for c in casos for v in c["outputs"]["vectores"])
        selecciones = {tuple(sorted(v["numero"] for v in c["outputs"]["vectores"])) for c in casos}
        self.stdout.write(self.style.SUCCESS(f"{len(casos)} pruebas válidas -> {op['salida']}"))
        self.stdout.write(f"Particiones: {dict(splits)} | familias que cruzan particiones: {len(cruzadas)}")
        self.stdout.write(f"Sectores: {dict(Counter(c['metadata']['sector'] for c in casos).most_common())}")
        self.stdout.write(f"Tipos de proyecto: {len({c['metadata']['tipo_proyecto'] for c in casos})} | "
                          f"combinaciones distintas de 15 fuentes: {len(selecciones)}")
        self.stdout.write(f"Fuentes usadas ({len(uso)} de {len(fuentes)}), veces elegida: {dict(uso.most_common())}")
        self.stdout.write(f"Muestra de 25 pruebas para revisar: {MUESTRA}")
