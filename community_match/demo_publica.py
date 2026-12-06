from threading import BoundedSemaphore

from django.urls import path

from . import views
from .ia import clima, selector_local, vectores
from .models import Fuente
from .urls import urlpatterns as originales


capacidad = BoundedSemaphore(2)


def plan_local(descripcion):
    dic = vectores.leer_diccionario()
    nombres = dict(Fuente.objects.values_list("numero", "nombre"))
    meses = clima.meses_del_proyecto(descripcion)
    fuentes = sorted(selector_local.sugerencia(descripcion, dic), key=lambda f: -f["peso"])
    for puesto, f in enumerate(fuentes, 1):
        numero = f["numero"]
        f.update(puesto=puesto, nombre=nombres[numero], estado="cargada")
        medidas = f.setdefault("indicadores", [dict(clave=f["clave"], sentido=f["sentido"])])
        etiquetas = []
        for i in medidas:
            ficha = dic[numero][i["clave"]]
            etiqueta = ficha["descripcion"]
            if numero == 107 and meses:
                i["meses"] = meses
                etiqueta = clima.descripcion_temporada(i["clave"], ficha, meses)
            etiquetas.append(etiqueta)
            i.setdefault("por_que", f"Se favorece un valor {i['sentido']} para este perfil de proyecto.")
        f.update(indicador=" / ".join(etiquetas), por_que=" ".join(i["por_que"] for i in medidas))
    return {"recomendaciones": fuentes, "fuentes": [f["nombre"] for f in fuentes], "selector_local": True}


def comparar(request):
    if not capacidad.acquire(blocking=False):
        return views.api_response({"error": "Hay dos comparaciones en curso. Intenta nuevamente en unos segundos."}, 429)
    try:
        return views.ia_fuentes(request)
    finally:
        capacidad.release()


urlpatterns = [path("api/ia/fuentes", comparar), *originales]
