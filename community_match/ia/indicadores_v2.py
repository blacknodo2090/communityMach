"""Especialista V2 de indicadores, compartido por el piloto web y LangSmith."""
import json
import os
import re
from functools import lru_cache
from pathlib import Path
from typing import Annotated, Literal

from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field, create_model

from . import clima, harness, vectores


CASOS_CLIMA = Path(__file__).with_name("evaluacion") / "clima_v2.jsonl"
ARCHIVO = Path(__file__).resolve().parents[2] / "datos-locales/entrenamiento/community_match_5000_completo.jsonl"


# Ejemplos de decisión para el especialista y para el plan que puntúa comunas.
CRITERIO_CLIMA = (
    "Evalúa si el tiempo meteorológico condiciona la operación. Para deportes a la intemperie, "
    "faenas exteriores o eventos expuestos, incluye el indicador climático disponible más pertinente "
    "entre los vectores y pondera según el impacto que describe el proyecto. "
    "Ejemplos: escuela de tenis con pistas descubiertas que suspende clases por lluvia → menos días "
    "con al menos 1 mm; cuadrilla que evita jornadas de calor intenso → menos días con máximas sobre "
    "30 °C; excursiones que buscan días secos y máximas de 15–25 °C → más días con ambas condiciones. "
    "Un gimnasio cubierto con clases en línea no prioriza clima por la sola mención del deporte. "
    "Para vela considera viento medio según la necesidad de propulsión; para tiro con arco puede importar "
    "un viento menor. Para secado al aire usa menor humedad específica si interesa aire con menos vapor. "
    "Para equipos fotovoltaicos en terreno considera mayor radiación solar global horizontal. "
    "La humedad específica mide g/kg, no humedad relativa; el viento medio no mide rachas "
    "y la radiación global no mide UV. No prometas condiciones a una hora o en un predio concreto. "
    "Respeta temporada, exposición y requisitos específicos. Si faltan medidas de rachas, nieve u "
    "otra condición decisiva, indica esa limitación en el resumen; no infieras esas medidas de la lluvia. "
    "Trata ARClim como referencia histórica comunal del período de cada indicador, no como pronóstico ni garantía de seguridad. "
)


class Etiqueta(BaseModel):
    id_vector: str
    etiqueta_humana: int = Field(ge=0, le=3)
    relevancia: int = Field(ge=0, le=100)
    peso_pct: int = Field(ge=0, le=100)


class Salida(BaseModel):
    evaluaciones: list[Etiqueta]


def validar(entrada, salida):
    candidatos = [c["id"] for c in entrada["vectores_candidatos"]]
    etiquetas = Salida.model_validate(salida).evaluaciones
    ids = [e.id_vector for e in etiquetas]
    if sorted(ids) != sorted(candidatos) or len(ids) != len(set(ids)):
        raise ValueError("IDs de candidatos incompletos o duplicados")
    if sum(e.peso_pct for e in etiquetas) != 100 or any(e.peso_pct for e in etiquetas if not e.etiqueta_humana):
        raise ValueError("Distribución de pesos inválida")


def palabras(entrada):
    return set(re.findall(r"\w+", entrada["descripcion_proyecto"].casefold()))


def indice_entrenamiento(rows):
    return [(palabras(r["inputs"]),r) for r in rows if r["metadata"]["split"]=="entrenamiento"]


def cercanos(indice, entrada):
    q = palabras(entrada)
    return sorted(indice, key=lambda item: -len(q & item[0])/max(1,len(q | item[0])))


class PrioridadCandidata(BaseModel):
    etiqueta_humana: int = Field(ge=0, le=3)
    relevancia: int = Field(ge=0, le=100)
    peso_pct: int = Field(ge=0, le=100)


