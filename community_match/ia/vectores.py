"""Reordena fuentes evaluadas y valida la selección contra su vocabulario local."""
import json
import re
from pathlib import Path
from typing import Literal

from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field, ValidationError

from . import chile_hub, harness


DICCIONARIO = Path(__file__).with_name("diccionario_indicadores.json")


class IndicadorElegido(BaseModel):
    sentido: Literal["mayor", "menor", "contexto"]
    clave: str
    por_que: str


class FuenteRecomendada(BaseModel):
    peso: int = Field(ge=1, le=100, strict=True, description="Importancia relativa: 100 para el vector principal; 50 si importa la mitad. El puesto es otro campo.")
    numero: int
    puesto: int
    por_que: str
    estado: Literal["cargada", "pendiente_de_carga"]
    indicadores: list[IndicadorElegido]
    datos_a_buscar: list[str]


class RecomendacionVectores(BaseModel):
    perfil_resumen: str
    fuentes: list[FuenteRecomendada]
    como_comparar: str


PROMPT = ChatPromptTemplate.from_messages([
    ("system", "Asesora a una empresa que compara comunas chilenas. Usa exclusivamente las candidatas "
     "y las claves de cada fuente. Ordena exactamente {cantidad} fuentes distintas por utilidad, "
     "con puestos consecutivos desde 1. Justifica cada elección. Para una fuente cargada elige "
     "entre 2 y 6 indicadores (uno si solo hay uno), explica su utilidad concreta y deja "
     "datos_a_buscar vacío. Para cada indicador asigna sentido mayor o menor si ese valor favorece "
     "el proyecto y justifica esa dirección en por_que. Usa contexto para tamaños de muestra, "
     "categorías, incertidumbre o si no hay una dirección defendible. Para una pendiente, deja indicadores vacío y especifica variables "
     "concretas a buscar. Explica cómo comparar comunas considerando año, cobertura y nivel "
     "territorial. Asigna a cada vector un peso entero de importancia para este proyecto de 1 a 100. "
     "Da 100 al vector más importante, 50 si otro importa la mitad y 10 si importa una décima parte. Ordena por peso decreciente y justifica su importancia relativa. Los pesos son relativos, no necesitan sumar 100. No inventes valores ni comunas ganadoras. Responde en español."),
    ("human", "Perfil: {perfil}\nCandidatas e indicadores: {candidatas}\nCorrecciones: {errores}"),
])


def leer_diccionario():
    por_fuente = {}
    for ficha in json.loads(DICCIONARIO.read_text(encoding="utf-8")):
        por_fuente.setdefault(ficha["fuente"], {})[ficha["clave"]] = ficha
    serie = chile_hub.consultar().get("29/nacimientos_2023")
    if serie:
        por_fuente.setdefault(29, {})["nacimientos_2023"] = dict(fuente=29, clave="nacimientos_2023",
            descripcion="Nacimientos registrados por comuna de residencia en 2023, publicados por INE vía chile-hub.",
            unidad="nacimientos", anio=2023, nivel="comuna", mejor_si="depende", cobertura=len(serie["valores"]))
    return por_fuente


def preseleccionar(df, evaluaciones, diccionario, bono, limite=30):
    orden = sorted(evaluaciones, key=lambda n: (
        -(evaluaciones[n].puntuacion + (bono if n in diccionario else 0)), n))
    candidatas = {}
    for numero in orden[:limite]:
        ev = evaluaciones[numero]
        candidatas[numero] = dict(numero=numero, nombre=harness.etiqueta_fila(df.loc[numero]),
            puntuacion=ev.puntuacion, utilidad=ev.uso, motivo=ev.justificacion, variables=[m.variable for m in ev.mide],
            estado="cargada" if numero in diccionario else "pendiente_de_carga",
            indicadores=diccionario.get(numero, {}))
    return candidatas


def problema(fuente, candidata):
    if candidata is None:
        return "fuente fuera de la preselección"
    if fuente.estado != candidata["estado"] or not fuente.por_que.strip():
        return "estado incorrecto o motivo vacío"
    if fuente.estado == "pendiente_de_carga":
        if fuente.indicadores or not fuente.datos_a_buscar or not all(x.strip() for x in fuente.datos_a_buscar):
            return "especifica datos a buscar y deja indicadores vacío"
    else:
        claves = [i.clave for i in fuente.indicadores]
        disponibles = candidata["indicadores"]
        if not min(2, len(disponibles)) <= len(claves) <= 6 or fuente.datos_a_buscar:
            return "cantidad de indicadores incorrecta o datos_a_buscar no vacío"
        if len(set(claves)) != len(claves) or set(claves) - disponibles.keys():
            return "claves repetidas o ajenas al diccionario de la fuente"
        if not all(i.por_que.strip() for i in fuente.indicadores):
            return "explica cada indicador"


