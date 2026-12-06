/* Interacción de la interfaz: consulta los endpoints del mismo origen Nginx. */

const searchForm = document.querySelector("#search-form");
const searchInput = document.querySelector("#search-input");
const categorySelect = document.querySelector("#category-select");
const clearButton = document.querySelector("#clear-button");
const documentsList = document.querySelector("#documents-list");
const resultsSummary = document.querySelector("#results-summary");
const documentCount = document.querySelector("#document-count");
const errorMessage = document.querySelector("#error-message");
const statusDot = document.querySelector("#status-dot");
const statusText = document.querySelector("#status-text");
const apiVersion = document.querySelector("#api-version");

function showError(message) {
  errorMessage.textContent = message;
  errorMessage.hidden = false;
}

function clearError() {
  errorMessage.textContent = "";
  errorMessage.hidden = true;
}

function updateHealth(isHealthy, body = {}) {
  statusDot.classList.remove("ok", "error", "pending");
  statusDot.classList.add(isHealthy ? "ok" : "error");
  statusText.textContent = isHealthy ? "Servicio disponible" : "Servicio no disponible";
  apiVersion.textContent = isHealthy ? (body.version || "Disponible") : "Sin conexión";
}

async function checkHealth() {
  try {
    const response = await fetch("/health", { headers: { Accept: "application/json" } });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const body = await response.json();
    updateHealth(body.status === "ok", body);
  } catch (error) {
    updateHealth(false);
    showError("No fue posible comprobar el estado de la API. Revisa los logs de Docker Compose.");
  }
}

function createDocumentCard(item) {
  // Se utiliza textContent para mostrar los datos como texto, evitando insertar HTML recibido.
  const article = document.createElement("article");
  article.className = "document-card";

  const category = document.createElement("span");
  category.className = "category-tag";
  category.textContent = item.categoria || "Sin categoría";

  const title = document.createElement("h3");
  title.textContent = item.titulo || "Documento sin título";

  const description = document.createElement("p");
  description.textContent = item.descripcion || "Sin descripción disponible.";

  const meta = document.createElement("div");
  meta.className = "document-meta";

  const id = document.createElement("span");
  id.textContent = `ID: ${item.id}`;
  const updated = document.createElement("span");
  updated.textContent = `Actualización: ${item.fecha_actualizacion || "No informada"}`;
  const filename = document.createElement("span");
  filename.textContent = `Archivo de referencia: ${item.nombre_archivo || "No informado"}`;

  meta.append(id, updated, filename);
  article.append(category, title, description, meta);
  return article;
}

async function loadDocuments() {
  clearError();
  documentsList.replaceChildren();
  const parameters = new URLSearchParams();
  const query = searchInput.value.trim();
  const category = categorySelect.value;
  if (query) parameters.set("q", query);
  if (category) parameters.set("categoria", category);

  const suffix = parameters.toString();
  const endpoint = suffix ? `/api/documentos?${suffix}` : "/api/documentos";

  try {
    const response = await fetch(endpoint, { headers: { Accept: "application/json" } });
    if (!response.ok) throw new Error(`La API respondió HTTP ${response.status}`);
    const body = await response.json();
    const documents = body.documentos || [];

    documentCount.textContent = `${body.total} ${body.total === 1 ? "documento" : "documentos"}`;
    resultsSummary.textContent = `${body.total} resultado(s) encontrado(s).`;

    if (documents.length === 0) {
      const empty = document.createElement("p");
      empty.className = "empty-state";
      empty.textContent = "No se encontraron documentos con los filtros seleccionados.";
      documentsList.append(empty);
      return;
    }

    documents.forEach((document) => documentsList.append(createDocumentCard(document)));
  } catch (error) {
    documentCount.textContent = "Sin datos";
    resultsSummary.textContent = "No fue posible cargar el catálogo.";
    showError("No fue posible consultar los documentos. Comprueba que los servicios estén activos.");
    const empty = document.createElement("p");
    empty.className = "empty-state";
    empty.textContent = "Catálogo temporalmente no disponible.";
    documentsList.append(empty);
  }
}

searchForm.addEventListener("submit", (event) => {
  event.preventDefault();
  loadDocuments();
});

clearButton.addEventListener("click", () => {
  searchInput.value = "";
  categorySelect.value = "";
  loadDocuments();
});

checkHealth();
loadDocuments();
