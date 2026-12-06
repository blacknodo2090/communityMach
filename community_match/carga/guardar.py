"""Guarda el resultado de una fuente: un DatoComunal por cada una de las comunas."""

from dataclasses import dataclass, field

from django.db import transaction
from django.utils import timezone

from ..models import Comuna, DatoComunal, Fuente


@dataclass
class Resultado:
    datos: dict = field(default_factory=dict)       # id de Comuna -> {indicador: valor}
    nivel: str = "comuna"                           # comuna, región o país
    meta: dict = field(default_factory=dict)        # año, archivo, url, notas
    sin_asignar: list = field(default_factory=list)  # nombres o códigos de la fuente que no calzaron
    motivo_faltante: str = "La fuente no trae datos de esta comuna."

    def agregar(self, comuna, valores: dict):
        if comuna is None:
            return False
        limpios = {k: limpiar(v) for k, v in valores.items()}
        self.datos[comuna.id] = {k: v for k, v in limpios.items() if v is not None}
        return True


def limpiar(valor):
    """Valores aptos para JSON: sin NaN ni tipos de numpy; los diccionarios se limpian por dentro."""
    if isinstance(valor, dict):
        return {str(k): limpiar(v) for k, v in valor.items() if limpiar(v) is not None}
    if hasattr(valor, "item"):  # numpy.int64, numpy.float64...
        valor = valor.item()
    if isinstance(valor, float) and (valor != valor or valor in (float("inf"), float("-inf"))):
        return None
    return valor


@transaction.atomic
def guardar_resultado(numero: int, resultado: Resultado) -> dict:
    fuente = Fuente.objects.get(numero=numero)
    meta = {**resultado.meta, "cargado": timezone.now().isoformat(timespec="seconds")}
    DatoComunal.objects.filter(fuente=fuente).delete()
    filas = []
    for comuna in Comuna.objects.all():
        valores = resultado.datos.get(comuna.id)
        if valores:
            filas.append(DatoComunal(comuna=comuna, fuente=fuente, estado=DatoComunal.Estado.CARGADO,
                                     nivel=resultado.nivel, datos={**valores, "_meta": meta}))
        else:
            filas.append(DatoComunal(comuna=comuna, fuente=fuente, estado=DatoComunal.Estado.NO_DISPONIBLE,
                                     nivel=resultado.nivel, datos={"_meta": meta, "motivo": resultado.motivo_faltante}))
    DatoComunal.objects.bulk_create(filas)
    cargadas = sum(1 for f in filas if f.estado == DatoComunal.Estado.CARGADO)
    return {"cargadas": cargadas, "total": len(filas), "sin_asignar": resultado.sin_asignar}
