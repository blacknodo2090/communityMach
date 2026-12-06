"""Fuentes que publican tablas (Excel o CSV) con una fila por comuna o listados para contar."""

import json
import re

import pandas as pd

from ..guardar import Resultado
from ..territorio import completar_codigos_cut
from ..util import BIDAT, abrir, ckan_url, clave, descargar, numero, redondear
from . import fuente
from ._comun import columna, contar, es_ruido, leer_con_encabezado

URL_PROYECCIONES = ("https://www.ine.cl/docs/default-source/proyecciones-de-poblacion/cuadros-estadisticos/"
                    "base-2017/estimaciones-y-proyecciones-2002-2035-comunas.xlsx?sfvrsn=8c87fc3f_3")


def pct(valor, decimales=2):
    v = numero(valor)
    return None if v is None else round(v * 100, decimales)


# --- Población -----------------------------------------------------------------------------

def proyecciones_df():
    df = pd.read_excel(descargar(URL_PROYECCIONES, "006_proyecciones_comunas.xlsx"))
    df.columns = [str(c).strip() for c in df.columns]
    return df


def codigos_cut_ine() -> dict:
    """Completa el código CUT de cada comuna con la tabla oficial de comunas del INE."""
    df = proyecciones_df()[["Comuna", "Nombre Comuna"]].drop_duplicates()
    return completar_codigos_cut(df.itertuples(index=False, name=None))


@fuente(6, "Estimaciones y proyecciones de población (INE, base 2017)")
def proyecciones(indice):
    df = proyecciones_df()
    c_sexo, c_edad = columna(df, "sexo"), columna(df, "edad")
    r = Resultado(meta={"fuente": "INE, estimaciones y proyecciones 2002-2035, base Censo 2017", "año_referencia": 2026,
                        "url": URL_PROYECCIONES})
    for (codigo, nombre), g in df.groupby(["Comuna", "Nombre Comuna"]):
        comuna = indice.buscar(codigo, nombre)
        if comuna is None:
            r.sin_asignar.append(nombre)
            continue
        edad = pd.to_numeric(g[c_edad], errors="coerce")

        def pob(anio, filtro=None):
            col = g[f"Poblacion {anio}"]
            return float((col[filtro] if filtro is not None else col).sum())

        total, total17, total35 = pob(2026), pob(2017), pob(2035)
        menores15, mayores65 = pob(2026, edad < 15), pob(2026, edad >= 65)
        r.agregar(comuna, {
            "poblacion_2026": total, "hombres_2026": pob(2026, g[c_sexo] == 1), "mujeres_2026": pob(2026, g[c_sexo] == 2),
            "edad_0_4_2026": pob(2026, edad <= 4), "edad_0_14_2026": menores15,
            "edad_15_29_2026": pob(2026, (edad >= 15) & (edad <= 29)), "edad_30_44_2026": pob(2026, (edad >= 30) & (edad <= 44)),
            "edad_45_64_2026": pob(2026, (edad >= 45) & (edad <= 64)), "edad_65_mas_2026": mayores65,
            "edad_80_mas_2026": pob(2026, edad >= 80),
            "pct_65_mas_2026": redondear(100 * mayores65 / total) if total else None,
            "indice_envejecimiento_2026": redondear(100 * mayores65 / menores15) if menores15 else None,
            "poblacion_2017": total17, "poblacion_2035": total35,
            "variacion_2017_2026_pct": redondear(100 * (total / total17 - 1)) if total17 else None,
            "variacion_2026_2035_pct": redondear(100 * (total35 / total - 1)) if total else None,
        })
    return r


