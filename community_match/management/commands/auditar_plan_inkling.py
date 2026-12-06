"""Auditoría reproducible de los dos conjuntos y baseline TF-IDF de vecino más próximo."""
import csv
import hashlib
import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

from django.core.management.base import BaseCommand, CommandError

from community_match.ia import indicadores_v2 as v2, vectores
from .entrenar_inkling import metricas

EXACTAS = {
    "poblacion_total": (3, "personas"), "poblacion_0_14": (3, "edad_0_14"),
    "poblacion_65_mas": (3, "edad_65_mas"), "hogares_total": (3, "hogares"),
    "mujeres_total": (3, "mujeres"), "permisos_unidades_total": (75, "viviendas_autorizadas_2025"),
    "permisos_casas": (75, "casas_2025"), "permisos_departamentos": (75, "departamentos_2025"),
    "permisos_superficie_m2": (75, "m2_autorizados_2025"), "nacimientos_anuales": (29, "nacimientos_2023"),
}
PARCIALES = {"hospitales_total": (40, "hospitales_y_clinicas"), "src_precipitacion_arclim": (107, "precipitacion_anual_mm"),
             "src_riesgo_calor_arclim": (107, "dias_sobre_30c_por_anio")}


def escribir_csv(path, campos, filas, preservar=False):
    if preservar and path.exists():
        return
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(campos)
        w.writerows(filas)


def tfidf_vecino(train, val):
    def frecuencias(row):
        return Counter(re.findall(r"\w{2,}", row["inputs"]["descripcion_proyecto"].casefold()))
    df = Counter()
    for r in train:
        df.update(frecuencias(r).keys())
    idf = {t: 1 + math.log((1+len(train))/(1+n)) for t,n in df.items()}
    def vector(row):
        pesos = {t: n*idf[t] for t,n in frecuencias(row).items() if t in idf}
        norma = math.sqrt(sum(v*v for v in pesos.values())) or 1
        return {t: p/norma for t,p in pesos.items()}
    indice = defaultdict(list)
    for i,r in enumerate(train):
        for t,p in vector(r).items():
            indice[t].append((i,p))
    for r in val:
        similitud = Counter()
        for t,p in vector(r).items():
            for i,q in indice[t]:
                similitud[i] += p*q
        mejor = max(similitud, key=lambda i:(similitud[i],-i)) if similitud else 0
        yield r, train[mejor]


