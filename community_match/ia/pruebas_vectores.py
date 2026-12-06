"""Generador de pruebas para Smart Match: un proyecto descrito en español -> 15 vectores esperados.

Cada prueba trae la descripción de un proyecto o mercado y la selección de referencia: 15 fuentes
distintas, un indicador real por fuente (de VECTORES_BASE_DE_DATOS.md), si conviene un valor mayor
o menor y un peso entero (los 15 suman 100). Las referencias salen de reglas por temas, no de
revisión experta: sirven para entrenar y medir, y se marcan como «sinteticas_reglas_no_validadas».

    python manage.py generar_pruebas_vectores --cantidad 5000
"""

import hashlib
import random
import re
from dataclasses import dataclass
from pathlib import Path

VECTORES_MD = Path(__file__).with_name("VECTORES_BASE_DE_DATOS.md")
CANTIDAD_VECTORES = 15

# --- Indicadores ------------------------------------------------------------------------------

@dataclass(frozen=True)
class Indicador:
    fuente: int
    nombre_fuente: str
    clave: str
    que_mide: str
    unidad: str
    periodo: str
    comparables: int


def leer_vectores(ruta: Path = VECTORES_MD) -> dict[int, list[Indicador]]:
    """Indicadores usables por fuente: con comunas comparables y que varían entre comunas."""
    texto = ruta.read_text(encoding="utf-8").split("## Catálogo completo de vectores")[0]
    fuentes = {}
    for bloque in re.split(r"\n### ", texto)[1:]:
        numero, nombre = re.match(r"(\d+)\. (.+)", bloque).groups()
        filas = re.findall(r"^\| `([^`]+)` \| ([^|]+)\| ([^|]+)\| ([^|]+)\|[^|]+\|[^|]+\|[^|]+\| (\d+) \| (Sí|No) \|", bloque, re.M)
        usables = [Indicador(int(numero), nombre.strip(), c, q.strip(), u.strip(), p.strip(), int(comp))
                   for c, q, u, p, comp, varia in filas if int(comp) > 0 and varia == "Sí" and not EXCLUIR.search(c)]
        if usables:
            fuentes[int(numero)] = usables
    return fuentes


def huella(ruta: Path = VECTORES_MD) -> str:
    return hashlib.sha256(ruta.read_bytes()).hexdigest()


# Datos de control o de muestra que no sirven para comparar comunas
EXCLUIR = re.compile(r"limite_|encuestad|en_muestra|^manzanas$|comuna_bajo_umbral|cuartil_regional")

# Calidad relativa de cada fuente para comparar comunas hoy (1 = normal)
CALIDAD_FUENTE = {11: 0.25, 5: 0.55, 361: 0.6, 10: 0.8, 78: 0.9}

