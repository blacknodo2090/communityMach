"""Evaluación de la selección final y consumo de todas las etapas de Smart Match."""
import csv
import json
from collections import defaultdict
from math import log2
from threading import Lock

from langchain_core.callbacks import BaseCallbackHandler


def casos_aprobados(carpeta, conjunto, numeros, diccionario):
    casos = {}
    for linea in (carpeta / "casos.jsonl").read_text(encoding="utf-8-sig").splitlines():
        caso = json.loads(linea)
        if caso["id"] in casos:
            raise ValueError(f"ID repetido: {caso['id']}")
        casos[caso["id"]] = caso
    filas = defaultdict(list)
    with (carpeta / "casos_revision.csv").open(encoding="utf-8-sig", newline="") as archivo:
        lector = csv.DictReader(archivo, delimiter=";")
        campos = {"id", "conjunto", "puesto_revisado", "fuente_revisada",
                  "indicadores_revisados", "estado_revision_fila"}
        if not campos.issubset(lector.fieldnames or []):
            raise ValueError("Faltan columnas de revisión en la hoja CSV.")
        for fila in lector:
            cid = fila["id"]
            if cid not in casos or fila["conjunto"] != casos[cid]["conjunto"]:
                raise ValueError(f"ID o conjunto inconsistente en la hoja: {cid}")
            if fila["conjunto"] == conjunto:
                filas[cid].append(fila)

    seleccion = []
    cohorte = [c for c in casos.values() if c["conjunto"] == conjunto]
    for caso in cohorte:
        cid = caso["id"]
        grupo = filas[cid]
        if not grupo or any(f["estado_revision_fila"].strip().casefold()
                            not in {"aprobado", "aprobada"} for f in grupo):
            continue
        try:
            orden = sorted(grupo, key=lambda f: int(f["puesto_revisado"]))
            puestos = [int(f["puesto_revisado"]) for f in orden]
            if puestos != list(range(1, 16)):
                raise ValueError("se requieren los puestos 1 a 15 sin repetir")
            gold = {}
            for fila in orden:
                n = int(fila["fuente_revisada"])
                if n in gold or n not in numeros:
                    raise ValueError(f"fuente repetida o desconocida: {n}")
                texto = fila["indicadores_revisados"].strip()
                claves = [k.strip() for k in texto.split("|")] if texto else []
                disponibles = diccionario.get(n, {})
                if not (min(2, len(disponibles)) <= len(claves) <= 6
                        and len(set(claves)) == len(claves) and set(claves) <= disponibles.keys()):
                    raise ValueError(f"indicadores inválidos en la fuente {n}")
                gold[n] = claves
        except (TypeError, ValueError, AttributeError) as exc:
            raise ValueError(f"Revisión inválida de {cid}: {exc}") from exc
        seleccion.append((caso, gold))
    return len(cohorte), seleccion


class Traza(BaseCallbackHandler):
    """Los lotes paralelos comparten este contador durante una sola consulta."""
    def __init__(self, diccionario):
        self.diccionario = diccionario
        self.lock = Lock()
        self.llamadas_seleccion = 0
        self.llamadas = 0
        self.con_uso = 0
        self.tokens_entrada = self.tokens_salida = 0
        self.valida_al_primer_intento = False
        self.claves_inexistentes = 0

    def on_chat_model_start(self, serialized, messages, *, tags=None, **kwargs):
        with self.lock:
            self.llamadas += 1
            if "seleccion_vectores" in (tags or []):
                self.llamadas_seleccion += 1

    def on_llm_end(self, response, **kwargs):
        for lote in response.generations:
            if not lote:
                continue
            msg = getattr(lote[0], "message", None)
            uso = getattr(msg, "usage_metadata", None) or {}
            if "input_tokens" in uso and "output_tokens" in uso:
                with self.lock:
                    self.con_uso += 1
                    self.tokens_entrada += uso["input_tokens"]
                    self.tokens_salida += uso["output_tokens"]

    def registrar_seleccion(self, respuesta):
        for fuente in respuesta.fuentes:
            self.claves_inexistentes += sum(
                i.clave not in self.diccionario.get(fuente.numero, {}) for i in fuente.indicadores)


def puntuar(fuentes, gold):
    # Ganancia lineal: 15 al primer puesto revisado, 1 al último y 0 fuera del gold.
    ganancias = {n: 15-i for i, n in enumerate(gold)}
    ideal = sum(g / log2(i+2) for i, g in enumerate(ganancias.values()))
    dcg = 0
    aciertos = claves_correctas = claves_elegidas = 0
    for i, fuente in enumerate(fuentes[:15]):
        n = fuente["numero"]
        if n in gold:
            aciertos += 1
            dcg += ganancias[n] / log2(i+2)
            claves = {ind["clave"] for ind in fuente["indicadores"]}
            claves_elegidas += len(claves)
            claves_correctas += len(claves.intersection(gold[n]))
    return {"precision_15": aciertos / 15, "ndcg_15": dcg / ideal,
            "indicadores_correctos": claves_correctas, "indicadores_elegidos": claves_elegidas}


def resumir(filas):
    if not filas:
        return None
    n = len(filas)
    elegidos = sum(f["indicadores_elegidos"] for f in filas)
    completos = all(f["uso_completo"] for f in filas)
    return {
        "validez_sin_reintento": sum(f["valida_al_primer_intento"] for f in filas) / n,
        "claves_inexistentes": sum(f["claves_inexistentes"] for f in filas),
        "precision_15": sum(f["precision_15"] for f in filas) / n,
        "ndcg_15": sum(f["ndcg_15"] for f in filas) / n,
        "precision_indicadores": sum(f["indicadores_correctos"] for f in filas) / elegidos if elegidos else None,
        "segundos_promedio": sum(f["segundos"] for f in filas) / n,
        "segundos_maximos": max(f["segundos"] for f in filas),
        "consultas_sobre_90_s": sum(f["segundos"] > 90 for f in filas),
        "uso_completo": completos,
        "tokens_entrada_observados": sum(f["tokens_entrada_observados"] for f in filas),
        "tokens_salida_observados": sum(f["tokens_salida_observados"] for f in filas),
        "costo_estimado_usd": (sum(f["costo_estimado_usd"] for f in filas)
                               if all(f["costo_estimado_usd"] is not None for f in filas) else None),
    }

