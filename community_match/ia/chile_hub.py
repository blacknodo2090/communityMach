"""Instantánea de las capas públicas de chile-hub, consultada por código CUT."""
import json
import logging
import math
import os
import re
from functools import lru_cache
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import urlopen


REVISION = "cb4bb3733ea5001c18988ab08a5764bced11eb0b"
RUTA = Path(__file__).resolve().parents[2] / "datos-locales/chile-hub/indicadores.json"
# Equivalencias por definición y año. Ej.: pobreza SAE 2022 no sustituye a SAE 2024.
CAPAS = {
    "censo_comunal": (3, 2024, {"personas": "poblacion_censada", "hombres": "hombres",
        "mujeres": "mujeres", **{f"edad_{g}": f"poblacion_{g}" for g in ("0_14","15_29","30_44","45_64","65_mas")}}),
    "censo_hogares_viviendas": (3, 2024, {"hogares": "hogares_censados", "viviendas": "viviendas_censadas"}),
    "permisos_edificacion": (75, 2025, {"casas_2025":"unidades_casas", "departamentos_2025":"unidades_departamentos",
        "viviendas_autorizadas_2025":"unidades_total", "m2_autorizados_2025":"superficie_m2_total"}),
    "estadisticas_vitales": (29, 2023, {"nacimientos_2023":"cantidad"}),
}


def actualizar():
    base = f"https://raw.githubusercontent.com/cortega26/chile-hub/{REVISION}/data/normalized/"
    def descargar(capa):
        with urlopen(base + capa + ".json", timeout=30) as respuesta:
            return json.load(respuesta)
    estado = {r["dataset"]: r for r in descargar("dataset_status")["datasets"]}
    series = {}
    for capa, (numero, anio, columnas) in CAPAS.items():
        filas = descargar(capa)
        info = estado[capa]
        if (info["validation_status"] != "ok" or info["source_mode"] not in {"live","monthly"}
                or len(filas) != info["record_count"]):
            raise ValueError(f"Capa sin validación o incompleta: {capa}")
        if capa == "estadisticas_vitales":
            por_cut = {}
            for fila in filas:
                if fila["anio"] == anio and fila["evento"] == "nacimiento":
                    grupo = por_cut.setdefault(fila["codigo_comuna"], {})
                    if fila["sexo"] in grupo:
                        raise ValueError("Registro de nacimientos duplicado")
                    grupo[fila["sexo"]] = fila["cantidad"]
            filas = [{"codigo_comuna":cut, "cantidad":sum(grupo.values())}
                     for cut, grupo in por_cut.items()
                     if grupo.keys() == {"hombre","mujer","indeterminado"} and
                     all(type(v) is int and v >= 0 for v in grupo.values())]
        for fila in filas:
            if fila.get("anio", anio) != anio:
                continue
            cut = fila["codigo_comuna"]
            if not re.fullmatch(r"[0-9]{5}", cut):
                raise ValueError(f"CUT inválido en {capa}")
            valores = {clave:fila[col] for clave,col in columnas.items()}
            if capa == "censo_comunal" and valores["personas"]:
                for grupo in ("0_14", "65_mas"):
                    conteo = valores["edad_" + grupo]
                    if conteo is not None:
                        valores["pct_" + grupo] = round(100 * conteo / valores["personas"], 1)
            for clave, valor in valores.items():
                if type(valor) not in (int,float) or not math.isfinite(valor) or valor < 0:
                    continue
                serie = series.setdefault(f"{numero}/{clave}", {"url":base+capa+".json","anio":anio,"valores":{}})
                if cut in serie["valores"]:
                    raise ValueError(f"Observación duplicada en {capa}: {cut}")
                serie["valores"][cut] = valor
        if any(f"{numero}/{clave}" not in series for clave in columnas):
            raise ValueError(f"Faltan indicadores para {anio} en {capa}")
    RUTA.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=RUTA.parent, delete=False, mode="w", encoding="utf8") as f:
        temporal = Path(f.name)
        try:
            json.dump({"revision":REVISION,"series":series}, f, allow_nan=False)
        finally:
            f.close()
    try:
        os.replace(temporal, RUTA)
    finally:
        temporal.unlink(missing_ok=True)
    return series


@lru_cache(maxsize=1)
def _leer(ruta, version):
    datos = json.loads(ruta.read_text(encoding="utf8"))
    if datos["revision"] != REVISION or not isinstance(datos["series"], dict):
        raise ValueError("Versión de chile-hub incompatible")
    return datos["series"]


def consultar():
    try:
        return _leer(RUTA, RUTA.stat().st_mtime_ns)
    except FileNotFoundError:
        return {}
    except (OSError, ValueError, KeyError):
        logging.getLogger(__name__).warning("No se pudo leer chile-hub. Se usarán los datos locales.")
        return {}