# Tema -> patrón sobre la clave del indicador
TEMAS = {
    "mercado": r"^(personas|hogares|viviendas|viviendas_ocupadas|poblacion_202[4-6]|poblacion_estimada_2024|hogares_2024|viviendas_2024|poblacion_rsh|hogares_rsh|personas_rsh)$",
    "crecimiento": r"variacion_|promedio_viviendas|viviendas_autorizadas|m2_autorizados|poblacion_2035|transferencias_202",
    "ninos": r"edad_0_4|edad_0_14|pct_0_14|nacimientos",
    "jovenes": r"edad_15_29",
    "adultos": r"edad_30_44|edad_45_64",
    "mayores": r"edad_65|pct_65|edad_80|indice_envejecimiento|^edad_promedio$",
    "dependencia": r"dependencia|postradas|centros_diurnos",
    "discapacidad": r"discapacidad|^en_tramo_0_40$",
    "poder": r"ingreso_hogar|ingreso_per_capita|quintil_v|^pct_isapre$|beneficiarios_isapre|cotizantes_isapre|cargas_isapre|personas_rsh_isapre|monto_mediano|monto_promedio|escolaridad",
    "vulnerabilidad": r"pobreza_ingresos_pct|pobreza_multidimensional_pct|pct_pobreza|quintil_i|inseguridad_alimentaria_pct|cuartil_nacional|ranking_nacional|fonasa_tramo_0_40|pobreza_.*personas",
    "vivienda_precaria": r"hacinad|deficit|allegados|irrecuperables",
    "empleo": r"tasa_ocupacion|afiliados|trabajadores_dependientes",
    "desempleo": r"tasa_desocupacion",
    "economia": r"^empresas$|ventas_anuales|patentes",
    "municipio": r"ingresos_municipales|ingresos_propios|patentes",
    "salud_oferta": r"^establecimientos$|hospitales|atencion_primaria|con_urgencia|^publicos$|^privados$",
    "salud_demanda": r"inscritos_salud|gasto_salud|personas_rsh_fonasa",
    "urbano": r"densidad|pct_urbano|urbana_2017|pct_departamentos|departamentos_2025",
    "rural": r"rural|superficie_km2|area_km2|casas_2025",
    "digital": r"internet|computador",
    "arriendo": r"arrendatarios",
    "propiedad": r"propietarios|transferencias_202|monto_",
    "migrantes": r"nacidos_extranjero",
    "entorno": r"mbht|dimension_social|dimension_ambiental|dimension_accesibilidad|areas_verdes",
    "seguridad": r"dimension_seguridad",
    "educacion": r"matricula_municipal|escolaridad",
    "lluvia": r"dias_lluvia|precipitacion",
    "calor": r"dias_sobre_30|tmax",
    "seco_templado": r"dias_secos_templados",
    "viento": r"viento",
    "sol": r"radiacion",
    "humedad": r"humedad",
    "mujeres": r"^mujeres|pct_mujeres",
}
TEMAS_RE = {t: re.compile(p) for t, p in TEMAS.items()}
ANTIGUO = re.compile(r"_(1952|1970|1982|1992|2002|2017)$|^poblacion_2017$")
TAMANO_TERRITORIAL = re.compile(r"^(area_km2|superficie_km2)$")

RAZON = {
    "mercado": "dimensiona cuántas personas u hogares podrían ser clientes",
    "crecimiento": "muestra si la comuna está creciendo y sumará demanda",
    "ninos": "cuenta a los niños, que son parte central de su público",
    "jovenes": "cuenta a los jóvenes de 15 a 29 años, su público principal",
    "adultos": "cuenta a los adultos en edad de trabajar y formar familia",
    "mayores": "refleja cuántas personas mayores hay",
    "dependencia": "mide personas mayores o con dependencia que necesitan cuidados",
    "discapacidad": "mide personas con discapacidad que requieren apoyo",
    "poder": "aproxima la capacidad de pago de los hogares",
    "vulnerabilidad": "mide pobreza o vulnerabilidad social",
    "vivienda_precaria": "mide carencias de vivienda",
    "empleo": "refleja empleo formal y movimiento laboral",
    "desempleo": "mide desocupación",
    "economia": "refleja actividad empresarial y comercial",
    "municipio": "indica la capacidad financiera del municipio como socio",
    "salud_oferta": "muestra la oferta de salud ya instalada",
    "salud_demanda": "mide la demanda de atención de salud",
    "urbano": "indica densidad y vida urbana",
    "rural": "indica ruralidad o disponibilidad de suelo",
    "digital": "mide acceso digital de los hogares",
    "arriendo": "muestra el peso del arriendo en la comuna",
    "propiedad": "refleja el mercado y el valor de las propiedades",
    "migrantes": "cuenta a la población migrante",
    "entorno": "resume la calidad del entorno urbano",
    "seguridad": "resume la seguridad del entorno",
    "educacion": "refleja el nivel educativo o la educación pública",
    "lluvia": "mide la lluvia, que condiciona la operación al aire libre",
    "calor": "mide el calor, que condiciona la operación",
    "seco_templado": "cuenta días secos y templados aptos para actividades al aire libre",
    "viento": "mide el viento medio",
    "sol": "mide la radiación solar disponible",
    "humedad": "mide la humedad del aire",
    "mujeres": "cuenta a las mujeres, su público principal",
}

# --- Proyectos ---------------------------------------------------------------------------------
# (tipo, sector, maneras de nombrar el negocio, público, temas «tema:peso» con signo = dirección,
#  objetivos permitidos, si usa segmentos de precio)

