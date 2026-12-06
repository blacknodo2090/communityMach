"""Piloto reproducible. Ejecutar con Python y DSPy 3.5.0: evaluar_mipro.py base|optimizar|prueba."""
import hashlib
import json
import os
import random
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "community_match.settings")
import django
django.setup()
import dspy
from community_match.ia.indicadores_v2 import ARCHIVO, seleccionar_diez
from community_match.ia.vectores import leer_diccionario

SALIDA = ARCHIVO.parents[1] / "experimento-dspy"
SALIDA.mkdir(exist_ok=True)
SEMILLA = 20261206
INICIAL = "Selecciona y pondera diez indicadores territoriales para el proyecto descrito."
DIC = leer_diccionario()


def casos():
    grupos = {}
    vistos = {}
    with ARCHIVO.with_name("pruebas_15_vectores.jsonl").open(encoding="utf-8-sig") as f:
        for linea in f:
            caso = json.loads(linea)
            m = caso["metadata"]
            assert vistos.setdefault(m["familia"], m["split"]) == m["split"]
            validos = [v for v in caso["outputs"]["vectores"]
                       if (ficha := DIC.get(v["numero"], {}).get(v["clave"])) and
                       ficha["unidad"] not in {"categoría", "fecha", "sí/no"} and ficha["cobertura"] >= 2]
            if len(validos) < 10:
                continue
            refs = sorted(validos, key=lambda v: -v["peso"])[:10]
            esperado = [[v["numero"], v["clave"], v["sentido"]] for v in refs]
            ej = dspy.Example(proyecto=caso["inputs"]["descripcion_proyecto"], vectores=esperado,
                              id=m["id_caso"], familia=m["familia"]).with_inputs("proyecto")
            grupos.setdefault(m["split"], {}).setdefault(m["familia"], []).append(ej)
    rng = random.Random(SEMILLA)
    seleccion = {}
    for split in ("entrenamiento", "validacion", "test"):
        familias = sorted(grupos[split])
        rng.shuffle(familias)
        seleccion[split] = [rng.choice(grupos[split][fam]) for fam in familias]
    return seleccion


class Elegir(dspy.Signature):
    """Selecciona y pondera diez indicadores territoriales para el proyecto descrito."""
    proyecto: str = dspy.InputField()
    vectores: list[list] = dspy.OutputField(desc="Diez triples de fuente, clave exacta y sentido favorable.")


class Programa(dspy.Module):
    def __init__(self):
        super().__init__()
        self.selector = dspy.Predict(Elegir)

    def forward(self, proyecto):
        # DSPy optimiza instrucciones y demostraciones. El plan y su validación usan el código web real.
        regla = self.selector.signature.instructions.strip()
        contexto = "" if regla == INICIAL else "\n" + regla
        if self.selector.demos:
            demos = [{"proyecto": d.proyecto, "vectores": d.vectores} for d in self.selector.demos]
            contexto += "\nEjemplos de entrenamiento: " + json.dumps(demos, ensure_ascii=False)
        clave = hashlib.sha256((proyecto + "\0" + contexto).encode()).hexdigest()
        ruta = SALIDA / (clave + ".json")
        if ruta.exists():
            return dspy.Prediction(**json.loads(ruta.read_text(encoding="utf8")))
        try:
            plan = seleccionar_diez(proyecto, False, instrucciones_evaluacion=contexto)
            pred = [[f["numero"], f["indicadores"][0]["clave"], f["indicadores"][0]["sentido"]]
                    for f in plan["recomendaciones"]]
            res = dict(vectores=pred, valida=True)
            ruta.write_text(json.dumps(res), encoding="utf8")
        except Exception as exc:
            print("Plan fallido:", type(exc).__name__, flush=True)
            res = dict(vectores=[], valida=False, error=type(exc).__name__)
        return dspy.Prediction(**res)


def metrica(ej, pred, trace=None):
    return len(set(map(tuple, ej.vectores)) & set(map(tuple, pred.vectores))) / 10


def evaluar(programa, ejemplos, nombre):
    def uno(ej):
        pred = programa(proyecto=ej.proyecto)
        return dict(id=ej.id, familia=ej.familia, valida=pred.valida, acierto=metrica(ej, pred),
                    acierto_fuente=len({v[0] for v in ej.vectores} & {v[0] for v in pred.vectores})/10,
                    esperado=ej.vectores, obtenido=pred.vectores)
    filas = []
    with ThreadPoolExecutor(max_workers=4) as pool:
        for fila in pool.map(uno, ejemplos):
            filas.append(fila)
            (SALIDA / (nombre + ".json")).write_text(json.dumps(filas, ensure_ascii=False, indent=2), encoding="utf8")
            print(nombre, len(filas), fila["valida"], flush=True)


if __name__ == "__main__":
    modo = sys.argv[1]
    datos = casos()
    programa = Programa()
    if modo == "base":
        evaluar(programa, datos["test"], "base")
    elif modo == "optimizar":
        lm = dspy.LM("openai/inkling-2-mini", model_type="chat", api_base=os.environ["LLM_BASE_URL"],
                     api_key=os.environ["LLM_API_KEY"], max_tokens=6000, num_retries=1)
        dspy.configure(lm=lm)
        opt = dspy.MIPROv2(metric=metrica, auto=None, num_candidates=3, num_threads=3,
                           max_bootstrapped_demos=0, max_labeled_demos=2, seed=SEMILLA)
        mejor = opt.compile(programa, trainset=datos["entrenamiento"][:32], valset=datos["validacion"][:8],
                            num_trials=5, minibatch=False, program_aware_proposer=False,
                            data_aware_proposer=False, fewshot_aware_proposer=True)
        for nombre, modelo in [("optimizado", mejor), *[
            (f"variante-{n}", item["program"]) for n, item in enumerate(mejor.candidate_programs)
        ]]:
            estado = {"instrucciones": modelo.selector.signature.instructions,
                      "ejemplos": [dict(proyecto=d.proyecto, vectores=d.vectores) for d in modelo.selector.demos]}
            (SALIDA / (nombre + ".json")).write_text(json.dumps(estado, ensure_ascii=False, indent=2), encoding="utf8")
            if nombre.startswith("variante-") and (estado["ejemplos"] or estado["instrucciones"].strip() != INICIAL):
                (SALIDA / "alternativa.json").write_text(json.dumps(estado, ensure_ascii=False, indent=2), encoding="utf8")
                break
    elif modo in ("prueba", "contraste"):
        archivo = "optimizado.json" if modo == "prueba" else "alternativa.json"
        estado = json.loads((SALIDA / archivo).read_text(encoding="utf8"))
        programa.selector.signature = programa.selector.signature.with_instructions(estado["instrucciones"])
        programa.selector.demos = [dspy.Example(**d) for d in estado["ejemplos"]]
        if estado["instrucciones"].strip() == INICIAL and not estado["ejemplos"]:
            # El optimizador devolvió el flujo original. Reutilizar también sus fallos evita
            # atribuir la variabilidad de la API a un cambio de configuración inexistente.
            base = json.loads((SALIDA / "base.json").read_text(encoding="utf8"))
            assert [f["id"] for f in base] == [e.id for e in datos["test"]]
            (SALIDA / "candidato.json").write_text(json.dumps(base, ensure_ascii=False, indent=2), encoding="utf8")
        else:
            evaluar(programa, datos["test"], "candidato" if modo == "prueba" else "contraste")
    else:
        raise SystemExit("Usa base, optimizar o prueba.")
