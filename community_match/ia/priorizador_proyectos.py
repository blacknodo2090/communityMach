"""Prioridades sugeridas por un regresor local. Inkling decide el plan definitivo."""
import json
import re
import unicodedata
from collections import Counter
from functools import lru_cache
from pathlib import Path

import numpy as np

MODELO = Path(__file__).with_name("evaluacion") / "prioridades_2000.npz"
MODELO_INDIVIDUAL = MODELO.with_name("prioridades_codex_individuales.npz")


def terminos(texto):
    limpio = unicodedata.normalize("NFKD", texto.casefold()).encode("ascii", "ignore").decode()
    palabras = re.findall("[a-z0-9]+", limpio)
    return Counter(palabras + [" ".join(par) for par in zip(palabras, palabras[1:])])


def representar(texto, vocabulario, idf):
    fila = np.zeros(len(vocabulario))
    for termino, cuenta in terminos(texto).items():
        if termino in vocabulario:
            i = vocabulario[termino]
            fila[i] = (1 + np.log(cuenta))*idf[i]
    return fila / max(1., np.linalg.norm(fila))


def seleccionar_pesos(etiquetas, pesos):
    fuentes = set()
    resultado = []
    for i in np.argsort(-pesos):
        numero,clave = etiquetas[i].split("/",1)
        if pesos[i] < 2 or numero in fuentes:
            continue
        fuentes.add(numero)
        resultado.append([int(numero),clave,round(float(pesos[i]),1)])
        if len(resultado)==10:
            break
    return resultado


@lru_cache(maxsize=1)
def cargar(ruta, version):
    with np.load(ruta, allow_pickle=False) as m:
        modelo = dict(vocabulario={p:i for i,p in enumerate(m["terminos"].tolist())},
                      idf=m["idf"], coef=m["coef"], sesgo=m["sesgo"], etiquetas=m["etiquetas"].tolist())
        if "ejemplos" in m.files:
            modelo.update(ejemplos=m["ejemplos"].tolist(), entradas=m["entradas"])
        return modelo


def orientar(descripcion, *, ruta=None):
    if ruta is None:
        ruta = MODELO_INDIVIDUAL if MODELO_INDIVIDUAL.is_file() else MODELO
        if not ruta.is_file():
            return [], None
    modelo = cargar(ruta, ruta.stat().st_mtime_ns)
    fila = representar(descripcion, modelo["vocabulario"], modelo["idf"])
    if not fila.any():
        return [], None
    pesos = fila @ modelo["coef"] + modelo["sesgo"]
    sugerencias = seleccionar_pesos(modelo["etiquetas"], pesos)
    ejemplo = None
    if "entradas" in modelo:
        afinidades = modelo["entradas"] @ fila.astype(np.float32)
        vecino = int(np.argmax(afinidades))
        if afinidades[vecino] >= 0.35:
            ejemplo = json.loads(modelo["ejemplos"][vecino])
    return sugerencias, ejemplo


def sugerir(descripcion):
    return orientar(descripcion)[0]
