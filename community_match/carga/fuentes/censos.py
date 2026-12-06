"""Censos de población: Censo 2024 (microdatos en Parquet) y censos históricos."""

import zipfile
from pathlib import Path

from ..guardar import Resultado
from ..util import CARPETA_DESCARGAS, descargar, redondear
from . import fuente

URL_CENSO_2024 = "https://storage.googleapis.com/bktdescargascenso2024/viv_hog_per_censo2024.zip"


def _parquets_censo_2024() -> dict:
    """Descarga y extrae los Parquet de personas, hogares y viviendas del Censo 2024."""
    carpeta = CARPETA_DESCARGAS / "003_censo2024"
    archivos = {k: carpeta / f"{k}_censo2024.parquet" for k in ("personas", "hogares", "viviendas")}
    if not all(a.exists() for a in archivos.values()):
        carpeta.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(descargar(URL_CENSO_2024, "003_censo2024.zip")) as z:
            for miembro in z.infolist():
                if miembro.filename.endswith(".parquet"):
                    (carpeta / Path(miembro.filename).name).write_bytes(z.read(miembro))
    return {k: a.as_posix() for k, a in archivos.items()}


def _consulta(sql: str) -> dict:
    import duckdb  # pyarrow está bloqueado por Control de aplicaciones de Windows; duckdb lee Parquet sin él

    rel = duckdb.sql(sql)
    columnas = rel.columns
    return {int(fila[0]): dict(zip(columnas[1:], fila[1:])) for fila in rel.fetchall()}


def _pct(parte, total, decimales=1):
    return redondear(100 * parte / total, decimales) if parte is not None and total else None


@fuente(3, "Censo 2024: microdatos de personas, hogares y viviendas")
def censo_2024(indice):
    p = _parquets_censo_2024()
    personas = _consulta(f"""
        SELECT comuna, count(*) AS personas, count_if(sexo = 1) AS hombres, count_if(sexo = 2) AS mujeres,
               avg(edad) FILTER (WHERE edad >= 0) AS edad_promedio,
               count_if(edad BETWEEN 0 AND 4) AS e0_4, count_if(edad BETWEEN 0 AND 14) AS e0_14,
               count_if(edad BETWEEN 15 AND 29) AS e15_29, count_if(edad BETWEEN 30 AND 44) AS e30_44,
               count_if(edad BETWEEN 45 AND 64) AS e45_64, count_if(edad >= 65) AS e65,
               count_if(area = 1) AS urbanos,
               count_if(p25_lug_nacimiento_rec = 2) AS extranjero, count_if(p25_lug_nacimiento_rec IN (1, 2)) AS nac_validos,
               avg(escolaridad) FILTER (WHERE edad >= 25 AND escolaridad >= 0) AS escolaridad_25,
               count_if(sit_fuerza_trabajo = 1) AS ocupados, count_if(sit_fuerza_trabajo = 2) AS desocupados,
               count_if(sit_fuerza_trabajo IN (1, 2, 3)) AS edad_trabajar,
               count_if(discapacidad = 1) AS discapacidad, count_if(discapacidad IN (1, 2)) AS disc_validos,
               max(comuna_bajo_umbral) = 1 AS bajo_umbral
        FROM '{p["personas"]}' GROUP BY comuna""")
    hogares = _consulta(f"""
        SELECT comuna, count(*) AS hogares,
               count_if(p15d_serv_internet_fija = 1) AS internet, count_if(p15d_serv_internet_fija IN (1, 2)) AS internet_validos,
               count_if(p15b_serv_compu = 1) AS compu, count_if(p15b_serv_compu IN (1, 2)) AS compu_validos,
               count_if(p12_tenencia_viv IN (1, 2)) AS propietarios, count_if(p12_tenencia_viv IN (3, 4)) AS arrendatarios,
               count_if(p12_tenencia_viv > 0) AS tenencia_validos
        FROM '{p["hogares"]}' GROUP BY comuna""")
    viviendas = _consulta(f"""
        SELECT comuna, count(*) AS viviendas, count_if(p3a_estado_ocupacion = 1) AS ocupadas,
               count_if(p2_tipo_vivienda = 1) AS casas, count_if(p2_tipo_vivienda = 3) AS departamentos,
               count_if(p2_tipo_vivienda > 0) AS tipo_validos,
               count_if(indice_hacinamiento IN (2, 3)) AS hacinadas, count_if(indice_hacinamiento IN (1, 2, 3)) AS hacinamiento_validos
        FROM '{p["viviendas"]}' GROUP BY comuna""")

    r = Resultado(meta={"fuente": "INE, Censo de Población y Vivienda 2024 (microdatos)", "url": URL_CENSO_2024,
                        "nota": "Escolaridad promedio de personas de 25 años o más. En comunas «bajo umbral» la fuente "
                                "protege algunos datos, así que ciertos porcentajes pueden ser menos precisos."})
    for codigo, pe in personas.items():
        ho, vi = hogares.get(codigo, {}), viviendas.get(codigo, {})
        total, fuerza = pe["personas"], pe["ocupados"] + pe["desocupados"]
        valores = {
            "personas": total, "hombres": pe["hombres"], "mujeres": pe["mujeres"],
            "edad_promedio": redondear(pe["edad_promedio"], 1),
            "edad_0_4": pe["e0_4"], "edad_0_14": pe["e0_14"], "edad_15_29": pe["e15_29"], "edad_30_44": pe["e30_44"],
            "edad_45_64": pe["e45_64"], "edad_65_mas": pe["e65"],
            "pct_0_14": _pct(pe["e0_14"], total), "pct_65_mas": _pct(pe["e65"], total), "pct_urbano": _pct(pe["urbanos"], total),
            "pct_nacidos_extranjero": _pct(pe["extranjero"], pe["nac_validos"]),
            "escolaridad_promedio_25_mas": redondear(pe["escolaridad_25"], 1),
            "tasa_ocupacion_pct": _pct(pe["ocupados"], pe["edad_trabajar"]),
            "tasa_desocupacion_pct": _pct(pe["desocupados"], fuerza),
            "pct_con_discapacidad": _pct(pe["discapacidad"], pe["disc_validos"]),
            "hogares": ho.get("hogares"), "personas_por_hogar": redondear(total / ho["hogares"], 2) if ho.get("hogares") else None,
            "pct_hogares_internet_fija": _pct(ho.get("internet"), ho.get("internet_validos")),
            "pct_hogares_computador": _pct(ho.get("compu"), ho.get("compu_validos")),
            "pct_hogares_propietarios": _pct(ho.get("propietarios"), ho.get("tenencia_validos")),
            "pct_hogares_arrendatarios": _pct(ho.get("arrendatarios"), ho.get("tenencia_validos")),
            "viviendas": vi.get("viviendas"), "viviendas_ocupadas": vi.get("ocupadas"),
            "pct_departamentos": _pct(vi.get("departamentos"), vi.get("tipo_validos")),
            "pct_viviendas_hacinadas": _pct(vi.get("hacinadas"), vi.get("hacinamiento_validos")),
            "comuna_bajo_umbral": bool(pe["bajo_umbral"]),
        }
        if not r.agregar(indice.buscar(codigo), valores):
            r.sin_asignar.append(str(codigo))
    return r


