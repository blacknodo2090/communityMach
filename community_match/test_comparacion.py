from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.test import TestCase

from .ia import comparacion, indicadores_v2, recomendador
from .models import Comuna, DatoComunal, Fuente, Region


class ComparacionTests(TestCase):
    def setUp(self):
        region = Region.objects.create(nombre="Región de prueba", orden=1)
        fuente = Fuente.objects.create(numero=6, nombre="Proyecciones")
        self.fuentes = [dict(numero=6, nombre=fuente.nombre, peso=80, puesto=1, estado="cargada",
            por_que="Demanda y estructura etaria", datos_a_buscar=[], indicadores=[
                dict(clave="edad_65_mas_2026", sentido="mayor", por_que="Más potenciales residentes."),
                dict(clave="poblacion_2026", sentido="menor", por_que="Priorizar localidades pequeñas."),
                dict(clave="poblacion_2035", sentido="contexto", por_que="Contexto futuro.")])]
        for nombre, mayores, poblacion, estado, nivel in [
            ("A", 20, 40, "cargado", "comuna"), ("B", 20, 100, "cargado", "comuna"),
            ("C", 0, 150, "cargado", "comuna"), ("D", None, 20, "cargado", "comuna"),
            ("E", 500, 20, "pendiente", "comuna"), ("F", 600, 30, "cargado", "region")]:
            comuna = Comuna.objects.create(nombre=nombre, region=region)
            DatoComunal.objects.create(fuente=fuente, comuna=comuna, estado=estado, nivel=nivel,
                datos={"edad_65_mas_2026": mayores, "poblacion_2026": poblacion, "poblacion_2035": 5000})

    def test_ocho_finalistas_cinco_visibles_y_pesos_sin_redistribuir(self):
        fuentes = [dict(numero=1, puesto=1, nombre="A", peso=60),
                   dict(numero=2, puesto=2, nombre="B", peso=40)]
        criterios = {(n, "x"): dict(sentido="mayor", unidad="u", anio=2025) for n in (1, 2)}
        nombres = {i: (f"Comuna {i}", "Región") for i in range(10)}
        meta = {"origen": "Base local"}
        series = {(1, "x"): [(i, i, meta) for i in nombres],
                  (2, "x"): [(i, i, meta) for i in nombres if i != 9]}
        r = comparacion.comparar(fuentes, instantanea=(criterios, series, nombres), pesos_fijos=True)
        self.assertEqual(len(r["finalistas"]), 8)
        self.assertEqual([c["id"] for c in r["comunas"]], [c["id"] for c in r["finalistas"][:5]])
        incompleta = next(c for c in r["finalistas"] if c["id"] == 9)
        self.assertEqual(incompleta["puntaje"], 60)

    def test_evidencia_sentido_empates_ceros_y_cobertura(self):
        r = comparacion.comparar(self.fuentes)
        self.assertEqual([c["nombre"] for c in r["comunas"]], list("DABC"))
        self.assertEqual(r["comparadas"], 4)
        self.assertEqual(r["indicadores_utilizados"], 2)
        self.assertEqual(r["lideres"][0]["comunas"], ["A", "B"])
        self.assertEqual(r["lideres"][1]["comunas"], ["D"])
        d, a, b, c = r["comunas"]
        self.assertAlmostEqual(a["puntaje"], (75+200/3)/2, places=3)
        self.assertEqual(c["evidencia"][0]["valor"], 0)
        self.assertNotIn("valor", d["evidencia"][0])
        self.assertEqual(d["cobertura"], 50)

    def test_pesos_invierten_ranking_y_excluyen_vectores_sin_datos(self):
        region = Region.objects.get()
        fuente = Fuente.objects.create(numero=369, nombre="Centros diurnos")
        self.fuentes.append(dict(numero=369, puesto=2, nombre=fuente.nombre, peso=10, indicadores=[
            dict(clave="centros_diurnos", sentido="mayor", por_que="Red de derivación.")]))
        self.fuentes.append(dict(numero=13, puesto=3, nombre="Encuesta", peso=5, indicadores=[]))
        # Seis comunas con esta fuente, incluyendo dos sin proyección cargada.
        for i, comuna in enumerate(Comuna.objects.filter(region=region).order_by("nombre")):
            DatoComunal.objects.create(fuente=fuente, comuna=comuna, estado="cargado", nivel="comuna",
                                        datos={"centros_diurnos": 10 if i == 2 else i})
        primero = comparacion.comparar(self.fuentes)
        self.assertEqual(primero["comparadas"], 6)
        self.assertEqual(len(primero["comunas"]), 5)
        self.assertEqual(primero["comunas"][0]["nombre"], "D")
        self.fuentes[0]["peso"], self.fuentes[1]["peso"] = 10, 80
        segundo = comparacion.comparar(self.fuentes)
        comuna = segundo["comunas"][0]
        self.assertEqual(comuna["nombre"], "C")
        self.assertAlmostEqual(comuna["puntaje"], 8000/90, places=3)
        self.assertAlmostEqual(sum(v["peso_efectivo"] for v in comuna["vectores"]), 100)
        self.assertIsNone(comuna["vectores"][-1]["puntaje"])
        self.assertEqual(comuna["vectores"][-1]["peso_efectivo"], 0)
        self.assertAlmostEqual(sum(v["aporte"] or 0 for v in comuna["vectores"]), comuna["puntaje"], places=3)

    def test_preferencia_hub_por_cut_y_respaldo_por_indicador(self):
        Comuna.objects.filter(nombre="A").update(codigo_cut="01101")
        Comuna.objects.filter(nombre="B").update(codigo_cut="01107")
        hub = {"6/edad_65_mas_2026": {"anio": 2026, "url": "https://example.org/capa",
                                     "valores": {"01101": 0, "01107": None}},
               "6/poblacion_2026": {"anio": 2024, "url": "", "valores": {"01101": 900}}}
        with patch.object(comparacion.chile_hub, "consultar", return_value=hub):
            salida = comparacion.comparar(self.fuentes)
        valores = {c["nombre"]: c["evidencia"] for c in salida["comunas"]}
        self.assertEqual((valores["A"][0]["valor"], valores["A"][0]["origen"]), (0, "chile-hub"))
        self.assertEqual((valores["A"][1]["valor"], valores["A"][1]["origen"]), (40, "Base local"))
        self.assertEqual((valores["B"][0]["valor"], valores["B"][0]["origen"]), (20, "Base local"))
        self.assertEqual(valores["A"][0]["comparadas"], 3)

    def test_endpoint_con_explicacion_y_archivo(self):
        resultado = dict(fuentes=["Proyecciones"], recomendaciones=self.fuentes)
        def motivos(_, comunas):
            return {c["id"]: "Explicación de prueba" for c in comunas}
        with TemporaryDirectory() as tmp, patch.object(recomendador, "CARPETA_LISTAS", tmp), \
                patch.object(indicadores_v2, "planificar_comparacion", return_value=resultado), \
                patch.object(comparacion, "explicar", side_effect=motivos):
            respuesta = self.client.post("/api/ia/fuentes", {"descripcion": "Busco una comuna para abrir una residencia de mayores."},
                                         content_type="application/json")
            self.assertEqual(respuesta.status_code, 200)
            self.assertEqual(respuesta.json()["comparacion"]["comunas"][0]["explicacion"], "Explicación de prueba")
            from pathlib import Path
            texto = next(Path(tmp).glob("*.txt")).read_text(encoding="utf8")
            self.assertIn("N° 6 Proyecciones", texto)
            self.assertIn("edad_65_mas_2026 (mayor)", texto)


    def test_santiago_excluido_antes_de_calcular_percentiles(self):
        antes = comparacion.comparar(self.fuentes)
        rm = Region.objects.create(nombre="Metropolitana de Santiago", orden=2)
        for nombre, region, cut in [("Ñuñoa", rm, ""), ("Santiago", Region.objects.get(orden=1), "13101")]:
            c = Comuna.objects.create(nombre=nombre, region=region, codigo_cut=cut)
            DatoComunal.objects.create(comuna=c, fuente=Fuente.objects.get(), estado="cargado",
                nivel="comuna", datos={"edad_65_mas_2026": 10000, "poblacion_2026": 1})
        self.assertEqual(comparacion.comparar(self.fuentes), antes)

    def test_viento_estacional_cambia_el_ranking_sin_sustituir_por_media_anual(self):
        fuente = Fuente.objects.create(numero=107, nombre="ARClim")
        clave = "viento_medio_ms"
        for nombre, anual, mensual in [
            ("A", 3, {"12": [310, 31], "1": [62, 31], "2": [28, 28]}),
            ("B", 7, {"12": [93, 31], "1": [93, 31], "2": [84, 28]}),
            ("C", 9, {"12": [620, 31]})]:
            DatoComunal.objects.create(fuente=fuente, comuna=Comuna.objects.get(nombre=nombre),
                estado="cargado", nivel="comuna", datos={clave: anual, "_clima_mensual": {clave: mensual}})
        indicador = dict(clave=clave, sentido="mayor", por_que="Propulsión de tablas")
        fuentes = [dict(numero=107, puesto=1, nombre="ARClim", peso=100, indicadores=[indicador])]
        self.assertEqual(comparacion.comparar(fuentes)["comunas"][0]["nombre"], "C")
        indicador["meses"] = [12, 1, 2]
        ranking = comparacion.comparar(fuentes)["comunas"]
        self.assertEqual([c["nombre"] for c in ranking], ["A", "B"])
        self.assertEqual(ranking[0]["evidencia"][0]["valor"], round(400/90, 3))

    def test_promedio_climatico_sin_dias_observados(self):
        from .ia.clima import valor_temporada
        datos = {"_clima_mensual": {"viento_medio_ms": {"1": [0, 0]}}}
        self.assertIsNone(valor_temporada(datos, "viento_medio_ms", [1]))

    def test_ajuste_reutiliza_datos_congelados_y_valida_regiones(self):
        from django.core.cache import cache
        from uuid import uuid4
        token = uuid4().hex
        original = dict(recomendaciones=self.fuentes, fuentes=["Proyecciones"])
        cache.set("smart-match:" + token, ("Residencia de mayores", original,
                  comparacion.cargar_observaciones(self.fuentes)), 60)
        DatoComunal.objects.all().delete()
        with patch.object(comparacion, "explicar", side_effect=lambda d,cs:{c["id"]:"Evidencia" for c in cs}):
            respuesta = self.client.post("/api/ia/ajustar", {"analisis":token,"regiones":["Región de prueba"],
                "prioridad":6}, content_type="application/json")
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.json()["comparacion"]["comparadas"], 4)
        self.assertEqual(respuesta.json()["recomendaciones"][0]["peso"],100)
        resp = self.client.post("/api/ia/ajustar",{"analisis":token,"regiones":["Inválida"]},content_type="application/json")
        self.assertEqual(resp.status_code,400)
        cache.delete("smart-match:" + token)
        resp = self.client.post("/api/ia/ajustar",{"analisis":token},content_type="application/json")
        self.assertEqual(resp.status_code,410)
