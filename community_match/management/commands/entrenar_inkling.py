"""Importación reproducible y evaluación de Inkling con ejemplos sintéticos V2."""
import hashlib
import json
import math
import os
from collections import Counter
from time import perf_counter
from langchain_core.callbacks import get_usage_metadata_callback
from pathlib import Path
from uuid import uuid5

from django.core.management.base import BaseCommand, CommandError
from dotenv import load_dotenv
from langsmith import Client
from langsmith.schemas import ExampleCreate

from community_match.ia.indicadores_v2 import ARCHIVO, crear_objetivo, indice_entrenamiento, validar, planificar_comparacion
from community_match.ia import vectores


def metricas(outputs, reference_outputs):
    pred = {e["id_vector"]: e for e in (outputs or {}).get("evaluaciones", [])}
    ref = {e["id_vector"]: e for e in reference_outputs["evaluaciones"]}
    if pred.keys() != ref.keys():
        return {"validez": 0, "recall_10": 0.0, "ndcg_10": 0.0, "error_peso_pp": 100.0}
    def orden(dic):
        return sorted(dic, key=lambda k: (-dic[k]["peso_pct"], -dic[k]["relevancia"], k))[:10]
    esperado, obtenido = orden(ref), orden(pred)
    def dcg(ids):
        return sum((2**ref[k]["etiqueta_humana"]-1)/math.log2(i+2) for i,k in enumerate(ids))
    ideal = sorted(ref, key=lambda k: -ref[k]["etiqueta_humana"])[:10]
    return {"validez": 1, "recall_10": len(set(esperado)&set(obtenido))/len(esperado),
            "ndcg_10": dcg(obtenido)/dcg(ideal) if dcg(ideal) else 1.0,
            "error_peso_pp": sum(abs(pred[k]["peso_pct"]-ref[k]["peso_pct"]) for k in ref)/len(ref)}


