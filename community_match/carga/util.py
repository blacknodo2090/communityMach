"""Herramientas comunes: descargas con caché, recursos CKAN y resumen de archivos."""

import json
import re
import time
import unicodedata
import urllib.request
from pathlib import Path

try:  # usa los certificados de Windows (algunos sitios del Estado no validan con los de Python)
    import truststore

    truststore.inject_into_ssl()
except ImportError:
    pass

CARPETA_DESCARGAS = Path(__file__).resolve().parents[2] / "datos-locales" / "descargas"
UA = {"User-Agent": "Mozilla/5.0 (Community Match; carga de datos comunales)"}
BIDAT = "https://bid-ckan.ministeriodesarrollosocial.gob.cl"
DATOS_GOB = "https://datos.gob.cl"


def clave(texto) -> str:
    """Clave para comparar nombres: sin tildes, minúsculas y solo letras y números."""
    texto = unicodedata.normalize("NFKD", str(texto)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]", "", texto)


def abrir(url: str, timeout=120, datos: bytes | None = None, cabeceras: dict | None = None):
    req = urllib.request.Request(url, data=datos, headers={**UA, **(cabeceras or {})})
    return urllib.request.urlopen(req, timeout=timeout)


def descargar(url: str, nombre: str | None = None, forzar: bool = False) -> Path:
    """Descarga una vez y reutiliza el archivo en las siguientes corridas."""
    CARPETA_DESCARGAS.mkdir(parents=True, exist_ok=True)
    nombre = nombre or re.sub(r"[^\w.-]", "_", url.split("?")[0].rstrip("/").rsplit("/", 1)[-1])[:120]
    destino = CARPETA_DESCARGAS / nombre
    if destino.exists() and destino.stat().st_size > 0 and not forzar:
        return destino
    parcial = destino.with_name(destino.name + ".parcial")
    for intento in range(3):
        try:
            with abrir(url, timeout=300) as respuesta, open(parcial, "wb") as archivo:
                while bloque := respuesta.read(1 << 20):
                    archivo.write(bloque)
            parcial.replace(destino)
            return destino
        except Exception:
            if intento == 2:
                raise
            time.sleep(5 * (intento + 1))
    return destino


def ckan_url(base: str, paquete: str, patron: str) -> str:
    """URL del recurso de un paquete CKAN cuyo nombre o URL coincide con `patron`."""
    with abrir(f"{base}/api/3/action/package_show?id={paquete}", timeout=60) as r:
        recursos = json.load(r)["result"]["resources"]
    for recurso in recursos:
        if re.search(patron, f"{recurso.get('name') or ''} {recurso['url']}", re.I):
            return recurso["url"]
    raise LookupError(f"El paquete {paquete} no tiene un recurso que coincida con «{patron}».")


def numero(valor):
    """Convierte '12.345,6' / '12345.6' / 12345 en float; None si no es número."""
    if valor is None:
        return None
    if isinstance(valor, (int, float)):
        return None if valor != valor else float(valor)  # NaN -> None
    texto = str(valor).strip().replace("\xa0", "").replace(" ", "")
    if not texto or texto in {"-", "—", "*", "s/i", "nan"}:
        return None
    if "," in texto and "." in texto:
        texto = texto.replace(".", "").replace(",", ".")
    elif "," in texto:
        texto = texto.replace(",", ".")
    try:
        return float(texto)
    except ValueError:
        return None


def redondear(valor, decimales=2):
    return None if valor is None else round(float(valor), decimales)


def resumen(ruta: Path, filas: int = 3, hoja=None) -> str:
    """Texto corto con las hojas, columnas y primeras filas de un archivo (para revisar formatos)."""
    import pandas as pd

    ruta = Path(ruta)
    partes = [f"{ruta.name} ({ruta.stat().st_size / 1e6:.1f} MB)"]
    sufijo = ruta.suffix.lower()
    if sufijo in {".xlsx", ".xls"}:
        libro = pd.ExcelFile(ruta)
        partes.append(f"hojas: {libro.sheet_names[:12]}")
        df = libro.parse(hoja if hoja is not None else libro.sheet_names[0], nrows=filas + 8, header=None)
    elif sufijo == ".csv":
        df = pd.read_csv(ruta, nrows=filas, sep=None, engine="python", encoding_errors="replace")
    elif sufijo == ".parquet":
        df = pd.read_parquet(ruta).head(filas)
    elif sufijo == ".dta":
        df = next(pd.read_stata(ruta, chunksize=filas, convert_categoricals=False))
    else:
        return partes[0]
    partes.append(f"columnas ({len(df.columns)}): {[str(c)[:30] for c in df.columns[:40]]}")
    partes.append(df.head(filas + 8).to_string(max_colwidth=22)[:2500])
    return "\n".join(partes)
