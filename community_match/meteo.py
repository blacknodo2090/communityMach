"""Consulta histórica puntual para las comunas de Chile."""
import hashlib
import json
import re
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlencode

import requests
from django.core.cache import cache
from django.shortcuts import render
from django.views.decorators.http import require_GET

from .models import Comuna

ARCHIVO = "https://archive-api.open-meteo.com/v1/archive"
VARIABLES = {
    "daily": "temperature_2m_max,precipitation_sum",
    "hourly": "temperature_2m,relative_humidity_2m,wind_speed_10m,shortwave_radiation",
}


@lru_cache(maxsize=1)
def puntos():
    ruta = Path(__file__).with_name("datos") / "puntos_meteo.json"
    return json.loads(ruta.read_text(encoding="utf8"))


@require_GET
def historico(request):
    comunas = list(Comuna.objects.order_by("nombre").values_list("codigo_cut", "nombre"))
    q = request.GET
    cut = q.get("comuna", "")
    escala = q.get("escala", "daily")
    fin = date.today() - timedelta(days=7)
    contexto = dict(comunas=comunas, cut=cut, escala=escala,
                    variables=q.get("variables", VARIABLES.get(escala, "")),
                    inicio=q.get("inicio", str(fin - timedelta(days=6))), fin=q.get("fin", str(fin)))
    estado = 200
    if "consultar" in q:
        try:
            if cut not in puntos() or cut not in dict(comunas):
                raise ValueError("Selecciona una comuna de la lista.")
            inicio, final = (date.fromisoformat(contexto[k]) for k in ("inicio", "fin"))
            if not date(1940, 1, 1) <= inicio <= final <= date.today():
                raise ValueError("Revisa las fechas del período histórico.")
            variables = list(dict.fromkeys(x.strip() for x in contexto["variables"].split(",")))
            if escala not in VARIABLES or not 1 <= len(variables) <= 12 or any(
                not re.fullmatch(r"[a-z][a-z0-9_]{0,63}", x) for x in variables
            ):
                raise ValueError("Usa de 1 a 12 identificadores de la misma frecuencia, separados por comas.")
            if (final - inicio).days >= (366 if escala == "daily" else 31):
                raise ValueError("Elige hasta 366 días para datos diarios o 31 días para datos horarios.")
            lat, lon = puntos()[cut]
            parametros = dict(latitude=lat, longitude=lon, start_date=inicio, end_date=final,
                              timezone="auto", **{escala: ",".join(variables)})
            url = ARCHIVO + "?" + urlencode(parametros)
            contexto.update(url=url, csv=url+"&format=csv", punto=f"{lat}, {lon}", nombre=dict(comunas)[cut])
            clave = "meteo:" + hashlib.sha256(url.encode()).hexdigest()
            data = cache.get(clave)
            if data is None:
                respuesta = requests.get(ARCHIVO, params=parametros, timeout=(5, 18))
                if respuesta.status_code == 400:
                    raise ValueError("Open-Meteo rechazó las variables o el período. Comprueba su frecuencia en el catálogo.")
                respuesta.raise_for_status()
                data = respuesta.json()
            serie = data.get(escala, {})
            fechas = serie.get("time", [])
            if not fechas or any(not isinstance(serie.get(v), list) or len(serie[v]) != len(fechas) for v in variables):
                raise RuntimeError("Serie incompleta")
            cache.set(clave, data, 86400)
            contexto.update(zona=data.get("timezone"), columnas=[(v, data.get(escala+"_units", {}).get(v)) for v in variables],
                            filas=zip(fechas, *(serie[v] for v in variables)))
        except ValueError as exc:
            contexto["error"], estado = str(exc), 400
        except (requests.RequestException, RuntimeError):
            contexto["error"], estado = "El histórico web no está disponible en este momento. Vuelve a intentarlo.", 503
    return render(request, "meteorologia.html", contexto, status=estado)
