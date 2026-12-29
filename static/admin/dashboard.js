async function fetchData(url) {
  const response = await fetch(url);
  if (!response.ok) throw new Error("Could not load dashboard data");
  return response.json();
}

function tableMessage(body, message) {
  const row = document.createElement("tr");
  const cell = document.createElement("td");
  cell.colSpan = 2;
  cell.textContent = message;
  row.appendChild(cell);
  body.replaceChildren(row);
}

function tableRow(body, first, second, badgeClass = null) {
  const row = document.createElement("tr");
  const name = document.createElement("td");
  const value = document.createElement("td");
  name.textContent = first;
  if (badgeClass) {
    const badge = document.createElement("span");
    badge.className = `badge ${badgeClass}`;
    badge.textContent = second;
    value.appendChild(badge);
  } else {
    value.textContent = second;
  }
  row.append(name, value);
  body.appendChild(row);
}

async function loadDashboardStats() {
  const status = document.getElementById("stats-status");
  const usage = document.getElementById("api-usage");
  try {
    const data = await fetchData("/admin/dashboard/stats");
    document.getElementById("daily-queries").textContent = data.daily_queries;
    document.getElementById("avg-response-time").textContent =
      data.avg_response_time_ms == null ? "—" : `${(data.avg_response_time_ms / 1000).toFixed(2)} s`;
    document.getElementById("daily-failed-requests").textContent = data.daily_failed_requests;
    usage.replaceChildren();
    for (const item of data.api_usage) {
      tableRow(usage, item.provider.toUpperCase(), `${item.total_calls} calls`);
    }
    if (!data.api_usage.length) tableMessage(usage, "No calls recorded today.");
    status.textContent = "";
  } catch {
    status.textContent = "Could not load dashboard statistics.";
    tableMessage(usage, "Could not load API usage.");
  }
}

async function loadDocumentStatus() {
  const body = document.getElementById("document-status");
  try {
    const data = await fetchData("/admin/dashboard/document_status");
    body.replaceChildren();
    for (const doc of data.documents) {
      const badgeClass = doc.status === "Fully Ingested" ? "success" : "neutral";
      tableRow(body, doc.document_name, doc.status, badgeClass);
    }
    if (!data.documents.length) tableMessage(body, "No documents available.");
  } catch {
    tableMessage(body, "Could not load document status.");
  }
}

let selectionVersion = 0;

function detailField(container, label, value, badgeClass = null) {
  const heading = document.createElement("p");
  heading.className = "detail-label";
  heading.textContent = label;
  const text = document.createElement("p");
  text.className = badgeClass ? `badge ${badgeClass}` : "detail-text";
  text.textContent = value;
  container.append(heading, text);
}

async function showRequest(request, button) {
  const version = ++selectionVersion;
  document.querySelectorAll(".request-item").forEach((item) =>
    item.setAttribute("aria-pressed", String(item === button))
  );
  const container = document.getElementById("request-details");
  container.replaceChildren();
  detailField(container, "Request", `#${request.request_id}`);
  detailField(container, "Query", request.query ?? "Not recorded");
  detailField(container, "Answer", request.answer ?? "No answer recorded");
  detailField(container, "Status", request.status, request.status === "failed" ? "failed" : request.status === "completed" ? "success" : "neutral");
  detailField(container, "Response Time", request.response_time_ms == null ? "—" : `${(request.response_time_ms / 1000).toFixed(2)} s`);
  if (request.status === "failed") {
    detailField(container, "Failed Stage", request.failed_stage ?? "—");
    detailField(container, "Error", request.error_message ?? "Not recorded");
  }
  const heading = document.createElement("p");
  heading.className = "detail-label";
  heading.textContent = "RAG Trace";
  const trace = document.createElement("div");
  trace.textContent = "Loading trace…";
  container.append(heading, trace);
  try {
    const data = await fetchData(`/admin/dashboard/requests/${request.request_id}/trace`);
    if (version !== selectionVersion) return;
    trace.replaceChildren();
    for (const stage of data.trace) {
      const row = document.createElement("div");
      row.className = "trace-row";
      row.textContent = `${stage.stage} · ${stage.status} · ${stage.duration_ms} ms`;
      trace.appendChild(row);
    }
    if (!data.trace.length) trace.textContent = "No trace recorded.";
  } catch {
    if (version === selectionVersion) trace.textContent = "Could not load trace.";
  }
}

function requestButton(request) {
  const button = document.createElement("button");
  button.type = "button";
  button.className = "request-item";
  button.setAttribute("aria-pressed", "false");
  const label = document.createElement("span");
  label.textContent = `Request #${request.request_id}`;
  const badge = document.createElement("span");
  badge.className = `badge ${request.status === "failed" ? "failed" : request.status === "completed" ? "success" : "neutral"}`;
  badge.textContent = request.status;
  button.append(label, badge);
  button.addEventListener("click", () => showRequest(request, button));
  return button;
}

async function loadRequests(url, key, containerId, selectFirst = false) {
  const container = document.getElementById(containerId);
  try {
    const data = await fetchData(url);
    container.replaceChildren();
    let firstButton;
    for (const request of data[key]) {
      const button = requestButton(request);
      container.appendChild(button);
      firstButton ??= button;
    }
    if (!data[key].length) container.textContent = "No requests recorded.";
    if (selectFirst && firstButton && selectionVersion === 0) firstButton.click();
  } catch {
    container.textContent = "Could not load requests.";
  }
}

loadDashboardStats();
loadDocumentStatus();
loadRequests("/admin/dashboard/failed_requests", "failed_requests", "failed-requests");
loadRequests("/admin/dashboard/history", "requests", "query-history", true);
