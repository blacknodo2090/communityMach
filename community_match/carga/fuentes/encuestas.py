"""Encuestas de hogares: Casen 2024 (expandida a nivel comunal) y Panel Casen 2006 (muestra)."""

import zipfile

import numpy as np
import pandas as pd

from ..guardar import Resultado
from ..util import BIDAT, CARPETA_DESCARGAS, ckan_url, descargar, redondear
from . import fuente


def _dta_casen_2024():
    destino = CARPETA_DESCARGAS / "010_casen_2024.dta"
    if not destino.exists():
        zip_ = descargar(ckan_url(BIDAT, "base-de-datos-casen-2024", r"casen_2024stata\.zip"), "010_casen2024_stata.zip")
        with zipfile.ZipFile(zip_) as z, z.open("casen_2024.dta") as origen, open(destino, "wb") as salida:
            while bloque := origen.read(1 << 24):
                salida.write(bloque)
    return destino


def _promedio(valores, pesos):
    ok = valores.notna() & pesos.notna()
    return float(np.average(valores[ok], weights=pesos[ok])) if ok.any() and pesos[ok].sum() > 0 else None


def _proporcion(condicion, validos, pesos):
    total = pesos[validos].sum()
    return redondear(100 * pesos[validos & condicion].sum() / total, 1) if total > 0 else None


@fuente(10, "Encuesta Casen 2024: microdatos expandidos por comuna")
def casen_2024(indice):
    columnas = ["folio", "id_persona", "edad", "pobreza", "pobreza_multi", "ypchtotcor", "ytotcorh", "qaut", "esc", "activ", "s13"]
    personas = pd.read_stata(_dta_casen_2024(), columns=columnas, convert_categoricals=False)
    comunas = pd.read_stata(descargar(ckan_url(BIDAT, "base-de-datos-casen-2024", r"provincia_comuna\.dta"),
                                      "010_casen2024_comunas.dta"), convert_categoricals=False)
    df = personas.merge(comunas[["folio", "id_persona", "expc", "comuna"]], on=["folio", "id_persona"], how="inner")
    r = Resultado(meta={"fuente": "MDSF, Casen 2024, expandida con el factor comunal (expc)",
                        "nota": "La Casen no es representativa en todas las comunas: revisa «personas_encuestadas». "
                                "Para pobreza comunal usa preferentemente la fuente N°19 (estimaciones SAE)."})
    for codigo, g in df.groupby("comuna"):
        w, jefes = g["expc"].astype(float), g["id_persona"] == 1
        valores = {
            "personas_encuestadas": int(len(g)), "hogares_encuestados": int(g["folio"].nunique()),
            "pct_pobreza_ingresos": _proporcion(g["pobreza"].isin([1, 2]), g["pobreza"].isin([1, 2, 3]), w),
            "pct_pobreza_multidimensional": _proporcion(g["pobreza_multi"] == 1, g["pobreza_multi"].isin([0, 1]), w),
            "ingreso_per_capita_promedio_clp": redondear(_promedio(g["ypchtotcor"], w), 0),
            "ingreso_hogar_promedio_clp": redondear(_promedio(g.loc[jefes, "ytotcorh"], w[jefes]), 0),
            "pct_hogares_quintil_v": _proporcion(g["qaut"] == 5, jefes & g["qaut"].between(1, 5), w),
            "pct_hogares_quintil_i": _proporcion(g["qaut"] == 1, jefes & g["qaut"].between(1, 5), w),
            "pct_isapre": _proporcion(g["s13"] == 2, g["s13"].between(1, 5), w),
            "escolaridad_promedio_15_mas": redondear(_promedio(g.loc[(g["edad"] >= 15) & (g["esc"] >= 0), "esc"], w), 1),
            "tasa_desocupacion_pct": _proporcion(g["activ"] == 2, g["activ"].isin([1, 2]), w),
        }
        if not r.agregar(indice.buscar(codigo), valores):
            r.sin_asignar.append(str(codigo))
    return r


@fuente(11, "Panel Casen 2006 (corte transversal): muestra por comuna")
def panel_casen(indice):
    import io

    url = ("https://observatorio.ministeriodesarrollosocial.gob.cl/storage/docs/panel-casen/2006/"
           "Corte_transversal_2006_2011oct24.dta.zip")
    with zipfile.ZipFile(descargar(url, "011_panel_casen_2006.dta.zip")) as z:
        datos = io.BytesIO(z.read(z.namelist()[0]))
    with pd.read_stata(datos, iterator=True) as lector:
        etiquetas = lector.value_labels()
        tabla_etiquetas = dict(zip(lector._varlist, lector._lbllist))
        df = lector.read(convert_categoricals=False)
    nombres = etiquetas.get(tabla_etiquetas.get("comuna_06"), {})
    c_hogar = next((c for c in df.columns if c.lower() in ("folio_06", "folio", "hogar_06", "id_hogar")), None)
    r = Resultado(meta={"fuente": "MDSF, Encuesta Panel Casen 2006, corte transversal", "url": url,
                        "nota": "Es una muestra para seguir hogares en el tiempo, no representativa por comuna: "
                                "sirve como referencia de qué comunas tienen hogares en el panel."},
                  motivo_faltante="La comuna no tiene hogares en la muestra del Panel Casen 2006.")
    for codigo, g in df.groupby("comuna_06"):
        nombre = nombres.get(codigo)
        comuna = indice.buscar(nombre=nombre) if nombre else None  # los códigos de 2006 son anteriores a las regiones nuevas
        valores = {"personas_en_muestra": int(len(g)),
                   "hogares_en_muestra": int(g[c_hogar].nunique()) if c_hogar else None,
                   "edad_promedio": redondear(pd.to_numeric(g["edad_06"], errors="coerce").mean(), 1),
                   "pct_mujeres": redondear(100 * (g["sexo_06"] == 2).mean(), 1)}
        if not r.agregar(comuna, valores):
            r.sin_asignar.append(f"{nombre or 'sin etiqueta'} ({codigo})")
    return r
