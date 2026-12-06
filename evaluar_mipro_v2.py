"""Comparación V2 sobre el archivo de prioridades de chile-hub. Ver INFORME_MIPRO_V2.md."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import random
import time

import dspy
import requests
from dotenv import dotenv_values

SEED = 20261206
ROOT = Path(__file__).resolve().parent
OUT = ROOT / "datos-locales/experimento-mipro-v2-numerado"
OUT.mkdir(parents=True, exist_ok=True)
INICIAL = "Escoge para cada proyecto los diez indicadores candidatos más importantes, de mayor a menor prioridad para su objetivo."
CFG = dotenv_values(os.environ.get("CM_IA_ENV") or Path(os.environ["LOCALAPPDATA"]) / "CommunityMatch/ia.env")
URL = os.environ.get("LLM_BASE_URL") or CFG["LLM_BASE_URL"]
KEY = os.environ.get("LLM_API_KEY") or CFG["LLM_API_KEY"]


class Priorizar(dspy.Signature):
    """Escoge para cada proyecto los diez indicadores candidatos más importantes, de mayor a menor prioridad para su objetivo."""
    proyectos: list[dict] = dspy.InputField(desc="Proyectos independientes con sus propias listas de candidatos numerados desde cero.")
    ordenes: list[list[int]] = dspy.OutputField(desc="Una lista de diez índices distintos por proyecto, en el mismo orden de los proyectos.")


def cargar(ruta):
    filas = {"entrenamiento": [], "validacion": [], "test": []}
    familias = {}
    ids = set()
    for line in ruta.read_text(encoding="utf-8-sig").splitlines():
        r = json.loads(line)
        m, x = r["metadata"], r["inputs"]
        split = m["split"]
        familia = (m["tipo_proyecto"], m["objetivo"])
        assert familias.setdefault(familia, split) == split and m["id_caso"] not in ids
        ids.add(m["id_caso"])
        candidatos = sorted(x["vectores_candidatos"], key=lambda c:c["id"])
        etiquetas = sorted(r["outputs"]["evaluaciones"], key=lambda e:(-e["peso_pct"],-e["relevancia"],e["id_vector"]))
        claves = [c["id"] for c in candidatos]
        assert len(set(claves))==len(claves)==len(etiquetas) and set(claves)=={e["id_vector"] for e in etiquetas}
        filas[split].append((m, dict(proyecto=x["descripcion_proyecto"], candidatos=[f"{i}. {c['indicador']}" for i,c in enumerate(candidatos)]),
                             [claves.index(e["id_vector"]) for e in etiquetas[:10]]))
    grupos = {}
    for split, casos in filas.items():
        random.Random(SEED).shuffle(casos)
        lotes = [casos[i:i+5] for i in range(0,len(casos),5)]
        grupos[split] = [dspy.Example(proyectos=[x for _,x,_ in lote], ordenes=[y for _,_,y in lote],
                                      ids=[m["id_caso"] for m,_,_ in lote],
                                      familias=[m["tipo_proyecto"]+"|"+m["objetivo"] for m,_,_ in lote]).with_inputs("proyectos")
                         for lote in lotes]
    return grupos


TOOL = {"type":"function","function":{"name":"priorizar","description":"Entregar las prioridades de cada proyecto",
        "parameters":{"type":"object","properties":{"ordenes":{"type":"array","items":{"type":"array","items":{"type":"integer"}}}},
                      "required":["ordenes"]}}}


class Programa(dspy.Module):
    def __init__(self):
        super().__init__()
        self.selector = dspy.Predict(Priorizar)

    def forward(self, proyectos):
        demo = [dict(proyectos=d.proyectos, ordenes=d.ordenes) for d in self.selector.demos]
        regla = self.selector.signature.instructions
        sysmsg = (regla+"\nTrabaja por proyecto independientemente. Para cada proyecto devuelve los índices desde 0 "
                  "de sus diez candidatos más pertinentes, distintos y en orden de importancia. Respeta el orden de los proyectos.")
        if demo:
            sysmsg += "\nEjemplos resueltos: "+json.dumps(demo,ensure_ascii=False)
        mensajes = [{"role":"system","content":sysmsg},{"role":"user","content":json.dumps(proyectos,ensure_ascii=False)}]
        clave = hashlib.sha256(json.dumps(mensajes,ensure_ascii=False).encode()).hexdigest()
        archivo = OUT/(clave+".json")
        if archivo.exists():
            return dspy.Prediction(ordenes=json.loads(archivo.read_text()))
        validas = [[] for x in proyectos]
        for intento in range(3):
            try:
                resp = requests.post(URL.rstrip("/")+"/chat/completions",headers={"Authorization":"Bearer "+KEY},timeout=(10,120),
                                     json={"model":"inkling-2-mini","messages":mensajes,"tools":[TOOL],
                                           "tool_choice":{"type":"function","function":{"name":"priorizar"}},"max_tokens":18000,"reasoning_effort":"low"})
                resp.raise_for_status()
                m = resp.json()["choices"][0]["message"]
                raw=m["tool_calls"][0]["function"]["arguments"] if m.get("tool_calls") else m["content"]
                resultado=json.loads(raw)["ordenes"]
                if len(resultado)==len(proyectos):
                    for j,(orden,x) in enumerate(zip(resultado,proyectos)):
                        if isinstance(orden,list) and len(orden)==10 and all(type(i) is int and 0<=i<len(x["candidatos"]) for i in orden) and len(set(orden))==10:
                            validas[j]=orden
                if all(validas):
                    archivo.write_text(json.dumps(validas),encoding="utf8")
                    break
                mensajes.append({"role":"user","content":"Revisa cantidad de índices, duplicados y límites. Devuelve el lote completo corregido."})
            except (requests.RequestException,ValueError,KeyError,TypeError,IndexError) as exc:
                print("Reintento",intento+1,type(exc).__name__,flush=True)
                time.sleep(1+intento)
        return dspy.Prediction(ordenes=validas)


def metric(ej,pred,trace=None):
    return sum(len(set(a)&set(b)) for a,b in zip(ej.ordenes,pred.ordenes))/(10*len(ej.ordenes))


def estado(p):
    return dict(instruccion=p.selector.signature.instructions,ejemplos=[dict(proyectos=d.proyectos,ordenes=d.ordenes) for d in p.selector.demos])


def evaluar(p, lotes, nombre):
    def predecir(e):
        pred=p(proyectos=e.proyectos)
        return [dict(id=i,familia=f,referencia=a,prediccion=b,aciertos=len(set(a)&set(b)),valida=len(b)==10)
                for i,f,a,b in zip(e.ids,e.familias,e.ordenes,pred.ordenes)]
    filas=[]
    with ThreadPoolExecutor(max_workers=5) as pool:
        for lote in pool.map(predecir,lotes):
            filas.extend(lote)
            (OUT/(nombre+".json")).write_text(json.dumps(filas,ensure_ascii=False),encoding="utf8")
            print(nombre,len(filas),flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("modo",choices=["base","optimizar","prueba","contraste"])
    parser.add_argument("archivo",type=Path)
    args=parser.parse_args()
    g=cargar(args.archivo)
    p=Programa()
    if args.modo=="base":
        evaluar(p,g["test"],"base")
    elif args.modo=="optimizar":
        lm=dspy.LM("openai/inkling-2-mini",model_type="chat",api_base=URL,api_key=KEY,max_tokens=4500,num_retries=1)
        dspy.configure(lm=lm)
        m=dspy.MIPROv2(metric=metric,auto=None,num_candidates=3,num_threads=3,max_bootstrapped_demos=0,max_labeled_demos=1,seed=SEED)
        mejor=m.compile(p,trainset=g["entrenamiento"][:16],valset=g["validacion"][:6],num_trials=5,minibatch=False,
                        program_aware_proposer=False,data_aware_proposer=False,fewshot_aware_proposer=True)
        alternativas=[(item["score"],estado(item["program"])) for item in mejor.candidate_programs]
        salida=dict(seleccion=estado(mejor),validacion=[s for s,_ in alternativas],
                    alternativa=next((e for _,e in alternativas if e!=estado(p)),None))
        (OUT/"optimizacion.json").write_text(json.dumps(salida,ensure_ascii=False),encoding="utf8")
    else:
        resultado=json.loads((OUT/"optimizacion.json").read_text(encoding="utf8"))
        conf=resultado["seleccion" if args.modo=="prueba" else "alternativa"]
        if conf==estado(p):
            print("El optimizador retuvo la configuración base.")
            return
        p.selector.signature=p.selector.signature.with_instructions(conf["instruccion"])
        p.selector.demos=[dspy.Example(**d) for d in conf["ejemplos"]]
        evaluar(p,g["test"],args.modo)


if __name__=="__main__":
    main()