def completar(c, puesto, perfil):
    fichas = c["indicadores"].values()
    contexto = " ".join([perfil.resumen, c["utilidad"], *c["variables"]]).casefold()
    palabras = set(re.findall(r"\w{4,}", contexto))
    def afinidad(ficha):
        terminos = set(re.findall(r"\w{4,}", ficha["descripcion"].casefold()))
        return (-len(terminos & palabras), -ficha["cobertura"], ficha["clave"])
    elegidas = sorted(fichas, key=afinidad)[:2]
    return FuenteRecomendada(peso=max(1, c["puntuacion"]), numero=c["numero"], puesto=puesto, estado=c["estado"],
        por_que=c["motivo"] or c["utilidad"] or c["nombre"],
        indicadores=[IndicadorElegido(sentido="contexto", clave=f["clave"], por_que=f["descripcion"] + " " + c["utilidad"])
                     for f in elegidas],
        datos_a_buscar=[] if elegidas else c["variables"] or [c["utilidad"] or c["nombre"]])


def seleccionar(perfil, candidatas, cadena, cantidad=15, *, traza=None):
    if len(candidatas) < cantidad:
        raise harness.ErrorModelo("No hay suficientes fuentes evaluadas para completar la selección.")
    entradas = dict(perfil=perfil.model_dump_json(), cantidad=cantidad,
                    candidatas=json.dumps(list(candidatas.values()), ensure_ascii=False))
    conservadas = {}
    pesos_validados = {}
    errores = []
    resumen = perfil.resumen
    guia = "Compara indicadores del mismo período y nivel territorial. Revisa su cobertura antes de ordenar las comunas."
    for intento in range(2):
        try:
            respuesta = cadena.invoke(dict(entradas, errores="; ".join(errores) or "ninguna"))
        except (harness.ErrorModelo, ValidationError) as exc:
            errores = [str(exc)[:1200]]
            continue
        if traza is not None:
            traza.registrar_seleccion(respuesta)
        errores = []
        validas = {}
        if len(respuesta.fuentes) != cantidad:
            errores.append(f"Se esperaban {cantidad} fuentes.")
        if not respuesta.perfil_resumen.strip() or not respuesta.como_comparar.strip():
            errores.append("Completa el resumen y la guía de comparación.")
        resumen = respuesta.perfil_resumen.strip() or resumen
        guia = respuesta.como_comparar.strip() or guia
        for puesto, f in enumerate(respuesta.fuentes, 1):
            error = problema(f, candidatas.get(f.numero))
            if error or f.numero in validas or f.puesto != puesto or puesto > cantidad:
                errores.append(f"Fuente {f.numero}: {error or 'fuente duplicada o puesto incorrecto'}")
            else:
                validas[f.numero] = f
        pesos_coherentes = (respuesta.fuentes and respuesta.fuentes[0].peso == 100 and
                            all(a.peso >= b.peso for a, b in zip(respuesta.fuentes, respuesta.fuentes[1:])))
        if pesos_coherentes:
            pesos_validados.update({n: f.peso for n, f in validas.items()})
        else:
            errores.append("El primer vector debe pesar 100. Los siguientes deben pesar igual o menos. Distingue peso y puesto.")
        if not errores:
            if traza is not None:
                traza.valida_al_primer_intento = intento == 0 and traza.llamadas_seleccion == 1
            return respuesta
        conservadas = {**validas, **{n:f for n,f in conservadas.items() if n not in validas}}
    for numero, candidata in candidatas.items():
        if len(conservadas) >= cantidad:
            break
        if numero not in conservadas:
            conservadas[numero] = completar(candidata, len(conservadas) + 1, perfil)
    elegidas = list(conservadas.values())[:cantidad]
    # Si no hay una escala final coherente para todos, usa las puntuaciones de la IA
    # en la etapa de catálogo, escaladas respecto al vector más relevante.
    if all(f.numero in pesos_validados for f in elegidas):
        pesos = pesos_validados
    else:
        pesos = {f.numero: max(1, candidatas[f.numero]["puntuacion"]) for f in elegidas}
    maximo = max(pesos[f.numero] for f in elegidas)
    elegidas = sorted((f.model_copy(update={"peso": max(1, round(100 * pesos[f.numero] / maximo))})
                       for f in elegidas), key=lambda f: -f.peso)
    fuentes = [f.model_copy(update={"puesto": i}) for i, f in enumerate(elegidas, 1)]
    return RecomendacionVectores(perfil_resumen=resumen, fuentes=fuentes, como_comparar=guia)

