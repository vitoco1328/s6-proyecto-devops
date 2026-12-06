"""Prueba de integración HTTP a través del frontend Nginx.

Se ejecuta desde el host (por ejemplo, GitHub Actions) después de levantar
Docker Compose. No consulta directamente el puerto 5000 de la API.
"""

import json
import os
import sys
import time
import urllib.error
import urllib.request

BASE_URL = os.getenv("BASE_URL", "http://localhost:8080").rstrip("/")


def get_json(path: str, timeout: int = 5):
    request = urllib.request.Request(
        f"{BASE_URL}{path}",
        headers={"Accept": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        body = response.read().decode("utf-8")
        return response.status, json.loads(body)


def wait_for_health(max_attempts: int = 30, delay_seconds: int = 2):
    """Espera a que Nginx y la API respondan a través del proxy."""
    last_error = None
    for _ in range(max_attempts):
        try:
            status, body = get_json("/health")
            if status == 200 and body.get("status") == "ok":
                return
        except (OSError, urllib.error.URLError, ValueError) as error:
            last_error = error
        time.sleep(delay_seconds)
    raise RuntimeError(f"El endpoint /health no respondió. Último error: {last_error}")


def main():
    wait_for_health()

    health_status, health_body = get_json("/health")
    assert health_status == 200, "GET /health debe responder HTTP 200"
    assert health_body.get("service") == "api-documentos"

    documents_status, documents_body = get_json("/api/documentos")
    assert documents_status == 200, "GET /api/documentos debe responder HTTP 200"
    assert documents_body.get("total", 0) >= 1, "El catálogo debe contener documentos"
    assert isinstance(documents_body.get("documentos"), list)

    category_status, category_body = get_json("/api/documentos?categoria=Actas")
    assert category_status == 200, "El filtro de categoría debe responder HTTP 200"
    assert all(
        document.get("categoria", "").casefold() == "actas"
        for document in category_body.get("documentos", [])
    ), "La API debe devolver únicamente documentos de la categoría Actas"

    print("OK: frontend Nginx responde y comunica las solicitudes a la API Flask.")
    print(f"OK: /health -> {health_body}")
    print(f"OK: /api/documentos -> {documents_body['total']} documentos")
    print(f"OK: filtro categoria=Actas -> {category_body['total']} documentos")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:  # Se imprime el motivo para facilitar el diagnóstico en CI.
        print(f"ERROR: {error}", file=sys.stderr)
        raise