@fuente(361, "Población comunal de Chile 1952–2024: serie histórica armonizada")
def poblacion_historica(indice):
    url = "https://zenodo.org/records/12807987/files/poblacion_comunal_1952-2024.xlsx?download=1"
    df = pd.read_excel(descargar(url, "361_poblacion_1952_2024.xlsx"))
    r = Resultado(meta={"fuente": "Serie armonizada 1952-2024 (Zenodo 12807987)", "url": url})
    anios = [1952, 1970, 1982, 1992, 2002, 2017, 2024]
    for (codigo, nombre), g in df.groupby(["Comuna", "Nombre Comuna"]):
        serie = g.set_index("year")["poblacion"]
        serie = serie.map(numero)  # algunas celdas dicen «comuna no existía»
        valores = {f"poblacion_{a}": redondear(serie.get(a), 0) for a in anios}
        p92, p02, p24 = serie.get(1992), serie.get(2002), serie.get(2024)
        valores["variacion_2002_2024_pct"] = redondear(100 * (p24 / p02 - 1)) if p02 and p24 else None
        valores["variacion_1992_2024_pct"] = redondear(100 * (p24 / p92 - 1)) if p92 and p24 else None
        if not r.agregar(indice.buscar(codigo, nombre), valores):
            r.sin_asignar.append(nombre)
    return r


# --- Pobreza y vulnerabilidad --------------------------------------------------------------

def _sae(nombre_archivo, patron):
    ruta = descargar(ckan_url(BIDAT, "base-de-datos-pobreza-comunal-2024", patron), nombre_archivo)
    return leer_con_encabezado(ruta, "Nombre comuna")


@fuente(19, "Estimaciones de pobreza comunal por ingresos y multidimensional")
def pobreza_comunal(indice):
    ing = _sae("019_sae_ingresos_2024.xlsx", r"sae_ingresos_2024")
    mul = _sae("019_sae_multidimensional_2024.xlsx", r"sae_multidimensional_2024")
    r = Resultado(meta={"fuente": "MDSF, estimaciones comunales (SAE) 2024 basadas en Casen 2024",
                        "nota": "Porcentajes de personas en situación de pobreza; ver límites del intervalo de confianza."})
    multi = {int(numero(f[columna(mul, "codigo")])): f for _, f in mul.iterrows() if numero(f[columna(mul, "codigo")])}
    for _, f in ing.iterrows():
        codigo = numero(f[columna(ing, "codigo")])
        if codigo is None:
            continue
        m = multi.get(int(codigo))
        valores = {
            "poblacion_estimada_2024": numero(f[columna(ing, "numero de personas", excluir=("pobreza",))]),
            "pobreza_ingresos_pct": pct(f[columna(ing, "porcentaje")]),
            "pobreza_ingresos_personas": redondear(numero(f[columna(ing, "pobreza", excluir=("porcentaje",))]), 0),
            "pobreza_ingresos_limite_inferior_pct": pct(f[columna(ing, "limite inferior")]),
            "pobreza_ingresos_limite_superior_pct": pct(f[columna(ing, "limite superior")]),
            "pobreza_multidimensional_pct": pct(m[columna(mul, "porcentaje")]) if m is not None else None,
            "pobreza_multidimensional_personas": redondear(numero(m[columna(mul, "pobreza", excluir=("porcentaje",))]), 0) if m is not None else None,
            "tipo_estimacion": str(f[columna(ing, "tipo de estimacion")]),
        }
        if not r.agregar(indice.buscar(codigo, f[columna(ing, "nombre comuna")]), valores):
            r.sin_asignar.append(str(f[columna(ing, "nombre comuna")]))
    return r


@fuente(20, "Estimaciones de inseguridad alimentaria comunal")
def inseguridad_alimentaria(indice):
    df = _sae("020_sae_inseguridad_alimentaria_2024.xlsx", r"inseguridad-alimentaria-2024")
    r = Resultado(meta={"fuente": "MDSF, estimaciones comunales (SAE) 2024 de inseguridad alimentaria moderada o severa"})
    for _, f in df.iterrows():
        codigo = numero(f[columna(df, "codigo")])
        if codigo is None:
            continue
        valores = {"inseguridad_alimentaria_pct": pct(f[columna(df, "porcentaje")]),
                   "limite_inferior_pct": pct(f[columna(df, "limite inferior")]),
                   "limite_superior_pct": pct(f[columna(df, "limite superior")]),
                   "tipo_estimacion": str(f[columna(df, "tipo de estimacion")])}
        if not r.agregar(indice.buscar(codigo, f[columna(df, "nombre comuna")]), valores):
            r.sin_asignar.append(str(f[columna(df, "nombre comuna")]))
    return r


