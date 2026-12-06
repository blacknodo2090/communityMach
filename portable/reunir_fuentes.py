"""Reconstruye y verifica el ZIP original descargado en partes desde GitHub Releases."""
import argparse
import hashlib
from pathlib import Path
from tempfile import NamedTemporaryFile

SHA256 = "0b1e4f9aa39a884674801485e23b1b998926d3f852717a86aa15a1c90a81fae3"
TAMANO = 2034459884
TAMANO_PARTE = 24 * 1024 * 1024


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("carpeta", type=Path, help="Directorio que contiene fuentes.zip.parte-001 y las demás partes")
    args = parser.parse_args()
    salida = args.carpeta / "fuentes-originales.zip"
    if salida.exists():
        raise SystemExit(f"Ya existe {salida}. Mueve ese archivo antes de reconstruir otra copia.")
    resumen = hashlib.sha256()
    cantidad = (TAMANO + TAMANO_PARTE - 1) // TAMANO_PARTE
    with NamedTemporaryFile(dir=args.carpeta, delete=False) as archivo:
        temporal = Path(archivo.name)
    try:
        with temporal.open("wb") as archivo:
            for i in range(cantidad):
                parte = args.carpeta / f"fuentes.zip.parte-{i+1:03d}"
                if not parte.is_file() or parte.stat().st_size != min(TAMANO_PARTE, TAMANO - i*TAMANO_PARTE):
                    raise SystemExit(f"Falta la parte {parte.name} o su tamaño es incorrecto.")
                with parte.open("rb") as origen:
                    while bloque := origen.read(1024 * 1024):
                        resumen.update(bloque)
                        archivo.write(bloque)
        if resumen.hexdigest() != SHA256:
            raise SystemExit("Las partes descargadas no reproducen el archivo original. Revisa la descarga.")
        if salida.exists():
            raise SystemExit(f"Ya existe {salida}.")
        temporal.rename(salida)
    finally:
        temporal.unlink(missing_ok=True)
    print(f"ZIP verificado: {salida}")


if __name__ == "__main__":
    main()