ARQUETIPOS = [
    ("jardin_infantil", "educación", ["un jardín infantil y sala cuna", "una sala cuna con jornada extendida"], "familias con niños de 0 a 5 años donde ambos padres trabajan", "ninos:5 poder:3 adultos:2 empleo:2 mercado:2 crecimiento:1 seguridad:1", "rie", 1),
    ("preuniversitario", "educación", ["un preuniversitario", "un centro de reforzamiento para la PAES"], "jóvenes de 15 a 19 años y sus familias", "jovenes:5 educacion:3 poder:2 digital:2 mercado:2 urbano:1", "re", 1),
    ("academia_idiomas", "educación", ["una academia de inglés", "un instituto de idiomas"], "adultos jóvenes y profesionales", "adultos:3 jovenes:3 poder:3 educacion:3 digital:2 empleo:2 urbano:1", "re", 1),
    ("colegio_particular", "educación", ["un colegio particular pagado", "un colegio bilingüe"], "familias con hijos en edad escolar y buen ingreso", "ninos:5 poder:5 educacion:3 crecimiento:2 seguridad:2 entorno:1", "re", 0),
    ("centro_formacion_tecnica", "educación", ["un centro de formación técnica", "un instituto de oficios"], "jóvenes y adultos que buscan empleo", "jovenes:4 desempleo:4 adultos:2 vulnerabilidad:2 empleo:2 mercado:1", "rie", 0),
    ("farmacia", "salud", ["una farmacia de barrio", "una farmacia independiente"], "hogares del barrio, con énfasis en adultos mayores", "mayores:4 mercado:3 salud_demanda:3 salud_oferta:-3 urbano:2 poder:1", "re", 1),
    ("clinica_dental", "salud", ["una clínica dental", "un centro odontológico"], "familias y adultos con previsión", "poder:4 adultos:3 mercado:3 salud_oferta:-2 urbano:2 economia:1", "re", 1),
    ("centro_medico", "salud", ["un centro médico ambulatorio", "un centro de especialidades"], "pacientes FONASA e Isapre de la zona", "salud_demanda:4 mayores:3 salud_oferta:-3 mercado:3 poder:2 crecimiento:1", "rie", 1),
    ("optica", "salud", ["una óptica", "una tienda de lentes ópticos"], "adultos mayores y trabajadores de oficina", "mayores:4 poder:3 mercado:3 urbano:2 economia:1", "re", 1),
    ("kinesiologia", "salud", ["un centro de kinesiología", "un centro de rehabilitación física"], "personas mayores, deportistas y personas con discapacidad", "mayores:3 discapacidad:4 salud_demanda:3 salud_oferta:-2 mercado:2", "rie", 1),
    ("laboratorio_clinico", "salud", ["un laboratorio clínico", "una toma de muestras"], "pacientes derivados por consultorios y clínicas", "salud_demanda:5 salud_oferta:2 mercado:3 mayores:2 urbano:1", "re", 0),
    ("centro_dialisis", "salud", ["un centro de diálisis", "una unidad de hemodiálisis"], "pacientes crónicos y adultos mayores", "mayores:4 salud_demanda:4 salud_oferta:3 dependencia:2 mercado:2", "rie", 0),
    ("residencia_mayores", "cuidados", ["una residencia de larga estadía para adultos mayores", "un ELEAM privado"], "personas mayores con dependencia y sus familias", "dependencia:5 mayores:5 salud_oferta:3 poder:2 crecimiento:1", "rie", 1),
    ("centro_diurno", "cuidados", ["un centro diurno para personas mayores", "un centro de día para adultos mayores"], "personas mayores autovalentes o con dependencia leve", "mayores:5 dependencia:4 vulnerabilidad:2 salud_oferta:2 mercado:1", "ie", 0),
    ("cuidado_domiciliario", "cuidados", ["un servicio de cuidado domiciliario", "una empresa de enfermería a domicilio"], "personas postradas o con dependencia y sus familias", "dependencia:5 discapacidad:3 mayores:4 poder:2 salud_demanda:2", "rie", 1),
    ("centro_rehabilitacion_discapacidad", "cuidados", ["un centro de apoyo para personas con discapacidad", "un centro de terapia ocupacional"], "niños y adultos con discapacidad", "discapacidad:5 dependencia:2 vulnerabilidad:2 salud_oferta:2 ninos:2", "ie", 0),
    ("supermercado", "comercio", ["un supermercado de cercanía", "un supermercado mediano"], "hogares que compran semanalmente", "mercado:5 poder:3 crecimiento:3 urbano:2 economia:-1 empleo:1", "re", 1),
    ("almacen", "comercio", ["un minimarket", "un almacén de barrio"], "vecinos del sector", "mercado:5 urbano:3 vulnerabilidad:1 poder:1 crecimiento:1", "re", 1),
    ("ferreteria", "comercio", ["una ferretería", "una tienda de materiales de construcción"], "maestros, constructoras y hogares que remodelan", "crecimiento:5 propiedad:3 economia:2 rural:1 mercado:2 vivienda_precaria:1", "re", 1),
    ("tienda_ropa", "comercio", ["una tienda de ropa", "una tienda de vestuario juvenil"], "mujeres y jóvenes", "mujeres:3 jovenes:3 poder:3 mercado:3 urbano:2 economia:1", "re", 1),
    ("tienda_mascotas", "comercio", ["una tienda de mascotas", "un pet shop"], "hogares con mascotas", "hogares:0 mercado:4 poder:3 propiedad:2 crecimiento:2 rural:1", "re", 1),
    ("panaderia", "gastronomía", ["una panadería", "una panadería y pastelería"], "hogares del barrio", "mercado:5 urbano:3 adultos:1 crecimiento:2", "re", 1),
    ("restaurante_familiar", "gastronomía", ["un restaurante familiar", "una picada de comida casera"], "familias y trabajadores de la zona", "mercado:3 empleo:3 economia:3 poder:2 urbano:2", "re", 1),
    ("cafeteria_especialidad", "gastronomía", ["una cafetería de especialidad", "un café con coworking"], "profesionales jóvenes y estudiantes", "poder:4 jovenes:3 adultos:2 urbano:3 digital:2 economia:2", "re", 0),
    ("comida_rapida", "gastronomía", ["un local de comida rápida", "una sanguchería"], "jóvenes y trabajadores", "jovenes:4 mercado:4 empleo:2 urbano:2 economia:1", "re", 1),
    ("cocina_delivery", "gastronomía", ["una cocina solo para delivery", "una dark kitchen"], "hogares que piden comida por aplicación", "digital:5 urbano:4 poder:3 adultos:2 mercado:2", "re", 1),
    ("lavanderia", "servicios", ["una lavandería de autoservicio", "una lavandería industrial pequeña"], "arrendatarios, estudiantes y hogares pequeños", "arriendo:4 urbano:4 jovenes:2 mercado:3 humedad:1", "re", 1),
    ("gimnasio", "servicios", ["un gimnasio", "un centro de entrenamiento funcional"], "jóvenes y adultos que trabajan", "jovenes:4 adultos:3 poder:3 empleo:2 urbano:2 mercado:2", "re", 1),
    ("barberia", "servicios", ["una barbería", "un salón de belleza"], "hombres y mujeres jóvenes del sector", "jovenes:3 mercado:4 urbano:2 poder:2 mujeres:1", "re", 1),
    ("cowork", "servicios", ["un cowork", "un centro de oficinas compartidas"], "trabajadores independientes y pymes", "economia:4 digital:4 poder:3 adultos:2 urbano:2", "re", 1),
    ("veterinaria", "servicios", ["una clínica veterinaria", "una veterinaria con peluquería canina"], "hogares con mascotas", "mercado:4 poder:3 propiedad:2 crecimiento:2 rural:1", "re", 1),
    ("servicio_tecnico", "servicios", ["un servicio técnico de celulares y computadores", "una tienda de reparación de tecnología"], "hogares y pymes con equipos digitales", "digital:5 mercado:3 economia:2 urbano:2 jovenes:1", "re", 1),
    ("edificio_departamentos", "inmobiliario", ["un edificio de departamentos", "un proyecto de departamentos para arriendo"], "hogares jóvenes y arrendatarios", "crecimiento:5 arriendo:3 poder:3 urbano:3 propiedad:3 entorno:2", "re", 1),
    ("condominio_casas", "inmobiliario", ["un condominio de casas", "un loteo de casas"], "familias que buscan casa propia", "crecimiento:5 propiedad:4 ninos:3 poder:3 rural:2 entorno:2", "re", 1),
    ("vivienda_social", "inmobiliario", ["un proyecto de vivienda social", "una cooperativa de vivienda"], "familias allegadas o con déficit habitacional", "vivienda_precaria:5 vulnerabilidad:4 mercado:2 crecimiento:2 propiedad:-1", "ie", 0),
    ("centro_distribucion", "logística", ["un centro de distribución", "una bodega de última milla"], "empresas y comercio que despachan a hogares", "economia:4 empleo:3 mercado:3 urbano:2 rural:2 crecimiento:2", "re", 0),
    ("taller_mecanico", "logística", ["un taller mecánico", "un servicentro con lubricentro"], "conductores particulares y flotas", "mercado:3 economia:3 empleo:2 adultos:2 poder:2 rural:1", "re", 1),
    ("fibra_optica", "telecomunicaciones", ["un proveedor de internet por fibra óptica", "una empresa de internet hogar"], "hogares sin buena conexión a internet", "digital:-5 mercado:4 crecimiento:3 poder:2 urbano:2", "re", 1),
    ("tienda_tecnologia", "comercio", ["una tienda de tecnología", "una tienda de electrónica"], "jóvenes y hogares conectados", "digital:4 poder:4 jovenes:3 mercado:3 economia:1", "re", 1),
    ("hostal", "turismo", ["un hostal", "un hotel boutique"], "turistas y viajeros de negocios", "seco_templado:3 lluvia:-2 entorno:3 economia:2 seguridad:2 poder:1", "re", 1),
    ("cabanas", "turismo", ["un complejo de cabañas", "un glamping"], "familias en vacaciones y turistas de naturaleza", "seco_templado:4 lluvia:-3 rural:3 entorno:3 calor:-1", "re", 1),
    ("tour_operador", "turismo", ["una empresa de excursiones al aire libre", "un operador de trekking"], "turistas que buscan naturaleza", "seco_templado:5 lluvia:-4 rural:3 viento:-1 entorno:2", "re", 0),
    ("escuela_surf_vela", "deporte", ["una escuela de vela", "una escuela de surf y windsurf"], "jóvenes y turistas deportistas", "viento:5 seco_templado:3 jovenes:3 lluvia:-2 poder:2", "re", 0),
    ("canchas_padel", "deporte", ["un club de pádel con canchas descubiertas", "un complejo de canchas al aire libre"], "adultos y jóvenes que hacen deporte", "lluvia:-4 adultos:3 jovenes:3 poder:3 seco_templado:2 urbano:1", "re", 1),
    ("planta_solar", "energía", ["una planta fotovoltaica", "un parque solar pequeño"], "empresas eléctricas y clientes libres", "sol:5 rural:4 economia:2 lluvia:-2 municipio:1", "re", 0),
    ("secado_frutos", "agroindustria", ["una planta de secado de fruta", "un deshidratador de frutos secos al aire libre"], "productores agrícolas de la zona", "humedad:-5 seco_templado:3 rural:4 empleo:2 lluvia:-3", "re", 0),
    ("vivero", "agroindustria", ["un vivero", "un centro de jardinería"], "hogares con jardín y paisajistas", "propiedad:3 rural:3 poder:3 crecimiento:3 lluvia:1 entorno:1", "re", 1),
    ("comedor_solidario", "social", ["un comedor solidario", "una olla común con apoyo de empresas"], "familias en situación de pobreza e inseguridad alimentaria", "vulnerabilidad:5 mercado:2 desempleo:3 ninos:2 municipio:1", "i", 0),
    ("centro_comunitario", "social", ["un centro comunitario", "una sede vecinal con talleres"], "vecinos de barrios vulnerables", "vulnerabilidad:4 entorno:3 jovenes:2 mayores:2 municipio:2", "i", 0),
    ("programa_empleo", "social", ["un programa de empleo y capacitación", "una oficina de inserción laboral"], "personas desocupadas y jóvenes sin trabajo", "desempleo:5 vulnerabilidad:3 jovenes:3 empleo:-2 educacion:2", "i", 0),
    ("servicios_migrantes", "servicios", ["un centro de atención para migrantes", "una agencia de trámites y remesas"], "población migrante", "migrantes:5 empleo:2 urbano:2 mercado:2 vulnerabilidad:2", "rie", 0),
    ("tienda_gourmet", "comercio", ["una tienda gourmet", "una vinoteca"], "hogares de ingreso alto", "poder:5 mercado:2 adultos:2 urbano:2 economia:2 seguridad:1", "re", 0),
    ("concesionario_autos", "comercio", ["un concesionario de autos", "una automotora de usados"], "hogares con capacidad de crédito", "poder:4 empleo:3 crecimiento:3 mercado:3 rural:1", "re", 1),
]

