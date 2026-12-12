// API-Client. Der OpenAI-Key liegt ausschließlich auf dem Server; das Frontend kennt ihn nie.

export class ApiError extends Error {
  constructor(message, status) {
    super(message);
    this.status = status;
  }
}

async function request(path, { method = "GET", body, timeoutMs = 60000 } = {}) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);
  try {
    const res = await fetch(path, {
      method,
      headers: body ? { "Content-Type": "application/json" } : undefined,
      body: body ? JSON.stringify(body) : undefined,
      signal: controller.signal,
    });
    let data = null;
    try { data = await res.json(); } catch { /* keine JSON-Antwort */ }
    if (!res.ok) {
      const detail = data && typeof data.detail === "string" ? data.detail : "Die Anfrage ist fehlgeschlagen.";
      const fields = data && Array.isArray(data.errors) && data.errors.length
        ? " (" + data.errors.map((e) => `${e.field}: ${e.message}`).join("; ") + ")" : "";
      throw new ApiError(detail + fields, res.status);
    }
    return data;
  } catch (err) {
    if (err instanceof ApiError) throw err;
    if (err.name === "AbortError") throw new ApiError("Die Anfrage hat zu lange gedauert. Bitte erneut versuchen.", 0);
    throw new ApiError("Der Server ist nicht erreichbar. Läuft das Backend noch?", 0);
  } finally {
    clearTimeout(timer);
  }
}

export const api = {
  health: () => request("/api/health", { timeoutMs: 8000 }),
  catalogOptions: () => request("/api/catalog/options", { timeoutMs: 8000 }),
  analyze: (question) => request("/api/analyze", { method: "POST", body: { question }, timeoutMs: 90000 }),
  refresh: (profile) => request("/api/profile/refresh", { method: "POST", body: { profile }, timeoutMs: 15000 }),
  recommend: (profile, filters, options) =>
    request("/api/recommend", { method: "POST", body: { profile, filters, options }, timeoutMs: 120000 }),
};
