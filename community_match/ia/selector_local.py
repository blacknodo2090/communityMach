"""Priorización local por regresión ridge con vocabulario aprendido en entrenamiento."""
import json
import re
from collections import Counter
from functools import lru_cache
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np

DIRECTORIO = Path(__file__).resolve().parents[2] / "datos-locales/entrenamiento/selector_local"


def terminos(texto):
    return re.findall(r"[^\W\d_]+", texto.casefold())


class Selector:
    def __init__(self, vocabulario, etiquetas, coeficientes=None):
        self.vocabulario = vocabulario
        self.indice = {t:i for i,t in enumerate(vocabulario)}
        self.etiquetas = etiquetas
        self.coeficientes = coeficientes

    def matriz(self, textos):
        x = np.zeros((len(textos), len(self.indice)+1))
        for i,texto in enumerate(textos):
            for t in set(terminos(texto)):
                if t in self.indice:
                    x[i,self.indice[t]] = 1
        x[:,-1] = 1
        return x

    @classmethod
    def entrenar(cls, textos, objetivos):
        df = Counter(t for texto in textos for t in set(terminos(texto)))
        etiquetas = sorted({k for caso in objetivos for k in caso})
        modelo = cls(sorted(t for t,n in df.items() if n >= 3), etiquetas)
        x = modelo.matriz(textos)
        y = np.array([[caso.get(k,0) for k in etiquetas] for caso in objetivos])
        gram = x.T @ x
        gram.flat[::gram.shape[0]+1] += 1
        modelo.coeficientes = np.linalg.solve(gram, x.T @ y)
        return modelo

    def guardar(self, ruta):
        with NamedTemporaryFile(dir=ruta.parent, suffix=".npz", delete=False) as f:
            temporal = Path(f.name)
        try:
            np.savez_compressed(temporal, vocabulario=self.vocabulario, etiquetas=self.etiquetas, coef=self.coeficientes)
            temporal.replace(ruta)
        finally:
            temporal.unlink(missing_ok=True)

    def predecir(self, descripcion):
        scores = (self.matriz([descripcion]) @ self.coeficientes)[0]
        return dict(zip(self.etiquetas, scores.tolist()))


@lru_cache(maxsize=4)
def cargar(ruta, version):
    with np.load(ruta, allow_pickle=False) as d:
        return Selector(d["vocabulario"].tolist(), d["etiquetas"].tolist(), d["coef"])


class IndicadoresPorFuente:
    """Clasificador condicional. Cada fuente aprende solo de proyectos que la eligieron."""

    def __init__(self, vocabulario, etiquetas, soporte, coef, grado, perfil_coef=None, bloques=(), temas=None):
        self.texto = Selector(vocabulario, etiquetas)
        self.etiquetas = [json.loads(e) for e in etiquetas]
        self.soporte = soporte
        self.coef = coef
        self.grado = grado
        self.perfil_coef = perfil_coef
        self.bloques = bloques
        self.temas = dict(zip((tuple(e) for e in self.etiquetas),temas)) if temas is not None else {}

    def refinar(self, descripcion, fuentes, dic):
        x = self.texto.matriz([descripcion])[0]
        if self.perfil_coef is not None:
            perfil = x @ self.perfil_coef
            x = np.zeros_like(perfil)
            inicio = 0
            for ancho in self.bloques:
                x[inicio+np.argmax(perfil[inicio:inicio+ancho])] = 1
                inicio += ancho
        x /= np.linalg.norm(x)
        similitud = self.soporte @ x
        if np.ndim(self.grado) == 0:
            scores = (similitud ** self.grado) @ self.coef
        else:
            scores = np.empty(len(self.etiquetas))
            for grado in np.unique(self.grado):
                cols = self.grado == grado
                scores[cols] = (similitud ** grado) @ self.coef[:,cols]
        mejores = {}
        for (numero,clave,sentido), score in zip(self.etiquetas,scores):
            if clave in dic.get(numero,{}) and (numero not in mejores or score > mejores[numero][0]):
                mejores[numero] = (score,clave,sentido)
        resultado = []
        for f in fuentes:
            n = f["numero"]
            if n in mejores:
                _,k,s = mejores[n]
                if (self.temas and self.temas.get((n,k,s)) == self.temas.get((n,f["clave"],f["sentido"]))
                    and s == f["sentido"]):
                    # Con igual tema y dirección, mantener el desempate del modelo original.
                    k = f["clave"]
                f = dict(f,clave=k,sentido=s)
            resultado.append(f)
        return resultado


@lru_cache(maxsize=2)
def cargar_refinador(ruta, version):
    with np.load(ruta, allow_pickle=False) as d:
        return IndicadoresPorFuente(d["vocabulario"].tolist(), d["etiquetas"].tolist(),
                                    d["soporte"], d["coef"], d["grado"],
                                    d["perfil_coef"], d["bloques"], d["temas"])


def plan(scores, dic):
    elegidas = []
    usadas = set()
    for etiqueta,score in sorted(scores.items(), key=lambda item:-item[1]):
        numero,clave,sentido = json.loads(etiqueta)
        if numero in usadas or clave not in dic.get(numero,{}):
            continue
        usadas.add(numero)
        elegidas.append((numero,clave,sentido,max(0.01,score)))
        if len(elegidas)==15:
            break
    if len(elegidas)!=15:
        raise ValueError("Faltan fuentes válidas para completar 15 vectores.")
    total = sum(x[3] for x in elegidas)
    cuotas = [85*x[3]/total for x in elegidas]
    pesos = [1+int(c) for c in cuotas]
    for i in sorted(range(15), key=lambda i:cuotas[i]-int(cuotas[i]),reverse=True)[:100-sum(pesos)]:
        pesos[i]+=1
    return [dict(numero=n,clave=k,sentido=s,peso=p) for (n,k,s,_),p in zip(elegidas,pesos)]


