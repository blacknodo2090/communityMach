"""Ayudas para leer tablas oficiales con encabezados en filas variables."""

import re

import pandas as pd

from ..util import clave


def leer_con_encabezado(ruta, buscar: str, hoja=0, engine=None) -> pd.DataFrame:
    """Lee una hoja Excel cuyo encabezado está en la fila que contiene `buscar`."""
    crudo = pd.read_excel(ruta, sheet_name=hoja, header=None, engine=engine, nrows=40)
    objetivo = clave(buscar)
    for fila in range(len(crudo)):
        if any(objetivo == clave(v) or (objetivo and objetivo in clave(v)) for v in crudo.iloc[fila].tolist() if pd.notna(v)):
            df = pd.read_excel(ruta, sheet_name=hoja, header=fila, engine=engine)
            df.columns = [str(c).strip() for c in df.columns]
            return df
    raise ValueError(f"No encontré el encabezado «{buscar}» en {ruta}.")


def columna(df: pd.DataFrame, *partes: str, excluir: tuple = ()) -> str:
    """Primera columna cuyo nombre contiene todas las `partes` (sin tildes ni mayúsculas)."""
    for c in df.columns:
        k = clave(c)
        if all(clave(p) in k for p in partes) and not any(clave(e) in k for e in excluir):
            return c
    raise KeyError(f"No hay una columna con {partes} entre {list(df.columns)[:30]}")


def contar(serie: pd.Series) -> dict:
    return {str(k): int(v) for k, v in serie.value_counts().items()}


def es_ruido(nombre) -> bool:
    """Filas que no son comunas: notas al pie, totales, «sin dato», guiones."""
    return bool(re.match(r"^\s*(notas?\b|\(|-|sin dato|sin inform|total|regi[oó]n|pa[ií]s|extranjer)", str(nombre), re.I))
