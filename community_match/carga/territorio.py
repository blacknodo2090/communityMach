"""Encuentra la comuna de la base a partir del código CUT o del nombre que trae cada fuente."""

from ..models import Comuna
from .util import clave

# Variantes de nombre que usan algunas fuentes -> nombre de nuestra lista (ya como clave)
ALIAS = {
    "aisen": "aysen", "coihaique": "coyhaique", "llayllay": "llaillay", "marchigue": "marchihue",
    "trehuaco": "treguaco", "paiguano": "paihuano", "cabodehornosexnavarino": "cabodehornos",
    "cabodehornosexnavarino2": "cabodehornos", "navarino": "cabodehornos", "puertonatales": "natales",
    "calera": "lacalera", "altobiobio": "altobiobio", "sanvicentedetaguatagua": "sanvicente",
    "sanfranciscodemostazal": "mostazal", "puertosaavedra": "saavedra", "antarticachilena": "antartica",
    "tiltil": "tiltil", "cholchol": "cholchol", "isladepascuarapanui": "isladepascua", "rapanui": "isladepascua",
    "juanfernandezrobinsoncrusoe": "juanfernandez", "padrelascasas": "padrelascasas",
    "ohiggins": "ohiggins", "villaohiggins": "ohiggins", "lagoranco": "lagoranco",
    "sanjosedemaipo": "sanjosedemaipo", "quintadetilcoco": "quintadetilcoco",
    "titil": "tiltil", "quinteros": "quintero", "teodoroschimdt": "teodoroschmidt",  # erratas de las fuentes
    "sanfcomostazal": "mostazal", "quintatilcoco": "quintadetilcoco", "sanjosemaipo": "sanjosedemaipo",  # abreviaturas del SII
}


class IndiceComunas:
    def __init__(self):
        self.comunas = list(Comuna.objects.select_related("region"))
        self.por_codigo = {int(c.codigo_cut): c for c in self.comunas if c.codigo_cut}
        self.por_nombre = {clave(c.nombre): c for c in self.comunas}

    def buscar(self, codigo=None, nombre=None) -> Comuna | None:
        if codigo not in (None, ""):
            try:
                comuna = self.por_codigo.get(int(float(codigo)))
            except (TypeError, ValueError):
                comuna = None
            if comuna:
                return comuna
        if nombre not in (None, ""):
            k = clave(nombre)
            return self.por_nombre.get(ALIAS.get(k, k))
        return None


def completar_codigos_cut(pares) -> dict:
    """Guarda el código CUT de cada comuna a partir de pares (código, nombre) de una fuente oficial.

    No sobrescribe un código ya cargado. Devuelve cuántas quedaron con código y qué nombres
    de la fuente no se pudieron asignar.
    """
    indice = IndiceComunas()
    sin_asignar, cambios = [], []
    for codigo, nombre in pares:
        comuna = indice.buscar(nombre=nombre)
        if comuna is None:
            sin_asignar.append(f"{nombre} ({codigo})")
            continue
        if not comuna.codigo_cut:
            comuna.codigo_cut = f"{int(codigo):05d}"
            cambios.append(comuna)
    Comuna.objects.bulk_update(cambios, ["codigo_cut"])
    faltan = list(Comuna.objects.filter(codigo_cut="").values_list("nombre", flat=True))
    return {"con_codigo": Comuna.objects.exclude(codigo_cut="").count(), "nuevos": len(cambios),
            "sin_asignar": sin_asignar, "comunas_sin_codigo": faltan}
