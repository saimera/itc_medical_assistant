async function loadDashboardStats() {
  const status = document.getElementById("stats-status");

  try {
    const response = await fetch("/admin/dashboard/stats");

    if (!response.ok) {
      throw new Error("Could not load dashboard stats");
    }

    const data = await response.json();

    // Display daily queries.
    document.getElementById("daily-queries").textContent =
      data.daily_queries;

    // Convert response time to seconds.
    document.getElementById("avg-response-time").textContent =
      data.avg_response_time_ms === null
        ? "—"
        : `${(data.avg_response_time_ms / 1000).toFixed(2)} s`;

    // Display API usage.
    const apiUsage = document.getElementById("api-usage");
    apiUsage.replaceChildren();

    for (const usage of data.api_usage) {
      const item = document.createElement("p");

      item.textContent =
        `${usage.provider.toUpperCase()} — ${usage.total_calls} calls`;

      apiUsage.appendChild(item);
    }

    if (data.api_usage.length === 0) {
      apiUsage.textContent = "No API usage recorded today.";
    }

    status.textContent = "";
  } catch (error) {
    status.textContent = "Could not load dashboard statistics.";
  }
}


async function loadDocumentStatus() {
  const container = document.getElementById("document-status");

  try {
    const response = await fetch("/admin/dashboard/document_status");

    if (!response.ok) {
      throw new Error("Could not load document status");
    }

    const data = await response.json();
    container.replaceChildren();

    // Display documents with coloured status badges.
    for (const documentItem of data.documents) {
      const row = document.createElement("div");
      row.className = "document-row";

      const name = document.createElement("span");
      name.textContent = documentItem.document_name;

      const badge = document.createElement("span");
      badge.className = "status-badge";
      badge.textContent = documentItem.status;

      if (documentItem.status === "Fully Ingested") {
        badge.classList.add("status-success");
      } else if (documentItem.status === "Processing") {
        badge.classList.add("status-processing");
      } else {
        badge.classList.add("status-unknown");
      }

      row.append(name, badge);
      container.appendChild(row);
    }

    if (data.documents.length === 0) {
      container.textContent = "No documents available.";
    }
  } catch (error) {
    container.textContent = "Could not load document status.";
  }
}


async function loadFailedRequests() {
  const container = document.getElementById("failed-requests");

  try {
    const response = await fetch("/admin/dashboard/failed_requests");

    if (!response.ok) {
      throw new Error("Could not load failed requests");
    }

    const data = await response.json();
    container.replaceChildren();

    // Create expandable failed request panels.
    for (const request of data.failed_requests) {
      const details = document.createElement("details");
      const summary = document.createElement("summary");
      const traceContainer = document.createElement("div");

      let traceLoaded = false;
      let traceLoading = false;

      summary.textContent =
        `Request #${request.request_id} — ${request.failed_stage}`;

      details.append(summary, traceContainer);
      container.appendChild(details);

      // Load the trace when the panel opens.
      details.addEventListener("toggle", async () => {
        if (!details.open || traceLoaded || traceLoading) return;

        traceLoading = true;
        traceContainer.textContent = "Loading trace...";

        try {
          const response = await fetch(
            `/admin/dashboard/requests/${request.request_id}/trace`
          );

          if (!response.ok) {
            throw new Error("Could not load request trace");
          }

          const traceData = await response.json();
          traceContainer.replaceChildren();

          // Display each RAG stage.
          for (const stage of traceData.trace) {
            const item = document.createElement("p");

            item.textContent =
              `${stage.stage} — ${stage.status} — ${stage.duration_ms} ms`;

            traceContainer.appendChild(item);
          }

          if (traceData.trace.length === 0) {
            traceContainer.textContent = "No trace recorded.";
          }

          traceLoaded = true;
        } catch (error) {
          traceContainer.textContent =
            "Could not load trace. Close and reopen to retry.";
        } finally {
          traceLoading = false;
        }
      });
    }

    if (data.failed_requests.length === 0) {
      container.textContent = "No failed requests recorded.";
    }
  } catch (error) {
    container.textContent = "Could not load failed requests.";
  }
}


// Load dashboard data when the page opens.
loadDashboardStats();
loadDocumentStatus();
loadFailedRequests();