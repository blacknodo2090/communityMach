import json
import logging
from uuid import uuid4
from django.core.cache import cache

from django.conf import settings
from django.core.exceptions import RequestDataTooBig
from django.db import DatabaseError, connection
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST, require_safe

from .comunas import comunas_adheridas
from .services import ApiError, Community
from .storage import with_state


logger = logging.getLogger(__name__)


@require_safe
@never_cache
@ensure_csrf_cookie
def index(request):
    return render(request, "bitcommunty.html")


@require_safe
@never_cache
@ensure_csrf_cookie
def bitcommunty(request):
    return render(request, "bitcommunty.html")


def api_response(body, status=200):
    response = JsonResponse(body, status=status, safe=isinstance(body, dict))
    response["Cache-Control"] = "no-store"
    return response


def csrf_failure(request, reason=""):
    return api_response({"error": "La solicitud no se pudo validar. Recarga la página e inténtalo de nuevo."}, 403)


def read_body(request):
    if request.content_type != "application/json":
        raise ApiError(415, "Envía los datos en JSON.")
    try:
        raw = request.body
    except RequestDataTooBig:
        raise ApiError(413, "El archivo o formulario supera el tamaño permitido.") from None
    if len(raw) > settings.DATA_UPLOAD_MAX_MEMORY_SIZE:
        raise ApiError(413, "El archivo o formulario supera el tamaño permitido.")
    try:
        body = json.loads(raw or b"{}")
    except (UnicodeError, ValueError, RecursionError):
        raise ApiError(400, "Formulario JSON inválido.") from None
    if not isinstance(body, dict):
        raise ApiError(400, "Formulario JSON inválido.")
    return body


COMUNAS_NO_DISPONIBLES = "La lista de comunas aún no está disponible en este servidor."


@require_safe
def comunas(request):
    """Comunas adheridas, agrupadas por región. Por ahora solo existe en la base local."""
    if connection.vendor != "sqlite":
        return api_response({"error": COMUNAS_NO_DISPONIBLES}, 503)
    try:
        return api_response(comunas_adheridas(excluir_santiago=request.GET.get("ambito") == "match"))
    except DatabaseError:  # p. ej. falta correr migrate
        logger.exception("No se pudo leer la lista de comunas.")
        return api_response({"error": COMUNAS_NO_DISPONIBLES}, 503)


def explicar_ranking(descripcion, ranking):
    if getattr(settings, "SMART_MATCH_LOCAL", False) or not ranking["comunas"]:
        return
    from .ia import comparacion
    try:
        motivos = comparacion.explicar(descripcion, ranking["comunas"])
        for comuna in ranking["comunas"]:
            comuna["explicacion"] = motivos[comuna["id"]]
    except Exception:
        logger.exception("No se pudo redactar la explicación del ranking.")
        ranking["aviso"] = "La explicación de la IA no está disponible. Puedes consultar los datos del cálculo."


@require_POST
def ia_fuentes(request):
    """Smart Match con IA: recibe la descripción de la empresa y devuelve los nombres
    de las 15 fuentes del catálogo que más le sirven."""
    try:
        body = read_body(request)
        descripcion = str(body.get("descripcion", "")).strip()
    except ApiError as error:
        return api_response({"error": str(error)}, error.status)
    if len(descripcion) < 30:
        return api_response({"error": "Describe tu empresa con un poco más de detalle."}, 400)
    if len(descripcion) > 4000:
        return api_response({"error": "La descripción no puede superar los 4.000 caracteres."}, 400)
    incluir_santiago = body.get("incluir_santiago", False)
    if type(incluir_santiago) is not bool:
        return api_response({"error":"La opción de Santiago debe ser verdadera o falsa."}, 400)
    local = getattr(settings, "SMART_MATCH_LOCAL", False)
    if not local and body.get("modo") == "indicadores_v2":
        try:
            from .ia.indicadores_v2 import analizar
            return api_response(analizar(descripcion))
        except FileNotFoundError:
            return api_response({"error": "El conjunto V2 no está instalado en este servidor."}, 503)
        except Exception:
            logger.exception("No se completó la evaluación de indicadores V2.")
            return api_response({"error": "Inkling no pudo completar la evaluación de indicadores."}, 502)
    try:
        from .ia import comparacion
        if local:
            from .demo_publica import plan_local
            resultado = plan_local(descripcion)
        else:
            from .ia.indicadores_v2 import planificar_comparacion
            from .ia.recomendador import guardar_lista
            resultado = planificar_comparacion(descripcion, incluir_santiago=incluir_santiago)
    except FileNotFoundError:
        return api_response({"error": "Faltan archivos del catálogo o de entrenamiento V2 en este servidor."}, 503)
    except Exception:
        logger.exception("La IA de Smart Match no pudo completar el análisis.")
        return api_response({"error": "La IA no pudo completar el análisis. Intenta de nuevo en un momento."}, 502)
    if not local:
        try:
            ruta = guardar_lista(resultado["recomendaciones"], descripcion)  # lista interna de vectores a investigar
            logger.info("Lista de vectores guardada en %s", ruta)
        except OSError:
            logger.warning("No se pudo guardar la lista de vectores en un .txt.", exc_info=True)
    try:
        alcance_web = resultado.get("regiones", []) if any(f["numero"] == 388 for f in resultado["recomendaciones"]) else []
        muestra = comparacion.cargar_observaciones(resultado["recomendaciones"], incluir_santiago=incluir_santiago, regiones=alcance_web)
        ranking = comparacion.comparar(resultado["recomendaciones"], instantanea=muestra, regiones=resultado.get("regiones", []),
                                     pesos_fijos=resultado.get("seleccion_directa", False))
        token = uuid4().hex
        cache.set("smart-match:" + token, (descripcion, resultado, muestra), timeout=3600)
        resultado["analisis"] = token
        resultado["regiones_disponibles"] = sorted({region for _,region in muestra[2].values()})
    except DatabaseError:
        logger.exception("No se pudieron comparar los datos comunales.")
        return api_response({"error": "La base de datos comunales no está disponible."}, 503)
    explicar_ranking(descripcion, ranking)
    resultado["comparacion"] = ranking
    return api_response(resultado)