class Command(BaseCommand):
    help = "Audita, importa y compara Inkling base y con ejemplos del conjunto de entrenamiento."

    def add_arguments(self, parser):
        parser.add_argument("accion", choices=["auditar", "importar", "evaluar"])
        parser.add_argument("--archivo", type=Path, default=ARCHIVO)
        parser.add_argument("--muestra", type=int, default=5)
        parser.add_argument("--esquema-por-id", action="store_true", help="Evalúa el candidato con identificadores obligatorios")
        parser.add_argument("--ejemplos", default="0,2",
                            help="Cantidades de ejemplos de entrenamiento a comparar, separadas por coma (0 = sin ejemplos)")

    def handle(self, *args, **op):
        path = op["archivo"]
        rows = [json.loads(l) for l in path.read_text(encoding="utf-8-sig").splitlines() if l.strip()]
        huella = hashlib.sha256(path.read_bytes()).hexdigest()
        planes = "vectores" in rows[0]["outputs"]
        dic = vectores.leer_diccionario() if planes else {}
        name = ("Community Match 15 vectores " if planes else "Community Match V2 ") + huella[:12]
        seen = set()
        split = Counter()
        for row in rows:
            m = row["metadata"]
            cid = m["id_caso"]
            if cid in seen or m["split"] not in {"entrenamiento","validacion","test"}:
                raise CommandError(f"Identidad o partición inválida: {cid}")
            seen.add(cid)
            split[m["split"]] += 1
            if planes:
                vs = row["outputs"]["vectores"]
                if (len(vs)!=15 or len({v["numero"] for v in vs})!=15 or sum(v["peso"] for v in vs)!=100
                    or any(v["clave"] not in dic.get(v["numero"],{}) or type(v["peso"]) is not int or v["peso"]<=0
                           or v["sentido"] not in {"mayor","menor"} for v in vs)):
                    raise CommandError(f"Plan inválido: {cid}")
            else:
                validar(row["inputs"], row["outputs"])
        self.stdout.write(f"{name}: {len(rows)} casos. {dict(split)}")
        if op["accion"] == "auditar":
            return
        config = Path(os.environ["LOCALAPPDATA"]) / "CommunityMatch"
        load_dotenv(config/"ia.env", override=False)
        key = os.getenv("LANGSMITH_API_KEY") or (config/"langsmith.key").read_text().strip()
        if key == os.getenv("LLM_API_KEY") or not key.startswith("ls"):
            raise CommandError("Se requiere una clave de LangSmith.")
        client = Client(api_key=key, api_url="https://api.smith.langchain.com")
        if op["accion"] == "importar" and not client.has_dataset(dataset_name=name):
            ds = client.create_dataset(name, description="Selección de indicadores. Referencias sintéticas sin revisión experta.", metadata={"sha256":huella})
        else:
            ds = client.read_dataset(dataset_name=name)
        def uid(row):
            return uuid5(ds.id, row["metadata"]["id_caso"])
        if op["accion"] == "importar":
            existentes = {e.id for e in client.list_examples(dataset_id=ds.id,select=["id"],exclude_default_fields=True)}
            nuevos = [ExampleCreate(id=uid(r), inputs=r["inputs"], reference_outputs=r["outputs"],
                      metadata=r["metadata"],split=[r["metadata"]["split"]]) for r in rows if uid(r) not in existentes]
            for i in range(0,len(nuevos),100):
                client.create_examples(dataset_id=ds.id, examples=nuevos[i:i+100])
            saved = client.read_dataset(dataset_id=ds.id)
            self.stdout.write(f"Dataset {ds.id}: {saved.example_count} ejemplos en LangSmith.")
            return

        train = [r for r in rows if r["metadata"]["split"]=="entrenamiento"]
        val = sorted((r for r in rows if r["metadata"]["split"]=="validacion"),
                     key=lambda r:hashlib.sha256(r["metadata"]["id_caso"].encode()).digest())
        if not 1 <= op["muestra"] <= len(val):
            raise CommandError("Tamaño de muestra fuera de rango.")
        ejemplos = list(client.list_examples(dataset_id=ds.id, example_ids=[uid(r) for r in val[:op["muestra"]]]))
        if len(ejemplos) != op["muestra"]:
            raise CommandError("Faltan ejemplos. Ejecuta importar.")
        modelo = os.getenv("MODELO","openai:inkling-2-mini")
        indice = indice_entrenamiento(train)
        def puntuar(outputs, referencia):
            if not planes:
                return metricas(outputs, referencia)
            gold = {v["numero"]:v for v in referencia["vectores"]}
            elegidas = (outputs or {}).get("recomendaciones",[])
            aciertos = [gold[f["numero"]] for f in elegidas if f["numero"] in gold]
            dcg = sum(gold.get(f["numero"],{}).get("peso",0)/math.log2(i+2) for i,f in enumerate(elegidas))
            ideal = sum(v["peso"]/math.log2(i+2) for i,v in enumerate(sorted(gold.values(),key=lambda v:-v["peso"])))
            return {"validez": int(len(elegidas)==15),"precision_15":len(aciertos)/15,"ndcg_15_peso":dcg/ideal,
                    "indicador_y_sentido_15":sum(any(v["clave"]==i["clave"] and v["sentido"]==i["sentido"]
                        for i in f["indicadores"]) for f in elegidas if (v:=gold.get(f["numero"])))/15}
        def evaluar(outputs, reference_outputs):
            return {"results": [{"key": k, "score": v} for k,v in puntuar(outputs, reference_outputs).items()]}

        variantes = [int(x) for x in str(op["ejemplos"]).split(",") if x.strip()]
        for k in variantes:
            nombre = f"Inkling-V2-{k}-ejemplos" if k else "Inkling-V2-base"
            if op["esquema_por_id"]:
                nombre += "-por-id"
            if planes:
                if path.resolve() != ARCHIVO.with_name("pruebas_15_vectores.jsonl").resolve() or k not in (0,2):
                    raise CommandError("Evalúa los planes del proyecto con 0 o 2 ejemplos adicionales.")
                objetivo = lambda inputs: planificar_comparacion(inputs["descripcion_proyecto"], candidato=bool(k),
                    usar_selector_local=bool(k) and os.getenv("CM_IA_USAR_SELECTOR_LOCAL") == "1")
            else:
                objetivo = crear_objetivo(indice, k > 0, k, esquema_por_id=op["esquema_por_id"])
            def medido(inputs):
                inicio = perf_counter()
                with get_usage_metadata_callback() as uso:
                    salida = objetivo(inputs)
                registros = list(uso.usage_metadata.values())
                salida["_uso"] = {"segundos": perf_counter() - inicio,
                    "entrada": sum(r["input_tokens"] for r in registros) if registros else None,
                    "salida": sum(r["output_tokens"] for r in registros) if registros else None}
                return salida
            result = client.evaluate(medido, data=ejemplos,evaluators=[evaluar],
                experiment_prefix=nombre,max_concurrency=4,
                metadata={"modelo":modelo,"sha256":huella,"ejemplos":k,"muestra":op["muestra"]})
            salida = []
            for item in result:
                run=item["run"]
                salida.append(dict(id=item["example"].metadata["id_caso"],error=bool(run.error),
                    uso=(run.outputs or {}).get("_uso"), metricas=puntuar(run.outputs,item["example"].outputs)))
            reporte = {"experimento":result.experiment_name,"dataset":str(ds.id),"casos":salida,
                       "medias":{k:sum(f["metricas"][k] for f in salida)/len(salida) for k in salida[0]["metricas"]}}
            destino=path.parent/(result.experiment_name+".json")
            destino.write_text(json.dumps(reporte,indent=2,ensure_ascii=False),encoding="utf8")
            self.stdout.write(str(reporte["medias"]))

