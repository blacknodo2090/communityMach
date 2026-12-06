import json
from pathlib import Path
from tempfile import TemporaryDirectory

from django.core.management import call_command
from django.test import TestCase

from .models import Region, Comuna, Fuente, DatoComunal


class DiccionarioIndicadoresTests(TestCase):
    def test_claves_y_cobertura_provienen_de_la_base(self):
        region = Region.objects.create(nombre="Ejemplo", orden=1)
        fuente = Fuente.objects.create(numero=347, nombre="Fuente de prueba")
        for i, datos in enumerate([{"afiliados": 0, "_meta": {}}, {"afiliados": None, "activo": False}]):
            comuna = Comuna.objects.create(nombre=str(i), region=region)
            DatoComunal.objects.create(fuente=fuente, comuna=comuna, estado="cargado", datos=datos, nivel="comuna")
        with TemporaryDirectory() as carpeta:
            ruta = Path(carpeta) / "indicadores.json"
            call_command("generar_diccionario_indicadores", salida=ruta, verbosity=0)
            fichas = json.loads(ruta.read_text(encoding="utf-8"))
            self.assertEqual([(f["clave"], f["cobertura"]) for f in fichas], [("activo", 1), ("afiliados", 1)])
            fichas[1].update(descripcion="Texto revisado", revision="aprobada")
            ruta.write_text(json.dumps(fichas), encoding="utf-8")
            call_command("generar_diccionario_indicadores", salida=ruta, verbosity=0)
            self.assertEqual(fichas, json.loads(ruta.read_text(encoding="utf-8")))


    def test_dias_climaticos_excluyen_anios_incompletos_y_conservan_ceros(self):
        import pandas as pd
        from .carga.fuentes.tablas import promedio_dias_anuales

        fechas = pd.date_range("2015-01-01", "2016-12-31")
        indice = pd.MultiIndex.from_arrays([fechas.year, fechas.month, fechas.day], names=["año", "mes", "día"])
        lluvia = pd.DataFrame({"completa": 0., "parcial": 0.}, index=indice)
        lluvia.loc[(2016, 2, 29), :] = 1.
        lluvia.loc[(2016, 1, 1), "parcial"] = float("nan")
        dias = promedio_dias_anuales(lluvia >= 1, lluvia.notna())
        self.assertEqual(dias.to_dict(), {"completa": 0.5, "parcial": 0.0})
