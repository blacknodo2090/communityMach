"""Histórico diario de Open-Meteo para el ranking, consultado por coordenadas CUT."""
import calendar
import hashlib
import logging
import math
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from statistics import mean

import requests
from django.core.cache import cache

from ..meteo import ARCHIVO, puntos

FUENTE = 388  # Identificador del proveedor web adicional al inventario de 387 fuentes.
NOMBRE = "Open-Meteo · histórico por punto comunal"
MEDIDAS = {
    "temperature_2m_max": ("Máxima diaria media", "°C"),
    "temperature_2m_min": ("Mínima diaria media", "°C"),
    "temperature_2m_mean": ("Temperatura diaria media", "°C"),
    "precipitation_sum": ("Precipitación media por día", "mm/día"),
    "dias_con_lluvia": ("Días con al menos 1 mm de precipitación", "% de días"),
    "wind_speed_10m_mean": ("Viento medio a 10 m", "km/h"),
    "wind_gusts_10m_max": ("Racha máxima diaria media a 10 m", "km/h"),
    "relative_humidity_2m_mean": ("Humedad relativa media", "%"),
    "shortwave_radiation_sum": ("Radiación solar global diaria media", "MJ/m²/día"),
    "snowfall_sum": ("Nieve caída media por día", "cm/día"),
    "cloud_cover_mean": ("Nubosidad media", "%"),
    "sunshine_duration": ("Duración media diaria de insolación", "s/día"),
}


def intervalos(meses, hoy=None):
    """Último ciclo completo de los meses pedidos, con los veranos unidos."""
    meses = sorted(set(meses or range(1, 13)))
    limite = (hoy or date.today()) - timedelta(days=7)
    # El corte en la mayor pausa conserva diciembre-febrero en el mismo verano.
    pausa = max(range(len(meses)), key=lambda i: (meses[(i+1) % len(meses)] - meses[i]) % 12)
    if len(meses) < 12:
        meses = meses[pausa+1:] + meses[:pausa+1]
    ultimo = meses[-1]
    anio = limite.year
    if date(anio, ultimo, calendar.monthrange(anio, ultimo)[1]) > limite:
        anio -= 1
    tramos = []
    for m in meses:
        y = anio - int(m > ultimo)
        inicio = date(y, m, 1)
        fin = date(y, m, calendar.monthrange(y, m)[1])
        if tramos and tramos[-1][1] + timedelta(days=1) == inicio:
            tramos[-1] = (tramos[-1][0], fin)
        else:
            tramos.append((inicio, fin))
    return tramos


def consultar(comunas, claves, tramos):
    sitios = [(cid, puntos()[cut]) for cid, cut, *_ in comunas if cut in puntos()]
    variables = sorted({"precipitation_sum" if k == "dias_con_lluvia" else k for k in claves})
    def lote(sitios):
        acumulados = {cid: {k: [] for k in claves} for cid, _ in sitios}
        for inicio, fin in tramos:
            params = dict(latitude=",".join(str(p[0]) for _, p in sitios),
                          longitude=",".join(str(p[1]) for _, p in sitios),
                          daily=",".join(variables), timezone="auto", start_date=inicio, end_date=fin)
            url = requests.Request("GET", ARCHIVO, params=params).prepare().url
            key = "meteo-ranking:" + hashlib.sha256(url.encode()).hexdigest()
            try:
                data = cache.get(key)
                if data is None:
                    r = requests.get(ARCHIVO, params=params, timeout=(3, 12))
                    r.raise_for_status()
                    data = r.json()
                    if isinstance(data, dict):
                        data = [data]
                    if not isinstance(data, list) or len(data) != len(sitios):
                        return {}
                    cache.set(key, data, 86400)
                fechas = [(inicio + timedelta(days=i)).isoformat() for i in range((fin-inicio).days+1)]
                for (cid, _), fila in zip(sitios, data):
                    serie = fila["daily"]
                    if serie["time"] != fechas:
                        continue
                    for k in claves:
                        valores = serie.get("precipitation_sum" if k == "dias_con_lluvia" else k, [])
                        if len(valores) == len(fechas) and all(type(v) in (float, int) and math.isfinite(v) for v in valores):
                            acumulados[cid][k].extend((100 * (v >= 1) for v in valores) if k == "dias_con_lluvia" else valores)
            except (requests.RequestException, ValueError, KeyError, TypeError):
                logging.getLogger(__name__).warning("Open-Meteo sin histórico completo para un lote de %d comunas", len(sitios))
                return {}
        dias = sum((fin-inicio).days+1 for inicio, fin in tramos)
        return {cid: {k: round(mean(v), 4) for k, v in medidas.items() if len(v) == dias}
                for cid, medidas in acumulados.items()}

    with ThreadPoolExecutor(max_workers=3) as pool:
        return {cid: valores for grupo in pool.map(lote, [sitios[i:i+15] for i in range(0,len(sitios),15)])
                for cid, valores in grupo.items()}
