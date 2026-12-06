import json
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from time import time

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import Client, TestCase, override_settings

from .comunas import LISTA_COMUNAS, leer_lista_comunas
from .models import AppState, Comuna, DatoComunal, Fuente, Region
from .services import session_hash
from .storage import empty_state


class CommunityApiTests(TestCase):
    def send(self, client, route, data, method="post"):
        return getattr(client, method)("/api/" + route, data, content_type="application/json")

    def register(self, client, role, name):
        return self.send(client, "register", {
            "role": role, "name": name, "email": f"{name.lower()}@example.invalid", "password": "clave-validá",
        })

    def test_old_node_account_and_session_still_work(self):
        state = empty_state()
        state["users"].append({
            "id": "legacy-id",
            "name": "Cuenta anterior",
            "role": "empresa",
            "email": "anterior@example.invalid",
            "salt": "0123456789abcdef0123456789abcdef",
            "hash": "da067d2fd95d1e110d6a19bf3b3c5f7a21d9e4575f1161f770c58fb8a914d3e3edf0e1f1eb9c7d6960377457ef758e7b45c8bfaf3bd6c8b5ac2ee2254ef8c105",
        })
        state["sessions"][session_hash("legacy-opaque-token")] = {
            "userId": "legacy-id", "expires": round(time() * 1000) + 60_000,
        }
        AppState.objects.filter(pk=1).update(data=state)
        self.client.cookies["cm_session"] = "legacy-opaque-token"
        self.assertEqual(self.client.get("/api/session").json()["user"]["id"], "legacy-id")
        result = self.send(self.client, "login", {"email": "anterior@example.invalid", "password": "Contraseña🙂"})
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.json()["user"]["id"], "legacy-id")
        self.assertNotIn(session_hash("legacy-opaque-token"), AppState.objects.get(pk=1).data["sessions"])
        self.send(self.client, "logout", {})
        self.assertIsNone(self.client.get("/api/session").json()["user"])

    def test_api_matches_the_marketplace_flow_and_permissions(self):
        company, municipality, visitor = Client(), Client(), Client()
        self.assertEqual(self.register(company, "empresa", "Empresa").status_code, 200)
        self.assertEqual(self.register(municipality, "municipalidad", "Municipio").status_code, 200)
        self.assertEqual(self.register(municipality, "municipalidad", "Municipio").status_code, 409)
        created = self.send(company, "posts", {
            "title": "Proveedores locales", "description": "Demostración", "category": "Servicios", "location": "Santiago",
        })
        self.assertEqual(created.status_code, 200)
        post_id = created.json()["id"]
        self.assertNotIn("scenario", created.json())
        self.assertEqual(self.send(municipality, f"posts/{post_id}", {"status": "Cerrada"}, "patch").status_code, 403)
        self.assertEqual(self.send(municipality, f"saved/{post_id}", {}).json(), [post_id])
        contact = self.send(municipality, "collabs", {"postId": post_id, "message": "Buscamos colaborar."})
        self.assertEqual(contact.status_code, 200)
        collab = contact.json()["id"]
        self.assertEqual(company.get("/api/messages").json()[0]["text"], "Buscamos colaborar.")
        self.assertEqual(visitor.get("/api/messages").status_code, 401)
        self.assertEqual(self.send(company, "messages", {"collabId": collab, "text": "Conversemos."}).status_code, 200)
        update = self.send(municipality, f"collabs/{collab}", {"status": "En curso", "validation": {"data": "Sí"}}, "patch")
        self.assertEqual(update.json()["validation"]["data"], "Sí")
        invalid = self.send(municipality, f"collabs/{collab}", {"status": "Inválido", "validation": {"data": "No"}}, "patch")
        self.assertEqual(invalid.status_code, 400)
        self.assertEqual(municipality.get("/api/collabs").json()[0]["validation"]["data"], "Sí")
        self.assertTrue(company.get("/api/notifications").json())
        self.assertEqual(self.send(company, "profile", {"name": "Empresa nueva"}, "patch").status_code, 200)
        self.assertEqual(next(p for p in company.get("/api/posts").json() if p["id"] == post_id)["org"], "Empresa nueva")

    def test_demo_posts_are_isolated_and_voice_accepts_evidence(self):
        community, other = Client(), Client()
        entry = self.send(community, "demo", {"role": "comunidad"})
        self.assertEqual(entry.status_code, 200)
        self.assertTrue(entry.json()["user"]["demo"])
        self.assertTrue(entry.cookies["cm_session"]["httponly"])
        voice = self.send(community, "posts", {
            "kind": "voice", "title": "Transporte", "description": "Prueba", "category": "Movilidad",
            "location": "Santiago", "affected": 120, "urgency": "Alta", "lat": -33.45, "lng": -70.66,
            "evidence": {"name": "prueba.pdf", "data": "data:application/pdf;base64,JVBERi0xLjA="},
        })
        self.assertEqual(voice.status_code, 200)
        self.assertEqual(voice.json()["evidence"]["name"], "prueba.pdf")
        self.assertFalse(any(post["id"] == voice.json()["id"] for post in other.get("/api/posts").json()))

    def test_browser_csrf_and_invalid_payload(self):
        client = Client(enforce_csrf_checks=True)
        self.assertEqual(client.get("/").status_code, 200)
        self.assertEqual(self.send(client, "demo", {"role": "empresa"}).status_code, 403)
        token = client.cookies["csrftoken"].value
        body = json.dumps({"role": "empresa"})
        accepted = client.post("/api/demo", body, content_type="application/json", HTTP_X_CSRFTOKEN=token)
        self.assertEqual(accepted.status_code, 200)
        rejected = client.post("/api/demo", body, content_type="application/json", HTTP_X_CSRFTOKEN=token,
                               HTTP_ORIGIN="https://otro.example")
        self.assertEqual(rejected.status_code, 403)
        self.assertEqual(client.post("/api/demo", "[1]", content_type="application/json", HTTP_X_CSRFTOKEN=token).status_code, 400)

    @override_settings(COMMUNITY_DATABASE_READY=False)
    def test_hosted_api_requires_a_persistent_database(self):
        self.assertEqual(self.client.get("/api/session").status_code, 503)

    def test_legacy_json_import_refuses_to_replace_existing_data(self):
        with TemporaryDirectory() as directory:
            source = Path(directory) / "legacy.json"
            source.write_text(json.dumps({"users": [], "posts": [{"id": "old-post"}], "scenarios": []}), encoding="utf-8")
            call_command("import_legacy_json", source, stdout=StringIO())
            self.assertEqual(AppState.objects.get(pk=1).data["posts"][0]["id"], "old-post")
            with self.assertRaises(CommandError):
                call_command("import_legacy_json", source, stdout=StringIO())


