import csv
import json
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import SimpleTestCase
from langchain_core.messages import AIMessage
from langchain_core.outputs import ChatGeneration, LLMResult

from .ia import metricas, recomendador
from .management.commands.evaluar_vectores import EVALUACION


class EvaluacionTests(SimpleTestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        casos = [json.loads(l) for l in (EVALUACION / "casos.jsonl").read_text(encoding="utf8").splitlines()]
        self.casos = [c for c in casos if c["conjunto"] == "prueba"][:2]
        (self.dir / "casos.jsonl").write_text("\n".join(map(json.dumps, self.casos)), encoding="utf8")
        with (EVALUACION / "casos_revision.csv").open(encoding="utf-8-sig", newline="") as f:
            self.filas = [r for r in csv.DictReader(f, delimiter=";") if r["id"] in {c["id"] for c in self.casos}]
        self.filas.sort(key=lambda r: (r["id"], int(r["puesto_borrador"])))
        for f in self.filas:
            f["fuente_revisada"] = f["fuente_borrador"]
            f["puesto_revisado"] = f["puesto_borrador"]
            f["indicadores_revisados"] = f["indicadores_borrador"]
            f["estado_revision_fila"] = "aprobada"
        self.filas[-1]["estado_revision_fila"] = "pendiente"
        self.filas[0]["puesto_revisado"], self.filas[1]["puesto_revisado"] = "2", "1"

    def ejecutar(self):
        with (self.dir / "casos_revision.csv").open("w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, delimiter=";", fieldnames=self.filas[0])
            w.writeheader()
            w.writerows(self.filas)
        call_command("evaluar_vectores", datos=self.dir, stdout=StringIO(), stderr=StringIO(),
                     usd_entrada_millon=1, usd_salida_millon=2)

    def informe(self):
        return json.loads(next((self.dir / "resultados").glob("*.json")).read_text(encoding="utf8"))

    def test_correcciones_validas_y_uso(self):
        def modelo(descripcion, *, traza):
            self.assertEqual(descripcion, self.casos[0]["descripcion"])
            traza.on_chat_model_start({}, [[]], tags=["seleccion_vectores"])
            msg = AIMessage(content="", usage_metadata=dict(input_tokens=20, output_tokens=5, total_tokens=25))
            traza.on_llm_end(LLMResult(generations=[[ChatGeneration(message=msg)]]))
            traza.valida_al_primer_intento = True
            orden = sorted(self.filas[:15], key=lambda r: int(r["puesto_revisado"]))
            return {"recomendaciones": [
                {"numero": int(r["fuente_revisada"]),
                 "indicadores": [{"clave": k} for k in r["indicadores_revisados"].split(" | ") if k]}
                for r in orden]}
        with patch.object(recomendador, "recomendar_vectores", side_effect=modelo) as recomendar:
            self.ejecutar()
        recomendar.assert_called_once()
        inf = self.informe()
        self.assertEqual((inf["aprobados"], inf["omitidos"]), (1, 1))
        m = inf["metricas"]
        for clave in ("ndcg_15", "precision_15", "precision_indicadores", "validez_sin_reintento"):
            self.assertEqual(m[clave], 1)
        self.assertAlmostEqual(m["costo_estimado_usd"], 0.000030)

    def test_gold_invalido_antes_de_llamar(self):
        self.filas[0]["indicadores_revisados"] = "inventada"
        with patch.object(recomendador, "recomendar_vectores") as modelo, self.assertRaises(CommandError):
            self.ejecutar()
        modelo.assert_not_called()

    def test_fallo_permanece_en_denominador(self):
        with patch.object(recomendador, "recomendar_vectores", side_effect=RuntimeError), self.assertRaises(CommandError):
            self.ejecutar()
        m = self.informe()["metricas"]
        self.assertEqual(m["precision_15"], 0)
        self.assertEqual(m["ndcg_15"], 0)
        self.assertIsNone(m["precision_indicadores"])
        self.assertIsNone(m["costo_estimado_usd"])

    def test_sin_aprobados(self):
        self.filas[0]["estado_revision_fila"] = "pendiente"
        with patch.object(recomendador, "recomendar_vectores") as modelo:
            self.ejecutar()
        modelo.assert_not_called()
        self.assertIsNone(self.informe()["metricas"])

    def test_orden_y_precision_parcial(self):
        gold = {i: ["a", "b"] for i in range(15)}
        fuentes = [{"numero": i, "indicadores": [{"clave": "a"}, {"clave": "c"}]} for i in range(15, 0, -1)]
        m = metricas.puntuar(fuentes, gold)
        self.assertEqual(m["precision_15"], 14 / 15)
        self.assertLess(m["ndcg_15"], m["precision_15"])
        self.assertEqual((m["indicadores_correctos"], m["indicadores_elegidos"]), (14, 28))