def crear_objetivo(indice, usar, k=2, *, esquema_por_id=False):
    """Objetivo para LangSmith y la web. Con `usar`, agrega los k casos de entrenamiento más parecidos como ejemplos."""
    prompt = ChatPromptTemplate.from_messages([
        ("system", CRITERIO_CLIMA + "Eres analista territorial de Community Match. Evalúa únicamente los indicadores suministrados. "
         "El universo V2 tiene 149 indicadores y el inventario 387 fuentes. Respeta la escala y asigna pesos enteros "
         "que sumen 100. No recomiendes comunas en esta etapa. Ejemplos sintéticos de entrenamiento: {ejemplos}"),
        ("human","Proyecto y candidatos: {entrada}")])
    modelo = os.getenv("MODELO","openai:inkling-2-mini")
    llm = harness.crear_modelo(modelo)
    cadena = harness.cadena_estructurada(prompt,llm,Salida,"indicadores_v2")
    def objetivo(inputs):
        demos = []
        if usar:
            cerca = cercanos(indice, inputs)
            demos = [dict(inputs=r["inputs"],outputs=r["outputs"]) for _,r in cerca[:k]]
        args = dict(ejemplos=json.dumps(demos,ensure_ascii=False), entrada=json.dumps(inputs,ensure_ascii=False))
        if esquema_por_id:
            ids = [v["id"] for v in inputs["vectores_candidatos"]]
            esquema = create_model("PrioridadesDelProyecto", **{clave:(PrioridadCandidata, ...) for clave in ids})
            valores = harness.cadena_estructurada(prompt,llm,esquema,"prioridades_por_id").invoke(args).model_dump()
            out = {"evaluaciones":[dict(id_vector=clave, **valores[clave]) for clave in ids]}
        else:
            out = cadena.invoke(args).model_dump()
        validar(inputs,out)
        return out
    return objetivo

@lru_cache(maxsize=1)
def indice_web(ruta, version, version_clima=None):
    with ruta.open(encoding="utf-8-sig") as f:
        base = indice_entrenamiento(json.loads(linea) for linea in f if linea.strip())
    with CASOS_CLIMA.open(encoding="utf-8") as f:
        return base + indice_entrenamiento(json.loads(linea) for linea in f if linea.strip())


def analizar(descripcion):
    indice = indice_web(ARCHIVO, ARCHIVO.stat().st_mtime_ns, CASOS_CLIMA.stat().st_mtime_ns)
    entrada = {"descripcion_proyecto": descripcion}
    cercania = cercanos(indice, entrada)
    # Reutilizar el conjunto de candidatos del proyecto de entrenamiento más próximo.
    plantilla = next(caso["inputs"] for _, caso in cercania if "escala_relevancia" in caso["inputs"])
    entrada.update({k:v for k,v in plantilla.items() if k != "descripcion_proyecto"})
    candidatos = {c["id"]: c for c in entrada["vectores_candidatos"]}
    for clave, nombre in (("src_precipitacion_arclim", "Precipitaciones comunales ARClim"),
                          ("src_riesgo_calor_arclim", "Indicadores comunales de riesgo por calor"),
                          ("viento_medio_ms", "Velocidad media histórica del viento (m/s)"),
                          ("humedad_especifica_media_g_kg", "Humedad específica media (g/kg)"),
                          ("radiacion_solar_media_w_m2", "Radiación solar global horizontal media (W/m²)")):
        candidatos.setdefault(clave, {"id": clave, "indicador": nombre})
    entrada["vectores_candidatos"] = list(candidatos.values())
    salida = crear_objetivo(indice, True)(entrada)
    nombres = {c["id"]:c["indicador"] for c in entrada["vectores_candidatos"]}
    filas = [dict(e, nombre=nombres[e["id_vector"]]) for e in salida["evaluaciones"]]
    return {"indicadores":sorted(filas,key=lambda f:-f["peso_pct"]), "total_catalogo":149,
            "candidatos":len(filas)}


class VectorProyecto(BaseModel):
    numero: int
    clave: str
    peso: int = Field(ge=1, le=100)
    sentido: Literal["mayor", "menor"]
    por_que: str = Field(min_length=1)


class PlanProyecto(BaseModel):
    regiones: list[str] = Field(default_factory=list, description="Regiones a las que el proyecto limita la búsqueda, con el nombre exacto del catálogo")
    faltan_regiones: bool = Field(default=False, description="Solicita una comparación regional específica pero no identifica todas sus regiones")
    meses_operacion: list[Annotated[int, Field(ge=1, le=12)]] = Field(default_factory=list,
        description="Meses de operación del proyecto en Chile. Vacío para año completo o sin temporada.")
    perfil_resumen: str
    vectores: list[VectorProyecto] = Field(min_length=15, max_length=15)


@lru_cache(maxsize=1)
def indice_planes(ruta, version):
    with ruta.open(encoding="utf-8-sig") as archivo:
        return indice_entrenamiento(json.loads(linea) for linea in archivo if linea.strip())


