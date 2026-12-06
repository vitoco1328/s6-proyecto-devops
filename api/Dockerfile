# Imagen oficial liviana de Python para ejecutar la API.
FROM python:3.12-slim

# Evita archivos .pyc y envía los logs directamente a la salida del contenedor.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

# Directorio de trabajo de la aplicación.
WORKDIR /app

# Instala primero las dependencias para aprovechar la caché de capas Docker.
COPY api/src/requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt

# Incorpora el código fuente. El catálogo se montará desde el host como solo lectura.
COPY api/src/ /app/

# Ejecuta el servicio con un usuario no privilegiado.
RUN useradd --create-home --uid 10001 appuser \
    && chown -R appuser:appuser /app
USER appuser

# Puerto interno del servicio; no se publica al host desde Compose.
EXPOSE 5000

# Gunicorn sirve la aplicación WSGI de Flask.
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "--threads", "2", "--access-logfile", "-", "--error-logfile", "-", "app:app"]