SEGMENTOS = {
    "económico": ("de precios bajos", {"poder": 0.4, "vulnerabilidad": 1.0, "mercado": 1.3}),
    "medio": ("de precio medio", {}),
    "premium": ("de segmento alto", {"poder": 1.8, "vulnerabilidad": -1.5}),
}
OBJETIVOS = {
    "r": ("rentabilidad", {"economia": 1.0, "crecimiento": 1.0}),
    "i": ("impacto_social", {"vulnerabilidad": 3.0, "vivienda_precaria": 1.0, "poder": -0.7}),
    "e": ("expansion", {"crecimiento": 2.0, "mercado": 1.0}),
}
REGIONES = ["Región de Arica y Parinacota", "Región de Tarapacá", "Región de Antofagasta", "Región de Atacama",
            "Región de Coquimbo", "Región de Valparaíso", "Región del Libertador General Bernardo O'Higgins",
            "Región del Maule", "Región de Ñuble", "Región del Biobío", "Región de La Araucanía", "Región de Los Ríos",
            "Región de Los Lagos", "Región de Aysén", "Región de Magallanes", None]
NOMBRES_A = ["Raíces", "Nexo", "Austral", "Brisa", "Andino", "Cordillera", "Horizonte", "Faro", "Semilla", "Puente",
             "Lumbre", "Altamar", "Quillay", "Copihue", "Mirador", "Cumbre", "Ruta", "Origen", "Sendero", "Alerce"]