class MedidaMeteo(BaseModel):
    clave: str
    sentido: Literal["mayor", "menor"]
    por_que: str = Field(min_length=1)


class PlanComparador(PlanProyecto):
    faltan_regiones: bool = Field(default=False, description="En Match la búsqueda geográfica es automática. Devuelve false.")
    meteo_adicionales: list[MedidaMeteo] = Field(default_factory=list, max_length=3)
    vectores: list[VectorProyecto] = Field(min_length=10, max_length=10)


def seleccionar_diez(descripcion, incluir_santiago, *, instrucciones_evaluacion="", usar_priorizador=True):
    from .recomendador import catalogo
    from ..comunas import LISTA_COMUNAS, leer_lista_comunas

    dic = vectores.leer_diccionario()
    fuentes = {int(n): harness.etiqueta_fila(fila) for n, fila in catalogo().iterrows()}
    puntuables = {(n, k) for n, claves in dic.items() for k, f in claves.items()
                  if f["unidad"] not in {"categoría", "fecha", "sí/no"} and f.get("cobertura", 0) >= 2}
    catalogo_completo = [
        dict(numero=n, descripcion=nombre, indicadores=[
            dict(clave=k, descripcion=f["descripcion"], unidad=f["unidad"], anio=f["anio"], puntuable=(n, k) in puntuables)
            for k, f in dic.get(n, {}).items()])
        for n, nombre in fuentes.items()
    ]
    from . import meteo_match as meteo
    fuentes[meteo.FUENTE] = meteo.NOMBRE
    medidas_web = {k: dict(descripcion=d, unidad=u, anio="Último ciclo completo") for k,(d,u) in meteo.MEDIDAS.items()}
    dic = {**dic, meteo.FUENTE: medidas_web}
    puntuables.update((meteo.FUENTE, k) for k in medidas_web)
    catalogo_completo.append(dict(numero=meteo.FUENTE, descripcion=meteo.NOMBRE, indicadores=[
        dict(clave=k, puntuable=True, **ficha) for k, ficha in medidas_web.items()]))
    regiones = [nombre for nombre, _ in leer_lista_comunas(LISTA_COMUNAS.read_text(encoding="utf8"))]
    prompt = ChatPromptTemplate.from_messages([
        ("system", "Eres Inkling 2 Mini. Lee todo el catálogo y selecciona exactamente diez vectores de fuentes "
         "distintas con datos comparables para este proyecto. Cada vector corresponde a un indicador. "
         "Las fuentes sin indicadores están inventariadas pero no tienen datos para puntuar. Usa solo claves "
         "literales marcadas puntuable=true y pertinentes. Los únicos números de fuente con indicadores son {elegibles}. Evalúa la relación con las necesidades concretas, "
         "sin inventar correlaciones estadísticas. Evita duplicar una misma señal. Para cada vector asigna "
         "peso entero positivo (suma 100), sentido mayor o menor y una explicación breve de su importancia, "
         "su dirección y cualquier aproximación. Considera exposición y meses de operación en Chile. "
         "El objetivo principal es un análisis poblacional. Da la mayor parte del peso al público objetivo y la demanda "
         "territorial según el proyecto: edades pertinentes, hogares, densidad, evolución demográfica o actividad de los "
         "clientes previstos. Evita contar la misma población varias veces y no confundas población total con demanda. "
         "El clima es un ajuste operativo secundario con un máximo conjunto de {tope_clima} puntos de 100. "
         "Decide si el tiempo meteorológico condiciona realmente el proyecto. Solo en ese caso incluye "
         "la fuente web 388 entre los diez vectores, eligiendo la variable decisiva y, solo si son necesarias, "
         "hasta tres meteo_adicionales de esa fuente con clave, sentido y motivo. No dupliques el clima con ARClim. "
         "Un proyecto interior sin dependencia climática omite 388 y devuelve meteo_adicionales vacío. "
         "Indica meses_operacion según los meses explícitos o la temporada chilena (verano diciembre a febrero, "
         "invierno junio a agosto); vacío indica todo el año. El servidor compara y recomienda las comunas. No pidas al usuario elegir comunas ni regiones. Si no especifica regiones, usa regiones=[] y faltan_regiones=false. Si indica una región concreta, respeta el filtro. Regiones válidas: {regiones}. {alcance}{instrucciones_evaluacion}"),
        ("human", "Proyecto: {descripcion}\nCatálogo completo: {catalogo}\nCorrecciones: {correcciones}")])
    modelo = harness.crear_modelo("openai:inkling-2-mini")
    cadena = harness.cadena_estructurada(prompt, modelo, PlanComparador, "seleccion_diez")
    entrada = dict(descripcion=descripcion, catalogo=json.dumps(catalogo_completo, ensure_ascii=False),
                   regiones=regiones, alcance="Incluye la RM." if incluir_santiago else "Django ya excluye la RM. Para todo Chile fuera de Santiago/RM devuelve regiones=[]; solo usa nombres de regiones si el usuario acota positivamente la búsqueda a alguna. No enumeres las demás regiones.",
                   tope_clima=clima.PESO_EXTERIOR, elegibles=sorted(dic), correcciones="", instrucciones_evaluacion=instrucciones_evaluacion)
    if usar_priorizador:
        from .priorizador_proyectos import orientar
        sugerencias, ejemplo = orientar(descripcion)
        if sugerencias:
            entrada["instrucciones_evaluacion"] += (
                " Orientación de un regresor ajustado con proyectos sintéticos, en formato [fuente, clave, peso orientativo]: "
                + json.dumps(sugerencias, ensure_ascii=False)
                + ". Revisa su pertinencia frente a TODO el catálogo. Decide tú los indicadores, meses, sentidos y pesos "
                "para este proyecto. Descarta sugerencias ajenas al público, a la actividad o a la exposición real."
            )
        if ejemplo:
            entrada["instrucciones_evaluacion"] += (
                " Caso de entrenamiento etiquetado individualmente por Codex, recuperado por semejanza. "
                "Usa sus justificaciones como referencia y evalúa cada indicador según la descripción actual: "
                + json.dumps(ejemplo, ensure_ascii=False)
            )
    for intento in range(3):
        try:
            plan = cadena.invoke(entrada)
        except harness.ErrorModelo:
            if intento == 2:
                raise
            entrada["correcciones"] = "Devuelve un plan completo con exactamente diez vectores."
            continue
        errores = []
        numeros = [v.numero for v in plan.vectores]
        if len(set(numeros)) != 10:
            errores.append(f"Hay fuentes repetidas en {numeros}. Usa diez fuentes distintas.")
        total = sum(v.peso for v in plan.vectores)
        if total != 100:
            errores.append(f"Los pesos anteriores suman {total}. Deben sumar 100.")
        if not set(plan.regiones).issubset(regiones):
            errores.append("Usa regiones literales del catálogo o [] para una búsqueda nacional.")
        for v in plan.vectores:
            if (v.numero, v.clave) not in puntuables:
                errores.append(f"La fuente {v.numero} no admite la clave {v.clave} para el cálculo.")
            if not v.por_que.strip():
                errores.append(f"Falta el motivo de la fuente {v.numero}.")
        peso_clima = sum(v.peso for v in plan.vectores if v.numero in (107, meteo.FUENTE))
        if peso_clima > clima.PESO_EXTERIOR:
            errores.append(f"El clima suma {peso_clima}. Asigna hasta {clima.PESO_EXTERIOR} puntos y distribuye el resto según el público y la demanda.")
        principales = [v.clave for v in plan.vectores if v.numero == meteo.FUENTE]
        extras = [m.clave for m in plan.meteo_adicionales]
        if (extras and not principales) or any(k not in medidas_web for k in extras) or len(set(principales+extras)) != len(principales+extras):
            errores.append("Usa medidas web distintas del catálogo solo junto a la fuente 388.")
        if 107 in numeros and meteo.FUENTE in numeros:
            errores.append("Usa solo la fuente 388 para meteorología.")
        if not errores:
            break
        entrada["correcciones"] = json.dumps(plan.model_dump(), ensure_ascii=False) + " " + " ".join(errores)
    else:
        raise harness.ErrorModelo("Inkling no completó un plan válido. " + " ".join(errores))
    filas = []
    for puesto, v in enumerate(sorted(plan.vectores, key=lambda v: -v.peso), 1):
        ficha = dic[v.numero][v.clave]
        indicador = dict(clave=v.clave, sentido=v.sentido, por_que=v.por_que)
        etiqueta = ficha["descripcion"]
        meses = list(dict.fromkeys(plan.meses_operacion))
        if v.numero == 107 and 0 < len(meses) < 12:
            indicador["meses"] = meses
            etiqueta = clima.descripcion_temporada(v.clave, ficha, meses)
        indicadores = [indicador]
        if v.numero == meteo.FUENTE:
            indicadores += [m.model_dump() for m in plan.meteo_adicionales]
            for medida in indicadores:
                medida["meses"] = meses
            etiqueta = " · ".join(medidas_web[m["clave"]]["descripcion"] for m in indicadores)
            if meses:
                etiqueta += " (" + clima.nombres_meses(meses) + ")"
        filas.append(dict(numero=v.numero, puesto=puesto, nombre=fuentes[v.numero], indicador=etiqueta,
                          peso=v.peso, estado="cargada", por_que=v.por_que,
                          datos_a_buscar=[], indicadores=indicadores))
    return dict(modelo="inkling-2-mini", seleccion_directa=True, fuentes_revisadas=len(fuentes),
                indicadores_en_catalogo=sum(len(c) for c in dic.values()), recomendaciones=filas,
                fuentes=[f["nombre"] for f in filas], perfil_resumen=plan.perfil_resumen,
                regiones=plan.regiones, faltan_regiones=plan.faltan_regiones)


