"""Entrena y valida los dos selectores sin invocar servicios externos."""
import hashlib
import json
import math
from statistics import mean

from django.core.management.base import BaseCommand
from community_match.ia.selector_local import DIRECTORIO, Selector, cargar, plan, sugerencia
from community_match.ia.vectores import leer_diccionario


class Command(BaseCommand):
    help = "Entrena con CPU o consulta los modelos guardados sin usar servicios de pago."

    def add_arguments(self, parser):
        parser.add_argument("--descripcion", help="Solo inferencia local sobre una descripción.")

    def handle(self, **opts):
        dic = leer_diccionario()
        if opts["descripcion"]:
            ruta = DIRECTORIO/"indicadores.npz"
            scores = cargar(ruta,ruta.stat().st_mtime_ns).predecir(opts["descripcion"])
            salida = {"indicadores_v2":sorted(scores,key=scores.get,reverse=True)[:10],
                      "vectores":sugerencia(opts["descripcion"],dic)}
            self.stdout.write(json.dumps(salida,ensure_ascii=False,indent=2))
            return
        DIRECTORIO.mkdir(exist_ok=True)
        informe = {}
        for tipo,archivo in [("indicadores","community_match_5000_completo.jsonl"),("planes","pruebas_15_vectores.jsonl")]:
            ruta = DIRECTORIO.parent/archivo
            textos, objetivos, validacion = [], [], []
            with ruta.open(encoding="utf-8-sig") as f:
                for linea in f:
                    r = json.loads(linea)
                    split = r["metadata"]["split"]
                    if split == "validacion":
                        validacion.append(r)
                    if split != "entrenamiento":
                        continue
                    textos.append(r["inputs"]["descripcion_proyecto"])
                    if tipo == "planes":
                        objetivos.append({json.dumps([v["numero"],v["clave"],v["sentido"]]):v["peso"] for v in r["outputs"]["vectores"]})
                    else:
                        objetivos.append({v["id_vector"]:v["peso_pct"] for v in r["outputs"]["evaluaciones"]})
            modelo = Selector.entrenar(textos,objetivos)
            destino = DIRECTORIO/(tipo+".npz")
            modelo.guardar(destino)
            modelo = cargar(destino,destino.stat().st_mtime_ns)
            recall, ndcg, exactas = [], [], []
            for r in validacion:
                scores = modelo.predecir(r["inputs"]["descripcion_proyecto"])
                if tipo == "planes":
                    gold = {v["numero"]:v for v in r["outputs"]["vectores"]}
                    pred = plan(scores,dic)
                    orden = [f["numero"] for f in pred]
                    ganancias = {n:v["peso"] for n,v in gold.items()}
                    esperado = set(gold)
                    exactas.append(sum(n in gold and all(f[k]==gold[n][k] for k in ("clave","sentido"))
                                       for f,n in zip(pred,orden))/15)
                else:
                    gold = {v["id_vector"]:v for v in r["outputs"]["evaluaciones"]}
                    orden = sorted(gold,key=lambda k:(-scores.get(k,0),k))[:10]
                    esperado = set(sorted(gold,key=lambda k:(-gold[k]["peso_pct"],-gold[k]["relevancia"],k))[:10])
                    ganancias = {k:2**v["etiqueta_humana"]-1 for k,v in gold.items()}
                recall.append(len(set(orden)&esperado)/len(esperado))
                def dcg(ids):
                    return sum(ganancias.get(k,0)/math.log2(i+2) for i,k in enumerate(ids))
                ideal = dcg(sorted(ganancias,key=ganancias.get,reverse=True)[:len(orden)])
                ndcg.append(dcg(orden)/ideal if ideal else 1.)
            informe[tipo] = {"entrenamiento":len(textos),"validacion":len(validacion),"sha256_datos":hashlib.sha256(ruta.read_bytes()).hexdigest(),
                "precision_15" if tipo=="planes" else "recall_10":mean(recall),"ndcg":mean(ndcg)}
            if exactas:
                informe[tipo]["fuente_clave_sentido_15"]=mean(exactas)
        resumen=json.dumps(informe,ensure_ascii=False,indent=2)
        (DIRECTORIO/"validacion.json").write_text(resumen+"\n",encoding="utf8")
        self.stdout.write(resumen)