NOMBRES_B = ["Sur", "Norte", "Vivo", "Plus", "Chile", "Local", "Común", "Activo", "Claro", "Pacífico", "Nativo", "Uno"]


def _temas(texto: str) -> dict[str, float]:
    return {t: float(p) for t, p in (par.split(":") for par in texto.split()) if t in TEMAS}


def _perfil(arquetipo, segmento, objetivo) -> dict[str, float]:
    pesos = _temas(arquetipo[4])
    for tema, cambio in SEGMENTOS[segmento][1].items():
        if tema in pesos or cambio < 0:
            base = pesos.get(tema, 1.0)
            pesos[tema] = abs(base) * cambio if cambio < 0 else base * cambio
    for tema, extra in OBJETIVOS[objetivo][1].items():
        if extra < 0 and tema in pesos:
            pesos[tema] = pesos[tema] * (1 + extra)
        elif extra > 0:
            signo = -1 if pesos.get(tema, 0) < 0 else 1
            pesos[tema] = pesos.get(tema, 0) + signo * extra
    pesos.setdefault("mercado", 0.5)  # todo proyecto necesita dimensionar su demanda
    return pesos


def seleccionar(fuentes: dict[int, list[Indicador]], pesos: dict[str, float], azar: random.Random) -> list[dict]:
    """Elige 15 fuentes distintas con su mejor indicador; repetir un tema rinde cada vez menos."""
    candidatos = []
    for numero, indicadores in fuentes.items():
        for ind in indicadores:
            temas = [t for t, rx in TEMAS_RE.items() if rx.search(ind.clave)]
            if not temas:
                continue
            principal = max(temas, key=lambda t: abs(pesos.get(t, 0)))
            puntaje = sum(abs(pesos.get(t, 0)) for t in temas)
            puntaje *= CALIDAD_FUENTE.get(numero, 1.0) * (0.5 if ANTIGUO.search(ind.clave) else 1.0)
            puntaje *= 0.4 if TAMANO_TERRITORIAL.search(ind.clave) else 1.0  # superficie ≠ ruralidad
            puntaje = puntaje * (1 + azar.uniform(-0.06, 0.06)) + azar.uniform(0, 0.05)
            candidatos.append((puntaje, ind, principal))
    elegidos, usados_fuente, usos_tema = [], set(), {}
    while len(elegidos) < CANTIDAD_VECTORES:
        mejor = max((c for c in candidatos if c[1].fuente not in usados_fuente),
                    key=lambda c: c[0] * 0.55 ** usos_tema.get(c[2], 0))
        puntaje, ind, tema = mejor
        ajustado = puntaje * 0.55 ** usos_tema.get(tema, 0)
        usos_tema[tema] = usos_tema.get(tema, 0) + 1
        usados_fuente.add(ind.fuente)
        elegidos.append((ajustado, ind, tema))
    return _ponderar(elegidos, pesos)


