"""Fuentes grandes o geográficas: transferencias de bienes raíces (SII), Matriz de Bienestar
Humano Territorial (SUBDERE), WorldPop, SINIM y directorio de establecimientos educacionales."""

import re
import zipfile
from collections import defaultdict

from ..guardar import Resultado
from ..util import CARPETA_DESCARGAS, descargar, numero, redondear
from . import fuente

URL_F2890 = "https://www.sii.cl/destacados/transparencia/F2890_01-12-2026.zip"
URL_MBHT = "https://ide.subdere.gov.cl/descargas/KML/MBHT.kmz"


@fuente(86, "Extracto público de transferencias de bienes raíces — F2890 (SII)")
def transferencias_bienes_raices(indice):
    import duckdb

    txt = CARPETA_DESCARGAS / "086_f2890.txt"
    if not txt.exists():
        with zipfile.ZipFile(descargar(URL_F2890, "086_f2890.zip")) as z, z.open(z.namelist()[0]) as origen, open(txt, "wb") as salida:
            while bloque := origen.read(1 << 24):
                salida.write(bloque)
    filas = duckdb.sql(f"""
        SELECT CASE WHEN COMUNA LIKE 'SANTIAGO %' THEN 'SANTIAGO' ELSE COMUNA END AS COMUNA_N,  -- el SII divide Santiago en Centro, Oeste y Sur
               count_if(FECHA_INSCRIPCION // 10000 = 2025) AS transferencias_2025,
               median(MONTO_PESOS) FILTER (WHERE FECHA_INSCRIPCION // 10000 = 2025 AND MONTO_PESOS > 0) AS mediana_2025,
               avg(MONTO_PESOS) FILTER (WHERE FECHA_INSCRIPCION // 10000 = 2025 AND MONTO_PESOS > 0) AS promedio_2025,
               count_if(FECHA_INSCRIPCION // 10000 BETWEEN 2021 AND 2025) AS transferencias_2021_2025,
               max(FECHA_INSCRIPCION) AS ultima_inscripcion
        FROM read_csv('{txt.as_posix()}', delim=';', header=true, encoding='latin-1', ignore_errors=true,
                      types={{'FECHA_INSCRIPCION': 'BIGINT', 'MONTO_PESOS': 'DOUBLE'}})
        GROUP BY COMUNA_N""").fetchall()
    r = Resultado(meta={"fuente": "SII, extracto público F2890 de transferencias de bienes raíces (corte 2026-12-01)", "url": URL_F2890,
                        "nota": "Montos en pesos nominales; año según fecha de inscripción."})
    for comuna_sii, n25, mediana, promedio, n5, ultima in filas:
        valores = {"transferencias_2025": int(n25), "monto_mediano_2025_clp": redondear(mediana, 0),
                   "monto_promedio_2025_clp": redondear(promedio, 0), "transferencias_2021_2025": int(n5),
                   "ultima_inscripcion": str(ultima) if ultima else None}
        if not r.agregar(indice.buscar(nombre=comuna_sii), valores):
            r.sin_asignar.append(str(comuna_sii))
    return r


@fuente(218, "Matriz de Bienestar Humano Territorial (SUBDERE), promedio de manzanas por comuna")
def matriz_bienestar(indice):
    """El KML trae una figura por manzana con el índice y sus dimensiones; se promedian por comuna."""
    # los atributos vienen en la tabla HTML de la descripción de cada manzana: <td>CAMPO</td><td>valor</td>
    patron = re.compile(r"<td>(COD_COM|MBHT|DIM_ACC|DIM_SOC|DIM_AMB|DIM_SEG|TERR_OP_BI)</td>\s*<td>([^<]*)</td>")
    sumas = defaultdict(lambda: defaultdict(float))
    cuentas = defaultdict(lambda: defaultdict(int))
    categorias = defaultdict(lambda: defaultdict(int))
    resto = ""
    with zipfile.ZipFile(descargar(URL_MBHT, "218_mbht.kmz")) as z, z.open("doc.kml") as kml:
        while bloque := kml.read(1 << 23):
            texto = resto + bloque.decode("utf-8", "ignore")
            corte = texto.rfind("</Placemark>")
            if corte < 0:
                resto = texto
                continue
            for figura in texto[:corte].split("</Placemark>"):
                campos = dict(patron.findall(figura))
                codigo = numero(campos.get("COD_COM"))
                if codigo is None:
                    continue
                for clave_ in ("MBHT", "DIM_ACC", "DIM_SOC", "DIM_AMB", "DIM_SEG"):
                    v = numero(campos.get(clave_))
                    if v is not None:
                        sumas[codigo][clave_] += v
                        cuentas[codigo][clave_] += 1
                categorias[codigo][campos.get("TERR_OP_BI") or "sin dato"] += 1
            resto = texto[corte + len("</Placemark>"):]
    r = Resultado(meta={"fuente": "SUBDERE, Matriz de Bienestar Humano Territorial (IDE SUBDERE, 2022)", "url": URL_MBHT,
                        "nota": "Promedio simple de las manzanas de la comuna (índice y dimensiones entre 0 y 1)."})
    nombres = {"MBHT": "mbht_promedio", "DIM_ACC": "dimension_accesibilidad", "DIM_SOC": "dimension_social",
               "DIM_AMB": "dimension_ambiental", "DIM_SEG": "dimension_seguridad"}
    for codigo, s in sumas.items():
        valores = {nombres[k]: redondear(s[k] / cuentas[codigo][k], 3) for k in s if cuentas[codigo][k]}
        valores["manzanas"] = sum(categorias[codigo].values())
        valores["manzanas_por_categoria"] = dict(categorias[codigo])
        if not r.agregar(indice.buscar(codigo), valores):
            r.sin_asignar.append(str(int(codigo)))
    return r


