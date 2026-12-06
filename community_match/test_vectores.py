from unittest.mock import Mock, patch

from django.test import SimpleTestCase

from .ia import harness, indicadores_v2, metricas, recomendador, vectores


class VectoresTests(SimpleTestCase):
    def setUp(self):
        self.perfil = harness.PerfilProyecto(nombre="Jardín", resumen="Cuidado infantil", sector="educación",
            propuesta_valor="Cuidado", usuarios_objetivo=[], zona_de_interes="Chile", variables_comunales=[],
            supuestos=[])
        df = recomendador.catalogo()
        self.evaluaciones = {n: harness.EvaluacionDato(id=n, puntuacion=100 if n == 347 else 70,
            nivel_territorial="comuna_o_menor", mide=[], uso="Comparar demanda local",
            justificacion="Aporta información territorial") for n in df.index}
        self.dic = vectores.leer_diccionario()
        self.c = vectores.preseleccionar(df, self.evaluaciones, self.dic, 0)
        self.base = vectores.RecomendacionVectores(perfil_resumen="Jardín", como_comparar="Comparar cobertura",
            fuentes=[vectores.completar(c, i, self.perfil) for i,c in enumerate(list(self.c.values())[:15], 1)])

    def test_reintento_corrige_claves_y_duplicados(self):
        mala = self.base.model_copy(deep=True)
        mala.fuentes[0].indicadores[0].clave = "inventada"
        mala.fuentes[2] = mala.fuentes[1]
        cadena = Mock()
        cadena.invoke.side_effect = [mala, self.base]
        traza = metricas.Traza(self.dic)
        salida = vectores.seleccionar(self.perfil, self.c, cadena, traza=traza)
        self.assertFalse(traza.valida_al_primer_intento)
        self.assertEqual(traza.claves_inexistentes, 1)
        self.assertEqual(salida, self.base)
        errores = cadena.invoke.call_args.args[0]["errores"]
        self.assertIn("claves", errores)
        self.assertIn("duplicada", errores)
        self.assertEqual(len(salida.fuentes[0].indicadores), 1)

    def test_puesto_no_se_interpreta_como_peso(self):
        respuesta = self.base.model_copy(deep=True)
        for fuente in respuesta.fuentes:
            fuente.peso = fuente.puesto
        cadena = Mock()
        cadena.invoke.return_value = respuesta
        salida = vectores.seleccionar(self.perfil, self.c, cadena)
        self.assertEqual(cadena.invoke.call_count, 2)
        self.assertEqual(salida.fuentes[0].numero, 347)
        self.assertEqual([f.peso for f in salida.fuentes], [100] + [70] * 14)

    def test_completa_respuesta_corta_y_descarta_fuente_ajena(self):
        mala = self.base.model_copy(deep=True)
        mala.fuentes = mala.fuentes[:3]
        mala.fuentes[0].numero = 9999
        cadena = Mock()
        cadena.invoke.return_value = mala
        salida = vectores.seleccionar(self.perfil, self.c, cadena)
        self.assertEqual(cadena.invoke.call_count, 2)
        self.assertEqual(len({f.numero for f in salida.fuentes}), 15)
        self.assertEqual([f.puesto for f in salida.fuentes], list(range(1,16)))
        for f in salida.fuentes:
            self.assertIsNone(vectores.problema(f, self.c.get(f.numero)))
        self.assertTrue(any(f.datos_a_buscar for f in salida.fuentes))

    def test_bono_y_recomendador_con_diccionario_real(self):
        bonificadas = vectores.preseleccionar(recomendador.catalogo(), self.evaluaciones, self.dic, 5)
        self.assertEqual(len(bonificadas), 30)
        self.assertEqual(set(list(bonificadas)[:len(self.dic)]), set(self.dic))
        cadena = Mock()
        cadena.invoke.return_value = self.base
        with patch.dict("os.environ", {"CM_IA_BONO_CARGADA": "0"}), patch.object(harness, "crear_modelo"), \
             patch.object(harness, "paso_perfil", return_value=self.perfil), \
             patch.object(harness, "paso_catalogo", return_value=self.evaluaciones), \
             patch.object(harness, "cadena_estructurada", return_value=cadena), \
             patch.object(recomendador, "guardar_lista"):
            datos = recomendador.recomendar_vectores("Jardín infantil para familias de la comuna.")
        self.assertEqual(datos["fuentes"], [f["nombre"] for f in datos["recomendaciones"]])
        self.assertEqual(datos["recomendaciones"][0]["indicadores"][0]["clave"], "afiliados_sistema_previsional")
        self.assertEqual(cadena.invoke.call_count, 1)


    def test_plan_v2_corrige_fuente_repetida_y_conserva_pesos(self):
        seleccion = [indicadores_v2.VectorProyecto(numero=n, clave=next(k for k,f in claves.items() if f["unidad"] not in {"categoría","fecha","sí/no"}), peso=19 if i == 0 else 9,
                         sentido="mayor", por_que="Favorece el acceso a servicios.")
                     for i, (n, claves) in enumerate(list(self.dic.items())[:10])]
        valido = indicadores_v2.PlanComparador(perfil_resumen="Cuidados", vectores=seleccion)
        repetido = valido.model_copy(deep=True)
        repetido.vectores[-1] = repetido.vectores[-2]
        cadena = Mock()
        cadena.invoke.side_effect = [repetido, valido]
        with patch("community_match.ia.selector_local.sugerencia", return_value=[v.model_dump() for v in seleccion]) as selector, \
             patch.object(harness, "crear_modelo") as modelo, \
             patch.object(harness, "cadena_estructurada", return_value=cadena):
            resultado = indicadores_v2.planificar_comparacion("Residencia de adultos mayores")
        selector.assert_not_called()
        import json
        entrada = cadena.invoke.call_args.args[0]
        catalogo = json.loads(entrada["catalogo"])
        from .ia import meteo_match
        self.assertEqual(len(catalogo), 388)
        self.assertEqual({i["clave"] for i in catalogo[-1]["indicadores"]}, set(meteo_match.MEDIDAS))
        self.assertEqual(sum(len(f["indicadores"]) for f in catalogo), sum(map(len, self.dic.values())) + len(meteo_match.MEDIDAS))
        self.assertTrue(all(i["descripcion"] for f in catalogo for i in f["indicadores"]))
        self.assertNotIn("propuesta_local", entrada)
        modelo.assert_called_once_with("openai:inkling-2-mini")
        self.assertEqual(cadena.invoke.call_count, 2)
        filas = resultado["recomendaciones"]
        self.assertEqual(len({f["numero"] for f in filas}), 10)
        self.assertEqual([f["peso"] for f in filas], [19] + [9] * 9)

    def test_refinar_clave_preserva_fuente_peso_y_filtra_claves_ajenas(self):
        import numpy as np
        from .ia.selector_local import IndicadoresPorFuente

        modelo = IndicadoresPorFuente(["cuidado"],
            ['[6, "ajena", "menor"]', '[6, "mayores", "mayor"]'],
            np.array([[1., 0.]]), np.array([[10., 2.]]), 1)
        originales = [dict(numero=6, clave="poblacion", sentido="mayor", peso=60),
                      dict(numero=40, clave="clinicas", sentido="mayor", peso=40)]
        resultado = modelo.refinar("cuidado", originales, {6:{"mayores":{}, "poblacion":{}},40:{"clinicas":{}}})
        self.assertEqual(resultado, [dict(numero=6, clave="mayores", sentido="mayor", peso=60), originales[1]])
        self.assertEqual(originales[0]["clave"], "poblacion")

    def test_clima_exterior_mantiene_quince_fuentes_y_peso_acotado(self):
        from .ia import clima
        fuentes = [dict(numero=i, peso=7 if i<=10 else 6) for i in range(1,16)]
        medidas = clima.indicadores_exterior("Una cancha de tenis descubierta")
        plan = clima.ponderar_exterior(fuentes, medidas)
        self.assertEqual(len({v["numero"] for v in plan}),15)
        self.assertEqual(sum(v["peso"] for v in plan),100)
        exterior = next(v for v in plan if v["numero"]==107)
        self.assertEqual(exterior["peso"],6)
        self.assertEqual([(i["clave"],i["sentido"]) for i in exterior["indicadores"]],
                         [("dias_lluvia_por_anio","menor"),("viento_medio_ms","menor")])
        self.assertEqual(clima.indicadores_exterior("Tenis bajo techo"),[])
        self.assertEqual(clima.indicadores_exterior("Escuela de windsurf")[1]["sentido"],"mayor")

