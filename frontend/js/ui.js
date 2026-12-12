// Gemeinsame UI-Bausteine: Statusanzeigen, Chips, Prüfergebnis-Listen.
import { h } from "./dom.js";

export const STATUS = {
  ok: { icon: "✓", label: "Passt laut Metadaten" },
  limited: { icon: "!", label: "Eingeschränkt" },
  conflict: { icon: "✕", label: "Widerspruch dokumentiert" },
  unknown: { icon: "?", label: "Unbekannt" },
  not_evaluated: { icon: "–", label: "Nicht bewertet" },
};

export const FREQ_LABELS = {
  Daily: "Täglich", Monthly: "Monatlich", Quarterly: "Quartalsweise", "Bi-annual": "Halbjährlich", Annual: "Jährlich",
};

export const ORIGIN_LABELS = {
  explicit: "steht in der Frage", inferred: "abgeleitet", user: "von dir", unknown: "noch unbekannt",
};

// Tooltip: kleines „?“ im Kreis, Text per CSS (kein Inline-Skript nötig); auch per Tastatur erreichbar.
export function help(text) {
  return h("span", { class: "help", tabindex: "0", role: "img", "aria-label": text, "data-tip": text, text: "?" });
}

export function statusPill(status, text) {
  const meta = STATUS[status] || STATUS.unknown;
  return h("span", { class: `st st--${status}`, title: meta.label },
    h("span", { class: "st__i", "aria-hidden": "true", text: meta.icon }),
    h("span", { text: text || meta.label }));
}

export function checkList(checks, keys) {
  const shown = keys ? checks.filter((c) => keys.includes(c.key)) : checks;
  return h("ul", { class: "check-list" }, shown.map((c) =>
    h("li", {}, h("div", {}, h("strong", { text: c.label }), h("div", {}, statusPill(c.status))), h("p", { text: c.detail }))));
}

export function idChips(ids) {
  if (!ids || !ids.length) return h("span", { class: "chip chip--plain chip--static", text: "nicht dokumentiert" });
  return h("span", { class: "chips" }, ids.map((i) => h("span", { class: "chip chip--id chip--static", text: i })));
}

export function bullets(items, cls = "") {
  if (!items || !items.length) return null;
  return h("ul", { class: `why ${cls}` }, items.map((t) => h("li", { text: t })));
}

export function details(summary, ...body) {
  return h("details", {}, h("summary", { text: summary }), h("div", { class: "details-body" }, body));
}

export function banners(messages, kind = "info") {
  if (!messages || !messages.length) return null;
  return h("div", { class: "banner-list" }, messages.map((m) => h("p", { class: `banner banner--${kind}`, text: m })));
}