# --- SINIM ------------------------------------------------------------------------------------

SINIM_URL = "https://datos.sinim.gov.cl/datos_municipales/obtener_datos_municipales.php"
SINIM_VARIABLES = {  # id de SINIM -> nombre del indicador (montos en miles de pesos nominales)
    745: "superficie_km2", 827: "densidad_hab_km2", 835: "pct_poblacion_rural",
    1110: "ingresos_municipales_miles_clp", 1262: "ingresos_propios_permanentes_per_capita_miles_clp",
    1311: "patentes_municipales_pagadas_miles_clp", 787: "inscritos_salud_municipal",
    1134: "gasto_salud_por_inscrito_miles_clp", 553: "matricula_municipal", 4558: "personas_rsh",
    512: "areas_verdes_con_mantencion_m2",
}


def _sinim(id_variable: int, anio: int) -> dict:
    """{código CUT: valor} de una variable SINIM en un año (2000 es el período 1)."""
    from ..util import abrir

    url = (f"{SINIM_URL}?area[]=T&subarea[]=T&variables[]={id_variable}&periodos[]={anio - 1999}"
           "&regiones[]=T&municipios[]=T&corrmon=0")
    cabeceras = {"Referer": "https://datos.sinim.gov.cl/datos_municipales.php", "X-Requested-With": "XMLHttpRequest"}
    with abrir(url, timeout=120, cabeceras=cabeceras) as respuesta:
        xml = respuesta.read().decode("utf-8", "ignore")
    valores = {}
    for fila in re.findall(r"<(?:ss:)?Row[^>]*>(.*?)</(?:ss:)?Row>", xml, re.S):
        celdas = re.findall(r"<(?:ss:)?Cell([^>]*)>.*?<(?:ss:)?Data[^>]*>([^<]*)</(?:ss:)?Data>", fila, re.S)
        datos = [v for atributos, v in celdas if "StyleID" not in atributos]
        if len(datos) == 3 and datos[0].strip().isdigit():
            valores[int(datos[0])] = numero(datos[2])
    return valores


@fuente(212, "Sistema Nacional de Información Municipal (SINIM): indicadores comunales")
def sinim(indice):
    por_comuna, anio_usado = defaultdict(dict), {}
    for id_variable, nombre in SINIM_VARIABLES.items():
        for anio in (2025, 2024):
            datos = _sinim(id_variable, anio)
            if sum(v is not None for v in datos.values()) > 200:  # el año tiene datos para la mayoría de las comunas
                break
        anio_usado[nombre] = anio
        for codigo, valor in datos.items():
            por_comuna[codigo][nombre] = valor
    r = Resultado(meta={"fuente": "SUBDERE, SINIM (datos.sinim.gov.cl), una consulta por variable", "años": anio_usado,
                        "nota": "Montos en miles de pesos nominales (M$). Matrícula municipal 0 = la comuna ya traspasó su educación a un Servicio Local de Educación Pública."})
    for codigo, valores in por_comuna.items():
        if not r.agregar(indice.buscar(codigo), valores):
            r.sin_asignar.append(str(codigo))
    return r


# --- WorldPop -----------------------------------------------------------------------------------

WORLDPOP_BASE = "https://data.worldpop.org/GIS/AgeSex_structures/Global_2015_2030/R2025A/2025/CHL/v1/100m/constrained/"
GEOBOUNDARIES_API = "https://www.geoboundaries.org/api/current/gbOpen/CHL/ADM3/"
WORLDPOP_GRUPOS = {  # indicador -> rásters que se suman (f/m = mujeres/hombres, número = edad inicial del grupo)
    "mujeres_2025": ["T_F"], "hombres_2025": ["T_M"],
    "edad_0_4_2025": ["f_00", "m_00", "f_01", "m_01"],
    "edad_65_mas_2025": [f"{s}_{e}" for s in "fm" for e in (65, 70, 75, 80, 85, 90)],
}


