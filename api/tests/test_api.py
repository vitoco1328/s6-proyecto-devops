"""Pruebas unitarias de los endpoints de la API Flask."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

# Permite importar app.py cuando unittest se ejecuta desde la raíz del repositorio.
API_SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(API_SRC))

from app import create_app  # noqa: E402


class DocumentApiTests(unittest.TestCase):
    """Prueba los endpoints sin iniciar un servidor HTTP real."""

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.data_file = Path(self.temp_dir.name) / "documentos-test.json"
        self.data_file.write_text(
            json.dumps(
                [
                    {
                        "id": 1,
                        "titulo": "Acta de prueba",
                        "categoria": "Actas",
                        "descripcion": "Documento de coordinación",
                    },
                    {
                        "id": 2,
                        "titulo": "Manual de respaldo",
                        "categoria": "Procedimientos",
                        "descripcion": "Instructivo de respaldo documental",
                    },
                ]
            ),
            encoding="utf-8",
        )
        self.app = create_app(
            {
                "TESTING": True,
                "API_ENV": "test",
                "API_VERSION": "test",
                "DOCUMENTOS_FILE": str(self.data_file),
            }
        )
        self.client = self.app.test_client()

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_health_returns_ok(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["status"], "ok")

    def test_list_documents(self):
        response = self.client.get("/api/documentos")
        body = response.get_json()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(body["total"], 2)
        self.assertEqual(len(body["documentos"]), 2)

    def test_filter_by_category_is_case_insensitive(self):
        response = self.client.get("/api/documentos?categoria=actas")
        body = response.get_json()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(body["total"], 1)
        self.assertEqual(body["documentos"][0]["categoria"], "Actas")

    def test_filter_by_text(self):
        response = self.client.get("/api/documentos?q=respaldo")
        body = response.get_json()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(body["total"], 1)
        self.assertIn("respaldo", body["documentos"][0]["titulo"].casefold())

    def test_get_document_by_id(self):
        response = self.client.get("/api/documentos/1")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["id"], 1)

    def test_missing_document_returns_404(self):
        response = self.client.get("/api/documentos/9999")
        self.assertEqual(response.status_code, 404)


if __name__ == "__main__":
    unittest.main(verbosity=2)
