"""Climatología para los meses de operación de un proyecto."""
import re
import unicodedata

MESES = ("enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre")
ACUMULADOS = {
    "precipitacion_anual_mm": "Precipitación acumulada",
    "dias_lluvia_por_anio": "Días con al menos 1 mm de lluvia",
    "dias_secos_templados_por_anio": "Días secos con máxima de 15 a 25 °C",
    "dias_sobre_30c_por_anio": "Días con máxima superior a 30 °C",
}


def nombres_meses(meses):
    return ", ".join(MESES[m-1] for m in meses)


def descripcion_temporada(clave, ficha, meses):
    nombre = ACUMULADOS.get(clave, ficha["descripcion"].rstrip("."))
    if clave.startswith("tmax_media_"):
        nombre = "Temperatura máxima diaria media"
    return f"{nombre} · {nombres_meses(meses)}"


def valor_temporada(datos, clave, meses):
    serie = datos.get("_clima_mensual", {}).get(clave, {})
    partes = [serie.get(str(m)) for m in meses]
    if not partes or any(p is None for p in partes):
        return None
    suma = sum(p[0] for p in partes)
    # Cada parte guarda suma y días por año; los promedios ponderan cada día por igual.
    if clave not in ACUMULADOS:
        dias = sum(p[1] for p in partes)
        if dias <= 0:
            return None
        suma /= dias
    return round(suma, 3)

PESO_EXTERIOR = 6


def indicadores_exterior(descripcion):
    texto = unicodedata.normalize("NFKD", descripcion.casefold()).encode("ascii", "ignore").decode()
    texto = re.sub(r"\b(?:no|nunca) (?:es |son |opera |operamos |se realiza |se realizan )?(?:al aire libre|a la intemperie)\b", "", texto)
    exterior = re.search(r"al aire libre|a la intemperie|a cielo abierto|sin (?:techo|cubierta)|\bdescubiert[ao]s?\b|"
                         r"\b(?:actividad(?:es)?|trabajos?|faenas?|pistas?|canchas?|entrenamientos?) (?:en )?(?:exterior(?:es)?|abiert[ao]s?)\b|"
                         r"\b(?:windsurf|kitesurf|senderismo|montanismo|trail running|ciclismo de ruta|navegacion a vela|regata)\b", texto)
    if not exterior:
        return []
    propulsado = re.search(r"windsurf|kitesurf|navegacion a vela|regata|deporte de vela", texto)
    return [dict(clave="dias_lluvia_por_anio", sentido="menor",
                 por_que="Menos días con lluvia reducen las posibles interrupciones de la actividad exterior."),
            dict(clave="viento_medio_ms", sentido="mayor" if propulsado else "menor",
                 por_que=("El viento aporta propulsión a esta actividad." if propulsado else
                          "Un viento medio menor reduce la exposición durante la actividad exterior."))]


def ponderar_exterior(fuentes, indicadores):
    """Reserva seis puntos al clima y redistribuye los restantes en enteros positivos."""
    otras = sorted((f for f in fuentes if f["numero"] != 107), key=lambda f:-f["peso"])[:14]
    total = sum(f["peso"] for f in otras)
    cuotas = [(100-PESO_EXTERIOR)*f["peso"]/total for f in otras]
    pesos = [max(1,int(c)) for c in cuotas]
    while sum(pesos) < 100-PESO_EXTERIOR:
        i = max(range(len(pesos)),key=lambda j:cuotas[j]-pesos[j])
        pesos[i] += 1
    while sum(pesos) > 100-PESO_EXTERIOR:
        i = max((j for j,p in enumerate(pesos) if p>1),key=lambda j:pesos[j]-cuotas[j])
        pesos[i] -= 1
    clima = next((f for f in fuentes if f["numero"] == 107), {})
    original = clima.get("indicadores", [])
    if not original and clima.get("clave"):
        original = [dict(clave=clima["clave"],sentido=clima["sentido"],por_que="Condición climática elegida para el proyecto.")]
    extras = [i for i in original if i["clave"] not in {x["clave"] for x in indicadores}]
    medidas = [*indicadores, *extras]
    vector = dict(clima, numero=107, peso=PESO_EXTERIOR, clave=medidas[0]["clave"],
                  sentido=medidas[0]["sentido"], indicadores=medidas)
    return sorted([*(dict(f,peso=p) for f,p in zip(otras,pesos)),vector],key=lambda f:-f["peso"])

def meses_del_proyecto(descripcion):
    """Meses explícitos, intervalos inclusivos o estaciones del hemisferio sur."""
    texto = descripcion.casefold()
    if re.search(r"todo el año|todo el ano|durante los doce meses|durante los 12 meses", texto):
        return []
    patron = r"\b(" + "|".join(MESES) + r")\b"
    meses = []
    anterior = None
    for actual in re.finditer(patron, texto):
        ultimo = MESES.index(actual[1]) + 1
        if anterior and re.fullmatch(r"\s*(?:a|hasta|[-–])\s*", texto[anterior.end():actual.start()]):
            primero = MESES.index(anterior[1]) + 1
            meses.extend((primero - 1 + i) % 12 + 1 for i in range(1, (ultimo - primero) % 12 + 1))
        else:
            meses.append(ultimo)
        anterior = actual
    if not meses:
        estaciones = {"verano": (12, 1, 2), "invierno": (6, 7, 8), "otoño": (3, 4, 5), "primavera": (9, 10, 11)}
        for estacion in re.findall(r"\b(verano|invierno|otoño|primavera)\b", texto):
            meses.extend(estaciones[estacion])
    return list(dict.fromkeys(meses)) if len(set(meses)) < 12 else []