def planificar_comparacion(descripcion, *, candidato=None, usar_selector_local=True, incluir_santiago=False):
    from .recomendador import catalogo

    if candidato is None:
        return seleccionar_diez(descripcion, incluir_santiago)
    # Las evaluaciones históricas de 15 fuentes mantienen su propio protocolo.
    indice = indice_web(ARCHIVO, ARCHIVO.stat().st_mtime_ns, CASOS_CLIMA.stat().st_mtime_ns)
    ejemplos = []
    for _, caso in cercanos(indice, {"descripcion_proyecto": descripcion})[:2]:
        nombres = {v["id"]: v["indicador"] for v in caso["inputs"]["vectores_candidatos"]}
        ejemplos.append(dict(proyecto=caso["inputs"]["descripcion_proyecto"],
            prioridades=[(nombres[e["id_vector"]], e["peso_pct"]) for e in caso["outputs"]["evaluaciones"]
                         if e["peso_pct"] > 0]))
    if candidato:
        ruta = ARCHIVO.with_name("pruebas_15_vectores.jsonl")
        planes = indice_planes(ruta, ruta.stat().st_mtime_ns)
        for _, caso in cercanos(planes, {"descripcion_proyecto": descripcion})[:2]:
            ejemplos.append(dict(proyecto=caso["inputs"]["descripcion_proyecto"],
                vectores=[{k:v[k] for k in ("numero","clave","peso","sentido")} for v in caso["outputs"]["vectores"]]))
    df = catalogo()
    diccionario = vectores.leer_diccionario()
    fuentes = {n: harness.etiqueta_fila(df.loc[n]) for n in diccionario}
    propuesta_local = []
    if usar_selector_local:
        from .selector_local import sugerencia
        propuesta_local = sugerencia(descripcion, diccionario)
    disponibles = [dict(numero=n, fuente=fuentes[n], indicadores={k: f["descripcion"] for k, f in claves.items()})
                   for n, claves in diccionario.items()]
    from ..comunas import LISTA_COMUNAS, leer_lista_comunas
    regiones = [nombre for nombre, _ in leer_lista_comunas(LISTA_COMUNAS.read_text(encoding="utf8"))]
    prompt = ChatPromptTemplate.from_messages([
        ("system", CRITERIO_CLIMA + "Para restricciones geográficas explícitas usa los nombres exactos de {regiones}. "
         "Devuelve regiones vacías para una búsqueda nacional. Un lugar citado solo como antecedente no restringe la búsqueda. "
         "Si la empresa quiere comparar dos regiones pero no indica cuáles, marca faltan_regiones. "
         "Eres Inkling V2, analista territorial. Elige exactamente 15 fuentes distintas del "
         "catálogo disponible. Para cada fuente escoge su indicador más pertinente para este proyecto. "
         "Determina meses_operacion por la temporada efectiva del proyecto, en orden y sin duplicados. "
         "Los meses explícitos prevalecen; incluye ambos extremos de un intervalo aunque cruce diciembre. "
         "En Chile verano = [12,1,2], otoño = [3,4,5], invierno = [6,7,8], primavera = [9,10,11]. "
         "Si opera todo el año o no se indica temporada, usa []. Para ARClim el servidor calcula la "
         "variable seleccionada con los datos diarios de esos meses. Explica el efecto en el proyecto. "
         "Copia numero y clave exactos. Asigna pesos enteros positivos que sumen 100 según su importancia. "
         "Indica si un valor mayor o menor favorece al proyecto y justifica brevemente la dirección y el peso. "
         "{alcance} El servidor calculará el ranking. "
         "Ejemplos de ponderación V2: {ejemplos}"),
        ("human", "Proyecto: {descripcion}\nPropuesta del selector local para este proyecto: {propuesta_local}. "
         "Úsala como punto de partida y ajusta las prioridades según los requisitos del proyecto.\nCatálogo disponible: {catalogo}\nCorrecciones: {errores}")])
    modelo = harness.crear_modelo("openai:inkling-2-mini")
    cadena = harness.cadena_estructurada(prompt, modelo, PlanProyecto, "plan_comparacion_v2")
    alcance = ("La Región Metropolitana también es elegible." if incluir_santiago else "Excluye la Región Metropolitana.")
    entrada = dict(descripcion=descripcion, alcance=alcance, propuesta_local=json.dumps(propuesta_local,ensure_ascii=False), regiones=json.dumps(regiones,ensure_ascii=False), ejemplos=json.dumps(ejemplos, ensure_ascii=False),
                   catalogo=json.dumps(disponibles, ensure_ascii=False), errores="")
    for _ in range(2):
        try:
            plan = cadena.invoke(entrada)
        except harness.ErrorModelo as exc:
            entrada["errores"] = "Devuelve exactamente 15 vectores con todos los campos requeridos."
            ultimo_error = exc
            continue
        numeros = {v.numero for v in plan.vectores}
        if (set(plan.regiones).issubset(regiones) and len(numeros) == 15 and sum(v.peso for v in plan.vectores) == 100 and
                all(v.clave in diccionario.get(v.numero, {}) and v.por_que.strip() for v in plan.vectores)):
            break
        ultimo_error = ValueError("Plan con identificadores o pesos inválidos")
        entrada["errores"] = ("La selección anterior tenía fuentes repetidas, claves ajenas a la fuente, "
                              "motivos vacíos o pesos que no sumaban 100. Revisa cada par y la suma.")
    else:
        raise harness.ErrorModelo("Inkling V2 no devolvió 15 vectores válidos con ponderaciones.") from ultimo_error
    filas = [dict(numero=v.numero, puesto=i, nombre=fuentes[v.numero], peso=v.peso, estado="cargada",
                 indicador=diccionario[v.numero][v.clave]["descripcion"], por_que=v.por_que, datos_a_buscar=[],
                 indicadores=[dict(clave=v.clave, sentido=v.sentido, por_que=v.por_que)])
             for i, v in enumerate(sorted(plan.vectores, key=lambda v: -v.peso), 1)]
    medidas = clima.indicadores_exterior(descripcion)
    if medidas and all(i["clave"] in diccionario.get(107,{}) for i in medidas):
        filas = clima.ponderar_exterior(filas, medidas)
        for puesto,fila in enumerate(filas,1):
            fila["puesto"] = puesto
            if fila["numero"] == 107:
                fila.update(nombre=fuentes[107], estado="cargada", datos_a_buscar=[],
                            por_que="Las condiciones exteriores aportan en conjunto un 6 % al ajuste del proyecto.")
    meses = list(dict.fromkeys(plan.meses_operacion))
    for fila in filas:
        if fila["numero"] != 107:
            continue
        etiquetas = []
        for ind in fila["indicadores"]:
            if meses and len(meses) < 12:
                if ind["clave"] == "tmax_media_verano_c":
                    ind["clave"] = "tmax_media_anual_c"
                ind["meses"] = meses
                etiquetas.append(clima.descripcion_temporada(ind["clave"], diccionario[107][ind["clave"]], meses))
            else:
                etiquetas.append(diccionario[107][ind["clave"]]["descripcion"])
        fila["indicador"] = " · ".join(etiquetas)
    return dict(modelo="inkling-2-mini", ejemplos_consultados=len(ejemplos), perfil_resumen=plan.perfil_resumen, recomendaciones=filas, regiones=plan.regiones, faltan_regiones=plan.faltan_regiones,
                fuentes=[f["nombre"] for f in filas], como_comparar=alcance)
