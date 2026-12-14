// Einstiegspunkt: Zustand, Navigation und Laden der Ansichten.
import { api } from "./api.js";
import { clear, h } from "./dom.js";
import { combinationsView, profileView, recommendationView, resultsView, startView } from "./views.js";

const STEPS = ["Frage", "Datenbedarf", "Datensätze", "Kombinationen", "Empfehlung"];

const state = {
  step: 1,
  question: "",
  profile: null,
  result: null,
  error: "",
  loading: null,      // Text der (dezenten) Ladeanzeige bei der Suche
  analyzing: null,    // { preview } solange die Ableitung läuft (Streaming); nie ein Profil
  method: "llm",      // Ableitung (Startseite gewählt): "llm" | "rules"
  searchMethod: "hybrid", // Suche: "bm25" | "embedding" | "hybrid"
  health: null,
  filters: { apply_time_filter: true, periodicities: [], identifiers_any: [], categories: [], assume_open_end_ongoing: true },
};

const ctx = {
  state,
  catalog: null,
  rerender,
  goto,
  analyze,
  search,
  reset,
  isUnknown(field) {
    const p = state.profile;
    if (!p) return true;
    if (field === "time_period") return p.time_period.start === null;
    if (field === "frequency") return p.frequency.values.length === 0;
    return (p[field] || []).length === 0;
  },
};

const mainEl = document.getElementById("main");
const stepperEl = document.getElementById("stepper");

const busy = () => !!state.loading || !!state.analyzing;

function maxStep() {
  if (state.result) return 5;
  if (state.profile || state.analyzing) return 2;
  return 1;
}

function renderStepper() {
  clear(stepperEl);
  STEPS.forEach((label, i) => {
    const n = i + 1;
    const cls = n === state.step ? "step--current" : n < state.step ? "step--done" : "";
    stepperEl.append(h("button", {
      class: `step ${cls}`, type: "button", disabled: n > maxStep() || busy(),
      "aria-current": n === state.step ? "step" : null,
      onclick: () => goto(n),
    }, h("span", { class: "step__num", text: n }), h("span", { class: "step__label", text: label })));
  });
}

function loadingView() {
  return h("div", { class: "loading", role: "status", "aria-live": "polite" }, h("div", { class: "spinner" }), h("p", { text: state.loading }));
}

function render(focusKey) {
  renderStepper();
  clear(mainEl);
  let view;
  if (state.loading) view = loadingView();
  else if (state.step === 2 && (state.analyzing || state.profile)) view = profileView(ctx);
  else if (state.step === 3 && state.result) view = resultsView(ctx);
  else if (state.step === 4 && state.result) view = combinationsView(ctx);
  else if (state.step === 5 && state.result) view = recommendationView(ctx);
  else view = startView(ctx);
  mainEl.append(view);
  if (focusKey) {
    const el = mainEl.querySelector(`[data-focus="${focusKey}"]`);
    if (el) el.focus();
  }
}

function rerender(focusKey) { render(focusKey); }

function goto(step) {
  if (busy() || step > maxStep()) return;
  state.step = step;
  state.error = "";
  render();
  window.scrollTo({ top: 0, behavior: "smooth" });
  mainEl.focus({ preventScroll: true });
}

// Ableitung des Anforderungsprofils (gestreamt). Während des Streams werden nur abgeschlossene Teile als
// schreibgeschützte Vorschau gezeigt; das Profil (und damit jede Bearbeitung/Suche) entsteht erst mit `final`.
async function analyze(question) {
  const q = (question || "").trim();
  if (q.length < 3 || busy()) return;
  state.question = q;
  state.error = "";
  const hadProfile = !!state.profile;
  state.analyzing = { preview: null };
  state.step = 2;
  render();
  window.scrollTo({ top: 0 });
  try {
    state.profile = await api.analyzeStream(q, state.method, (preview) => {
      if (state.analyzing) { state.analyzing.preview = preview; render(); }
    });
    state.result = null;
  } catch (err) {
    state.error = err.message;
    state.step = hadProfile ? 2 : 1;
  } finally {
    state.analyzing = null;
    render();
    window.scrollTo({ top: 0 });
  }
}

async function search() {
  const tp = state.profile.time_period;
  if (tp.start !== null && tp.end !== null && tp.end < tp.start) {
    state.error = "Bitte korrigiere den Zeitraum: Das Endjahr darf nicht vor dem Startjahr liegen.";
    render();
    return;
  }
  state.error = "";
  state.loading = "Katalog wird durchsucht und Verknüpfungen werden geprüft …";
  render();
  try {
    state.result = await api.recommend(state.profile, state.filters,
      { top_datasets: 8, max_combinations: 6, max_set_size: 3, search_method: state.searchMethod });
    state.step = 3;
  } catch (err) {
    state.error = err.message;
    state.step = 2;
  } finally {
    state.loading = null;
    render();
    window.scrollTo({ top: 0 });
  }
}

function reset() {
  if (busy()) return;
  state.step = 1;
  state.question = "";
  state.profile = null;
  state.result = null;
  state.error = "";
  render();
  window.scrollTo({ top: 0 });
}

document.getElementById("brand").addEventListener("click", reset);

async function init() {
  render();
  try {
    [state.health, ctx.catalog] = await Promise.all([api.health(), api.catalogOptions()]);
    // Ohne API-Key kann keine LLM-Ableitung laufen: die Auswahl startet ehrlich bei „regelbasiert“.
    if (!state.health.llm_configured) state.method = "rules";
  } catch (err) {
    state.error = err.message;
  }
  render();
}

init();