@fuente(21, "Índice Global de Vulnerabilidad Socioterritorial (IGVUST/SIVUST)")
def igvust(indice):
    ruta = descargar(ckan_url(BIDAT, "bases-de-datos-noviembre-2026", r"comunal_cuartil\.csv"), "021_igvust_comunal.csv")
    df = pd.read_csv(ruta, encoding="utf-8-sig")
    r = Resultado(meta={"fuente": "MDSF, IGVUST noviembre 2026", "nota": "Ver diccionario de variables del IGVUST para leer los cuartiles."})
    for _, f in df.iterrows():
        valores = {"ranking_nacional": numero(f["rank_nac"]), "cuartil_nacional": numero(f["c_ig_nac"]),
                   "cuartil_regional": numero(f["c_ig_reg"]), "poblacion_rsh": numero(f["pob_rsh_com"]),
                   "hogares_rsh": numero(f["hog_com"]), "clasificacion": str(f["Clasificación"])}
        if not r.agregar(indice.buscar(f["cod_com"], f["Comuna"]), valores):
            r.sin_asignar.append(str(f["Comuna"]))
    return r


def _rsh_por_comuna(paquete, patron, nombre_archivo):
    """Indicadores RSH por unidad vecinal: los totales comunales se repiten en cada fila; se toma una por comuna."""
    ruta = descargar(ckan_url(BIDAT, paquete, patron), nombre_archivo)
    df = pd.read_csv(ruta, encoding="latin-1", sep=None, engine="python")
    df.columns = [str(c).strip() for c in df.columns]
    return df.drop_duplicates(subset=["comuna"])


def _suma(fila, columnas):
    valores = [numero(fila[c]) for c in columnas]
    valores = [v for v in valores if v is not None]
    return sum(valores) if valores else None


@fuente(364, "Dependencia funcional por comuna (RSH, octubre de 2026)")
def dependencia(indice):
    df = _rsh_por_comuna("284d542e-899e-41b6-baa5-71ccb7c992bb", r"202610", "364_dependencia_202610.csv")
    r = Resultado(meta={"fuente": "MDSF, Registro Social de Hogares, octubre 2026",
                        "nota": "Valores pequeños vienen suprimidos por la fuente («Valores entre…») y quedan vacíos."})
    c_total = columna(df, "total de personas con dependencia moderada o postradas", "comuna", excluir=("tramo", "uv"))
    c_post = columna(df, "total de personas postradas", "comuna", excluir=("tramo", "uv", "moderada"))
    c_mod = columna(df, "total de personas con dependencia moderada", "comuna", excluir=("tramo", "uv", "postrad"))
    c_vuln = columna(df, "tramo 0% - 40% con dependencia moderada o postrados", "comuna", excluir=("uv",))
    for _, f in df.iterrows():
        valores = {"dependencia_moderada_o_postradas": numero(f[c_total]), "postradas": numero(f[c_post]),
                   "dependencia_moderada": numero(f[c_mod]), "dependencia_en_tramo_0_40": numero(f[c_vuln])}
        if not r.agregar(indice.buscar(f["comuna"]), valores):
            r.sin_asignar.append(str(f["comuna"]))
    return r


@fuente(363, "Previsión de salud por comuna: personas del RSH en FONASA o Isapre (junio de 2026)")
def prevision_salud(indice):
    df = _rsh_por_comuna("personas-en-rsh-adscritas-fonasa-isapre-segun-cse-2026", r"202606", "363_prevision_salud_202606.csv")
    r = Resultado(meta={"fuente": "MDSF, Registro Social de Hogares, junio 2026"})
    fonasa = [c for c in df.columns if re.search(r"adscritas a fonasa en tramo .* - comuna$", c)]
    isapre = [c for c in df.columns if re.search(r"adscritas a isapre en tramo .* - comuna$", c)]
    fonasa_vuln = next(c for c in fonasa if "0% - 40%" in c)
    for _, f in df.iterrows():
        nf, ni = _suma(f, fonasa), _suma(f, isapre)
        valores = {"personas_rsh_fonasa": nf, "personas_rsh_isapre": ni,
                   "pct_isapre": redondear(100 * ni / (nf + ni)) if nf is not None and ni is not None and nf + ni else None,
                   "fonasa_tramo_0_40": numero(f[fonasa_vuln])}
        if not r.agregar(indice.buscar(f["comuna"]), valores):
            r.sin_asignar.append(str(f["comuna"]))
    return r