def _ponderar(elegidos, pesos) -> list[dict]:
    """Pesos enteros (mínimo 1) que suman 100, proporcionales al puntaje ajustado."""
    base = [max(p, 0.01) ** 1.3 for p, _, _ in elegidos]
    total = sum(base)
    crudos = [100 * b / total for b in base]
    enteros = [max(1, int(c)) for c in crudos]
    while sum(enteros) > 100:  # se descuenta solo de vectores con peso mayor que 1
        i = max((j for j in range(len(enteros)) if enteros[j] > 1), key=lambda j: enteros[j] - crudos[j])
        enteros[i] -= 1
    while sum(enteros) < 100:
        i = max(range(len(enteros)), key=lambda j: crudos[j] - enteros[j])
        enteros[i] += 1
    salida = []
    for peso, (_, ind, tema) in sorted(zip(enteros, elegidos), key=lambda x: (-x[0], x[1][1].fuente)):
        sentido = "menor" if pesos.get(tema, 0) < 0 else "mayor"
        salida.append({"numero": ind.fuente, "fuente": ind.nombre_fuente, "clave": ind.clave, "peso": peso,
                       "sentido": sentido, "tema": tema,
                       "por_que": f"{ind.que_mide} {'Un valor mayor' if sentido == 'mayor' else 'Un valor menor'} "
                                  f"favorece al proyecto porque {RAZON[tema]}."})
    return salida


