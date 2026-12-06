"""API Flask para consultar un catálogo documental simulado.

La aplicación expone:
- GET /health: estado del servicio.
- GET /api/documentos: listado y filtros por categoría o texto.
- GET /api/documentos/<id>: consulta individual.

Los datos se leen desde un JSON montado como solo lectura en el contenedor.
"""

from __future__ import annotations

import json
import logging
import os
from pathlib import Path
from typing import Any

from flask import Flask, jsonify, request
from werkzeug.exceptions import HTTPException


def create_app(test_config: dict[str, Any] | None = None) -> Flask:
    """Crea y configura la aplicación Flask (patrón application factory)."""
    app = Flask(__name__)

    default_data_file = Path(__file__).resolve().parent / "data" / "documentos.json"
    app.config.from_mapping(
        API_ENV=os.getenv("API_ENV", "development"),
        API_VERSION=os.getenv("API_VERSION", "1.0.0"),
        DOCUMENTOS_FILE=os.getenv("DOCUMENTOS_FILE", str(default_data_file)),
    )

    if test_config:
        app.config.update(test_config)

    logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"))

    def load_documents() -> list[dict[str, Any]]:
        """Lee y valida que el catálogo JSON contenga una lista de objetos."""
        data_path = Path(app.config["DOCUMENTOS_FILE"])
        with data_path.open("r", encoding="utf-8") as data_file:
            documents = json.load(data_file)
        if not isinstance(documents, list) or not all(isinstance(item, dict) for item in documents):
            raise ValueError("El catálogo debe ser una lista de objetos JSON.")
        return documents

    @app.get("/health")
    def health():
        """Devuelve un estado sencillo para el healthcheck y el monitoreo."""
        return jsonify(
            {
                "status": "ok",
                "service": "api-documentos",
                "version": app.config["API_VERSION"],
                "environment": app.config["API_ENV"],
            }
        ), 200

    @app.get("/api/documentos")
    def get_documents():
        """Lista documentos; admite categoria y q como filtros opcionales."""
        documents = load_documents()
        category_filter = request.args.get("categoria", "").strip().casefold()
        text_filter = request.args.get("q", "").strip().casefold()

        if category_filter:
            documents = [
                item
                for item in documents
                if str(item.get("categoria", "")).casefold() == category_filter
            ]

        if text_filter:
            searchable_fields = ("titulo", "categoria", "descripcion", "nombre_archivo")
            documents = [
                item
                for item in documents
                if text_filter
                in " ".join(str(item.get(field, "")) for field in searchable_fields).casefold()
            ]

        return jsonify(
            {
                "total": len(documents),
                "filtros": {"categoria": category_filter, "q": text_filter},
                "documentos": documents,
            }
        ), 200

    @app.get("/api/documentos/<int:documento_id>")
    def get_document(documento_id: int):
        """Obtiene un documento específico por su identificador numérico."""
        document = next(
            (item for item in load_documents() if item.get("id") == documento_id),
            None,
        )
        if document is None:
            return jsonify({"error": "Documento no encontrado."}), 404
        return jsonify(document), 200

    @app.errorhandler(FileNotFoundError)
    def handle_missing_data(error: FileNotFoundError):
        app.logger.exception("No se encontró el archivo de catálogo.")
        return jsonify({"error": "El catálogo documental no está disponible."}), 500

    @app.errorhandler(json.JSONDecodeError)
    @app.errorhandler(ValueError)
    def handle_invalid_data(error: Exception):
        app.logger.exception("El catálogo documental no tiene un formato válido.")
        return jsonify({"error": "El catálogo documental tiene un formato inválido."}), 500

    @app.errorhandler(Exception)
    def handle_unexpected_error(error: Exception):
        # Conserva los códigos HTTP propios de Flask (404, 405, etc.).
        if isinstance(error, HTTPException):
            return error
        app.logger.exception("Error inesperado en la API.")
        return jsonify({"error": "Error interno del servicio."}), 500

    return app


# Instancia WSGI utilizada por Gunicorn.
app = create_app()


if __name__ == "__main__":
    # El servidor de desarrollo se reserva para ejecución manual local.
    # En el contenedor se utiliza Gunicorn, definido en el Dockerfile.
    app.run(host="0.0.0.0", port=5000, debug=False)
