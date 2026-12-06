"""Aprende una decisión de indicador y sentido condicionada a cada fuente ya elegida."""
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np
from django.core.management.base import BaseCommand, CommandError

from community_match.ia.selector_local import DIRECTORIO, Selector, cargar, cargar_refinador, plan, terminos
from community_match.ia.vectores import leer_diccionario


def ajustar(casos, grado, regularizacion):
    textos = [r["inputs"]["descripcion_proyecto"] for r in casos]
    frecuencia = Counter(t for texto in textos for t in set(terminos(texto)))
    vocabulario = sorted(t for t,n in frecuencia.items() if n >= 3)
    x = Selector(vocabulario, []).matriz(textos)
    # Aprender tipo de proyecto, segmento y objetivo. En inferencia solo se recibe texto.
    perfiles = []
    bloques = []
    for campo in ("tipo_proyecto", "sector", "segmento", "objetivo"):
        clases = sorted({r["metadata"][campo] for r in casos})
        indice = {valor:j for j,valor in enumerate(clases)}
        bloque = np.zeros((len(casos),len(clases)))
        bloque[np.arange(len(casos)),[indice[r["metadata"][campo]] for r in casos]] = 1
        perfiles.append(bloque)
        bloques.append(len(clases))
    perfil = np.concatenate(perfiles,axis=1)
    gram = x.T @ x
    gram.flat[::gram.shape[0]+1] += 1
    perfil_coef = np.linalg.solve(gram,x.T @ perfil)
    x = perfil / np.linalg.norm(perfil,axis=1,keepdims=True)
    x, perfiles_por_fila = np.unique(x,axis=0,return_inverse=True)
    kernel = (x @ x.T) ** grado
    grupos = defaultdict(list)
    temas = defaultdict(Counter)
    for i,r in enumerate(casos):
        for v in r["outputs"]["vectores"]:
            etiqueta = (v["numero"],v["clave"],v["sentido"])
            grupos[v["numero"]].append((i,etiqueta))
            temas[etiqueta][v["tema"]]+=1
    etiquetas = sorted({e for grupo in grupos.values() for _,e in grupo})
    columnas = {e:i for i,e in enumerate(etiquetas)}
    coef = np.zeros((len(x),len(etiquetas)))
    for grupo in grupos.values():
        filas = [i for i,_ in grupo]
        clases = sorted({e for _,e in grupo})
        indice = {e:j for j,e in enumerate(clases)}
        y = np.zeros((len(filas),len(clases)))
        y[np.arange(len(filas)),[indice[e] for _,e in grupo]] = 1
        ids, inversos, conteos = np.unique(perfiles_por_fila[filas],return_inverse=True,return_counts=True)
        medias = np.zeros((len(ids),len(clases)))
        np.add.at(medias,inversos,y)
        medias /= conteos[:,None]
        k = kernel[np.ix_(ids,ids)]
        k.flat[::len(ids)+1] += regularizacion/conteos
        coef[np.ix_(ids,[columnas[e] for e in clases])] = np.linalg.solve(k,medias)
    return dict(vocabulario=vocabulario, etiquetas=[json.dumps(e) for e in etiquetas],
                soporte=x, coef=coef, grado=grado, perfil_coef=perfil_coef, bloques=bloques,
                temas=[temas[e].most_common(1)[0][0] for e in etiquetas])


def medir(casos, base, refinador, dic):
    conteos = Counter()
    for r in casos:
        texto = r["inputs"]["descripcion_proyecto"]
        fuentes = plan(base.predecir(texto),dic)
        pred = refinador.refinar(texto,fuentes,dic) if refinador else fuentes
        assert [(v["numero"],v["peso"]) for v in pred]==[(v["numero"],v["peso"]) for v in fuentes]
        gold = {v["numero"]:v for v in r["outputs"]["vectores"]}
        for v in pred:
            conteos["decisiones"] += 1
            g = gold.get(v["numero"])
            if g:
                conteos["fuentes"] += 1
                if v["clave"]==g["clave"]:
                    conteos["indicadores"] += 1
                    conteos["completas"] += int(v["sentido"]==g["sentido"])
    return dict(conteos)