class Command(BaseCommand):
    help = "Audita particiones, mide TF-IDF en validación y prepara referencias para revisión."

    def handle(self, **opts):
        destino = v2.ARCHIVO.parent / "auditoria_plan"
        destino.mkdir(exist_ok=True)
        dic = vectores.leer_diccionario()
        informe = {}
        for path in [v2.ARCHIVO, v2.ARCHIVO.with_name("pruebas_15_vectores.jsonl")]:
            planes = path != v2.ARCHIVO
            rows = [json.loads(l) for l in path.read_text(encoding="utf-8-sig").splitlines() if l.strip()]
            ids, descripciones, familias = set(), set(), defaultdict(set)
            vocabulario = {}
            pares = 0
            for r in rows:
                m, i, o = r["metadata"], r["inputs"], r["outputs"]
                cid, desc = m["id_caso"], i["descripcion_proyecto"]
                if cid in ids or desc in descripciones or m["split"] not in {"entrenamiento","validacion","test"}:
                    raise CommandError(f"Identidad, partición o descripción inválida en {cid}")
                ids.add(cid)
                descripciones.add(desc)
                familias[m.get("familia",(m["tipo_proyecto"],m["objetivo"]))].add(m["split"])
                if planes:
                    vs = o["vectores"]
                    if (len(vs)!=15 or len({v["numero"] for v in vs})!=15 or sum(v["peso"] for v in vs)!=100
                        or any(v["clave"] not in dic.get(v["numero"],{}) or type(v["peso"]) is not int or v["peso"]<=0
                               or v["sentido"] not in {"mayor","menor"} for v in vs)):
                        raise CommandError(f"Plan inválido: {cid}")
                    pares += len(vs)
                else:
                    v2.validar(i,o)
                    vocabulario.update({c["id"]:c["indicador"] for c in i["vectores_candidatos"]})
                    pares += len(o["evaluaciones"])
            train = [r for r in rows if r["metadata"]["split"]=="entrenamiento"]
            val = [r for r in rows if r["metadata"]["split"]=="validacion"]
            resultados = []
            for r, vecino in tfidf_vecino(train,val):
                if planes:
                    esperado = {v["numero"]:v["peso"] for v in r["outputs"]["vectores"]}
                    pred = [v["numero"] for v in sorted(vecino["outputs"]["vectores"],key=lambda v:-v["peso"])]
                    def dcg(orden):
                        return sum(esperado.get(n,0)/math.log2(i+2) for i,n in enumerate(orden))
                    resultados.append({"precision_15":len(set(pred)&esperado.keys())/15,
                                       "ndcg_15_peso":dcg(pred)/dcg(sorted(esperado,key=esperado.get,reverse=True))})
                else:
                    ranking = {e["id_vector"]:e for e in vecino["outputs"]["evaluaciones"]}
                    etiquetas = [ranking.get(c["id"],dict(id_vector=c["id"],peso_pct=0,relevancia=0))
                                 for c in r["inputs"]["vectores_candidatos"]]
                    met = metricas({"evaluaciones":etiquetas},r["outputs"])
                    resultados.append({k:met[k] for k in ("recall_10","ndcg_10")})
            informe[path.name] = dict(sha256=hashlib.sha256(path.read_bytes()).hexdigest(), casos=len(rows), pares=pares,
                particiones=dict(Counter(r["metadata"]["split"] for r in rows)), familias=len(familias),
                familias_cruzadas=sum(len(p)>1 for p in familias.values()), descartes=0,
                validacion_tfidf_1nn={k:mean(x[k] for x in resultados) for k in resultados[0]})
            if planes:
                revision = []
                por_sector = defaultdict(list)
                for caso in sorted(val, key=lambda r:r["metadata"]["id_caso"]):
                    por_sector[caso["metadata"]["sector"]].append(caso)
                for sector, casos in sorted(por_sector.items()):
                    for caso in casos[:2]:
                        for puesto,v in enumerate(caso["outputs"]["vectores"],1):
                            revision.append([caso["metadata"]["id_caso"],sector,caso["inputs"]["descripcion_proyecto"],
                                             puesto,v["numero"],v["clave"],v["sentido"],v["peso"],"pendiente","","","","",""])
                escribir_csv(destino/"revision_planes.csv",["caso","sector","proyecto","puesto","fuente_sintetica",
                    "clave_sintetica","sentido_sintetico","peso_sintetico","estado","fuente_experta",
                    "clave_experta","sentido_experto","peso_experto","observaciones"],revision,preservar=True)
                continue
            filas = []
            for k,nombre in sorted(vocabulario.items()):
                n,clave = EXACTAS.get(k,PARCIALES.get(k,(None,None)))
                ficha = dic.get(n,{}).get(clave,{})
                estado = ("exacta" if k in EXACTAS else "parcial") if ficha else "pendiente"
                filas.append([k,nombre,estado,n,clave,*[ficha.get(c) for c in ("unidad","anio","nivel","cobertura")]])
            escribir_csv(destino/"equivalencias.csv",["id_v2","indicador","estado","fuente","clave","unidad","periodo","nivel","cobertura"],filas)
            # Cuotas iguales por grado y un proyecto distinto por fila, siempre de entrenamiento.
            revision, grados = [], Counter()
            for r in sorted(train,key=lambda r:hashlib.sha256(r["metadata"]["id_caso"].encode()).digest()):
                nombres={c["id"]:c["indicador"] for c in r["inputs"]["vectores_candidatos"]}
                for e in sorted(r["outputs"]["evaluaciones"],key=lambda e:(grados[e["etiqueta_humana"]],e["id_vector"])):
                    g=e["etiqueta_humana"]
                    if grados[g]>=25:
                        continue
                    revision.append([r["metadata"]["id_caso"],r["metadata"]["sector"],r["inputs"]["descripcion_proyecto"],
                                     e["id_vector"],nombres[e["id_vector"]],g,e["peso_pct"],"pendiente","","",""])
                    grados[g]+=1
                    break
                if len(revision)==100:
                    break
            escribir_csv(destino/"revision_100_pares.csv",["caso","sector","proyecto","id","indicador","grado_sintetico",
                         "peso_sintetico","estado","grado_experto","peso_experto","observacion"],revision,preservar=True)
        (destino/"auditoria.json").write_text(json.dumps(informe,indent=2,ensure_ascii=False)+"\n",encoding="utf8")
        self.stdout.write(json.dumps(informe,ensure_ascii=False))
