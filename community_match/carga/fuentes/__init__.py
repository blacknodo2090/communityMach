"""Registro de cargadores: N° del catálogo -> función cargar(indice) -> Resultado."""

REGISTRO: dict[int, tuple[str, callable]] = {}


def fuente(numero: int, nombre: str):
    def registrar(funcion):
        REGISTRO[numero] = (nombre, funcion)
        return funcion
    return registrar


def cargar_modulos():
    from . import censos, encuestas, geodatos, tablas  # noqa: F401  (registran sus fuentes al importarse)