def _limites_comunales(indice):
    """Polígonos comunales de geoBoundaries (BCN/OCHA, CC BY 3.0 IGO) con la comuna de nuestra base."""
    import json

    import geopandas as gpd

    from ..util import abrir

    with abrir(GEOBOUNDARIES_API, timeout=60) as respuesta:
        url = json.load(respuesta)["simplifiedGeometryGeoJSON"]
    limites = gpd.read_file(descargar(url, "358_geoboundaries_chl_adm3_simplificado.geojson")).to_crs("EPSG:4326")
    limites["comuna"] = [indice.buscar(nombre=n) for n in limites["shapeName"]]
    # si un nombre aparece en dos polígonos (geoBoundaries repite «Tocopilla»), no se sabe cuál es cuál: se descartan
    repetidas = limites["comuna"].map(lambda c: c.id if c else None).duplicated(keep=False) & limites["comuna"].notna()
    limites.loc[repetidas, "comuna"] = None
    return limites


@fuente(358, "WorldPop: estructura de edad y sexo 2025 (100 m), sumada por comuna")
def worldpop(indice):
    import numpy as np
    import rasterio
    from rasterio.features import rasterize
    from rasterio.windows import Window, bounds as limites_ventana, transform as transformada_ventana

    limites = _limites_comunales(indice)
    sin_comuna = limites.loc[limites["comuna"].isna(), "shapeName"].tolist()
    limites = limites[limites["comuna"].notna()].reset_index(drop=True)
    limites["id_raster"] = np.arange(1, len(limites) + 1, dtype="uint16")
    areas_km2 = limites.to_crs("EPSG:6933").area / 1e6  # proyección de áreas iguales

    rasters = sorted({r for lista in WORLDPOP_GRUPOS.values() for r in lista})
    rutas = {r: descargar(f"{WORLDPOP_BASE}chl_{r}_2025_CN_100m_R2025A_v1.tif", f"358_chl_{r}_2025_CN_100m_R2025A_v1.tif")
             for r in rasters}
    sumas = {r: np.zeros(len(limites) + 1) for r in rasters}
    abiertos = {r: rasterio.open(ruta) for r, ruta in rutas.items()}
    try:
        base = abiertos["T_F"]
        cajas = limites.geometry.bounds.to_numpy()
        for fila in range(0, base.height, 1024):
            ventana = Window(0, fila, base.width, min(1024, base.height - fila))
            oeste, sur, este, norte = limites_ventana(ventana, base.transform)
            dentro = np.where((cajas[:, 1] <= norte) & (cajas[:, 3] >= sur))[0]
            if not len(dentro):
                continue
            ids = rasterize(((limites.geometry[i], int(limites.id_raster[i])) for i in dentro),
                            out_shape=(int(ventana.height), int(ventana.width)),
                            transform=transformada_ventana(ventana, base.transform), fill=0, dtype="uint16").ravel()
            if not ids.any():
                continue
            for r, src in abiertos.items():
                datos = src.read(1, window=ventana).ravel().astype("float64")
                datos[(datos < 0) | ~np.isfinite(datos)] = 0  # sin dato
                sumas[r] += np.bincount(ids, weights=datos, minlength=len(limites) + 1)
    finally:
        for src in abiertos.values():
            src.close()

    r = Resultado(meta={"fuente": "WorldPop R2025A, estructura de edad y sexo 2025, 100 m (constrained)",
                        "limites": "geoBoundaries CHL ADM3 (BCN/OCHA, CC BY 3.0 IGO)",
                        "nota": "Estimación modelada a partir de rásters; puede diferir de las cifras oficiales del INE."},
                  motivo_faltante="No hay polígono comunal en geoBoundaries para esta comuna.")
    r.sin_asignar = sin_comuna
    for i, fila in limites.iterrows():
        k = int(fila.id_raster)
        grupos = {nombre: sum(sumas[x][k] for x in lista) for nombre, lista in WORLDPOP_GRUPOS.items()}
        total = grupos["mujeres_2025"] + grupos["hombres_2025"]
        valores = {"poblacion_2025": round(total), **{n: round(v) for n, v in grupos.items()},
                   "pct_65_mas_2025": redondear(100 * grupos["edad_65_mas_2025"] / total, 1) if total else None,
                   "area_km2": redondear(areas_km2[i], 1),
                   "densidad_hab_km2_2025": redondear(total / areas_km2[i], 1) if areas_km2[i] else None}
        r.agregar(fila.comuna, valores)
    return r