LISTA_PEQUENA = """# Comunas de prueba

## Región de Arica y Parinacota (2 comunas)
- Putre
- Arica

## Región Metropolitana de Santiago (1 comuna)
- Ñuñoa
"""

CATALOGO_PEQUENO = """| N° | Área | Nombre de la base o fuente de datos | Organismo | Tipo de acceso | Enlace y verificación |
|---|---|---|---|---|---|
| 3 | Población | Censo 2024: microdatos | INE | Abierta | [Página ✓](https://example.invalid/censo) |
| 10 | Pobreza | **Encuesta Casen** | Desarrollo Social | Abierta | — |
"""


class ComunaTests(TestCase):
    def crear(self, lista=LISTA_PEQUENA, catalogo=CATALOGO_PEQUENO):
        with TemporaryDirectory() as directory:
            comunas, fuentes = Path(directory) / "comunas.md", Path(directory) / "catalogo.md"
            comunas.write_text(lista, encoding="utf-8")
            fuentes.write_text(catalogo, encoding="utf-8")
            salida = StringIO()
            call_command("crear_perfiles_comunas", comunas=comunas, catalogo=fuentes, stdout=salida)
            return salida.getvalue()

    def test_crea_perfiles_vacios_y_es_idempotente(self):
        self.assertIn("nuevas: 2 regiones, 3 comunas, 2 fuentes", self.crear())
        self.assertEqual(list(Region.objects.values_list("orden", flat=True)), [1, 2])
        self.assertTrue(all(c.adherida and c.fecha_adhesion and c.codigo_cut == "" for c in Comuna.objects.all()))
        self.assertEqual(DatoComunal.objects.count(), 0)
        casen = Fuente.objects.get(numero=10)
        self.assertEqual((casen.nombre, casen.area, casen.tipo_acceso), ("Encuesta Casen", "Pobreza", "Abierta"))
        self.assertIn("nuevas: 0 regiones, 0 comunas, 0 fuentes", self.crear())
        self.assertEqual((Region.objects.count(), Comuna.objects.count(), Fuente.objects.count()), (2, 3, 2))

    def test_lista_incluida_tiene_las_346_comunas(self):
        regiones = leer_lista_comunas(LISTA_COMUNAS.read_text(encoding="utf-8"))
        self.assertEqual(len(regiones), 16)
        self.assertEqual(sum(len(comunas) for _, comunas in regiones), 346)
        self.assertEqual(regiones[0][0], "Región de Arica y Parinacota")

    def test_cantidad_que_no_coincide_con_el_titulo_da_error(self):
        with self.assertRaisesMessage(CommandError, "el título dice 2 comunas, pero la lista trae 1"):
            self.crear(lista="## Región de Prueba (2 comunas)\n- Única\n")
        self.assertEqual(Comuna.objects.count(), 0)

    def test_api_muestra_solo_adheridas_por_region(self):
        self.crear()
        call_command("adhesion_comuna", "putre", stdout=StringIO(), retirar=True)
        respuesta = self.client.get("/api/comunas")
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.json(), {"total": 2, "regiones": [
            {"nombre": "Región de Arica y Parinacota", "comunas": ["Arica"]},
            {"nombre": "Región Metropolitana de Santiago", "comunas": ["Ñuñoa"]},
        ]})
        call_command("adhesion_comuna", "Nunoa", stdout=StringIO(), retirar=True)
        self.assertEqual(self.client.get("/api/comunas").json()["total"], 1)
        with self.assertRaises(CommandError):
            call_command("adhesion_comuna", "Comuna Inexistente", stdout=StringIO())


