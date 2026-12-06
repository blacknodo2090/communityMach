"""Perfiles de las comunas de Chile.

Cada comuna tiene un perfil vacío (nombre, región, código CUT por completar y si está
adherida). Los datos de las 387 fuentes del catálogo irán en DatoComunal, que empieza
vacía: un registro se crea recién cuando se carga lo que una fuente dice de una comuna.

Uso:
    python manage.py crear_perfiles_comunas
    python manage.py adhesion_comuna "Ñuñoa" [--retirar]
"""

import re
import unicodedata
from pathlib import Path

from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from .models import Comuna, Fuente, Region

LISTA_COMUNAS = Path(__file__).with_name("datos") / "comunas_de_chile.md"
CATALOGO = Path(__file__).with_name("ia") / "catalogo_chile.md"

TITULO_REGION = re.compile(r"^##\s+(.+?)\s*\((\d+)\s+comunas?\)\s*$")
ITEM = re.compile(r"^\s*[-*]\s+(.+?)\s*$")


def plegar(texto: str) -> str:
    """Minúsculas y sin tildes, para ordenar y comparar nombres («Ñuñoa» -> «nunoa»)."""
    return unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().lower().strip()


def leer_lista_comunas(texto: str) -> list[tuple[str, list[str]]]:
    """Lee la lista oficial en markdown: «## Región … (N comunas)» seguido de «- Comuna».

    Devuelve [(región, [comunas]), …] en el orden del archivo (norte a sur). Falla si una
    región no tiene tantas comunas como dice su título o si una comuna se repite.
    """
    regiones: list[tuple[str, int, list[str]]] = []
    for numero, linea in enumerate(texto.splitlines(), 1):
        titulo = TITULO_REGION.match(linea)
        if titulo:
            regiones.append((titulo.group(1), int(titulo.group(2)), []))
            continue
        item = ITEM.match(linea)
        if item and regiones:
            regiones[-1][2].append(item.group(1))
    if not regiones:
        raise ValueError("La lista no tiene regiones con el formato «## Región … (N comunas)».")
    for nombre, esperadas, comunas in regiones:
        if len(comunas) != esperadas:
            raise ValueError(f"{nombre}: el título dice {esperadas} comunas, pero la lista trae {len(comunas)}.")
        repetidas = {c for c in comunas if comunas.count(c) > 1}
        if repetidas:
            raise ValueError(f"{nombre}: comunas repetidas: {', '.join(sorted(repetidas))}.")
    return [(nombre, comunas) for nombre, _, comunas in regiones]


def leer_fuentes(ruta_catalogo: Path) -> list[dict]:
    """Lista de fuentes del catálogo (N°, nombre, área, organismo, tipo de acceso), sin datos."""
    from .ia.harness import cargar_catalogo, limpiar_markdown, valor_util  # pandas solo cuando se usa

    df = cargar_catalogo(ruta_catalogo)

    def columna(*claves):
        return next((c for c in df.columns if any(k in c.lower() for k in claves)), None)

    campos = {"nombre": columna("nombre"), "area": columna("área", "area"),
              "organismo": columna("organismo"), "tipo_acceso": columna("acceso")}
    if campos["nombre"] is None:
        raise ValueError("El catálogo no tiene una columna con el nombre de la fuente.")
    limites = {campo: Fuente._meta.get_field(campo).max_length for campo in campos}
    return [
        {"numero": int(numero), **{
            campo: (limpiar_markdown(fila[col]) if col and valor_util(fila[col]) else "")[:limites[campo]]
            for campo, col in campos.items()}}
        for numero, fila in df.iterrows()
    ]


@transaction.atomic
def crear_perfiles(ruta_comunas: Path = LISTA_COMUNAS, ruta_catalogo: Path = CATALOGO) -> dict:
    """Crea las regiones, los perfiles vacíos de las comunas y la lista de fuentes.

    Se puede correr varias veces: solo agrega lo que falta y nunca borra ni modifica lo que
    ya existe. No crea ningún DatoComunal.
    """
    regiones = leer_lista_comunas(Path(ruta_comunas).read_text(encoding="utf-8"))
    fuentes = leer_fuentes(Path(ruta_catalogo))
    ahora = timezone.now()
    nuevas = {"regiones": 0, "comunas": 0, "fuentes": 0}

    for orden, (nombre_region, comunas) in enumerate(regiones, 1):
        region, creada = Region.objects.get_or_create(nombre=nombre_region, defaults={"orden": orden})
        nuevas["regiones"] += int(creada)
        existentes = set(region.comunas.values_list("nombre", flat=True))
        faltan = [Comuna(nombre=nombre, region=region, adherida=True, fecha_adhesion=ahora)
                  for nombre in comunas if nombre not in existentes]
        Comuna.objects.bulk_create(faltan)
        nuevas["comunas"] += len(faltan)

    existentes = set(Fuente.objects.values_list("numero", flat=True))
    faltan = [Fuente(**fuente) for fuente in fuentes if fuente["numero"] not in existentes]
    Fuente.objects.bulk_create(faltan)
    nuevas["fuentes"] = len(faltan)

    return {"regiones": Region.objects.count(), "comunas": Comuna.objects.count(),
            "fuentes": Fuente.objects.count(), "nuevas": nuevas}


def buscar_comuna(nombre: str, region: str | None = None) -> Comuna:
    """Encuentra una comuna por nombre sin importar mayúsculas ni tildes («nunoa» = «Ñuñoa»)."""
    candidatas = [c for c in Comuna.objects.select_related("region") if plegar(c.nombre) == plegar(nombre)]
    if region:
        candidatas = [c for c in candidatas if plegar(region) in plegar(c.region.nombre)]
    if not candidatas:
        raise ValueError(f"No existe la comuna «{nombre}». Revisa el nombre o crea los perfiles primero.")
    if len(candidatas) > 1:
        raise ValueError(f"Hay varias comunas llamadas «{nombre}»; indica la región.")
    return candidatas[0]


def cambiar_adhesion(nombre: str, adherida: bool, region: str | None = None) -> Comuna:
    comuna = buscar_comuna(nombre, region)
    comuna.adherida = adherida
    comuna.fecha_adhesion = timezone.now() if adherida else None
    comuna.save(update_fields=["adherida", "fecha_adhesion"])
    return comuna


def fuera_de_santiago(comunas):
    return comunas.exclude(Q(codigo_cut__startswith="13") | Q(region__nombre__icontains="metropolitana"))


def comunas_adheridas(*, excluir_santiago=False) -> dict:
    """Comunas adheridas agrupadas por región, de norte a sur y en orden alfabético."""
    regiones: dict[str, list[str]] = {}
    comunas = Comuna.objects.filter(adherida=True)
    if excluir_santiago:
        comunas = fuera_de_santiago(comunas)
    for comuna in comunas.select_related("region").order_by("region__orden"):
        regiones.setdefault(comuna.region.nombre, []).append(comuna.nombre)
    lista = [{"nombre": nombre, "comunas": sorted(comunas, key=plegar)} for nombre, comunas in regiones.items()]
    return {"total": sum(len(r["comunas"]) for r in lista), "regiones": lista}
