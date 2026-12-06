"""Carga de fuentes de datos por comuna (manage.py cargar_datos_comunales).

Cada fuente tiene un módulo en community_match/carga/fuentes/ con una función
`cargar(indice)` que descarga el archivo oficial, calcula unos pocos indicadores por
comuna y devuelve un Resultado. guardar_resultado() deja un DatoComunal por comuna:
«cargado» con sus indicadores o «no_disponible» con el motivo.
"""