# --- Salud y cuidados ----------------------------------------------------------------------

def _resumen_establecimientos(g, tipo, nivel, urgencia, sistema):
    return {
        "establecimientos": int(len(g)),
        "publicos": int((g[sistema].astype(str).str.contains("blic", case=False)).sum()) if sistema else None,
        "privados": int((g[sistema].astype(str).str.contains("rivad", case=False)).sum()) if sistema else None,
        "con_urgencia": int((g[urgencia].astype(str).str.upper().str.strip().isin(["SI", "SÍ"])).sum()),
        "atencion_primaria": int(g[nivel].astype(str).str.contains("rimari", case=False).sum()),
        "hospitales_y_clinicas": int(g[tipo].astype(str).str.contains("hospital|cl[ií]nica", case=False).sum()),
        "por_tipo": dict(list(contar(g[tipo]).items())[:6]),
    }


@fuente(40, "Establecimientos de salud vigentes")
def establecimientos_salud(indice):
    url = ("https://datos.gob.cl/dataset/3bf4cf7c-f638-4735-9a01-f65faae4beca/resource/"
           "2c44d782-3365-44e3-aefb-2c8b8363a1bc/download/establecimientos_20261201.csv")
    df = pd.read_csv(descargar(url, "040_establecimientos_salud.csv"), sep=None, engine="python", encoding_errors="replace")
    df = df[df["EstadoFuncionamiento"].astype(str).str.contains("Vigente", case=False)]
    r = Resultado(meta={"fuente": "MINSAL/DEIS vía datos.gob.cl, corte 2026-12-01", "url": url},
                  motivo_faltante="La fuente no registra establecimientos de salud vigentes en esta comuna.")
    for (codigo, nombre), g in df.groupby(["ComunaCodigo", "ComunaGlosa"]):
        if not r.agregar(indice.buscar(codigo, nombre), _resumen_establecimientos(
                g, "TipoEstablecimientoGlosa", "NivelAtencionEstabglosa", "TieneServicioUrgencia", "TipoSistemaSaludGlosa")):
            r.sin_asignar.append(str(nombre))
    return r


@fuente(261, "Establecimientos de salud de Chile: cobertura georreferenciada, febrero de 2026")
def establecimientos_salud_geo(indice):
    import pyogrio

    ruta = descargar("https://geoportal.cl/minsal/catalog/download/f1b6e90b-d532-3e80-86df-2b3b3ffd596a", "261_geoportal_salud.zip")
    df = pyogrio.read_dataframe(f"zip://{ruta}", read_geometry=False)
    if df["ESTADO"].astype(str).str.contains("Vigente", case=False).any():
        df = df[df["ESTADO"].astype(str).str.contains("Vigente", case=False)]
    r = Resultado(meta={"fuente": "MINSAL, capa georreferenciada de establecimientos (Geoportal), febrero 2026"},
                  motivo_faltante="La capa no registra establecimientos de salud en esta comuna.")
    for (codigo, nombre), g in df.groupby(["CUT_COMUNA", "NOM_COMUNA"]):
        if not r.agregar(indice.buscar(codigo, nombre), _resumen_establecimientos(g, "TIPO", "NIVEL", "URGENCIA", "PERTENENCI")):
            r.sin_asignar.append(str(nombre))
    return r


@fuente(369, "Centros Diurnos del Adulto Mayor: directorio por comuna (2025)")
def centros_diurnos(indice):
    ruta = descargar("https://www.senama.gob.cl/storage/docs/Centros_Diurnos_2025%281%29.xlsx", "369_centros_diurnos.xlsx")
    df = leer_con_encabezado(ruta, "COMPONENTE").dropna(subset=["COMUNA"])
    r = Resultado(meta={"fuente": "SENAMA, directorio de Centros Diurnos 2025"},
                  motivo_faltante="La comuna no tiene Centros Diurnos del Adulto Mayor en el directorio 2025.")
    for nombre, g in df.groupby("COMUNA"):
        if not r.agregar(indice.buscar(nombre=nombre), {"centros_diurnos": int(len(g)), "por_componente": contar(g["COMPONENTE"])}):
            r.sin_asignar.append(str(nombre))
    return r


