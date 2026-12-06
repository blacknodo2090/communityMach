"""Ranking reproducible de comunas usando exclusivamente observaciones cargadas."""
import json
import math
from collections import defaultdict
from fractions import Fraction
from itertools import groupby
from statistics import mean

from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel

from ..comunas import fuera_de_santiago
from ..models import Comuna, DatoComunal
from . import chile_hub, clima, harness, meteo_match, vectores


def cargar_observaciones(fuentes, *, incluir_santiago=False, regiones=()):
    dic = vectores.leer_diccionario()
    criterios = {}
    for fuente in fuentes:
        for ind in fuente["indicadores"]:
            par = (fuente["numero"], ind["clave"])
            if par[0] == meteo_match.FUENTE:
                desc, unidad = meteo_match.MEDIDAS[par[1]]
                tramos = meteo_match.intervalos(ind.get("meses"))
                periodo = ", ".join(f"{a.isoformat()} a {b.isoformat()}" for a,b in tramos)
                criterios[par] = dict(ind, fuente=par[0], nombre=fuente["nombre"], unidad=unidad,
                                      anio=periodo, descripcion=desc)
                continue
            ficha = dic.get(par[0], {}).get(par[1])
            if ficha and ind["sentido"] in ("mayor", "menor"):
                criterios[par] = dict(ind, fuente=par[0], nombre=fuente["nombre"],
                                      unidad=ficha["unidad"], anio=ficha["anio"], descripcion=ficha["descripcion"])
                if par[0] == 107 and ind.get("meses"):
                    criterios[par].update(descripcion=clima.descripcion_temporada(par[1], ficha, ind["meses"]),
                        unidad=ficha["unidad"].replace("/año", "/temporada"))
    hub = chile_hub.consultar()
    nombres = {}
    series = defaultdict(list)
    resueltos = defaultdict(set)
    faltantes = defaultdict(list)
    if criterios:
        universo = Comuna.objects.all() if incluir_santiago else fuera_de_santiago(Comuna.objects.all())
        if regiones:
            universo = universo.filter(region__nombre__in=regiones)
        comunas = list(universo.values_list("id", "codigo_cut", "nombre", "region__nombre"))
        for cid, cut, nombre, region in comunas:
            nombres[cid] = (nombre, region)
        web = [clave for numero, clave in criterios if numero == meteo_match.FUENTE]
        if web:
            meses = criterios[meteo_match.FUENTE, web[0]].get("meses")
            web_datos = meteo_match.consultar(comunas, web, meteo_match.intervalos(meses))
            for cid, medidas in web_datos.items():
                for clave, valor in medidas.items():
                    series[meteo_match.FUENTE, clave].append((valor, cid, dict(origen="Open-Meteo", url="https://open-meteo.com/en/docs/historical-weather-api")))
        for par, criterio in criterios.items():
            if par[0] == meteo_match.FUENTE:
                continue
            serie = hub.get(f"{par[0]}/{par[1]}")
            if criterio.get("meses"):
                serie = hub.get(f"{par[0]}/{par[1]}/meses/" + ",".join(map(str, sorted(criterio["meses"]))))
            if serie and serie["anio"] == criterio["anio"]:
                meta = {"origen":"chile-hub", "url":serie["url"]}
                for cid, cut, _, _ in comunas:
                    valor = serie["valores"].get(cut)
                    if type(valor) in (int, float) and math.isfinite(valor):
                        series[par].append((valor, cid, meta))
                        resueltos[par].add(cid)
            if len(resueltos[par]) < len(comunas):
                faltantes[par[0]].append(par[1])
    for numero, claves in faltantes.items():
        pendientes = set().union(*(nombres.keys() - resueltos[numero, clave] for clave in claves))
        registros = DatoComunal.objects.filter(estado=DatoComunal.Estado.CARGADO, nivel="comuna",
            fuente__numero=numero, comuna_id__in=pendientes).values_list("comuna_id", "datos")
        for cid, datos in registros.iterator():
            for clave in claves:
                meses = criterios[numero, clave].get("meses")
                valor = clima.valor_temporada(datos, clave, meses) if meses else datos.get(clave)
                if cid not in resueltos[numero, clave] and type(valor) in (int, float) and math.isfinite(valor):
                    meta = dict(datos.get("_meta", {}), origen="Base local")
                    series[numero, clave].append((valor, cid, meta))

    return criterios, dict(series), nombres