def api(request, route, key=None):
    if not settings.COMMUNITY_DATABASE_READY:
        return api_response({"error": "La API requiere una conexión a la base de datos."}, 503)
    writable = request.method in ("POST", "PATCH")
    may_write = writable or (request.method == "GET" and route == "posts" and key is None)
    try:
        body = read_body(request) if writable else {}

        def handle(state):
            community = Community(state, request.COOKIES)
            result = community.dispatch(request.method, route, key, body)
            return (result, community.cookie_updates), community.changed

        result, cookies = with_state(may_write, handle)
    except ApiError as error:
        return api_response({"error": str(error)}, error.status)
    except DatabaseError:
        logger.exception("Error al consultar la base de datos de Community Match.")
        return api_response({"error": "No se pudo guardar o consultar la información."}, 503)
    response = api_response(result)
    for name, value, age in cookies:
        response.set_cookie(
            name, value, max_age=age, httponly=True, samesite="Strict",
            secure=settings.SESSION_COOKIE_SECURE or request.is_secure(),
        )
    return response


@require_POST
def ajustar_analisis(request):
    from .ia import comparacion
    try:
        body = read_body(request)
    except ApiError as exc:
        return api_response({"error": str(exc)}, exc.status)
    token = body.get("analisis")
    original = cache.get("smart-match:" + token) if isinstance(token, str) and len(token) == 32 else None
    if original is None:
        return api_response({"error": "La sesión de comparación venció. Vuelve a comparar el proyecto."}, 410)
    descripcion, resultado, muestra = original
    regiones = body.get("regiones", [])
    disponibles = sorted({region for _,region in muestra[2].values()})
    if not isinstance(regiones,list) or any(not isinstance(r,str) or r not in disponibles for r in regiones):
        return api_response({"error":"Selecciona regiones del análisis."}, 400)
    fuentes = resultado["recomendaciones"]
    prioridad = body.get("prioridad")
    if prioridad is not None and resultado.get("seleccion_directa"):
        return api_response({"error": "Este análisis conserva la ponderación de Inkling."}, 400)
    if prioridad is not None:
        if type(prioridad) is not int or prioridad not in {f["numero"] for f in fuentes}:
            return api_response({"error":"Selecciona un vector del análisis."}, 400)
        # Doblar la prioridad y normalizar a 100 con el método del mayor resto.
        brutos = [f["peso"] * (2 if f["numero"] == prioridad else 1) for f in fuentes]
        total = sum(brutos)
        pesos = [max(1, 100*w//total) for w in brutos]
        while sum(pesos) < 100:
            i = max(range(len(pesos)), key=lambda j:100*brutos[j]-pesos[j]*total)
            pesos[i] += 1
        while sum(pesos) > 100:
            i = min((j for j,p in enumerate(pesos) if p>1), key=lambda j:100*brutos[j]-pesos[j]*total)
            pesos[i] -= 1
        fuentes = sorted([dict(f, peso=w) for f,w in zip(fuentes,pesos)],key=lambda f:-f["peso"])
        for i,f in enumerate(fuentes,1):
            f["puesto"] = i
    ranking = comparacion.comparar(fuentes, instantanea=muestra, regiones=regiones,
                                  pesos_fijos=resultado.get("seleccion_directa", False))
    pregunta = body.get("pregunta", "")
    if not isinstance(pregunta,str) or len(pregunta)>1000:
        return api_response({"error":"La pregunta debe tener hasta 1.000 caracteres."},400)
    contexto = descripcion + ("\nPregunta sobre estos resultados: " + pregunta if pregunta else "")
    explicar_ranking(contexto, ranking)
    return api_response(dict(resultado, analisis=token, regiones_disponibles=disponibles, recomendaciones=fuentes,
                             fuentes=[f["nombre"] for f in fuentes], comparacion=ranking, ajuste_manual=prioridad is not None))
