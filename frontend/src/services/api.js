const API_BASE_URL = process.env.REACT_APP_API_URL || "http://localhost:8000";

async function parseResponse(response) {
  const contentType = response.headers.get("content-type") || "";
  if (!contentType.includes("application/json")) {
    if (!response.ok) {
      throw new Error("Erro inesperado no servidor.");
    }
    return {};
  }

  const payload = await response.json();
  if (!response.ok) {
    const detail = payload?.detail || "Erro ao processar a requisicao.";
    throw new Error(detail);
  }

  return payload;
}

export async function analyzeText(text) {
  const response = await fetch(`${API_BASE_URL}/analyze`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ text }),
  });

  return parseResponse(response);
}

export async function fetchHistory(filterLabel = "todos") {
  const params = new URLSearchParams({ limit: "20" });
  if (filterLabel !== "todos") {
    params.set("label", filterLabel);
  }

  const response = await fetch(`${API_BASE_URL}/history?${params.toString()}`);
  const payload = await parseResponse(response);
  return payload.items || [];
}

export async function fetchTrends(days = 7) {
  const response = await fetch(`${API_BASE_URL}/trends?days=${days}`);
  const payload = await parseResponse(response);
  return payload.points || [];
}

export async function submitFeedback(analysisId, vote) {
  const response = await fetch(`${API_BASE_URL}/feedback`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ analysis_id: analysisId, vote }),
  });

  return parseResponse(response);
}

export async function fetchMetrics() {
  const response = await fetch(`${API_BASE_URL}/metrics`);
  return parseResponse(response);
}
