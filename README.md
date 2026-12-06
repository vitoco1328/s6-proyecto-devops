# s6-proyecto-devops — Catálogo documental local

**Asignatura:** DevOps, Unidad 2 · **Institución:** IACC · **Año:** 2026

## 1. Descripción

Este proyecto implementa una solución web local para una unidad administrativa que necesita consultar un catálogo común de documentos de referencia. El catálogo es simulado y utiliza datos ficticios almacenados en `api/src/data/documentos.json`.

La solución está compuesta por dos servicios:

- **frontend:** Nginx sirve la interfaz HTML, CSS y JavaScript y funciona como proxy inverso.
- **api:** Python Flask entrega el estado de salud y el catálogo documental en formato JSON.

El navegador accede a `http://localhost:8080`. Nginx reenvía `/health` y `/api/...` al servicio `api` por la red interna de Docker Compose, usando `http://api:5000`. El puerto 5000 no se publica en el computador anfitrión.

## 2. Arquitectura y puertos

| Componente | Tecnología | Puerto interno | Puerto del host | Función |
|---|---|---:|---:|---|
| Navegador | Navegador local | — | — | Presenta la aplicación. |
| frontend | `nginx:alpine` | 80 | 8080 | Sirve la interfaz y deriva las solicitudes al backend. |
| api | Python Flask + Gunicorn | 5000 | No publicado | Expone `/health` y `/api/documentos`. |
| Datos | JSON | — | — | Catálogo ficticio montado en solo lectura. |

**Flujo:** Navegador → frontend (Nginx) → api (Flask) → `documentos.json`.

## 3. Estructura del repositorio

```text
s6-proyecto-devops/
├── frontend/
│   ├── src/
│   │   ├── index.html
│   │   ├── styles.css
│   │   └── app.js
│   └── Dockerfile
├── api/
│   ├── src/
│   │   ├── data/
│   │   │   └── documentos.json
│   │   ├── app.py
│   │   └── requirements.txt
│   ├── tests/
│   │   ├── test_api.py
│   │   └── test_integration.py
│   └── Dockerfile
├── config/
│   └── nginx.conf
├── .github/
│   └── workflows/
│       └── ci-pipeline.yml
├── evidencias/
│   ├── README.md
│   └── .gitkeep
├── compose.yaml
├── docker-compose.yml
├── .env.example
├── .gitignore
├── .dockerignore
└── README.md
```

> **Compatibilidad con la pauta:** la figura de referencia muestra `docker-compose.yml`, mientras que las condiciones escritas solicitan `compose.yaml`. Se entregan ambos nombres con contenido idéntico. Los comandos de este README usan `compose.yaml`, que satisface expresamente la condición escrita. Si se edita uno de los archivos, se debe copiar el cambio al otro para mantenerlos sincronizados.

Como material complementario de entrega, la raíz del proyecto incluye `INFORME_TECNICO_APA7.docx` (informe editable en Word), `INFORME_TECNICO_APA7.md` (versión Markdown con los listados de código) y `arquitectura.png` (figura de arquitectura). Estos archivos amplían la documentación; no sustituyen la estructura mínima solicitada.

## 4. Requisitos previos

- Windows 10/11 (o un sistema compatible), Docker Desktop instalado y con el motor iniciado.
- Docker Compose v2 disponible como `docker compose`.
- Python 3.12 o posterior, si se ejecutan las pruebas desde el computador anfitrión.
- Git para versionar y publicar el repositorio.
- Visual Studio Code u otro editor de texto.
- Acceso a Internet durante la primera construcción para descargar las imágenes base y dependencias.

Verifica las herramientas desde PowerShell:

```powershell
docker --version
docker compose version
git --version
```

## 5. Configuración local

Abre PowerShell en la carpeta raíz `s6-proyecto-devops` y crea el archivo local `.env` desde la plantilla:

```powershell
Copy-Item .env.example .env
```

Contenido de `.env.example`:

```dotenv
FRONTEND_PORT=8080
API_ENV=development
API_VERSION=1.0.0
```

Son valores de demostración, no credenciales. El archivo `.env` local está excluido mediante `.gitignore`; no lo agregues al repositorio. Si en una ampliación se incorporan claves, contraseñas o tokens, deben gestionarse mediante variables protegidas del entorno o GitHub Actions Secrets y nunca escribirse en el código, las capturas ni este repositorio.