class SeleccionDeportivaTests(SimpleTestCase):
    def test_cancha_de_tenis_prioriza_demanda_acceso_y_clima(self):
        from .ia.selector_local import sugerencia

        seleccion = sugerencia("Quiero una cancha de tenis descubierta fuera de Santiago.", vectores.leer_diccionario())
        por_numero = {f["numero"]: f for f in seleccion}
        self.assertEqual(len(por_numero), 15)
        self.assertEqual(sum(f["peso"] for f in seleccion), 100)
        self.assertNotIn(20, por_numero)
        self.assertEqual(por_numero[218]["clave"], "dimension_accesibilidad")
        self.assertEqual(por_numero[86]["sentido"], "menor")
        self.assertEqual(por_numero[107]["peso"], 6)
        self.assertEqual({i["clave"] for i in por_numero[107]["indicadores"]},
                         {"dias_lluvia_por_anio", "viento_medio_ms"})

    def test_los_criterios_responden_al_publico_y_al_objetivo(self):
        from .ia.selector_local import criterios_de_pista

        dic = vectores.leer_diccionario()
        self.assertIsNone(criterios_de_pista("Residencia para adultos mayores", {}, dic))
        propuesta = criterios_de_pista("Escuela de tenis infantil gratuita para reducir la inseguridad alimentaria", {}, dic)
        por_numero = {f["numero"]: f for f in propuesta}
        self.assertEqual(por_numero[6]["clave"], "edad_0_14_2026")
        self.assertIn(20, por_numero)