@fuente(350, "Cartera anual de beneficiarios ISAPRE a nivel comunal (diciembre de 2025)")
def isapre(indice):
    url = "https://www.superdesalud.gob.cl/app/uploads/2026/01/estadistica-anual-de-cartera-de-beneficiarios-comunal-2025.xlsx"
    ruta = descargar(url, "350_isapre_comunal_2025.xlsx")

    def totales(hoja):
        crudo = pd.read_excel(ruta, sheet_name=hoja, header=None)
        h = next(i for i in range(40) if any(clave(v) == "nombrecomuna" for v in crudo.iloc[i].tolist()))
        c_com = next(j for j, v in enumerate(crudo.iloc[h].tolist()) if clave(v) == "nombrecomuna")
        c_tot = max(j for j, v in enumerate(crudo.iloc[h + 1].tolist()) if clave(v) == "total")
        datos = {}
        for _, f in crudo.iloc[h + 2:].iterrows():
            if pd.notna(f[c_com]) and numero(f[c_tot]) is not None:
                datos[str(f[c_com]).strip()] = numero(f[c_tot])
        return datos

    cotizantes, cargas = totales("Cotizantes"), totales("Cargas")
    r = Resultado(meta={"fuente": "Superintendencia de Salud, cartera comunal de Isapres, diciembre 2025", "url": url},
                  motivo_faltante="La fuente no registra beneficiarios de Isapre en esta comuna.")
    for nombre, cot in cotizantes.items():
        comuna = indice.buscar(nombre=nombre)
        if comuna is None:
            if not es_ruido(nombre):
                r.sin_asignar.append(nombre)
            continue
        car = cargas.get(nombre)
        r.agregar(comuna, {"cotizantes_isapre": cot, "cargas_isapre": car,
                           "beneficiarios_isapre": cot + car if car is not None else None})
    return r


# --- Clima ----------------------------------------------------------------------------------

def promedio_dias_anuales(condicion, observados):
    """Promedio de recuentos de años completos del calendario diario reindexado."""
    completos = observados.groupby(level="año").all()
    return condicion.groupby(level="año").sum().where(completos).mean()