class CargaDatosComunalesTests(TestCase):
    """Partes del cargador de fuentes que no necesitan red."""

    def setUp(self):
        call_command("crear_perfiles_comunas", stdout=StringIO())

    def test_indice_encuentra_comunas_por_codigo_nombre_y_alias(self):
        from .carga.territorio import IndiceComunas, completar_codigos_cut

        resumen = completar_codigos_cut([(13120, "Ñuñoa"), (11201, "Aisén"), (99999, "Comuna Inventada")])
        self.assertEqual(resumen["nuevos"], 2)
        self.assertEqual(resumen["sin_asignar"], ["Comuna Inventada (99999)"])
        completar_codigos_cut([(1, "Ñuñoa")])  # no sobrescribe un código ya cargado
        indice = IndiceComunas()
        self.assertEqual(indice.buscar("13120").nombre, "Ñuñoa")
        self.assertEqual(indice.buscar(13120.0).nombre, "Ñuñoa")
        self.assertEqual(indice.buscar(nombre="NUNOA").nombre, "Ñuñoa")
        self.assertEqual(indice.buscar(nombre="Coihaique").nombre, "Coyhaique")
        self.assertEqual(indice.buscar(nombre="SAN FCO MOSTAZAL").nombre, "Mostazal")
        self.assertIsNone(indice.buscar(99999, "Comuna Inventada"))

    def test_guardar_deja_un_registro_por_comuna_y_limpia_valores(self):
        import numpy as np

        from .carga.guardar import Resultado, guardar_resultado

        nunoa = Comuna.objects.get(nombre="Ñuñoa")
        resultado = Resultado(meta={"fuente": "prueba"})
        resultado.agregar(nunoa, {"poblacion": np.int64(241467), "vacio": float("nan"), "nada": None,
                                  "grupos": {"a": np.float64(1.5), "b": float("nan")}})
        resumen = guardar_resultado(3, resultado)
        self.assertEqual((resumen["cargadas"], resumen["total"]), (1, 346))
        dato = DatoComunal.objects.get(fuente__numero=3, comuna=nunoa)
        self.assertEqual(dato.estado, DatoComunal.Estado.CARGADO)
        self.assertEqual({k: v for k, v in dato.datos.items() if k != "_meta"}, {"poblacion": 241467, "grupos": {"a": 1.5}})
        self.assertEqual(DatoComunal.objects.filter(fuente__numero=3, estado=DatoComunal.Estado.NO_DISPONIBLE).count(), 345)
        guardar_resultado(3, resultado)  # recargar reemplaza, no duplica
        self.assertEqual(DatoComunal.objects.filter(fuente__numero=3).count(), 346)

    def test_ayudas_de_lectura(self):
        from .carga.fuentes._comun import es_ruido
        from .carga.util import numero

        self.assertEqual([numero(v) for v in ("12.345,6", "198.68", "2262", "-", None, float("nan"))],
                         [12345.6, 198.68, 2262.0, None, None, None])
        self.assertTrue(all(es_ruido(n) for n in ("Notas: (*)", "(**)", "Total País", "Sin dato Comuna", "-")))
        self.assertFalse(any(es_ruido(n) for n in ("Ñuñoa", "Totoral", "Pica")))


class PruebasVectoresTests(TestCase):
    """El generador de pruebas de 15 vectores cumple las reglas de Smart Match."""

    def test_generador_respeta_reglas_y_particiones(self):
        from .ia.pruebas_vectores import generar, leer_vectores, validar

        fuentes = leer_vectores()
        self.assertGreaterEqual(len(fuentes), 15)
        casos = generar(300, semilla=7)
        for caso in casos:
            validar(caso, fuentes)  # 15 fuentes distintas, claves reales, pesos enteros que suman 100
        self.assertEqual(len({c["inputs"]["descripcion_proyecto"] for c in casos}), 300)
        por_split = {}
        for c in casos:
            por_split.setdefault(c["metadata"]["split"], set()).add(c["metadata"]["familia"])
        self.assertFalse(por_split["entrenamiento"] & (por_split.get("validacion", set()) | por_split.get("test", set())))
        self.assertEqual(generar(20, semilla=7)[0]["inputs"], generar(20, semilla=7)[0]["inputs"])  # reproducible

    def test_validar_rechaza_referencias_invalidas(self):
        import copy

        from .ia.pruebas_vectores import generar, leer_vectores, validar

        fuentes, caso = leer_vectores(), generar(1, semilla=3)[0]
        repetida = copy.deepcopy(caso)
        repetida["outputs"]["vectores"][1]["numero"] = repetida["outputs"]["vectores"][0]["numero"]
        inventada = copy.deepcopy(caso)
        inventada["outputs"]["vectores"][0]["clave"] = "indicador_inventado"
        pesos = copy.deepcopy(caso)
        pesos["outputs"]["vectores"][0]["peso"] += 1
        for malo in (repetida, inventada, pesos):
            with self.assertRaises(ValueError):
                validar(malo, fuentes)