# Señales territoriales disponibles para instalaciones deportivas de uso recurrente.
# Los niveles son prioridades relativas; los pesos finales incorporan el modelo local.
PISTAS = (
    (218, "dimension_accesibilidad", "mayor", 10, "Facilidad de acceso para jugadores que se desplazan al recinto."),
    (358, "densidad_hab_km2_2025", "mayor", 9, "Una mayor concentración de residentes amplía el público cercano."),
    (6, "poblacion_2026", "mayor", 8, "Estima el tamaño actual del público potencial de la comuna."),
    (86, "monto_mediano_2025_clp", "menor", 5, "El monto mediano de las transferencias aproxima el costo inmobiliario; no es un precio de suelo por m²."),
    (10, "ingreso_hogar_promedio_clp", "mayor", 5, "El ingreso del hogar aproxima la capacidad de pagar por el uso del recinto."),
    (3, "pct_urbano", "mayor", 4, "La concentración urbana facilita reunir usuarios recurrentes."),
    (75, "viviendas_autorizadas_2025", "mayor", 3, "Las viviendas autorizadas aproximan la expansión residencial futura."),
    (361, "variacion_2002_2024_pct", "mayor", 3, "El crecimiento demográfico histórico complementa la estimación del mercado."),
    (198, "trabajadores_dependientes", "mayor", 2, "El empleo local aproxima el público que se desplaza por trabajo."),
    (40, "con_urgencia", "mayor", 2, "La oferta comunal de urgencias aporta contexto para la atención de lesiones."),
    (212, "areas_verdes_con_mantencion_m2", "mayor", 1, "Las áreas verdes mantenidas describen el entorno recreativo de la comuna."),
    (347, "afiliados_sistema_previsional", "mayor", 1, "La afiliación previsional complementa el contexto laboral de la comuna."),
    (78, "hogares_2024", "mayor", 1, "Los hogares residentes complementan la estimación del público potencial."),
    (5, "urbana_2017", "mayor", 1, "La población urbana histórica aporta una referencia secundaria de concentración."),
    (19, "poblacion_estimada_2024", "mayor", 1, "Estimación secundaria de población para contextualizar la demanda."),
)


def criterios_de_pista(descripcion, scores, dic):
    texto = descripcion.casefold()
    if not re.search(r"\b(?:cancha|pista|club|academia|escuela)s?\b", texto) or not re.search(
            r"\b(?:tenis|p[aá]del|f[uú]tbol|b[aá]squetbol|baloncesto|v[oó]leibol|voleibol)\b", texto):
        return None
    candidatos = []
    for numero, clave, sentido, nivel, motivo in PISTAS:
        if numero == 6 and re.search(r"\b(?:infantil|niños|niñas|escolar)\b", texto):
            clave, motivo = "edad_0_14_2026", "Mide el grupo de edad al que se dirige la escuela deportiva."
        if numero == 6 and re.search(r"\b(?:adultos mayores|tercera edad|personas mayores)\b", texto):
            clave, motivo = "edad_65_mas_2026", "Estima el público mayor al que se dirige la actividad deportiva."
        if numero == 10 and re.search(r"\b(?:gratis|gratuit[oa]s?)\b", texto):
            nivel, motivo = 1, "Contexto económico secundario para un recinto gratuito."
            if re.search(r"vulnerab|bajos ingresos|escasos recursos", texto):
                sentido, motivo = "menor", "El proyecto gratuito declara como prioridad los hogares de menores ingresos."
        candidatos.append((numero, clave, sentido, nivel, motivo))
    if re.search(r"\b(?:combatir|reducir|atender) (?:la )?inseguridad alimentaria\b", texto):
        candidatos.append((20, "inseguridad_alimentaria_pct", "mayor", 7,
                           "El proyecto declara como destinatarios a hogares con inseguridad alimentaria."))
    prioridades = {}
    motivos = {}
    for numero, clave, sentido, nivel, motivo in candidatos:
        if clave not in dic.get(numero, {}):
            continue
        etiqueta = json.dumps([numero, clave, sentido])
        afinidad = max(0, min(4, scores.get(etiqueta, 0)))
        prioridades[etiqueta] = nivel * (1 + afinidad / 8)
        motivos[numero] = motivo
    if len(prioridades) < 15:
        return None
    fuentes = plan(prioridades, dic)
    for f in fuentes:
        f["indicadores"] = [dict(clave=f["clave"], sentido=f["sentido"], por_que=motivos[f["numero"]])]
    return fuentes


def sugerencia(descripcion, dic):
    ruta = DIRECTORIO/"planes.npz"
    modelo = cargar(ruta,ruta.stat().st_mtime_ns)
    scores = modelo.predecir(descripcion)
    fuentes = criterios_de_pista(descripcion, scores, dic)
    refinador = DIRECTORIO/"indicadores_por_fuente.npz"
    if fuentes is None:
        fuentes = plan(scores, dic)
        if refinador.exists():
            fuentes = cargar_refinador(refinador, refinador.stat().st_mtime_ns).refinar(descripcion, fuentes, dic)
    from . import clima
    medidas = clima.indicadores_exterior(descripcion)
    if medidas and all(i["clave"] in dic.get(107,{}) for i in medidas):
        return clima.ponderar_exterior(fuentes, medidas)
    return fuentes