def _descripcion(azar, arquetipo, segmento, objetivo, region, nombre) -> str:
    negocio = azar.choice(arquetipo[2])
    usa_segmento = arquetipo[6]
    seg = f" {SEGMENTOS[segmento][0]}" if usa_segmento else ""
    apertura = azar.choice([f"{nombre} quiere abrir {negocio}{seg}.", f"Somos {nombre} y estamos evaluando instalar {negocio}{seg}.",
                            f"Buscamos la mejor comuna para {negocio}{seg}; el proyecto se llama {nombre}.",
                            f"Nuestra empresa, {nombre}, planea abrir {negocio}{seg}."])
    publico = azar.choice([f"Nuestro público son {arquetipo[3]}.", f"Atendemos principalmente a {arquetipo[3]}.",
                           f"El cliente objetivo: {arquetipo[3]}."])
    meta = {"r": ["Buscamos una comuna donde el negocio sea rentable.", "Queremos recuperar la inversión pronto y crecer."],
            "i": ["Queremos llegar donde más se necesita, a barrios vulnerables.", "Nuestro objetivo es el impacto social, no la ganancia."],
            "e": ["Ya operamos en otra ciudad y queremos expandirnos a una comuna con demanda creciente.",
                  "Es nuestra segunda sede y buscamos una zona que esté creciendo."]}[objetivo]
    lugar = (f"Evaluamos comunas de la {region}." if region else
             azar.choice(["Nos sirve cualquier región fuera de Santiago.", "No tenemos región definida, pero no queremos la Región Metropolitana."]))
    escala = azar.choice([f"La inversión inicial es de {azar.randint(15, 900)} millones de pesos.",
                          f"Partiremos con {azar.randint(3, 60)} trabajadores.",
                          f"Necesitamos un local de unos {azar.randint(40, 2500)} m².", ""])
    clima = ""
    temas = arquetipo[4]
    if "lluvia:-" in temas or "seco_templado" in temas:
        clima = azar.choice(["La lluvia nos obliga a suspender actividades.", "Operamos sobre todo en primavera y verano.",
                             "Necesitamos muchos días secos y templados al año."])
    elif "viento" in temas:
        clima = "Necesitamos viento constante para la actividad."
    elif "sol" in temas:
        clima = "La radiación solar es clave para la producción."
    elif "humedad:-" in temas:
        clima = "El secado es al aire libre, así que nos conviene aire seco."
    partes = [apertura, publico, azar.choice(meta), lugar, escala, clima]
    cuerpo = partes[:2] + azar.sample(partes[2:], k=len(partes) - 2)
    return " ".join(p for p in cuerpo if p)