Para ejecutar las pruebas de Python en Windows, crea y activa un entorno virtual e instala las dependencias de la API:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r api\src\requirements.txt
```

La carpeta `.venv` está excluida del repositorio mediante `.gitignore`.

## 6. Validar, construir y ejecutar

Primero valida la definición declarativa:

```powershell
docker compose -f compose.yaml config
```

Si el comando finaliza sin errores, construye e inicia los dos servicios:

```powershell
docker compose -f compose.yaml up -d --build
```

Comprueba el estado:

```powershell
docker compose -f compose.yaml ps
```

Espera a que los healthchecks indiquen `healthy`. El frontend depende de que `api` esté saludable (`depends_on: condition: service_healthy`).

Abre la aplicación en el navegador:

```text
http://localhost:8080
```

## 7. Endpoints y pruebas manuales

La API se consume a través de Nginx, por el puerto 8080. No se debe llamar a `localhost:5000` desde el host porque ese puerto no está publicado.

### 7.1 Salud

```powershell
Invoke-RestMethod http://localhost:8080/health
```

Respuesta esperada (campos): `status: ok`, `service: api-documentos`, versión y entorno.

### 7.2 Catálogo completo

```powershell
Invoke-RestMethod http://localhost:8080/api/documentos
```

La respuesta contiene `total`, filtros aplicados y una lista `documentos`.

### 7.3 Filtro por categoría

```powershell
Invoke-RestMethod "http://localhost:8080/api/documentos?categoria=Actas"
```

Las categorías ficticias son Actas, Formularios, Informes, Procedimientos y Reglamentos.

### 7.4 Búsqueda de texto

```powershell
Invoke-RestMethod "http://localhost:8080/api/documentos?q=respaldo"
```

### 7.5 Consulta individual

```powershell
Invoke-RestMethod http://localhost:8080/api/documentos/1
```

Un identificador inexistente, por ejemplo `9999`, debe responder HTTP 404.

## 8. Pruebas automatizadas

Las pruebas unitarias utilizan el cliente de pruebas de Flask y no requieren levantar un servidor. Desde la raíz del repositorio, con el entorno virtual activado:

```powershell
python -m unittest discover -s api\tests -p "test_api.py" -v
```

La prueba de integración consulta la aplicación publicada por Nginx. Primero se deben levantar los contenedores con `docker compose up -d --build`; después:

```powershell
python api\tests\test_integration.py
```

La prueba de integración verifica `/health`, `/api/documentos` y el filtro `categoria=Actas` desde `http://localhost:8080`. No accede al puerto 5000 del host.

## 9. Logs, healthchecks y detención

Logs de cada servicio:

```powershell
docker compose -f compose.yaml logs frontend
docker compose -f compose.yaml logs api
```

Logs de ambos servicios en tiempo real:

```powershell
docker compose -f compose.yaml logs -f frontend api
```

Estado detallado de los servicios:

```powershell
docker compose -f compose.yaml ps
```

Detención ordenada:

```powershell
docker compose -f compose.yaml down
```

`down` detiene y elimina los contenedores y la red del proyecto. No elimina el código fuente ni el JSON que está en la carpeta del proyecto.

## 10. Docker Compose: decisiones de configuración

- `services.api` construye la API desde `api/Dockerfile`, expone internamente el puerto 5000 y no declara `ports`.
- `services.frontend` construye Nginx desde `frontend/Dockerfile` y publica `8080:80`.
- `depends_on` con `condition: service_healthy` ordena el inicio del frontend después de que la API supere su healthcheck.
- `networks.devops-network` crea una red bridge propia. El nombre de servicio `api` funciona como nombre DNS interno.
- `volumes` monta `api/src/data` en `/app/data` con `read_only: true`.
- `environment` configura entorno, versión y ruta del catálogo sin incrustarlos en el código.
- `healthcheck` comprueba la API y el frontend.
- `restart: unless-stopped` permite reinicio automático ante salidas inesperadas, mientras el servicio no haya sido detenido expresamente.

## 11. Pipeline GitHub Actions

El workflow se encuentra en `.github/workflows/ci-pipeline.yml` y se activa mediante `push` y `pull_request` dirigidos a `main`. Incluye cuatro jobs:

1. `validate-compose`: checkout y validación con `docker compose -f compose.yaml config --quiet`.
2. `build`: construye las imágenes frontend y API.
3. `test`: instala dependencias, ejecuta pruebas unitarias, inicia Compose y ejecuta la prueba HTTP de integración; siempre intenta detener el entorno.
4. `deploy-simulado`: valida nuevamente la configuración y muestra el comando de despliegue local, sin ejecutar una publicación externa.

Cada job de GitHub Actions dispone de un runner independiente; por eso el job `test` vuelve a construir el stack con `up -d --build`. Esto evita depender de imágenes construidas en otro runner.