URL_CENSO_2017 = ("https://www.ine.gob.cl/docs/default-source/censo-de-poblacion-y-vivienda/cuadros-estadisticos/"
                  "censo-2017/1_1_poblacion.xls")


@fuente(5, "Censos históricos de población: Censo 2017 por comuna (cuadro 1.1 del INE)")
def censo_2017(indice):
    import pandas as pd

    from ..util import numero
    from ._comun import columna, leer_con_encabezado

    df = leer_con_encabezado(descargar(URL_CENSO_2017, "005_censo2017_1_1_poblacion.xls"), "NOMBRE COMUNA", hoja="Comuna")
    c_nom, c_cod, c_edad = columna(df, "nombre comuna"), columna(df, "codigo comuna"), columna(df, "edad")
    c_tot = columna(df, "total poblacion")
    c_h, c_m = columna(df, "hombres", excluir=("area",)), columna(df, "mujeres", excluir=("area",))
    c_urb, c_rur = columna(df, "total area urbana"), columna(df, "total area rural")
    df = df[pd.to_numeric(df[c_cod], errors="coerce").notna()]
    r = Resultado(meta={"fuente": "INE, Censo 2017, cuadro 1.1 (población por sexo, área y edad simple)", "url": URL_CENSO_2017,
                        "nota": "Los códigos de comuna de 2017 son anteriores a la región de Ñuble; se cruza por nombre."})
    for (codigo, nombre), g in df.groupby([c_cod, c_nom]):
        # «100 o más» cuenta como 100; «Total Comuna» queda fuera para no sumar dos veces
        edad = pd.to_numeric(g[c_edad].astype(str).str.extract(r"^\s*(\d+)")[0], errors="coerce")
        filas = g[edad.notna()]
        edad = edad[edad.notna()]

        def suma(col, filtro=None):
            serie = pd.to_numeric(filas[col], errors="coerce")
            return float(serie[filtro].sum() if filtro is not None else serie.sum())

        total = suma(c_tot)
        valores = {"poblacion_2017": total, "hombres_2017": suma(c_h), "mujeres_2017": suma(c_m),
                   "urbana_2017": suma(c_urb), "rural_2017": suma(c_rur),
                   "pct_urbano_2017": _pct(suma(c_urb), total), "edad_0_14_2017": suma(c_tot, edad < 15),
                   "edad_65_mas_2017": suma(c_tot, edad >= 65), "pct_65_mas_2017": _pct(suma(c_tot, edad >= 65), total)}
        comuna = indice.buscar(nombre=nombre) or indice.buscar(numero(codigo))
        if not r.agregar(comuna, valores):
            r.sin_asignar.append(str(nombre))
    return r