def generar(cantidad: int = 5000, semilla: int = 2026, ruta: Path = VECTORES_MD) -> list[dict]:
    azar = random.Random(semilla)
    fuentes = leer_vectores(ruta)
    if len(fuentes) < CANTIDAD_VECTORES:
        raise ValueError(f"Se necesitan al menos {CANTIDAD_VECTORES} fuentes con indicadores; hay {len(fuentes)}.")
    firma = huella(ruta)
    casos, vistos = [], set()
    while len(casos) < cantidad:
        arquetipo = azar.choice(ARQUETIPOS)
        objetivo = azar.choice(arquetipo[5])
        segmentos = ["económico", "medio"] if objetivo == "i" else list(SEGMENTOS)
        segmento = azar.choice(segmentos) if arquetipo[6] else "medio"
        region = azar.choice(REGIONES)
        nombre = f"{azar.choice(NOMBRES_A)} {azar.choice(NOMBRES_B)}"
        descripcion = _descripcion(azar, arquetipo, segmento, objetivo, region, nombre)
        if descripcion in vistos:
            continue
        vistos.add(descripcion)
        pesos = _perfil(arquetipo, segmento, objetivo)
        casos.append({
            "inputs": {"descripcion_proyecto": descripcion, "cantidad_vectores": CANTIDAD_VECTORES,
                       "regla": "Elige 15 fuentes distintas, un indicador por fuente, con dirección y pesos enteros que suman 100."},
            "outputs": {"vectores": seleccionar(fuentes, pesos, azar)},
            "metadata": {"sector": arquetipo[1], "tipo_proyecto": arquetipo[0], "segmento": segmento,
                         "objetivo": OBJETIVOS[objetivo][0], "region": region or "fuera de la RM",
                         "familia": f"{arquetipo[0]}|{segmento}|{OBJETIVOS[objetivo][0]}",
                         "origen_etiquetas": "sinteticas_reglas_no_validadas", "generador": "pruebas_vectores v1",
                         "semilla": semilla, "catalogo_sha256": firma},
        })
    _dividir(casos, azar)
    for i, caso in enumerate(casos, 1):
        caso["metadata"]["id_caso"] = f"PV-{i:05d}"
    return casos


def _dividir(casos, azar, validacion=0.1, prueba=0.1):
    """Particiones por familia (tipo, segmento, objetivo): ninguna familia cruza particiones."""
    familias = sorted({c["metadata"]["familia"] for c in casos})
    azar.shuffle(familias)
    tamanos = {f: sum(c["metadata"]["familia"] == f for c in casos) for f in familias}
    metas, destino, cuenta = {"test": prueba * len(casos), "validacion": validacion * len(casos)}, {}, {"test": 0, "validacion": 0}
    for familia in familias:
        split = next((s for s in ("test", "validacion") if cuenta[s] + tamanos[familia] <= metas[s] * 1.05), "entrenamiento")
        destino[familia] = split
        if split != "entrenamiento":
            cuenta[split] += tamanos[familia]
    for caso in casos:
        caso["metadata"]["split"] = destino[caso["metadata"]["familia"]]


def validar(caso, fuentes: dict[int, list[Indicador]]) -> None:
    """Falla si la referencia no cumple las reglas de Smart Match."""
    vectores = caso["outputs"]["vectores"]
    numeros = [v["numero"] for v in vectores]
    if len(vectores) != CANTIDAD_VECTORES or len(set(numeros)) != CANTIDAD_VECTORES:
        raise ValueError(f"{caso['metadata']['id_caso']}: se esperan {CANTIDAD_VECTORES} fuentes distintas")
    if sum(v["peso"] for v in vectores) != 100 or min(v["peso"] for v in vectores) < 1:
        raise ValueError(f"{caso['metadata']['id_caso']}: los pesos deben ser enteros positivos que sumen 100")
    for v in vectores:
        if v["clave"] not in {i.clave for i in fuentes.get(v["numero"], [])}:
            raise ValueError(f"{caso['metadata']['id_caso']}: {v['clave']} no es un indicador usable de la fuente {v['numero']}")
        if v["sentido"] not in ("mayor", "menor"):
            raise ValueError(f"{caso['metadata']['id_caso']}: sentido inválido")