@fuente(107, "ARClim: clima de referencia por comuna (1979–2018)")
def arclim(indice):
    pr = pd.read_csv(descargar("https://arclim.mma.gob.cl/media/FeatureSets/comunas/clima/ref_pr.csv", "107_arclim_pr.csv"))
    tx = pd.read_csv(descargar("https://arclim.mma.gob.cl/media/FeatureSets/comunas/clima/ref_tasmax.csv", "107_arclim_tasmax.csv"))
    fecha = ["año", "mes", "día"]
    anual = pr.drop(columns=["mes", "día"]).groupby("año").sum().mean()
    verano = tx[tx["mes"].isin([12, 1, 2])].drop(columns=fecha).mean()
    calor = (tx.drop(columns=["mes", "día"]).set_index("año") > 30).groupby(level=0).sum().mean()
    tmax = tx.drop(columns=fecha).mean()
    fechas = pd.date_range("1979-01-01", "2018-12-31")
    calendario = pd.MultiIndex.from_arrays([fechas.year, fechas.month, fechas.day], names=fecha)
    lluvia = pr.set_index(fecha, verify_integrity=True).reindex(calendario)
    maxima = tx.set_index(fecha, verify_integrity=True).reindex_like(lluvia)
    lluvia = lluvia.where(lluvia >= 0)
    dias_lluvia = promedio_dias_anuales(lluvia >= 1, lluvia.notna())
    dias_templados = promedio_dias_anuales(
        (lluvia < 1) & (maxima >= 15) & (maxima <= 25), lluvia.notna() & maxima.notna())
    mensuales = {}
    def guardar_meses(clave, matriz):
        grupos = matriz.groupby(level="mes")
        sumas, conteos = grupos.sum(), grupos.count()
        anios = matriz.index.get_level_values("año").nunique()
        completos = conteos.eq(grupos.size(), axis=0)
        for codigo in matriz.columns:
            meses = {int(m): [float(sumas.at[m, codigo])/anios, int(conteos.at[m, codigo])/anios]
                     for m in sumas.index if completos.at[m, codigo]}
            if meses:
                mensuales.setdefault(codigo, {})[clave] = meses

    guardar_meses("precipitacion_anual_mm", lluvia)
    guardar_meses("dias_lluvia_por_anio", (lluvia >= 1).where(lluvia.notna()).astype(float))
    guardar_meses("dias_sobre_30c_por_anio", (maxima > 30).where(maxima.notna()).astype(float))
    guardar_meses("dias_secos_templados_por_anio", ((lluvia < 1) & (maxima >= 15) & (maxima <= 25))
                  .where(lluvia.notna() & maxima.notna()).astype(float))
    guardar_meses("tmax_media_anual_c", maxima)
    ambientales = {}
    for variable, clave, inicio, fin in (
        ("vel", "viento_medio_ms", 1980, 2016),
        ("huss", "humedad_especifica_media_g_kg", 1980, 2016),
        ("rsds", "radiacion_solar_media_w_m2", 2004, 2014),
    ):
        url = f"https://arclim.mma.gob.cl/media/FeatureSets/comunas/clima/ref_{variable}.csv"
        diarios = pd.read_csv(descargar(url, f"107_arclim_{variable}.csv")).set_index(fecha, verify_integrity=True)
        periodo = calendario[(fechas.year >= inicio) & (fechas.year <= fin)]
        diarios = diarios.reindex(periodo)
        guardar_meses(clave, diarios.where((diarios >= 0) & (diarios < float("inf"))))
        # Una misma ventana completa para todas las comunas que entran en la comparación.
        validos = ((diarios >= 0) & (diarios < float("inf"))).all()
        ambientales[clave] = diarios.loc[:, validos].mean()
        if ambientales[clave].empty:
            raise ValueError(f"ARClim no tiene series completas para {variable} en {inicio}–{fin}")
    r = Resultado(meta={"fuente": "ARClim (MMA/CR2)",
        "url": "https://arclim.mma.gob.cl/features/datos_climaticos/comunas/",
        "nota": "Referencia histórica agregada al polígono comunal. El período depende del indicador."})
    for codigo in tmax.index:
        valores = {"precipitacion_anual_mm": redondear(anual.get(codigo), 1), "tmax_media_anual_c": redondear(tmax[codigo], 1),
                   "tmax_media_verano_c": redondear(verano.get(codigo), 1), "dias_sobre_30c_por_anio": redondear(calor.get(codigo), 1)}
        valores["_clima_mensual"] = mensuales.get(codigo, {})
        valores.update({k: redondear(serie.get(codigo), 3) for k, serie in ambientales.items()})
        valores["dias_lluvia_por_anio"] = redondear(dias_lluvia.get(codigo), 1)
        valores["dias_secos_templados_por_anio"] = redondear(dias_templados.get(codigo), 1)
        if not r.agregar(indice.buscar(codigo), valores):
            r.sin_asignar.append(str(codigo))
    return r


# --- Vivienda y construcción -----------------------------------------------------------------

