"""Ejecuta la evaluación sobre las etiquetas corregidas en la hoja de revisión."""
import json
import math
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter
from uuid import uuid4

from django.core.management.base import BaseCommand, CommandError
from dotenv import load_dotenv

from community_match.ia import metricas, recomendador, vectores


EVALUACION = Path(vectores.__file__).with_name("evaluacion")


class Command(BaseCommand):
    help = "Evalúa Smart Match contra las 15 filas aprobadas de cada caso y guarda la corrida."

    def add_arguments(self, parser):
        parser.add_argument("--conjunto", choices=["entrenamiento", "desarrollo", "prueba"], default="prueba")
        parser.add_argument("--datos", type=Path, default=EVALUACION, help="Carpeta con los casos y la hoja CSV.")
        parser.add_argument("--salida", type=Path, help="Carpeta de informes (por defecto, resultados/ junto al CSV).")
        parser.add_argument("--usd-entrada-millon", type=float, help="USD por millón de tokens de entrada.")
        parser.add_argument("--usd-salida-millon", type=float, help="USD por millón de tokens de salida.")

    def handle(self, *args, **opts):
        conjunto = opts["conjunto"]
        carpeta = opts["datos"]
        precios = (opts["usd_entrada_millon"], opts["usd_salida_millon"])
        if precios != (None, None) and any(p is None or not math.isfinite(p) or p < 0 for p in precios):
            raise CommandError("Indica ambas tarifas en USD, finitas y mayores o iguales a cero.")
        if os.getenv("LOCALAPPDATA"):
            load_dotenv(Path(os.environ["LOCALAPPDATA"]) / "CommunityMatch" / "ia.env", override=False)
        modelo = os.getenv("MODELO", recomendador.harness.MODELO_POR_DEFECTO)
        diccionario = vectores.leer_diccionario()
        try:
            total, casos = metricas.casos_aprobados(carpeta, conjunto, set(recomendador.catalogo().index), diccionario)
        except (OSError, KeyError, ValueError) as exc:
            raise CommandError(str(exc)) from exc
        inicio = datetime.now(timezone.utc)
        filas = []
        for caso, gold in casos:
            traza = metricas.Traza(diccionario)
            inicio_caso = perf_counter()
            fuentes = []
            error = None
            try:
                resultado = recomendador.recomendar_vectores(caso["descripcion"], traza=traza)
                fuentes = resultado["recomendaciones"]
            except Exception as exc:
                # Conserva el fallo en el denominador sin guardar mensajes privados del proveedor.
                error = type(exc).__name__
                self.stderr.write(f"{caso['id']}: {error}")
            segundos = perf_counter() - inicio_caso
            completo = traza.llamadas > 0 and traza.llamadas == traza.con_uso
            costo = None
            if completo and precios[0] is not None:
                costo = (traza.tokens_entrada * precios[0] + traza.tokens_salida * precios[1]) / 1_000_000
            filas.append({
                "id": caso["id"], "error": error, "segundos": segundos,
                "valida_al_primer_intento": traza.valida_al_primer_intento,
                "llamadas_modelo": traza.llamadas, "llamadas_seleccion": traza.llamadas_seleccion,
                "claves_inexistentes": traza.claves_inexistentes, "uso_completo": completo,
                "tokens_entrada_observados": traza.tokens_entrada, "tokens_salida_observados": traza.tokens_salida,
                "costo_estimado_usd": costo,
                "referencia": [{"numero": n, "indicadores": k} for n, k in gold.items()],
                "prediccion": [{"numero": f["numero"], "indicadores": [i["clave"] for i in f["indicadores"]]}
                               for f in fuentes], **metricas.puntuar(fuentes, gold),
            })
        fallos = sum(f["error"] is not None for f in filas)
        estado = "sin_casos_aprobados" if not filas else "con_errores" if fallos else "evaluado"
        informe = {
            "fecha_utc": inicio.isoformat(), "modelo": modelo, "conjunto": conjunto, "estado": estado,
            "total_conjunto": total, "aprobados": len(casos), "omitidos": total-len(casos), "errores": fallos,
            "usd_por_millon_entrada": precios[0], "usd_por_millon_salida": precios[1],
            "metricas": metricas.resumir(filas), "casos": filas,
        }
        salida = opts["salida"] or carpeta / "resultados"
        salida.mkdir(parents=True, exist_ok=True)
        nombre = re.sub(r"[^a-zA-Z0-9._-]+", "-", modelo)[:80]
        ruta = salida / f"{inicio:%Y%m%dT%H%M%SZ}_{nombre}_{conjunto}_{uuid4().hex[:8]}.json"
        ruta.write_text(json.dumps(informe, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        self.stdout.write(f"{len(casos)}/{total} casos aprobados. Informe: {ruta}")
        if filas:
            self.stdout.write(json.dumps(informe["metricas"], ensure_ascii=False, indent=2))
        if fallos:
            raise CommandError(f"Fallaron {fallos} consultas. El informe incluye esos casos.")

