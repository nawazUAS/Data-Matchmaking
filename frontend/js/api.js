// API-Client. Der OpenAI-Key liegt ausschließlich auf dem Server; das Frontend kennt ihn nie.

export class ApiError extends Error {
  constructor(message, status) {
    super(message);
    this.status = status;
  }
}

function httpError(res, data) {
  const detail = data && typeof data.detail === "string" ? data.detail : "Die Anfrage ist fehlgeschlagen.";
  const fields = data && Array.isArray(data.errors) && data.errors.length
    ? " (" + data.errors.map((e) => `${e.field}: ${e.message}`).join("; ") + ")" : "";
  return new ApiError(detail + fields, res.status);
}

function networkError(err) {
  if (err instanceof ApiError) return err;
  if (err.name === "AbortError") return new ApiError("Die Anfrage hat zu lange gedauert. Bitte erneut versuchen.", 0);
  return new ApiError("Der Server ist nicht erreichbar. Läuft das Backend noch?", 0);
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
    if (!res.ok) throw httpError(res, data);
    return data;
  } catch (err) {
    throw networkError(err);
  } finally {
    clearTimeout(timer);
  }
}

// Streaming der Anforderungsableitung (NDJSON). `preview`-Zeilen sind unvollständige Anzeigehilfen und
// werden nur an `onPreview` gereicht; als Ergebnis zählt ausschließlich die abschließende `final`-Zeile.
async function analyzeStream(question, method, onPreview, timeoutMs = 120000) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);
  try {
    const res = await fetch("/api/analyze/stream", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question, method }),
      signal: controller.signal,
    });
    if (!res.ok) {
      let data = null;
      try { data = await res.json(); } catch { /* keine JSON-Antwort */ }
      throw httpError(res, data);
    }
    const reader = res.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";
    let finalProfile = null;
    const handle = (line) => {
      if (!line.trim()) return;
      const msg = JSON.parse(line);
      if (msg.type === "preview") onPreview(msg.data);
      else if (msg.type === "final") finalProfile = msg.data;
      else if (msg.type === "error") throw new ApiError(msg.detail || "Die Analyse ist fehlgeschlagen.", 500);
    };
    for (;;) {
      const { done, value } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });
      let nl;
      while ((nl = buffer.indexOf("\n")) >= 0) {
        handle(buffer.slice(0, nl));
        buffer = buffer.slice(nl + 1);
      }
    }
    handle(buffer);
    if (!finalProfile) throw new ApiError("Die Analyse wurde nicht vollständig beendet. Bitte erneut versuchen.", 0);
    return finalProfile;
  } catch (err) {
    if (err instanceof SyntaxError) throw new ApiError("Unerwartete Antwort des Servers.", 0);
    throw networkError(err);
  } finally {
    clearTimeout(timer);
  }
}

export const api = {
  health: () => request("/api/health", { timeoutMs: 8000 }),
  catalogOptions: () => request("/api/catalog/options", { timeoutMs: 8000 }),
  analyzeStream,
  refresh: (profile) => request("/api/profile/refresh", { method: "POST", body: { profile }, timeoutMs: 15000 }),
  recommend: (profile, filters, options) =>
    request("/api/recommend", { method: "POST", body: { profile, filters, options }, timeoutMs: 120000 }),
};