## 12. Publicar el repositorio en GitHub

Crea un repositorio vacío en GitHub llamado `s6-proyecto-devops`. Desde PowerShell, en la raíz del proyecto:

```powershell
git init
git add .
git commit -m "chore: estructura inicial del proyecto DevOps"
git branch -M main
git remote add origin https://github.com/USUARIO/s6-proyecto-devops.git
git push -u origin main
```

Reemplaza `USUARIO` por tu nombre de usuario de GitHub. Para cambios posteriores:

```powershell
git add .
git commit -m "feat: mejora del catálogo documental"
git push
```

Después abre la pestaña **Actions** del repositorio, selecciona `CI - Catálogo documental DevOps` y revisa el resultado y los logs de cada job. La existencia del archivo workflow no demuestra por sí sola que haya pasado; debe revisarse una ejecución real.

## 13. Evidencias para el portafolio

Guarda capturas reales en `evidencias/`. La lista sugerida está en `evidencias/README.md`. Como mínimo, captura:

- Árbol del proyecto en el editor.
- Contenido de ambos Dockerfile y `compose.yaml`.
- Resultado correcto de `docker compose config`.
- Repositorio GitHub e historial de commits.
- Resumen y logs del workflow.
- `docker compose ps` con los dos servicios saludables.
- Aplicación web abierta en `http://localhost:8080`.
- Respuesta de `/health` y `/api/documentos`.
- Logs de frontend y API.
- Detención con `docker compose down`.
- `.env.example` y `.gitignore`, sin mostrar el contenido del `.env` real.

No se deben inventar capturas, resultados ni enlaces. Las evidencias deben obtenerse desde el computador del estudiante y su repositorio.

## 14. Diagnóstico de errores frecuentes

| Síntoma | Causa probable | Acción correctiva |
|---|---|---|
| `docker compose` no se reconoce | Docker Desktop no está instalado, no está iniciado o no está en PATH. | Inicia Docker Desktop y verifica `docker compose version`. |
| Error al construir la API | Ruta incorrecta al Dockerfile o dependencia no descargada. | Comprueba `api/Dockerfile`, `requirements.txt` y conexión a Internet. |
| Frontend devuelve 502 | API no está saludable o Nginx usa una dirección incorrecta. | Revisa `docker compose ps`, logs y `proxy_pass http://api:5000`. |
| API responde 404 en `/api/documentos` | Ruta de proxy alterada o endpoint incorrecto. | Mantén `proxy_pass http://api:5000;` sin URI final en `location /api/`. |
| Puerto 8080 ocupado | Otro proceso usa el puerto del host. | Detén el proceso o cambia `FRONTEND_PORT` en `.env`. |
| Healthcheck API falla | Flask no inicia, el catálogo no se encuentra o el contenedor no puede enlazar el puerto. | Revisa `docker compose logs api` y ruta `/app/data/documentos.json`. |
| Workflow falla en integración | Contenedores aún no responden o endpoint no coincide. | Revisa logs; el script espera el health endpoint y entrega errores de diagnóstico. |

## 15. Limitaciones y mejoras futuras

La solución es una demostración académica con datos ficticios y solo lectura. No incorpora autenticación, autorización, base de datos transaccional, carga de documentos, auditoría institucional ni almacenamiento de archivos reales. Para un escenario productivo se recomienda incorporar control de acceso, base de datos, gestión de versiones, backups, observabilidad, análisis de vulnerabilidades y pinning de imágenes por digest. La etiqueta `nginx:alpine` se mantiene porque corresponde a la tecnología base indicada en la pauta; para una cadena de suministro más reproducible se debe fijar una versión o digest validado.

## 16. Referencias (APA 7)

Docker. (s. f.-a). *Networking in Compose*. Docker Docs. https://docs.docker.com/compose/how-tos/networking/

Docker. (s. f.-b). *Define services in Docker Compose*. Docker Docs. https://docs.docker.com/reference/compose-file/services/

GitHub. (s. f.). *Workflow syntax for GitHub Actions*. GitHub Docs. https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax

Pallets Projects. (s. f.). *Testing Flask applications*. Flask Documentation. https://flask.palletsprojects.com/en/stable/testing/

F5, Inc. (s. f.). *Module ngx_http_proxy_module*. NGINX Documentation. https://nginx.org/en/docs/http/ngx_http_proxy_module.html

---

**Nota de ejecución:** el código y las pruebas quedan preparados en el repositorio. Para declarar la actividad ejecutada, el estudiante debe correr Docker Compose y GitHub Actions en sus propios entornos y guardar las evidencias reales.
