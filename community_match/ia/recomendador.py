"""Smart Match con IA: a partir de la descripción de una empresa, devuelve los nombres
de las fuentes del catálogo de datos de Chile que más le sirven.

La IA se configura con variables de entorno (ver harness.py):
    MODELO=openai:inkling-2-mini           (o anthropic:..., google_genai:..., ollama:...)
    LLM_BASE_URL=https://.../v1            (solo para endpoints compatibles con OpenAI)
    LLM_API_KEY=...                        (o la clave propia de cada proveedor)

Cada lista de fuentes recomendadas (los vectores a investigar) se guarda además en un
.txt, un nombre por línea, en datos-locales/vectores/ (o en CM_IA_LISTAS_DIR).
"""

import os
import re
import unicodedata
from datetime import datetime
from functools import lru_cache
from pathlib import Path

from . import clima, harness, vectores

CATALOGO = Path(__file__).with_name("catalogo_chile.md")
CANTIDAD = 15
CARPETA_LISTAS = Path(os.getenv("CM_IA_LISTAS_DIR") or Path(__file__).resolve().parents[2] / "datos-locales" / "vectores")


@lru_cache(maxsize=1)
def catalogo():
    return harness.cargar_catalogo(CATALOGO)


def recomendar_vectores(descripcion: str, cantidad: int = CANTIDAD, *, traza=None):
    if cantidad < 1:
        raise ValueError("La cantidad debe ser positiva.")
    modelo = os.getenv("MODELO", harness.MODELO_POR_DEFECTO)
    df = catalogo()
    opciones = {"callbacks": [traza]} if traza is not None else {}
    analista = harness.crear_modelo(modelo, "analisis", **opciones)
    perfil = harness.paso_perfil(descripcion, analista)
    evaluaciones = harness.paso_catalogo(df, perfil, harness.ListaKPIs(kpis=[]),
                                         harness.crear_modelo(modelo, "catalogo", **opciones), avisar=lambda *_: None)
    bono = int(os.getenv("CM_IA_BONO_CARGADA", "5"))
    candidatas = vectores.preseleccionar(df, evaluaciones, vectores.leer_diccionario(), bono,
                                         limite=max(30, cantidad))
    cadena = harness.cadena_estructurada(vectores.PROMPT, analista, vectores.RecomendacionVectores, "vectores")
    if traza is not None:
        cadena = cadena.with_config(tags=["seleccion_vectores"])
    seleccion = vectores.seleccionar(perfil, candidatas, cadena, cantidad, traza=traza)
    detalles = [dict(f.model_dump(), nombre=candidatas[f.numero]["nombre"]) for f in seleccion.fuentes]
    return {"fuentes": [f["nombre"] for f in detalles], "recomendaciones": detalles,
            "perfil_resumen": seleccion.perfil_resumen, "como_comparar": seleccion.como_comparar}


def recomendar_fuentes(descripcion: str, cantidad: int = CANTIDAD) -> list[str]:
    return recomendar_vectores(descripcion, cantidad)["fuentes"]


def guardar_lista(nombres: list[str | dict], descripcion: str, carpeta: Path | None = None) -> Path:
    """Guarda la selección y sus motivos en un .txt. El archivo se llama con la fecha y
    las primeras palabras de la descripción, p. ej. vectores_20261206-153012_pequenos-pasos-es-un.txt"""
    carpeta = Path(carpeta or CARPETA_LISTAS)
    carpeta.mkdir(parents=True, exist_ok=True)
    texto = unicodedata.normalize("NFKD", descripcion).encode("ascii", "ignore").decode().lower()
    slug = "-".join(re.findall(r"[a-z0-9]+", texto)[:5])[:40] or "empresa"
    base = f"vectores_{datetime.now():%Y%m%d-%H%M%S}_{slug}"
    lineas = []
    for item in nombres:
        if isinstance(item, str):
            lineas.append(item)
            continue
        lineas.append(f"{item['puesto']}. N° {item['numero']} {item['nombre']} ({item['estado']})")
        lineas.append(f"Peso relativo: {item['peso']}/100")
        lineas.append(item["por_que"])
        for indicador in item["indicadores"]:
            if indicador.get("meses"):
                lineas.append("  Temporada: " + clima.nombres_meses(indicador["meses"]))
            lineas.append(f"  {indicador['clave']} ({indicador['sentido']}): {indicador['por_que']}")
        lineas.extend(f"  Investigar: {v}" for v in item["datos_a_buscar"])
    n = 1
    while True:
        sufijo = "" if n == 1 else f"_{n}"
        ruta = carpeta / f"{base}{sufijo}.txt"
        try:
            archivo = ruta.open("x", encoding="utf-8")
        except FileExistsError:
            n += 1
            continue
        with archivo:
            archivo.write("\n".join(lineas) + "\n")
        return ruta
