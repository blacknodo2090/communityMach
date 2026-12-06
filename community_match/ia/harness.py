"""
Harness para elegir comuna: una empresa quiere entrar a un lugar nuevo y necesita
saber qué comuna concentra más de su público objetivo, y con qué datos medirlo.

Funciona con cualquier modelo que LangChain soporte: Claude, GPT, Gemini, Mistral,
Groq, DeepSeek, Ollama (local) o un endpoint compatible con OpenAI (p. ej. Inkling).

Paso 1. Entiende la empresa y su público objetivo, y define las variables por
        comuna que hay que medir para elegir dónde entrar      -> PerfilProyecto
Paso 2. KPIs opcionales (los tuyos, o sugeridos con --sugerir-kpis) -> ListaKPIs
Paso 3. Recorre un catálogo de fuentes de datos y puntúa de 0 a 100 cuáles
        sirven para medir esas variables comuna por comuna.
Paso 4. Arma el plan: qué fuente usar para cada variable y cómo combinarlas.

Uso rápido:
    python harness.py --empresa ejemplos/empresa.txt --catalogo mi_catalogo.md
    python harness.py --empresa ... --catalogo ... --zona "Región Metropolitana"
    python harness.py --modelo ollama:llama3.1 ...   (cambia de modelo)
    python harness.py                                (modo interactivo)
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Any, Literal

import pandas as pd
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.language_models import BaseChatModel
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda
from pydantic import BaseModel, Field

# ---------------------------------------------------------------------------
# Configuración
# ---------------------------------------------------------------------------

# Formato "proveedor:modelo". Se puede cambiar con --modelo o con MODELO=... en .env
MODELO_POR_DEFECTO = "anthropic:claude-opus-5-5"

TAMANO_LOTE = 40               # filas del catálogo por llamada al modelo
LLAMADAS_EN_PARALELO = int(os.getenv("CM_IA_PARALELO", "10"))  # lotes que se evalúan a la vez

UMBRAL_ALTA = 70
UMBRAL_MEDIA = 40
UMBRAL_DESCARTE = 20

# Paquete de LangChain y variable de la clave para cada proveedor
PROVEEDORES = {
    "anthropic": ("langchain-anthropic", "ANTHROPIC_API_KEY"),
    "openai": ("langchain-openai", "OPENAI_API_KEY"),
    "google_genai": ("langchain-google-genai", "GOOGLE_API_KEY"),
    "mistralai": ("langchain-mistralai", "MISTRAL_API_KEY"),
    "groq": ("langchain-groq", "GROQ_API_KEY"),
    "deepseek": ("langchain-deepseek", "DEEPSEEK_API_KEY"),
    "ollama": ("langchain-ollama", None),
}


class ErrorModelo(RuntimeError):
    """El modelo no devolvió una respuesta utilizable."""


# ---------------------------------------------------------------------------
# Esquemas de salida (el modelo responde exactamente con esta forma)
# ---------------------------------------------------------------------------

class SegmentoUsuario(BaseModel):
    nombre: str = Field(description="Nombre corto del segmento de público objetivo")
    descripcion: str = Field(description="Quiénes son, en una o dos frases")
    rasgos_medibles: list[str] = Field(
        description="Rasgos que se pueden contar con estadísticas por comuna: edad, tipo de "
                    "hogar, ingreso, ocupación, nivel educativo, etc."
    )


TipoVariable = Literal["publico_objetivo", "poder_adquisitivo", "demanda", "competencia",
                       "accesibilidad", "riesgo", "costos", "otro"]


class VariableComunal(BaseModel):
    nombre: str = Field(description="Etiqueta corta y única, de 2 a 6 palabras")
    tipo: TipoVariable = Field(
        description="publico_objetivo: cuánta gente del público vive o circula en la comuna; "
                    "poder_adquisitivo: si puede pagar; demanda: señales de que necesita el "
                    "producto; competencia: oferta similar ya presente; accesibilidad: "
                    "transporte, conectividad, logística; riesgo: inseguridad, desastres, "
                    "normas; costos: arriendos, permisos; otro"
    )
    que_mide: str = Field(description="El indicador concreto por comuna, p. ej. '% de hogares con niños de 0 a 5 años'")
    por_que_importa: str = Field(description="Por qué ayuda a elegir comuna, en una frase")
    direccion: Literal["mas_es_mejor", "menos_es_mejor"]
    peso: int = Field(description="Importancia para la decisión, de 1 (poca) a 5 (decisiva)")


class PerfilProyecto(BaseModel):
    nombre: str = Field(description="Nombre de la empresa o proyecto")
    resumen: str = Field(description="De qué trata, en 2 a 4 frases claras")
    sector: str
    propuesta_valor: str = Field(description="Qué ofrece y a quién")
    usuarios_objetivo: list[SegmentoUsuario] = Field(description="Su público objetivo")
    zona_de_interes: str = Field(
        description="Región, ciudad o comunas donde evalúa entrar; 'no indicada' si no se dice"
    )
    variables_comunales: list[VariableComunal] = Field(
        description="De 5 a 12 variables que hay que medir en cada comuna para elegir dónde entrar"
    )
    supuestos: list[str] = Field(
        description="Lo que tuviste que suponer porque la descripción no lo decía"
    )


class KPI(BaseModel):
    nombre: str
    definicion: str = Field(description="Qué mide, en una frase")
    formula: str = Field(description="Cómo se calcula")
    segmento: str = Field(description="Segmento de usuario objetivo al que aplica")
    origen: Literal["usuario", "sugerido"] = Field(
        description="'usuario' si lo dio la persona, 'sugerido' si lo propones tú"
    )


class ListaKPIs(BaseModel):
    kpis: list[KPI]


class Medicion(BaseModel):
    variable: str = Field(description="Nombre exacto de la variable comunal o KPI")
    ajuste: Literal["directo", "aproximado"] = Field(
        description="directo: la fuente trae ese indicador o uno casi igual; aproximado: solo "
                    "trae un dato relacionado que sirve de reemplazo"
    )


class EvaluacionDato(BaseModel):
    id: int = Field(description="El id del elemento del catálogo que evalúas")
    puntuacion: int = Field(description="Utilidad del dato para elegir comuna, de 0 a 100")
    nivel_territorial: Literal["comuna_o_menor", "mayor_que_comuna", "sin_territorio", "no_claro"] = Field(
        description="comuna_o_menor: trae datos por comuna o más finos (manzana, unidad vecinal, "
                    "punto con dirección); mayor_que_comuna: solo región o país; sin_territorio: "
                    "no se puede ubicar; no_claro: la descripción no lo dice"
    )
    mide: list[Medicion] = Field(
        description="Variables comunales o KPIs que esta fuente permite medir (puede ir vacío)"
    )
    uso: str = Field(description="Para qué se usaría este dato, en pocas palabras")
    justificacion: str = Field(description="Por qué esa puntuación, en una o dos frases")


class EvaluacionLote(BaseModel):
    evaluaciones: list[EvaluacionDato]


# ---------------------------------------------------------------------------
# Prompts
# ---------------------------------------------------------------------------

PROMPT_PERFIL = ChatPromptTemplate.from_messages([
    ("system",
     "Eres analista de expansión territorial. Una empresa o proyecto quiere entrar a "
     "una comuna nueva y necesita saber cuál le conviene más, sobre todo por dónde "
     "está su público objetivo. Te van a describir la empresa, a veces de forma breve "
     "o desordenada.\n\n"
     "1. Describe su público objetivo con rasgos que se puedan contar en estadísticas "
     "por comuna (edad, tipo de hogar, ingreso, ocupación, educación, etc.).\n"
     "2. Define las `variables_comunales`: lo que habría que medir en cada comuna para "
     "elegir dónde entrar. La más importante es cuánta gente del público objetivo hay; "
     "agrega las que correspondan a este negocio: poder adquisitivo, señales de "
     "demanda, competencia ya instalada, accesibilidad, riesgos y costos. Cada una con "
     "un indicador concreto, su dirección (más es mejor o menos es mejor) y su peso "
     "del 1 al 5. Etiquetas cortas y distintas entre sí.\n\n"
     "Cuando algo no se dice, infiérelo con criterio y anótalo en `supuestos`; no lo "
     "presentes como un hecho. Responde en español."),
    ("human",
     "Descripción de la empresa o proyecto:\n\n{descripcion}\n\n"
     "Zona donde evalúa entrar: {zona}"),
])

PROMPT_KPIS = ChatPromptTemplate.from_messages([
    ("system",
     "Eres analista y defines KPIs para los usuarios objetivo de una empresa o "
     "proyecto. Cada KPI debe ser medible con datos, tener una fórmula concreta y "
     "apuntar a un segmento del perfil. Responde en español.\n\n"
     "Si la persona dio KPIs, inclúyelos todos con origen 'usuario'. Puedes aclarar "
     "su definición y fórmula, pero no cambies lo que miden. {instruccion_sugeridos}"),
    ("human",
     "Perfil del proyecto:\n{perfil}\n\n"
     "KPIs que dio la persona:\n{kpis_usuario}"),
])

PROMPT_CATALOGO = ChatPromptTemplate.from_messages([
    ("system",
     "Evalúas qué fuentes de un catálogo sirven para elegir en qué comuna debe entrar "
     "una empresa, según dónde está su público objetivo. Para cada fuente decides si "
     "permite medir alguna de las variables comunales (o KPIs) y comparar comunas "
     "entre sí.\n\n"
     "Escala de puntuación:\n"
     "- 80 a 100: mide directamente una variable comunal importante, con datos por "
     "comuna o más finos.\n"
     "- 50 a 79: mide una variable secundaria por comuna, o una importante de forma "
     "aproximada.\n"
     "- 20 a 49: solo contexto: datos regionales o nacionales, o relación débil.\n"
     "- 0 a 19: no ayuda a comparar comunas para esta empresa.\n\n"
     "Una fuente sin datos por comuna (o más finos) no puede pasar de 49. Juzga por "
     "la descripción, no solo por el nombre. La puntuación mide utilidad, no "
     "facilidad de acceso: si cuesta obtenerla (a solicitud, sin confirmar, solo PDF, "
     "desactualizada), dilo en la justificación.\n\n"
     "En `mide` usa los nombres exactos de la lista de variables y KPIs. Marca "
     "`directo` solo si la fuente trae ese indicador (p. ej. ingreso del hogar para "
     "medir capacidad de pago); si solo permite estimarlo con otro dato (p. ej. nivel "
     "educativo en lugar de ingreso), márcalo `aproximado`. No pongas una variable que "
     "la fuente no ayuda a medir. Devuelve exactamente una evaluación por cada id "
     "recibido. Responde en español."),
    ("human",
     "Contexto del proyecto:\n{contexto}\n\n"
     "Elementos del catálogo a evaluar:\n{elementos}"),
])

INSTRUCCION_SUGERIR_CON_KPIS = (
    "Agrega como máximo 3 KPIs sugeridos (origen 'sugerido'), solo si cubren un hueco importante."
)
INSTRUCCION_SUGERIR_SIN_KPIS = (
    "La persona no dio KPIs: propón entre 5 y 8 KPIs sugeridos (origen 'sugerido') que "
    "cubran adquisición, uso, retención y valor para los usuarios objetivo."
)
INSTRUCCION_SOLO_USUARIO = "No agregues KPIs sugeridos: devuelve solo los que dio la persona."


# ---------------------------------------------------------------------------
# Modelo
# ---------------------------------------------------------------------------

def normalizar_modelo(modelo: str) -> tuple[str, str]:
    """'anthropic:claude-opus-5-5' -> ('anthropic', 'anthropic:claude-opus-5-5').

    Si no viene el proveedor, se deduce de los nombres más comunes.
    """
    modelo = modelo.strip()
    if ":" in modelo:
        return modelo.split(":", 1)[0], modelo
    deducciones = {"claude": "anthropic", "gpt": "openai", "o1": "openai", "o3": "openai",
                   "o4": "openai", "gemini": "google_genai", "mistral": "mistralai", "deepseek": "deepseek"}
    for prefijo, proveedor in deducciones.items():
        if modelo.lower().startswith(prefijo):
            return proveedor, f"{proveedor}:{modelo}"
    raise ValueError(f"No sé de qué proveedor es '{modelo}'. Escríbelo como proveedor:modelo, "
                     f"por ejemplo ollama:{modelo}. Proveedores: {', '.join(PROVEEDORES)}")


def ajustes_del_proveedor(proveedor: str, nombre: str, tarea: str) -> dict[str, Any]:
    """Opciones extra que solo entiende cada proveedor. Los demás usan sus valores por defecto."""
    if proveedor == "anthropic":
        ajustes: dict[str, Any] = {
            "max_tokens": 16000,
            # Si Claude rechaza una petición por política, el servidor reintenta en otro modelo.
            "betas": ["server-side-fallback-2026-07-01"],
            "model_kwargs": {"fallbacks": "default"},
        }
        if not nombre.startswith(("claude-3", "claude-haiku-4", "claude-sonnet-4-5", "claude-opus-4-5")):
            # Esfuerzo de razonamiento: alto para entender la empresa, medio para el catálogo.
            ajustes["effort"] = "high" if tarea == "analisis" else "medium"
        return ajustes
    return {}


def endpoint_compatible() -> tuple[str, str] | None:
    """Endpoint propio compatible con OpenAI (LLM_BASE_URL + LLM_API_KEY en .env), si hay."""
    base_url = os.getenv("LLM_BASE_URL", "").strip()
    return (base_url, os.getenv("LLM_API_KEY", "").strip()) if base_url else None


def crear_modelo(modelo: str = MODELO_POR_DEFECTO, tarea: Literal["analisis", "catalogo"] = "analisis",
                 **extra: Any) -> BaseChatModel:
    proveedor, modelo = normalizar_modelo(modelo)
    nombre = modelo.split(":", 1)[1]
    opciones = {**ajustes_del_proveedor(proveedor, nombre, tarea), **extra}
    compatible = endpoint_compatible()
    if nombre == "inkling-2-mini" and not compatible:
        raise ErrorModelo("Configura LLM_BASE_URL y LLM_API_KEY para Inkling.")
    if proveedor == "openai" and compatible and "base_url" not in opciones:
        # Cualquier servidor que imite la API de OpenAI (Inkling, vLLM, LM Studio, OpenRouter...)
        base_url, clave = compatible
        if not clave:
            raise ErrorModelo("Falta la clave: pon LLM_API_KEY=... en el archivo .env.")
        opciones.update(base_url=base_url, api_key=clave, use_responses_api=False)
    try:
        return init_chat_model(modelo, **opciones)
    except ImportError as e:
        paquete = PROVEEDORES.get(proveedor, (f"langchain-{proveedor}", None))[0]
        raise ErrorModelo(f"Para usar {modelo} instala su paquete:  pip install {paquete}") from e


def cadena_estructurada(prompt: ChatPromptTemplate, llm: BaseChatModel, esquema: type[BaseModel], paso: str):
    """prompt -> modelo -> objeto `esquema` ya validado.

    Prueba primero la salida estructurada nativa (json_schema). Si el servidor no la
    soporta o la respuesta no se puede leer, reintenta con llamada a función. Con Claude
    solo se usa json_schema (los modelos nuevos no aceptan forzar una herramienta).
    """
    metodos = ["json_schema"]
    if type(llm).__name__ != "ChatAnthropic":
        metodos.append("function_calling")
    leer = RunnableLambda(lambda r: extraer(r, paso))
    opciones = []
    for metodo in metodos:
        try:
            opciones.append(llm.with_structured_output(esquema, method=metodo, include_raw=True) | leer)
        except (ValueError, NotImplementedError, TypeError):
            continue
    if not opciones:
        opciones.append(llm.with_structured_output(esquema, include_raw=True) | leer)
    principal, *alternativas = opciones
    return prompt | (principal.with_fallbacks(alternativas) if alternativas else principal)


def extraer(resultado: dict, paso: str) -> BaseModel:
    if resultado.get("parsed") is not None:
        return resultado["parsed"]
    raw = resultado.get("raw")
    meta = (getattr(raw, "response_metadata", None) or {}) if raw is not None else {}
    motivo = str(meta.get("stop_reason") or meta.get("finish_reason") or meta.get("done_reason") or "").lower()
    if motivo in {"refusal", "content_filter", "safety"}:
        raise ErrorModelo(f"El modelo rechazó la petición en el paso '{paso}'. Revisa el texto de entrada.")
    if motivo in {"max_tokens", "length"}:
        raise ErrorModelo(f"La respuesta del paso '{paso}' quedó cortada. Usa lotes más pequeños (--lote).")
    raise ErrorModelo(f"No se pudo leer la respuesta del paso '{paso}': {resultado.get('parsing_error')}")


def ayuda_credenciales(modelo: str) -> str:
    try:
        proveedor, _ = normalizar_modelo(modelo)
    except ValueError:
        return ""
    if proveedor == "ollama":
        return ("¿Está Ollama abierto? Instálalo desde https://ollama.com y descarga el modelo con "
                f"`ollama pull {modelo.split(':', 1)[-1]}`.")
    if proveedor == "openai" and endpoint_compatible():
        return f"Revisa LLM_API_KEY y LLM_BASE_URL ({endpoint_compatible()[0]}) en el archivo .env."
    variable = PROVEEDORES.get(proveedor, (None, f"la clave de {proveedor}"))[1]
    ayuda = f"Revisa la clave: pon {variable}=... en el archivo .env."
    if proveedor == "anthropic":
        ayuda += " Con Claude también puedes iniciar sesión con `ant auth login`."
    return ayuda


# ---------------------------------------------------------------------------
# Catálogo
# ---------------------------------------------------------------------------

COLUMNAS_ID = {"n°", "nº", "no", "n", "id", "numero", "número"}
VACIOS = {"", "—", "-", "nan", "none"}


def leer_tablas_markdown(texto: str) -> pd.DataFrame:
    """Junta todas las tablas markdown del texto en un solo DataFrame."""
    def celdas(linea: str) -> list[str]:
        partes = re.split(r"(?<!\\)\|", linea.strip().strip("|"))
        return [p.strip().replace("\\|", "|") for p in partes]

    lineas = texto.splitlines()
    tablas: list[pd.DataFrame] = []
    i = 0
    while i < len(lineas) - 1:
        es_tabla = lineas[i].lstrip().startswith("|")
        separador = re.fullmatch(r"\s*\|?[\s:|-]+\|?\s*", lineas[i + 1]) and "-" in lineas[i + 1]
        if es_tabla and separador:
            encabezado = celdas(lineas[i])
            filas = []
            i += 2
            while i < len(lineas) and lineas[i].lstrip().startswith("|"):
                fila = celdas(lineas[i])
                filas.append((fila + [""] * len(encabezado))[:len(encabezado)])
                i += 1
            tablas.append(pd.DataFrame(filas, columns=encabezado))
        else:
            i += 1
    if not tablas:
        raise ValueError("No encontré tablas markdown (| col | col |) en el archivo.")
    return pd.concat(tablas, ignore_index=True)


def cargar_catalogo(ruta: str | Path) -> pd.DataFrame:
    """Lee un catálogo .md (tablas markdown), .csv (con , o ;) o .xlsx.

    Si hay una columna N° o id con números únicos, se usa como identificador;
    si no, las filas se numeran desde 1.
    """
    ruta = Path(ruta)
    sufijo = ruta.suffix.lower()
    if sufijo in {".xlsx", ".xls"}:
        df = pd.read_excel(ruta)
    elif sufijo in {".md", ".markdown"}:
        df = leer_tablas_markdown(ruta.read_text(encoding="utf-8"))
    else:
        try:
            df = pd.read_csv(ruta, sep=None, engine="python", encoding="utf-8-sig")
        except UnicodeDecodeError:
            df = pd.read_csv(ruta, sep=None, engine="python", encoding="latin-1")
    df.columns = [str(c).strip() for c in df.columns]
    df = df.dropna(how="all").reset_index(drop=True)
    if df.empty:
        raise ValueError(f"El catálogo {ruta} está vacío.")

    col_id = next((c for c in df.columns if c.lower() in COLUMNAS_ID), None)
    ids = pd.to_numeric(df[col_id], errors="coerce") if col_id else None
    if col_id and ids.notna().all() and ids.is_unique:
        df = df.drop(columns=col_id)
        df.index = ids.astype(int)
        df.index.name = col_id
    else:
        df.index = range(1, len(df) + 1)
        df.index.name = "id"
    return df


def limpiar_markdown(valor: Any) -> str:
    """Quita lo que no aporta al modelo: URLs de los enlaces, negritas, espacios."""
    texto = str(valor)
    texto = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", texto)   # [texto](url) -> texto
    texto = re.sub(r"\*\*([^*]+)\*\*", r"\1", texto)
    return re.sub(r"\s+", " ", texto).strip()


def valor_util(valor: Any) -> bool:
    return pd.notna(valor) and limpiar_markdown(valor).lower() not in VACIOS


def etiqueta_fila(fila: pd.Series) -> str:
    """Nombre legible del dato: base.tabla.campo, o la columna 'Nombre', o la primera columna."""
    claves = [c for c in fila.index if c.lower() in {"base_datos", "base", "tabla", "campo", "columna"}]
    partes = [limpiar_markdown(fila[c]) for c in claves if valor_util(fila[c])]
    if partes:
        return ".".join(partes)
    col_nombre = next((c for c in fila.index if "nombre" in c.lower()), None)
    if col_nombre and valor_util(fila[col_nombre]):
        return limpiar_markdown(fila[col_nombre])
    return next((limpiar_markdown(v) for v in fila.values if valor_util(v)), "(sin nombre)")


def encabezado_catalogo(df: pd.DataFrame) -> str:
    return "Columnas: id | " + " | ".join(df.columns)


def describir_fila(i: int, fila: pd.Series) -> str:
    valores = [limpiar_markdown(v) if valor_util(v) else "—" for v in fila.values]
    return f"id={i} | " + " | ".join(valores)


# ---------------------------------------------------------------------------
# Pasos del harness
# ---------------------------------------------------------------------------

def paso_perfil(descripcion: str, llm: BaseChatModel, zona: str | None = None) -> PerfilProyecto:
    cadena = cadena_estructurada(PROMPT_PERFIL, llm, PerfilProyecto, "perfil")
    perfil = cadena.invoke({"descripcion": descripcion,
                            "zona": zona or "no indicada (dedúcela de la descripción si se menciona)"})
    for v in perfil.variables_comunales:
        v.peso = max(1, min(5, v.peso))
    return perfil


def paso_kpis(perfil: PerfilProyecto, kpis_usuario: str | None, llm: BaseChatModel,
              sugerir: bool = False) -> ListaKPIs:
    """KPIs opcionales. Sin KPIs propios y sin --sugerir-kpis, no se llama al modelo."""
    if not kpis_usuario and not sugerir:
        return ListaKPIs(kpis=[])
    if not sugerir:
        instruccion = INSTRUCCION_SOLO_USUARIO
    else:
        instruccion = INSTRUCCION_SUGERIR_CON_KPIS if kpis_usuario else INSTRUCCION_SUGERIR_SIN_KPIS
    cadena = cadena_estructurada(PROMPT_KPIS, llm, ListaKPIs, "kpis")
    return cadena.invoke({
        "perfil": perfil.model_dump_json(indent=2),
        "kpis_usuario": kpis_usuario.strip() if kpis_usuario else "(ninguno)",
        "instruccion_sugeridos": instruccion,
    })


def criterios(perfil: PerfilProyecto, kpis: ListaKPIs) -> list[str]:
    """Todo lo que se busca medir con el catálogo: variables comunales y, si hay, KPIs."""
    return [v.nombre for v in perfil.variables_comunales] + [k.nombre for k in kpis.kpis]


def contexto_para_catalogo(perfil: PerfilProyecto, kpis: ListaKPIs) -> str:
    segmentos = "\n".join(f"- {s.nombre}: {s.descripcion} Rasgos: {'; '.join(s.rasgos_medibles)}"
                          for s in perfil.usuarios_objetivo)
    variables = "\n".join(f"- {v.nombre} [{v.tipo}, peso {v.peso}]: {v.que_mide}"
                          for v in sorted(perfil.variables_comunales, key=lambda v: -v.peso))
    texto = (f"{perfil.nombre}: {perfil.resumen}\nZona donde evalúa entrar: {perfil.zona_de_interes}\n\n"
             f"Público objetivo:\n{segmentos}\n\nVariables comunales a medir:\n{variables}")
    if kpis.kpis:
        lista_kpis = "\n".join(f"- {k.nombre}: {k.definicion} (fórmula: {k.formula})" for k in kpis.kpis)
        texto += f"\n\nKPIs:\n{lista_kpis}"
    return texto


def paso_catalogo(df: pd.DataFrame, perfil: PerfilProyecto, kpis: ListaKPIs, llm: BaseChatModel,
                  tamano_lote: int = TAMANO_LOTE, avisar=print) -> dict[int, EvaluacionDato]:
    cadena = cadena_estructurada(PROMPT_CATALOGO, llm, EvaluacionLote, "catálogo")
    contexto = contexto_para_catalogo(perfil, kpis)
    # nombre en minúsculas -> nombre original, para aceptar diferencias de mayúsculas
    nombres = {n.strip().lower(): n for n in criterios(perfil, kpis)}

    def evaluar(ids: list[int]) -> dict[int, EvaluacionDato]:
        lotes = [ids[i:i + tamano_lote] for i in range(0, len(ids), tamano_lote)]
        encabezado = encabezado_catalogo(df)
        entradas = [{"contexto": contexto,
                     "elementos": "\n".join([encabezado] + [describir_fila(i, df.loc[i]) for i in lote])}
                    for lote in lotes]
        avisar(f"  Evaluando {len(ids)} datos en {len(lotes)} lote(s)...")
        resultados = cadena.batch(entradas, config={"max_concurrency": LLAMADAS_EN_PARALELO},
                                  return_exceptions=True)
        if all(isinstance(r, Exception) for r in resultados):
            raise resultados[0]  # p. ej. credenciales inválidas: no tiene sentido seguir
        evaluados: dict[int, EvaluacionDato] = {}
        for lote, res in zip(lotes, resultados):
            if isinstance(res, Exception):
                avisar(f"  Aviso: falló un lote ({type(res).__name__}: {res})")
                continue
            pedidos = set(lote)
            for ev in res.evaluaciones:
                if ev.id in pedidos:
                    ev.puntuacion = max(0, min(100, ev.puntuacion))
                    if ev.nivel_territorial in ("mayor_que_comuna", "sin_territorio"):
                        ev.puntuacion = min(ev.puntuacion, UMBRAL_MEDIA + 9)  # sin datos por comuna: máx. 49
                    # nombres canónicos, sin repetidos; si aparece dos veces, gana "directo"
                    mide: dict[str, str] = {}
                    for m in ev.mide:
                        nombre = nombres.get(m.variable.strip().lower())
                        if nombre and mide.get(nombre) != "directo":
                            mide[nombre] = m.ajuste
                    ev.mide = [Medicion(variable=n, ajuste=a) for n, a in mide.items()]
                    evaluados[ev.id] = ev
        return evaluados

    todos = list(df.index)
    evaluados = evaluar(todos)
    faltan = [i for i in todos if i not in evaluados]
    if faltan:
        avisar(f"  Reintentando {len(faltan)} dato(s) que quedaron sin evaluar...")
        evaluados.update(evaluar(faltan))
    return evaluados


# ---------------------------------------------------------------------------
# Resultados
# ---------------------------------------------------------------------------

def prioridad(p: int | None) -> str:
    if p is None:
        return "sin evaluar"
    if p >= UMBRAL_ALTA:
        return "alta"
    if p >= UMBRAL_MEDIA:
        return "media"
    if p >= UMBRAL_DESCARTE:
        return "baja"
    return "descartar"


SEPARADOR = "; "


def tabla_puntuada(df: pd.DataFrame, evaluaciones: dict[int, EvaluacionDato]) -> pd.DataFrame:
    out = df.copy()
    out.insert(0, "dato", [etiqueta_fila(df.loc[i]) for i in df.index])
    out.insert(0, df.index.name or "id", df.index)
    ev = [evaluaciones.get(i) for i in df.index]
    out["puntuacion"] = [e.puntuacion if e else None for e in ev]
    out["prioridad"] = [prioridad(e.puntuacion if e else None) for e in ev]
    out["nivel_territorial"] = [e.nivel_territorial if e else "" for e in ev]
    out["mide_directo"] = [SEPARADOR.join(m.variable for m in e.mide if m.ajuste == "directo") if e else ""
                           for e in ev]
    out["mide_aproximado"] = [SEPARADOR.join(m.variable for m in e.mide if m.ajuste == "aproximado") if e else ""
                              for e in ev]
    out["uso"] = [e.uso if e else "" for e in ev]
    out["justificacion"] = [e.justificacion if e else "" for e in ev]
    return out.sort_values("puntuacion", ascending=False, na_position="last")


NIVEL_TEXTO = {"comuna_o_menor": "por comuna", "mayor_que_comuna": "solo región/país",
               "sin_territorio": "sin territorio", "no_claro": "no claro", "": "-"}
DIRECCION_TEXTO = {"mas_es_mejor": "más alto", "menos_es_mejor": "más bajo"}


def _celda(texto: Any) -> str:
    return str(texto).replace("|", "/").replace("\n", " ")


def primer_enlace(fila: pd.Series) -> str | None:
    for valor in fila.values:
        if isinstance(valor, str):
            m = re.search(r"https?://[^\s)\]]+", valor)
            if m:
                return m.group(0)
    return None


def _contiene(columna: pd.Series, nombre: str) -> pd.Series:
    return columna.apply(lambda s: nombre in str(s).split(SEPARADOR))


def fuentes_para(evaluadas: pd.DataFrame, nombre: str) -> pd.DataFrame:
    """Fuentes que miden `nombre`, ordenadas: por comuna antes que regionales, medición
    directa antes que aproximada y, a igualdad, por puntaje. Agrega la columna `directo`."""
    directo = _contiene(evaluadas["mide_directo"], nombre)
    aproximado = _contiene(evaluadas["mide_aproximado"], nombre)
    cubren = evaluadas[directo | aproximado].assign(directo=directo[directo | aproximado])
    orden = ((cubren["nivel_territorial"] == "comuna_o_menor").astype(int) * 2000
             + cubren["directo"].astype(int) * 1000 + cubren["puntuacion"])
    return cubren.loc[orden.sort_values(ascending=False).index]


def estado_cobertura(fuentes: pd.DataFrame) -> str:
    buenas = fuentes[(fuentes["nivel_territorial"] == "comuna_o_menor") & fuentes["directo"]
                     & (fuentes["puntuacion"] >= UMBRAL_ALTA)] if len(fuentes) else fuentes
    if len(buenas):
        return "✅ cubierta"
    if len(fuentes) and (fuentes["puntuacion"] >= UMBRAL_MEDIA).any():
        return "⚠️ parcial"
    return "❌ sin fuente"


def texto_mide(f: pd.Series) -> str:
    directas = [v for v in str(f["mide_directo"]).split(SEPARADOR) if v]
    aproximadas = [f"{v} (aprox.)" for v in str(f["mide_aproximado"]).split(SEPARADOR) if v]
    return "; ".join(directas + aproximadas) or "-"


def reporte_markdown(perfil: PerfilProyecto, kpis: ListaKPIs, tabla: pd.DataFrame, top: int) -> str:
    evaluadas = tabla[tabla["puntuacion"].notna()]
    col_id = tabla.columns[0]
    col_acceso = next((c for c in tabla.columns if "acceso" in c.lower()), None)

    def fuente_corta(f: pd.Series) -> str:
        enlace = primer_enlace(f)
        texto = f"{col_id} {f[col_id]} · {_celda(f['dato'])}"
        return f"{texto} ([abrir]({enlace}))" if enlace else texto

    L: list[str] = [f"# ¿En qué comuna entrar? — {perfil.nombre}", ""]
    L += ["## La empresa", "", perfil.resumen, "",
          f"- **Sector:** {perfil.sector}", f"- **Propuesta de valor:** {perfil.propuesta_valor}",
          f"- **Zona evaluada:** {perfil.zona_de_interes}", ""]
    L += ["## Público objetivo", ""]
    for s in perfil.usuarios_objetivo:
        L.append(f"- **{s.nombre}:** {s.descripcion} Rasgos medibles: {'; '.join(s.rasgos_medibles)}.")

    L += ["", "## Qué medir en cada comuna y con qué fuente", "",
          "| Peso | Variable | Indicador por comuna | Mejor si es | Fuente recomendada | Estado |",
          "|---|---|---|---|---|---|"]
    filas_plan = [(str(v.peso), v.nombre, v.que_mide, DIRECCION_TEXTO[v.direccion])
                  for v in sorted(perfil.variables_comunales, key=lambda v: -v.peso)]
    filas_plan += [("KPI", k.nombre, k.definicion, "-") for k in kpis.kpis]
    for peso, nombre, indicador, mejor in filas_plan:
        fuentes = fuentes_para(evaluadas, nombre)
        if len(fuentes):
            recomendada = fuente_corta(fuentes.iloc[0])
            if not fuentes.iloc[0]["directo"]:
                recomendada += " — aproximada"
            if len(fuentes) > 1:
                recomendada += f" (+{len(fuentes) - 1} más)"
        else:
            recomendada = "-"
        L.append(f"| {peso} | {_celda(nombre)} | {_celda(indicador)} | {mejor} | {recomendada} | "
                 f"{estado_cobertura(fuentes)} |")

    L += ["", "## Cómo comparar las comunas", "",
          "1. Para cada comuna candidata, saca el valor de cada variable con la fuente recomendada.",
          "2. Normaliza cada variable entre 0 y 1 comparando las comunas candidatas "
          "(la más baja = 0, la más alta = 1). Si la variable es «mejor si es más bajo», usa 1 − valor.",
          "3. Índice de la comuna = suma de (peso × valor normalizado) ÷ suma de los pesos.",
          "4. Ordena las comunas por el índice. La primera es la que más concentra a tu público "
          "objetivo en las condiciones que definiste.",
          "",
          "Pesos: " + ", ".join(f"{v.nombre} = {v.peso}" for v in
                                sorted(perfil.variables_comunales, key=lambda v: -v.peso)) + "."]

    extra = f" {col_acceso} |" if col_acceso else ""
    L += ["", f"## Fuentes más útiles (top {top})", "",
          f"| # | Puntos | {col_id} | Fuente | Nivel |{extra} Mide | Por qué |",
          "|---|---|---|---|---|" + ("---|" if col_acceso else "") + "---|---|"]
    for n, (_, f) in enumerate(evaluadas.head(top).iterrows(), 1):
        acceso = f" {_celda(limpiar_markdown(f[col_acceso]))} |" if col_acceso else ""
        L.append(f"| {n} | {int(f['puntuacion'])} | {f[col_id]} | {_celda(f['dato'])} | "
                 f"{NIVEL_TEXTO.get(f['nivel_territorial'], '-')} |{acceso} "
                 f"{_celda(texto_mide(f))} | {_celda(f['justificacion'])} |")

    conteo = tabla["prioridad"].value_counts()
    L += ["", "## Resumen del catálogo", "",
          f"- Fuentes con datos por comuna o más finos: {(tabla['nivel_territorial'] == 'comuna_o_menor').sum()}"]
    for nivel in ["alta", "media", "baja", "descartar", "sin evaluar"]:
        if conteo.get(nivel, 0):
            L.append(f"- Prioridad {nivel}: {conteo[nivel]}")
    if perfil.supuestos:
        L += ["", "## Supuestos del análisis", ""] + [f"- {s}" for s in perfil.supuestos]
    return "\n".join(L) + "\n"


# ---------------------------------------------------------------------------
# Orquestación
# ---------------------------------------------------------------------------

def ejecutar(descripcion: str, catalogo: pd.DataFrame, kpis_usuario: str | None = None,
             sugerir_kpis: bool = False, top: int = 15, carpeta_salida: str | Path = "salida",
             tamano_lote: int = TAMANO_LOTE, modelo: str = MODELO_POR_DEFECTO, zona: str | None = None,
             llm_analisis: BaseChatModel | None = None, llm_catalogo: BaseChatModel | None = None,
             avisar=print) -> dict[str, Path]:
    llm_analisis = llm_analisis or crear_modelo(modelo, "analisis")
    llm_catalogo = llm_catalogo or crear_modelo(modelo, "catalogo")
    avisar(f"Modelo: {normalizar_modelo(modelo)[1]}")

    avisar("1/3 Entendiendo la empresa y su público objetivo...")
    perfil = paso_perfil(descripcion, llm_analisis, zona)
    avisar(f"  -> {perfil.nombre}: {perfil.resumen}")
    avisar(f"  -> zona evaluada: {perfil.zona_de_interes}")
    for v in sorted(perfil.variables_comunales, key=lambda v: -v.peso):
        avisar(f"  -> variable (peso {v.peso}): {v.nombre}")

    if kpis_usuario or sugerir_kpis:
        avisar("2/3 KPIs...")
        kpis = paso_kpis(perfil, kpis_usuario, llm_analisis, sugerir_kpis)
        for k in kpis.kpis:
            avisar(f"  -> KPI ({k.origen}): {k.nombre}")
    else:
        avisar("2/3 Sin KPIs: se usan solo las variables comunales.")
        kpis = ListaKPIs(kpis=[])

    avisar(f"3/3 Buscando en el catálogo qué fuentes miden esas variables ({len(catalogo)} fuentes)...")
    evaluaciones = paso_catalogo(catalogo, perfil, kpis, llm_catalogo, tamano_lote, avisar)
    tabla = tabla_puntuada(catalogo, evaluaciones)

    salida = Path(carpeta_salida)
    salida.mkdir(parents=True, exist_ok=True)
    rutas = {
        "reporte": salida / "reporte.md",
        "catalogo": salida / "catalogo_puntuado.csv",
        "analisis": salida / "analisis.json",
    }
    rutas["reporte"].write_text(reporte_markdown(perfil, kpis, tabla, top), encoding="utf-8")
    tabla.to_csv(rutas["catalogo"], index=False, encoding="utf-8-sig")  # utf-8-sig: Excel muestra bien las tildes
    rutas["analisis"].write_text(json.dumps(
        {"perfil": perfil.model_dump(), "kpis": kpis.model_dump()["kpis"]},
        ensure_ascii=False, indent=2), encoding="utf-8")

    avisar("\nFuente recomendada para cada variable:")
    evaluadas = tabla[tabla["puntuacion"].notna()]
    for v in sorted(perfil.variables_comunales, key=lambda v: -v.peso):
        fuentes = fuentes_para(evaluadas, v.nombre)
        mejor = fuentes.iloc[0]["dato"] if len(fuentes) else "-"
        avisar(f"  {estado_cobertura(fuentes)[:1]} (peso {v.peso}) {v.nombre}: {mejor}")
    return rutas


# ---------------------------------------------------------------------------
# Línea de comandos
# ---------------------------------------------------------------------------

def texto_o_archivo(valor: str | None) -> str | None:
    if not valor:
        return None
    ruta = Path(valor)
    if ruta.is_file():
        return ruta.read_text(encoding="utf-8")
    return valor


def leer_varias_lineas(pregunta: str) -> str:
    print(pregunta + " (termina con una línea vacía)")
    lineas = []
    while True:
        linea = input("> ")
        if not linea.strip():
            break
        lineas.append(linea)
    return "\n".join(lineas)


def main() -> int:
    load_dotenv()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    p = argparse.ArgumentParser(description="¿En qué comuna entrar? Harness con LangChain (cualquier modelo)")
    p.add_argument("--modelo", default=os.getenv("MODELO", MODELO_POR_DEFECTO),
                   help="proveedor:modelo, p. ej. anthropic:claude-opus-5-5, openai:gpt-5, "
                        "google_genai:gemini-2.5-pro, ollama:llama3.1")
    p.add_argument("--empresa", help="Descripción de la empresa/proyecto, o ruta a un .txt/.md")
    p.add_argument("--zona", help="Opcional: región, ciudad o lista de comunas donde evalúas entrar")
    p.add_argument("--catalogo", help="Ruta al catálogo de datos (.md, .csv o .xlsx)")
    p.add_argument("--kpis", help="Opcional: KPIs propios (texto o ruta a .txt, uno por línea)")
    p.add_argument("--sugerir-kpis", action="store_true",
                   help="Que el modelo proponga KPIs (si no das ninguno) o complete los tuyos")
    p.add_argument("--top", type=int, default=15, help="Cuántos datos recomendados mostrar en el reporte")
    p.add_argument("--lote", type=int, default=TAMANO_LOTE, help="Filas del catálogo por llamada")
    p.add_argument("--salida", default="salida", help="Carpeta donde guardar los resultados")
    p.add_argument("--max-filas", type=int, help="Usar solo las primeras N filas (para pruebas baratas)")
    args = p.parse_args()

    descripcion = texto_o_archivo(args.empresa)
    if not descripcion:
        descripcion = leer_varias_lineas("Describe la empresa: qué hace, quién es su público objetivo "
                                         "y a qué lugar quiere entrar.")
    zona = args.zona
    if args.empresa is None and zona is None:
        zona = input("Opcional: región, ciudad o comunas donde evalúas entrar (Enter para omitir): ").strip() or None
    catalogo_ruta = args.catalogo or input("Ruta del catálogo de datos (.md, .csv o .xlsx): ").strip().strip('"')
    kpis = texto_o_archivo(args.kpis)
    if args.empresa is None and args.kpis is None:
        kpis = leer_varias_lineas("Opcional: KPIs de tus usuarios objetivo, uno por línea. "
                                  "Déjalo vacío si no tienes.") or None

    try:
        catalogo = cargar_catalogo(catalogo_ruta)
        if args.max_filas:
            catalogo = catalogo.head(args.max_filas)
        rutas = ejecutar(descripcion, catalogo, kpis, args.sugerir_kpis,
                         args.top, args.salida, args.lote, args.modelo, zona)
    except (ErrorModelo, ValueError, FileNotFoundError) as e:
        print(f"\nError: {e}", file=sys.stderr)
        return 1
    except Exception as e:  # errores del proveedor: clave, límite de uso, conexión...
        texto = str(e)
        print(f"\nError del modelo ({type(e).__name__}): {texto}", file=sys.stderr)
        pistas = ("api key", "api_key", "auth", "401", "403", "credential", "connect", "refused")
        if any(p in texto.lower() for p in pistas):
            print(ayuda_credenciales(args.modelo), file=sys.stderr)
        elif "429" in texto or "rate" in texto.lower():
            print("Llegaste al límite de uso del proveedor. Espera un minuto y vuelve a intentar.",
                  file=sys.stderr)
        return 1

    print("\nListo. Archivos generados:")
    for nombre, ruta in rutas.items():
        print(f"  {nombre:9} {ruta}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
