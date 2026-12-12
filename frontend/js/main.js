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
  loading: null,
  health: null,
  filters: { apply_time_filter: true, periodicities: [], identifiers_any: [], categories: [], assume_open_end_ongoing: false },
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
    if (field === "time_period") return p.time_period.start === null;
    if (field === "frequency") return p.frequency.values.length === 0;
    return (p[field] || []).length === 0;
  },
};

const mainEl = document.getElementById("main");
const stepperEl = document.getElementById("stepper");
const pillsEl = document.getElementById("status-pills");

function maxStep() {
  if (state.result) return 5;
  if (state.profile) return 2;
  return 1;
}

function renderStepper() {
  clear(stepperEl);
  STEPS.forEach((label, i) => {
    const n = i + 1;
    const cls = n === state.step ? "step--current" : n < state.step ? "step--done" : "";
    stepperEl.append(h("button", {
      class: `step ${cls}`, type: "button", disabled: n > maxStep() || !!state.loading,
      "aria-current": n === state.step ? "step" : null,
      onclick: () => goto(n),
    }, h("span", { class: "step__num", text: n < state.step ? "✓" : n }), h("span", { class: "step__label", text: label })));
  });
}

function renderPills() {
  clear(pillsEl);
  if (!state.health) return;
  const on = state.health.llm_configured;
  pillsEl.append(
    h("span", { class: `pill ${on ? "pill--on" : "pill--off"}`, text: on ? "KI-Analyse aktiv" : "KI-Analyse aus (Regelanalyse)" }),
    h("span", { class: `pill ${state.health.semantic_search_configured ? "pill--on" : "pill--off"}`,
      text: state.health.semantic_search_configured ? "Semantische Suche aktiv" : "Nur Stichwortsuche" }),
    h("span", { class: "pill", text: `${state.health.datasets} Datensätze im Katalog` }));
}

function loadingView() {
  return h("div", { class: "loading", role: "status", "aria-live": "polite" }, h("div", { class: "spinner" }), h("p", { text: state.loading }));
}

function render(focusKey) {
  renderStepper();
  renderPills();
  clear(mainEl);
  let view;
  if (state.loading) view = loadingView();
  else if (state.step === 1) view = startView(ctx);
  else if (state.step === 2 && state.profile) view = profileView(ctx);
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
  if (state.loading || step > maxStep()) return;
  state.step = step;
  state.error = "";
  render();
  window.scrollTo({ top: 0, behavior: "smooth" });
  mainEl.focus({ preventScroll: true });
}

async function analyze(question) {
  const q = (question || "").trim();
  if (q.length < 3) return;
  state.question = q;
  state.error = "";
  state.loading = "Ich analysiere deine Forschungsfrage …";
  render();
  try {
    state.profile = await api.analyze(q);
    state.result = null;
    state.step = 2;
  } catch (err) {
    state.error = err.message;
    state.step = 1;
  } finally {
    state.loading = null;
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
  state.loading = "Ich durchsuche den Katalog und prüfe Verknüpfungen …";
  render();
  try {
    state.result = await api.recommend(state.profile, state.filters, { top_datasets: 8, max_combinations: 6, max_set_size: 2 });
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
  state.step = 1;
  state.question = "";
  state.profile = null;
  state.result = null;
  state.error = "";
  render();
  window.scrollTo({ top: 0 });
}

document.getElementById("brand").addEventListener("click", () => { if (!state.loading) reset(); });

async function init() {
  render();
  try {
    [state.health, ctx.catalog] = await Promise.all([api.health(), api.catalogOptions()]);
  } catch (err) {
    state.error = err.message;
  }
  render();
}

init();