class Command(BaseCommand):
    help = "Ajusta el selector de indicadores en CPU y compara con los mismos 524 proyectos."

    def handle(self, **opts):
        from community_match.ia.selector_local import IndicadoresPorFuente
        ruta = DIRECTORIO.parent/"pruebas_15_vectores.jsonl"
        firma = hashlib.sha256(ruta.read_bytes()).hexdigest()
        referencia = json.loads((DIRECTORIO/"validacion.json").read_text(encoding="utf8"))["planes"]
        if firma != referencia["sha256_datos"]:
            raise CommandError("El conjunto difiere del usado para la medición de referencia.")
        entrenamiento, validacion = [], []
        with ruta.open(encoding="utf8") as archivo:
            for linea in archivo:
                r = json.loads(linea)
                if r["metadata"]["split"] == "entrenamiento":
                    entrenamiento.append(r)
                elif r["metadata"]["split"] == "validacion":
                    validacion.append(r)
        # Elegir por fuente con predicciones fuera de muestra dentro del entrenamiento.
        dic = leer_diccionario()
        def fold(r):
            return int(hashlib.sha256(r["metadata"]["familia"].encode()).hexdigest()[:8],16)%4
        opciones = [(1,3.),(3,1.),(5,10.)]
        aciertos = defaultdict(lambda:Counter())
        apariciones = Counter()
        for particion in range(4):
            ajuste = [r for r in entrenamiento if fold(r)!=particion]
            control = [r for r in entrenamiento if fold(r)==particion]
            etiquetas = [{json.dumps([v["numero"],v["clave"],v["sentido"]]):v["peso"]
                          for v in r["outputs"]["vectores"]} for r in ajuste]
            base_fold = Selector.entrenar([r["inputs"]["descripcion_proyecto"] for r in ajuste],etiquetas)
            preds = []
            for r in control:
                desc = r["inputs"]["descripcion_proyecto"]
                fuentes = plan(base_fold.predecir(desc),dic)
                oro = {v["numero"]:(v["clave"],v["sentido"]) for v in r["outputs"]["vectores"]}
                preds.append((desc,fuentes,oro))
                for v in fuentes:
                    n = v["numero"]
                    if n in oro:
                        apariciones[n]+=1
                        aciertos[n][-1] += ((v["clave"],v["sentido"])==oro[n])
            for j,(grado,reg) in enumerate(opciones):
                datos = ajustar(ajuste,grado,reg)
                modelo = IndicadoresPorFuente(**datos)
                for desc,fuentes,oro in preds:
                    for v in modelo.refinar(desc,fuentes,dic):
                        n = v["numero"]
                        if n in oro:
                            aciertos[n][j] += ((v["clave"],v["sentido"])==oro[n])
        config = {}
        for n,totales in aciertos.items():
            j = max(range(len(opciones)), key=lambda idx:totales[idx])
            if totales[j]-totales[-1] >= max(4,0.01*apariciones[n]):
                config[n]=j
        # Un bloque de coeficientes por fuente. Compartir la representación del perfil.
        bloques_coef = []
        etiquetas_finales = []
        temas_finales = []
        for j,(grado,reg) in enumerate(opciones):
            datos = ajustar(entrenamiento,grado,reg)
            columnas = [i for i,e in enumerate(datos["etiquetas"]) if config.get(json.loads(e)[0])==j]
            if columnas:
                bloques_coef.append(datos["coef"][:,columnas])
                temas_finales.extend(datos["temas"][i] for i in columnas)
                etiquetas_finales.extend((datos["etiquetas"][i],grado) for i in columnas)
        if not etiquetas_finales:
            raise CommandError("Las familias internas favorecen conservar el selector original.")
        datos.update(coef=np.concatenate(bloques_coef,axis=1),etiquetas=[e for e,g in etiquetas_finales],
                     grado=np.array([g for e,g in etiquetas_finales]), temas=temas_finales)
        ruta_base = DIRECTORIO/"planes.npz"
        base = cargar(ruta_base,ruta_base.stat().st_mtime_ns)
        anterior = medir(validacion,base,None,dic)
        destino = DIRECTORIO/"indicadores_por_fuente.npz"
        with NamedTemporaryFile(dir=DIRECTORIO,suffix=".npz",delete=False) as f:
            temporal = Path(f.name)
        try:
            np.savez_compressed(temporal,**datos)
            modelo = cargar_refinador(temporal,temporal.stat().st_mtime_ns)
            nuevo = medir(validacion,base,modelo,dic)
            if nuevo["completas"] <= anterior["completas"]:
                raise CommandError(f"El candidato no mejora la referencia: {nuevo} frente a {anterior}")
            temporal.replace(destino)
        finally:
            temporal.unlink(missing_ok=True)
        informe = dict(sha256_datos=firma, sha256_modelo_base=hashlib.sha256(ruta_base.read_bytes()).hexdigest(),
                       ids_validacion_sha256=hashlib.sha256("\n".join(sorted(r["metadata"]["id_caso"] for r in validacion)).encode()).hexdigest(),
                       casos_entrenamiento=len(entrenamiento), particiones_internas=4,
                       ajustes_por_fuente={n:opciones[j] for n,j in config.items()}, casos_validacion=len(validacion),
                       anterior=anterior, mejorado=nuevo)
        texto = json.dumps(informe,indent=2)
        (DIRECTORIO/"validacion_por_fuente.json").write_text(texto+"\n",encoding="utf8")
        self.stdout.write(texto)