@fuente(75, "Permisos de edificación: viviendas y superficie por comuna (MINVU)")
def permisos_edificacion(indice):
    ruta = descargar("https://catalogo.minvu.cl/cgi-bin/koha/opac-retrieve-file.pl?id=de88b024c695685a9005c6faedd55101",
                     "075_permisos_edificacion")

    def hoja(nombre):
        df = leer_con_encabezado(ruta, "Comuna", hoja=nombre).dropna(subset=["Comuna"])
        anios = {c: int(m.group()) for c in df.columns if (m := re.search(r"(19|20)\d{2}", c))}
        return {str(f["Comuna"]).strip(): {anios[c]: numero(f[c]) for c in anios} for _, f in df.iterrows()}

    total, m2, deptos, casas = hoja("número_total"), hoja("m2_total"), hoja("número_departamentos"), hoja("número_casas")
    r = Resultado(meta={"fuente": "MINVU con datos INE, permisos de edificación de viviendas",
                        "nota": "2024 y 2025 son cifras provisionales de la fuente."})
    for nombre, serie in total.items():
        comuna = indice.buscar(nombre=nombre)
        if comuna is None:
            if not es_ruido(nombre):
                r.sin_asignar.append(nombre)
            continue
        ultimos = [serie.get(a) for a in range(2021, 2026) if serie.get(a) is not None]
        r.agregar(comuna, {"viviendas_autorizadas_2025": serie.get(2025), "m2_autorizados_2025": m2.get(nombre, {}).get(2025),
                           "departamentos_2025": deptos.get(nombre, {}).get(2025), "casas_2025": casas.get(nombre, {}).get(2025),
                           "promedio_viviendas_2021_2025": redondear(sum(ultimos) / len(ultimos), 1) if ultimos else None})
    return r


@fuente(78, "Déficit habitacional cuantitativo y cualitativo censal (2002, 2017 y 2024)")
def deficit_habitacional(indice):
    ruta = descargar("https://catalogo.minvu.cl/cgi-bin/koha/opac-retrieve-file.pl?id=081c61c7739dc70094c000faf4c6d1f3",
                     "078_deficit_censal")
    libro = pd.ExcelFile(ruta)
    hoja = next(h for h in libro.sheet_names if "abreviada" in h.lower())
    crudo = pd.read_excel(ruta, sheet_name=hoja, header=None)
    h = next(i for i in range(40) if any("codigocomuna" in clave(v) for v in crudo.iloc[i].tolist()))
    grupos = crudo.iloc[h].ffill().tolist()
    anios = crudo.iloc[h + 1].tolist()
    c_cod = next(j for j, v in enumerate(crudo.iloc[h].tolist()) if "codigocomuna" in clave(v))
    c_com = next(j for j, v in enumerate(crudo.iloc[h].tolist()) if clave(v) == "comuna")
    nombres = {}
    for j, (g, a) in enumerate(zip(grupos, anios)):
        if j > c_cod and numero(a) in (2017.0, 2024.0) and pd.notna(g):
            corto = "_".join(re.findall(r"[a-z]+", clave(g) and str(g).lower().replace("ú", "u").replace("é", "e"))[:4])
            nombres[j] = f"{corto}_{int(numero(a))}"
    r = Resultado(meta={"fuente": "MINVU, déficit habitacional censal 2002-2017-2024 (versión abreviada)",
                        "columnas": sorted(set(nombres.values()))})
    for _, f in crudo.iloc[h + 2:].iterrows():
        if pd.isna(f[c_cod]) or numero(f[c_cod]) is None:
            continue
        valores = {nombre: numero(f[j]) for j, nombre in nombres.items()}
        if not r.agregar(indice.buscar(f[c_cod], f[c_com]), valores):
            r.sin_asignar.append(str(f[c_com]))
    return r


# --- Economía --------------------------------------------------------------------------------

@fuente(198, "Estadísticas de empresas del SII por comuna: empresas, ventas y trabajadores")
def empresas_sii(indice):
    ruta = descargar("https://www.sii.cl/sobre_el_sii/empresas/PUB_COMU.xlsb", "198_sii_pub_comu.xlsb")
    df = leer_con_encabezado(ruta, "Año Comercial", hoja="Datos", engine="pyxlsb")
    c_anio, c_com = columna(df, "ano comercial"), columna(df, "comuna")
    ultimo = int(pd.to_numeric(df[c_anio], errors="coerce").max())
    df = df[pd.to_numeric(df[c_anio], errors="coerce") == ultimo]
    c_emp, c_ventas = columna(df, "numero de empresas"), columna(df, "ventas")
    c_trab = columna(df, "trabajadores", excluir=("honorario", "femenin", "masculin"))
    r = Resultado(meta={"fuente": "SII, estadísticas de empresas por comuna del domicilio", "año_comercial": ultimo,
                        "nota": "Empresas según comuna de su domicilio tributario; ventas en UF."})
    for _, f in df.iterrows():
        nombre = str(f[c_com]).strip()
        comuna = indice.buscar(nombre=nombre)
        if comuna is None:
            if not es_ruido(nombre):
                r.sin_asignar.append(nombre)
            continue
        r.agregar(comuna, {"empresas": numero(f[c_emp]), "ventas_anuales_uf": redondear(numero(f[c_ventas]), 0),
                           "trabajadores_dependientes": numero(f[c_trab])})
    return r