def comparar(fuentes, *, instantanea=None, regiones=(), pesos_fijos=False):
    criterios, series, nombres = instantanea if instantanea is not None else cargar_observaciones(fuentes)
    permitidas = {cid for cid, (_, region) in nombres.items() if not regiones or region in regiones}
    evidencia = defaultdict(dict)
    activos = defaultdict(list)
    lideres = []
    for par, criterio in criterios.items():
        serie = sorted((fila for fila in series.get(par, ()) if fila[1] in permitidas), key=lambda t: t[0], reverse=criterio["sentido"] == "mayor")
        if len(serie) < 2 or serie[0][0] == serie[-1][0]:
            continue
        activos[par[0]].append(par)
        anterior = 0
        for valor, grupo in groupby(serie, key=lambda t: t[0]):
            bloque = list(grupo)
            puntos = 100 * (1 - (anterior + (len(bloque)-1)/2) / (len(serie)-1))
            if anterior == 0:
                lideres.append(dict(fuente=par[0], clave=par[1], unidad=criterio["unidad"],
                    sentido=criterio["sentido"], valor=valor, comparadas=len(serie),
                    comunas=sorted(nombres[cid][0] for _, cid, _ in bloque)))
            for _, cid, meta in bloque:
                evidencia[cid][par] = dict(valor=valor, puntos=puntos, puesto=anterior+1,
                    comparadas=len(serie), origen=meta["origen"], url=meta.get("url"), nota=meta.get("nota"),
                    anio=(meta.get("años") or {}).get(par[1], criterio["anio"]))
            anterior += len(bloque)

    pesos = {f["numero"]: f["peso"] for f in fuentes}
    total_pesos = sum(pesos.values())
    ranking = []
    for cid, observaciones in evidencia.items():
        medias = {}
        cobertura = Fraction()
        for numero, pares in activos.items():
            valores = [observaciones[p]["puntos"] for p in pares if p in observaciones]
            if valores:
                medias[numero] = mean(valores)
                cobertura += pesos[numero] * Fraction(len(valores), len(pares))
        peso_con_datos = sum(pesos[n] for n in medias)
        denominador = total_pesos if pesos_fijos else peso_con_datos
        puntos = sum(pesos[n] * media for n, media in medias.items()) / denominador
        ranking.append((puntos, cobertura, cid, medias, peso_con_datos))
    ranking.sort(key=lambda t: (-round(t[0], 10), -t[1], nombres[t[2]], t[2]))
    mejores = []
    for puesto, (puntos, cobertura, cid, medias, peso_con_datos) in enumerate(ranking[:8], 1):
        desglose = []
        for f in fuentes:
            numero = f["numero"]
            media = medias.get(numero)
            peso_efectivo = 100 * pesos[numero] / (total_pesos if pesos_fijos else peso_con_datos) if media is not None else 0
            desglose.append(dict(numero=numero, puesto=f["puesto"], nombre=f["nombre"], peso=pesos[numero],
                peso_efectivo=peso_efectivo, puntaje=media,
                aporte=media * peso_efectivo / 100 if media is not None else None))
        mejores.append(dict(id=cid, nombre=nombres[cid][0], region=nombres[cid][1], puesto=puesto,
            puntaje=round(puntos, 3), cobertura=round(float(100*cobertura/total_pesos), 2), vectores=desglose,
            evidencia=[dict(criterios[p], **{k:v for k,v in evidencia[cid].get(p, {}).items() if k != "anio"},
                            periodo=evidencia[cid].get(p, {}).get("anio", criterios[p]["anio"]))
                       for pares in activos.values() for p in pares]))
    faltas_web = [c["descripcion"] for par,c in criterios.items() if par[0] == meteo_match.FUENTE and
                  len({fila[1] for fila in series.get(par, ())} & permitidas) < len(permitidas)]
    aviso = ("Cobertura incompleta de Open-Meteo para " + ", ".join(faltas_web) + ". Consulta la cobertura de cada comuna.") if faltas_web else ""
    return dict(aviso=aviso, comunas=mejores[:5], finalistas=[dict(id=c["id"], puesto=c["puesto"], puntaje=c["puntaje"]) for c in mejores], lideres=lideres, comparadas=len(ranking), fuentes_utilizadas=list(activos),
                indicadores_utilizados=sum(map(len, activos.values())))


class MotivoComuna(BaseModel):
    id: int
    explicacion: str


class Lectura(BaseModel):
    comunas: list[MotivoComuna]


def explicar(descripcion, ranking):
    """El modelo recibe el orden ya resuelto y únicamente sus observaciones medidas."""
    filas = []
    for comuna in ranking:
        medidas = sorted((e for e in comuna["evidencia"] if "valor" in e), key=lambda e: -e["puntos"])
        destacadas = medidas if len(medidas) <= 6 else medidas[:4] + medidas[-2:]
        for medida in medidas:
            if medida["fuente"] == 107 and medida not in destacadas:
                destacadas.append(medida)
        datos = [dict(fuente=e["fuente"], clave=e["clave"], valor=e["valor"], unidad=e["unidad"],
                      periodo=e["periodo"], meses=e.get("meses"), sentido=e["sentido"], puesto_indicador=e["puesto"],
                      comunas_medidas=e["comparadas"], motivo=e["por_que"])
                 for e in destacadas]
        filas.append(dict(id=comuna["id"], nombre=comuna["nombre"], puesto=comuna["puesto"],
                          puntaje=comuna["puntaje"], cobertura=comuna["cobertura"], vectores=comuna["vectores"], indicadores=datos))
    prompt = ChatPromptTemplate.from_messages([
        ("system", "Explica en español en dos frases por comuna qué aspectos medidos favorecen el proyecto "
         "según el aporte ponderado de los vectores y qué limitación de cobertura importa. Usa solo la evidencia recibida. No alteres los puestos, no "
         "atribuyas causalidad, rentabilidad ni demanda garantizada. Si citas clima, identifica su período histórico. Devuelve cada id una vez."),
        ("human", "Proyecto: {proyecto}\nRanking calculado por el servidor: {evidencia}")])
    modelo = harness.crear_modelo("openai:inkling-2-mini", "analisis")
    cadena = harness.cadena_estructurada(prompt, modelo, Lectura, "explicacion_comunas")
    lectura = cadena.invoke(dict(proyecto=descripcion, evidencia=json.dumps(filas, ensure_ascii=False)))
    textos = {c.id: c.explicacion.strip() for c in lectura.comunas}
    if len(lectura.comunas) != len(filas) or textos.keys() != {c["id"] for c in filas} or not all(textos.values()):
        raise harness.ErrorModelo("La explicación no corresponde a las comunas calculadas.")
    return textos