@fuente(365, "Discapacidad registrada por comuna: personas del RSH presentes en el RND (diciembre de 2025)")
def discapacidad_rsh(indice):
    url = ("https://bidat.gob.cl/contenido-web/recurso/eyJpdiI6ImpIeElERVdCeUswTndQV2xxWm52elE9PSIsInZhbHVlIjoiUjVPdjFrNXUxNDc0L1FIckRvVGxkclorUHdsRnpqcHc3My9nWWdQeG4yWVBGd25VY1YrMUxSdnRXekZ2Yll6bTA0aDdpM0RnT2FGdEdBSTR1OWV2TGRMMnZpclVwaDBkNzkyelE4NFpPbDVVdGFzbWl3aVBWaU1xUmpEZlh3a1hZeWlyRXBpTDBvdGlkVTZySEZZZXlPYnNTamRqMTJ1MENYeUhuSTNXNWtYVStmVTRwWUFJcW52eXRhZDRNNnZxOTRnRk9KenFPa2tjU2dVL3V4U2UyeWpWRkFqQmRaeWFkbHZ6YS9rcW5vRVBncUFjSXdJVXFGRGZPYWtESFdIciIsIm1hYyI6IjJjNDNiNWI2ZDI2ZjAyY2JhYjBlMDQ0MjUyMzc5ODM4ODdkMGQyZDczNmMxMjNmMTYxM2E4ZDAwOTI4ZjEwMzEiLCJ0YWciOiIifQ==")
    df = pd.read_csv(descargar(url, "365_discapacidad_rsh_202512.csv"), encoding="latin-1", sep=None, engine="python")
    df.columns = [str(c).strip() for c in df.columns]
    df = df.drop_duplicates(subset=["comuna"])  # el total comunal se repite en cada unidad vecinal
    tramos = [c for c in df.columns if re.search(r"presentes en el rnd en tramo .* - comuna$", c)]
    vulnerable = next(c for c in tramos if "0% - 40%" in c)
    r = Resultado(meta={"fuente": "MDSF, RSH cruzado con el Registro Nacional de Discapacidad, diciembre 2025",
                        "nota": "Valores pequeños vienen suprimidos por la fuente y quedan fuera de la suma."})
    for _, f in df.iterrows():
        valores = {"personas_con_discapacidad_registrada": _suma(f, tramos), "en_tramo_0_40": numero(f[vulnerable])}
        if not r.agregar(indice.buscar(f["comuna"]), valores):
            r.sin_asignar.append(str(f["comuna"]))
    return r


@fuente(347, "Número de afiliados al sistema previsional por comuna (Superintendencia de Pensiones)")
def afiliados_previsionales(indice):
    import html as html_

    url = "https://www.spensiones.cl/apps/aficomuna.php"
    with abrir(url, timeout=60) as respuesta:
        pagina = respuesta.read().decode("latin-1", "ignore")
    r = Resultado(meta={"fuente": "Superintendencia de Pensiones, afiliados por comuna (último mes publicado)", "url": url,
                        "nota": "Afiliados según comuna registrada en su AFP; indicador de empleo formal."})
    for fila in re.findall(r"<tr[^>]*>(.*?)</tr>", pagina, re.S | re.I):
        celdas = [html_.unescape(re.sub(r"<[^>]+>", "", c)).strip()
                  for c in re.findall(r"<td[^>]*>(.*?)</td>", fila, re.S | re.I)]
        if len(celdas) < 4 or not celdas[0].isdigit():
            continue
        afiliados = int(re.sub(r"[^\d]", "", celdas[3]) or 0)  # miles con punto: «190.604»
        if not r.agregar(indice.buscar(celdas[0], celdas[1]), {"afiliados_sistema_previsional": afiliados}):
            r.sin_asignar.append(celdas[1])
    return r
