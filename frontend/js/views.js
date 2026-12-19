// Ansichten: Start, Datenbedarf, Datensätze, Kombinationen, Empfehlung.
import { h, plural, safeUrl } from "./dom.js";
import { FREQ_LABELS, ORIGIN_LABELS, banners, bullets, checkList, details, help, idChips, statusPill } from "./ui.js";
import { renderGraph } from "./graph.js";

const EXAMPLES = [
  "Welchen Einfluss haben regionale Hochwasserrisiken auf die Kreditvergabe deutscher Banken?",
  "Wie wirkt sich die Geldpolitik der EZB auf die Zinsweitergabe der Banken an Unternehmen aus?",
  "Wie beeinflussen Direktinvestitionen die Produktivität von Unternehmen in Deutschland zwischen 2010 und 2020?",
  "Wie entwickelt sich die Vermögensverteilung privater Haushalte in Deutschland?",
];

// Rückfragen nur zu den Angaben des Profils; Texte spiegeln `backend/models/requirements.py`.
const DEFAULT_QUESTIONS = {
  required_information: "Welche Informationen bzw. Variablen sind für deine Untersuchung besonders relevant?",
  time_period: "Für welchen Zeitraum benötigst du die Daten (von/bis Jahr)?",
  geographic_scope: "Soll sich die Untersuchung auf eine Region beschränken (z. B. Deutschland, Euroraum)?",
};

const METHOD_OPTIONS = [
  { value: "rules", label: "Regelbasiert",
    tip: "Der Datenbedarf wird anhand der implementierten Regeln abgeleitet, ohne ein LLM aufzurufen." },
  { value: "llm", label: "LLM-basiert",
    tip: "Der Datenbedarf wird mithilfe eines Large Language Models aus der Forschungsfrage abgeleitet." },
];

const SEARCH_OPTIONS = [
  { value: "bm25", title: "BM25 – Stichwortsuche",
    text: "Klassische Suche anhand von Begriffen und deren Vorkommen in den Metadaten." },
  { value: "embedding", title: "Embedding – Semantische Suche",
    text: "Suche anhand der Ähnlichkeit zwischen Anforderungsprofil und Datensatzbeschreibungen." },
  { value: "hybrid", title: "Kombiniert – BM25 + Embedding",
    text: "Führt beide Verfahren zusammen (Standard)." },
];

const SEARCH_MODE_LABELS = {
  hybrid: "Kombiniert (BM25 + Embedding)",
  keywords_only: "BM25 (Stichwortsuche)",
  semantic_only: "Embedding (semantische Suche)",
};

const NO_KEY = " Nicht verfügbar: kein OpenAI-API-Key konfiguriert.";

// ---------------------------------------------------------------- Start
// Ableitungsmethode (Regeln | LLM): wird auf der Startseite gewählt und steuert `POST /api/analyze[/stream]`.
function methodSelect(ctx) {
  const st = ctx.state;
  const llmOk = st.health ? st.health.llm_configured : true;
  return h("div", { class: "method" },
    h("span", { class: "method__label", id: "method-label", text: "Methode zur Ableitung" }),
    h("div", { class: "method__opts", role: "radiogroup", "aria-labelledby": "method-label" }, METHOD_OPTIONS.map((o) => {
      const off = o.value === "llm" && !llmOk;
      const input = h("input", { type: "radio", name: "method", id: `method-${o.value}`, value: o.value,
        checked: st.method === o.value, disabled: off });
      input.addEventListener("change", () => { st.method = o.value; });
      return h("span", { class: `method__opt ${off ? "method__opt--off" : ""}` },
        h("label", { for: `method-${o.value}` }, input, o.label), help(off ? o.tip + NO_KEY : o.tip));
    })));
}

export function startView(ctx) {
  const ta = h("textarea", {
    id: "question", rows: "4", maxlength: "2000", dataset: { focus: "question" }, "aria-required": "true",
    placeholder: "z. B. Welchen Einfluss haben regionale Hochwasserrisiken auf die Kreditvergabe deutscher Banken?",
  });
  ta.value = ctx.state.question || "";
  const count = h("span", { class: "ask__count", text: "" });
  const go = h("button", { class: "btn btn--primary btn--lg", type: "button", text: "Datenbedarf analysieren" });
  const update = () => {
    ctx.state.question = ta.value;
    count.textContent = `${ta.value.trim().length} / 2000`;
    go.disabled = ta.value.trim().length < 3;
  };
  ta.addEventListener("input", update);
  ta.addEventListener("keydown", (e) => {
    if ((e.metaKey || e.ctrlKey) && e.key === "Enter" && !go.disabled) ctx.analyze(ta.value);
  });
  go.addEventListener("click", () => ctx.analyze(ta.value));
  update();
  return h("section", { class: "hero" },
    h("h1", { text: "Was möchtest du erforschen?" }),
    h("p", { class: "hero__lead", text: "Beschreibe deine Forschungsfrage. Auf dieser Grundlage wird ein Datenanforderungsprofil erstellt und der Datenkatalog nach geeigneten Datensätzen durchsucht." }),
    ctx.state.error ? h("p", { class: "banner banner--error", role: "alert", text: ctx.state.error }) : null,
    h("label", { class: "field-label", for: "question" }, "Forschungsfrage", h("span", { class: "req-star", "aria-hidden": "true", text: "*" })),
    h("div", { class: "ask" }, ta, h("div", { class: "ask__bar" }, count)),
    h("div", { class: "start-row" }, methodSelect(ctx), go),
    h("div", { class: "examples" },
      h("span", { class: "examples__label", text: "Beispiele:" }),
      EXAMPLES.map((q) => h("button", { class: "example", type: "button", text: q,
        onclick: () => { ta.value = q; update(); ta.focus(); } }))));
}

// ---------------------------------------------------------------- Datenbedarf
function itemTitle(item) {
  const bits = [ORIGIN_LABELS[item.origin] || item.origin];
  if (item.confidence) bits.push({ high: "hohe", medium: "mittlere", low: "geringe" }[item.confidence] + " Sicherheit");
  if (item.rationale) bits.push(item.rationale);
  return bits.join(" · ");
}

function chipsEditor(ctx, list, { focusKey, placeholder, make, plain = false }) {
  const rerender = ctx.rerender;
  const chips = h("div", { class: "chips" }, list.map((item, i) => {
    const text = plain ? item : item.text;
    return h("span", { class: `chip ${plain ? "chip--plain" : ""}`, title: plain ? "" : itemTitle(item) },
      h("span", { class: "chip__text", text }),
      h("button", { class: "chip__x", type: "button", "aria-label": `${text} entfernen`, text: "×",
        onclick: () => { list.splice(i, 1); rerender(); } }));
  }));
  const input = h("input", { class: "input", type: "text", maxlength: "120", placeholder, "aria-label": placeholder, dataset: { focus: focusKey } });
  const add = () => {
    const text = input.value.trim().replace(/\s+/g, " ");
    if (!text) return;
    if (!list.some((x) => (plain ? x : x.text).toLowerCase() === text.toLowerCase())) { list.push(make(text)); }
    rerender(focusKey);
  };
  input.addEventListener("keydown", (e) => { if (e.key === "Enter") { e.preventDefault(); add(); } });
  return h("div", { class: "row__body" }, list.length ? chips : null,
    h("div", { class: "add" }, input, h("button", { class: "btn", type: "button", text: "Hinzufügen", onclick: add })));
}

const userItem = (text) => ({ text, origin: "user", confidence: "high", rationale: "" });
const userNeed = (text) => ({ ...userItem(text), role: "unknown", search_terms: [] });

// Alle Angaben sind optional; nur die Forschungsfrage selbst ist Pflicht (Startseite).
function row(label, hint, ask, known, body) {
  return h("div", { class: "row" },
    h("div", { class: "row__label" }, label, h("span", { class: "opt", text: "optional" }),
      hint ? h("span", { class: "row__hint", text: hint }) : null),
    h("div", { class: "row__body" },
      ask ? h("p", { class: "ask-q", text: ask }) : (known ? null : h("p", { class: "unknown", text: "unbekannt" })),
      body));
}

function openQuestion(p, field, known) {
  return known ? null : (((p.open_questions || []).find((o) => o.field === field) || {}).question || DEFAULT_QUESTIONS[field]);
}

function timeEditor(ctx) {
  const tp = ctx.state.profile.time_period;
  const mk = (key, label) => {
    const el = h("input", { class: "input input--num", type: "number", min: "1800", max: "2100", step: "1", "aria-label": label,
      placeholder: label, dataset: { focus: `time_${key}` } });
    el.value = tp[key] ?? "";
    el.addEventListener("change", () => {
      const v = el.value === "" ? null : parseInt(el.value, 10);
      tp[key] = Number.isFinite(v) ? v : null;
      if (tp.start === null) tp.end = null;
      tp.origin = tp.start === null ? "unknown" : "user";
      tp.confidence = tp.start === null ? "low" : "high";
      tp.rationale = "";
     
      ctx.rerender(`time_${key}`);
    });
    return el;
  };
  const invalid = tp.start !== null && tp.end !== null && tp.end < tp.start;
  return h("div", { class: "row__body" },
    h("div", { class: "time-inputs" }, mk("start", "von (Jahr)"), h("span", { text: "bis" }), mk("end", "bis (Jahr, optional)")),
    invalid ? h("p", { class: "inline-err", role: "alert", text: "Das Endjahr darf nicht vor dem Startjahr liegen." }) : null,
    tp.start !== null && tp.origin !== "user" ? h("p", { class: "row__hint", text: `${ORIGIN_LABELS[tp.origin]} (${{ high: "hohe", medium: "mittlere", low: "geringe" }[tp.confidence]} Sicherheit). ${tp.rationale || ""}` }) : null);
}

// Suchverfahren (BM25 | Embedding | Kombiniert): steuert `RecommendOptions.search_method`.
function searchMethodSelect(ctx) {
  const st = ctx.state;
  const semOk = st.health ? st.health.semantic_search_configured : true;
  const unknownCount = ["required_information", "time_period", "geographic_scope"].filter((k) => ctx.isUnknown(k)).length;
  return h("div", { class: "search-block" }, h("fieldset", { class: "search-pick" },
    h("legend", { text: "Suchverfahren" }),
    h("div", { class: "search-pick__opts" }, SEARCH_OPTIONS.map((o) => {
      const off = o.value === "embedding" && !semOk;
      const note = o.value === "hybrid" && !semOk ? " Ohne API-Key läuft nur BM25." : "";
      const input = h("input", { type: "radio", name: "search-method", value: o.value, checked: st.searchMethod === o.value, disabled: off });
      input.addEventListener("change", () => { st.searchMethod = o.value; });
      return h("label", { class: `pick ${off ? "pick--off" : ""}` }, input,
        h("span", { class: "pick__body" }, h("b", { text: o.title }), h("small", { text: o.text + note + (off ? NO_KEY : "") })));
    }))),
    h("div", { class: "search-go" },
      unknownCount ? h("p", { class: "start-hint", text: "Unbekannte Angaben blockieren die Suche nicht; sie werden in den Ergebnissen als unbekannt ausgewiesen." }) : null,
      h("button", { class: "btn btn--primary btn--lg", type: "button", text: "Datensätze finden", onclick: () => ctx.search() })));
}

function searchSetup(ctx) {
  const st = ctx.state;
  const f = st.filters;
  const periods = (ctx.catalog?.periodicities || []).filter((x) => x);
  return h("div", { class: "search-setup" },
    details("Weitere Einstellungen",
      h("label", { class: "toggle" }, h("input", { type: "checkbox", checked: f.assume_open_end_ongoing, onchange: (e) => { f.assume_open_end_ongoing = e.target.checked; } }),
        h("span", {}, "Fehlendes Endjahr als „laufend“ annehmen", h("small", { text: "Annahme, nicht im Katalog belegt. Ohne Haken gilt das Ende als nicht dokumentiert." }))),
      periods.length ? h("div", {}, h("strong", { text: "Periodizität eingrenzen" }),
        h("div", { class: "check-group" }, periods.map((per) => h("label", { class: "check" },
          h("input", { type: "checkbox", checked: f.periodicities.includes(per), onchange: (e) => {
            f.periodicities = e.target.checked ? [...f.periodicities, per] : f.periodicities.filter((x) => x !== per); } }),
          FREQ_LABELS[per] || per)))) : null),
    null);
}

// Während des Streamings: nur bereits abgeschlossene Angaben, schreibgeschützt. Kein Profil, keine Bearbeitung.
function livePreviewRows(pv) {
  const staticChips = (texts) => h("div", { class: "chips" }, texts.map((t) => h("span", { class: "chip chip--plain chip--static" }, h("span", { class: "chip__text", text: t }))));
  const rows = [];
  if (pv?.research_subjects?.length) rows.push(["Forschungsgegenstand", staticChips(pv.research_subjects)]);
  if (pv?.required_information?.length) rows.push(["Benötigte Informationen", staticChips(pv.required_information)]);
  if (pv?.time_period) rows.push(["Zeitraum", h("p", { text: `${pv.time_period.start}${pv.time_period.end ? ` – ${pv.time_period.end}` : ""}` })]);
  if (pv?.geographic_scope?.length) rows.push(["Geografische Abdeckung", staticChips(pv.geographic_scope)]);
  return rows.length ? h("div", { class: "req" }, rows.map(([label, body]) =>
    h("div", { class: "row" }, h("div", { class: "row__label", text: label }), h("div", { class: "row__body" }, body)))) : null;
}

export function profileView(ctx) {
  const st = ctx.state;
  const live = !!st.analyzing;
  const p = st.profile;
  const question = live ? st.question : p.research_question;

  const head = h("div", { class: "section-head" }, h("div", {}, h("h2", { text: "Datenbedarf" }),
    h("p", { text: "Wähle das Suchverfahren und prüfe die abgeleiteten Anforderungen. Ergänze, was fehlt." })));
  const ref = h("div", { class: "question-ref" }, h("small", { text: "Forschungsfrage" }), h("p", { text: question }));

  if (live) {
    return h("div", {}, head,
      st.error ? h("p", { class: "banner banner--error", role: "alert", text: st.error }) : null,
      ref, livePreviewRows(st.analyzing.preview),
      h("p", { class: "live-note", role: "status", "aria-live": "polite", text: "Anforderungen werden abgeleitet …" }));
  }

  const timeKnown = p.time_period.start !== null;
  const info = p.required_information.length > 0;
  const geo = p.geographic_scope.length > 0;
  return h("div", {},
    h("button", { class: "btn btn--ghost back", type: "button", text: "← Andere Frage", onclick: () => ctx.goto(1) }),
    head,
    banners(p.notices, "warn"),
    st.error ? h("p", { class: "banner banner--error", role: "alert", text: st.error }) : null,
    ref, searchMethodSelect(ctx),
    h("div", { class: "req" },
      row("Forschungsgegenstand", "Worum geht es?", null, p.research_subjects.length > 0,
        chipsEditor(ctx, p.research_subjects, { focusKey: "subjects", placeholder: "Gegenstand ergänzen", make: userItem })),
      row("Benötigte Informationen", "Variablen, Messgrößen", openQuestion(p, "required_information", info), info,
        chipsEditor(ctx, p.required_information, { focusKey: "info", placeholder: "Information ergänzen (z. B. Kreditvolumen)", make: userNeed })),
      row("Zeitraum", "Jahre", openQuestion(p, "time_period", timeKnown), timeKnown, timeEditor(ctx)),
      row("Geografische Abdeckung", null, openQuestion(p, "geographic_scope", geo), geo,
        chipsEditor(ctx, p.geographic_scope, { focusKey: "geo", placeholder: "Region ergänzen (z. B. Deutschland)", make: userItem }))),
    details("Suchbegriffe anpassen",
      h("p", { class: "row__hint", text: "Diese Begriffe steuern die Stichwortsuche. Der Datenkatalog ist überwiegend englisch." }),
      h("div", {}, h("strong", { text: "Suchbegriffe" }), chipsEditor(ctx, p.search_terms, { focusKey: "terms", placeholder: "Suchbegriff ergänzen", make: (t) => t, plain: true })),
      h("div", {}, h("strong", { text: "Synonyme / alternative Fachbegriffe" }), chipsEditor(ctx, p.synonyms, { focusKey: "syn", placeholder: "Synonym ergänzen", make: (t) => t, plain: true }))),
    searchSetup(ctx));
}

// ---------------------------------------------------------------- Datensätze
function datasetCard(d) {
  const url = d.url ? safeUrl(d.url) : null;
  const by = d.found_by.map((m) => h("span", { class: "tag", text: m === "keywords" ? "Stichwort-Treffer" : "Semantisch passend" }));
  const reg = d.access.registration === null ? "Angabe fehlt" : (d.access.registration.join(", ") || "keine");
  const keyChecks = d.checks.filter((c) => ["time", "frequency", "unit"].includes(c.key));
  return h("article", { class: "card dcard" },
    h("div", { class: "dcard__head" }, h("div", { class: "rank", "aria-label": `Platz ${d.rank}`, text: d.rank }),
      h("div", { class: "dcard__title" }, h("h3", { text: d.name }), h("div", { class: "meta" }, h("span", { text: d.abbreviation }), h("span", { text: d.category }))),
      h("div", { class: "tags" }, by)),
    h("div", { class: "facts" },
      h("span", {}, "Zeitraum: ", h("b", { text: d.time_label })), h("span", {}, "Periodizität: ", h("b", { text: d.periodicity })),
      h("span", {}, "Zugang: ", h("b", { text: `${d.access.access_type} · ${d.access.available_to}` }))),
    bullets(d.why),
    h("div", { class: "facts" }, h("span", { text: "Identifikatoren:" }), idChips(d.identifiers)),
    d.roles.length ? bullets(d.roles.map((r) => `${r.label} (für: ${r.via})`)) : null,
    h("div", { class: "statusrow" }, keyChecks.filter((c) => c.status !== "not_evaluated").map((c) => statusPill(c.status, c.label))),
    details("Details, Einschränkungen und fehlende Informationen",
      checkList(d.checks),
      h("dl", { class: "kv" },
        h("dt", { text: "Registrierung" }), h("dd", { text: reg }),
        h("dt", { text: "Personenbezogene Daten" }), h("dd", { text: d.access.personal_data ? "ja" : "nein" }),
        h("dt", { text: "Identifikator-Form" }), h("dd", { text: d.identifier_forms.join(", ") || "nicht dokumentiert" }),
        h("dt", { text: "Gefundene Begriffe" }), h("dd", { text: d.matched_terms.join(", ") || "–" }),
        url ? [h("dt", { text: "Quelle" }), h("dd", {}, h("a", { href: url, target: "_blank", rel: "noopener noreferrer", text: "Beschreibung beim Anbieter" }))] : null),
      d.parts.length ? h("div", {}, h("strong", { text: "Teilbestände laut Katalog" }),
        h("ul", { class: "why" }, d.parts.map((p) => h("li", { text: p.description ? `${p.abbreviation}: ${p.description}` : p.abbreviation })))) : null,
      h("div", {}, h("strong", { text: "Nicht dokumentiert / unbekannt" }), bullets(d.missing_info, "why--unk"))));
}

export function resultsView(ctx) {
  const r = ctx.state.result;
  const found = r.datasets.length;
  return h("div", { class: "stack" },
    h("div", { class: "section-head" }, h("div", {}, h("h2", { text: found ? "Das sind relevante Datensätze" : "Keine passenden Datensätze gefunden" }),
      h("p", { text: "Die Reihenfolge folgt der Suche und ist kein Qualitätsurteil. Es gibt keinen Gesamtscore." })),
      h("div", { class: "actions__right" },
        h("button", { class: "btn", type: "button", text: "← Anforderungen anpassen", onclick: () => ctx.goto(2) }),
        found ? h("button", { class: "btn btn--primary", type: "button", text: "Datengrundlage ansehen →", onclick: () => ctx.goto(4) }) : null)),
    banners(r.notices, "info"),
    h("div", { class: "summary-bar" }, h("span", {}, h("b", { text: found }), " Datensätze"), h("span", {}, h("b", { text: r.combinations.length }), " Vorschläge"),
      h("span", {}, "Suchverfahren: ", h("b", { text: SEARCH_MODE_LABELS[r.search_mode] || r.search_mode })),
      r.excluded.length ? h("span", {}, h("b", { text: r.excluded.length }), " ausgeblendet") : null),
    found ? r.datasets.map(datasetCard) : h("div", { class: "card empty" }, h("h3", { text: "Nichts Passendes im Katalog gefunden" }),
      h("p", { text: "Ergänze Informationen oder Synonyme im Anforderungsprofil, wähle ein anderes Suchverfahren oder formuliere die Frage um." })),
    r.excluded.length ? h("div", { class: "card card--flat" }, details(`${plural(r.excluded.length, "Datensatz", "Datensätze")} durch Filter ausgeblendet`,
      h("ul", { class: "excluded" }, r.excluded.map((e) => h("li", {}, h("b", { text: e.abbreviation }), ` – ${e.name}. ${e.reason}`))))) : null);
}

// ---------------------------------------------------------------- Kombinationen
function pathBlock(pair) {
  const l = pair.link;
  return h("div", { class: "pair" },
    h("h5", { text: `${pair.a} ↔ ${pair.b}` }),
    h("div", { class: "statusrow" }, h("span", { class: `kind kind--${l.kind === "none" ? "indirect" : l.kind}`, text: l.label })),
    l.paths.length ? h("ul", { class: "path" }, l.paths.map((p) => h("li", { class: "mini-path", text: `${p.description} (${p.mapping_steps === 0 ? "ohne Mapping-Tabelle" : plural(p.mapping_steps, "Mapping-Schritt", "Mapping-Schritte")})` }))) : null,
    h("ul", { class: "notes" }, l.notes.map((n) => h("li", { text: n }))),
    checkList(pair.checks, ["time", "periodicity", "unit", "geography"]));
}

function combinationCard(c) {
  const isSingle = c.recommendation_type === "single" || c.members.length === 1;
  const members = h("div", { class: "members" }, c.members.map((m) => h("div", { class: "member" },
    h("b", { text: m.name }), h("small", { text: m.abbreviation }),
    m.covers.length ? h("small", { text: `Deckt möglicherweise: ${m.covers.join("; ")}` }) : null,
    m.roles.map((r) => h("span", { class: "role", text: r.label })))));
  const timeCheck = c.checks.find((x) => x.key === "time");
  return h("article", { class: `card ccard ${c.is_primary ? "ccard--primary" : ""}` },
    h("div", { class: "ccard__head" },
      h("div", { class: "row gap-sm" },
        c.is_primary ? h("span", { class: "badge--primary", text: "Hauptempfehlung" }) : null,
        h("h3", { text: c.title })),
      h("span", { class: `kind kind--${c.kind}`, text: c.kind_label })),
    members,
    c.members.length > 1 ? renderGraph(c.graph, `Verknüpfungspfad: ${c.members.map((m) => m.abbreviation).join(" und ")}`) : null,
    h("div", { class: "cols-3" },
      h("div", {}, h("h4", { text: isSingle ? "Inhaltliche Eignung" : "Warum diese Kombination" }), bullets(c.reasons)),
      h("div", {}, h("h4", { text: "Einschränkungen" }), c.limitations.length ? bullets(c.limitations, "why--warn") : h("p", { class: "row__hint", text: "Keine weiteren Einschränkungen aus den Metadaten erkennbar." })),
      h("div", {}, h("h4", { text: "Technische Kompatibilität & Unbekanntes" }), bullets(c.unknowns, "why--unk"))),
    h("div", { class: "statusrow" },
      timeCheck ? statusPill(timeCheck.status, isSingle ? "Zeitraum" : "Gemeinsamer Zeitraum") : null,
      statusPill("unknown", "Empirischer Join: nicht geprüft")),
    c.pairs.length ? details("Verknüpfungspfade und technische Details", c.pairs.map(pathBlock)) : null);
}

export function combinationsView(ctx) {
  const r = ctx.state.result;
  const hasCombos = r.primary_recommendation || (r.combinations && r.combinations.length > 0);
  const alts = r.alternatives || [];
  return h("div", { class: "stack" },
    h("div", { class: "section-head" }, h("div", {}, h("h2", { text: hasCombos ? "Mögliche Datengrundlagen" : "Keine geeignete Datengrundlage erkannt" }),
      h("p", { text: "Vorgeschlagen werden geeignete Einzeldatensätze sowie Kombinationen mit dokumentierter Verknüpfungsmöglichkeit oder komplementärer Abdeckung. Die Hauptempfehlung priorisiert die fachlich passendste Datengrundlage." })),
      h("div", { class: "actions__right" },
        h("button", { class: "btn", type: "button", text: "← Datensätze", onclick: () => ctx.goto(3) }),
        h("button", { class: "btn btn--primary", type: "button", text: "Empfehlung ansehen →", onclick: () => ctx.goto(5) }))),
    hasCombos ? [
      r.primary_recommendation ? combinationCard(r.primary_recommendation) : null,
      alts.length ? h("h3", { class: "section-subhead", text: "Weitere Alternativen" }) : null,
      ...alts.map(combinationCard),
    ].filter(Boolean) : h("div", { class: "card empty" }, h("h3", { text: "Unter den gefundenen Datensätzen wurde keine geeignete Datengrundlage erkannt" }),
      h("p", { text: "Es konnte kein ausreichend begründbarer Datensatz bzw. keine Kombination identifiziert werden. Passe die Anforderungen an oder prüfe die Datensätze einzeln." })));
}

// ---------------------------------------------------------------- Empfehlung
export function recommendationView(ctx) {
  const r = ctx.state.result;
  const primary = r.primary_recommendation;
  const alts = r.alternatives || [];
  const hasCombos = !!primary || (r.combinations && r.combinations.length > 0);
  return h("div", { class: "stack" },
    h("div", { class: "section-head" }, h("div", {}, h("h2", { text: "Unsere Empfehlung" }),
      h("p", { text: "Eine eindeutige Hauptempfehlung sowie nachrangige Alternativen. Die finale Auswahl trifft der Forschende." })),
      h("div", { class: "actions__right" },
        h("button", { class: "btn", type: "button", text: "← Anforderungen anpassen", onclick: () => ctx.goto(2) }),
        h("button", { class: "btn btn--primary", type: "button", text: "Neue Frage", onclick: () => ctx.reset() }))),
    h("p", { class: "decision", text: r.caveats[0] }),
    hasCombos ? [
      primary ? h("article", { class: "card reco reco--primary" },
        h("div", { class: "reco__top" },
          h("div", { class: "row gap-sm" },
            h("span", { class: "badge--primary", text: "Hauptempfehlung" }),
            h("h3", { text: `${primary.members.map((m) => m.abbreviation).join(" + ")}` })),
          h("span", { class: `kind kind--${primary.kind}`, text: primary.kind_label })),
        h("p", { text: primary.members.map((m) => m.name).join(" · ") }),
        bullets(primary.reasons.slice(0, 4)),
        primary.limitations.length ? bullets(primary.limitations.slice(0, 2), "why--warn") : null,
        h("p", { class: "row__hint", text: "Nicht geprüft: tatsächliche Beobachtungsüberschneidung und Match Rate." })) : null,
      alts.length ? h("div", {},
        h("h3", { class: "section-subhead", text: "Mögliche Alternativen" }),
        h("div", { class: "stack" }, alts.map((c) => h("article", { class: "card reco" },
          h("div", { class: "reco__top" },
            h("div", { class: "row gap-sm" },
              h("span", { class: "badge--alt", text: c.title.split(" – ")[0] }),
              h("h3", { text: `${c.members.map((m) => m.abbreviation).join(" + ")}` })),
            h("span", { class: `kind kind--${c.kind}`, text: c.kind_label })),
          h("p", { text: c.members.map((m) => m.name).join(" · ") }),
          bullets(c.reasons.slice(0, 3)),
          c.limitations.length ? bullets(c.limitations.slice(0, 2), "why--warn") : null,
          h("p", { class: "row__hint", text: "Nicht geprüft: tatsächliche Beobachtungsüberschneidung und Match Rate." }))))) : null,
    ].filter(Boolean) : h("div", { class: "card empty" }, h("h3", { text: "Keine geeignete Empfehlung gefunden" }),
      h("p", { text: "Es konnte kein ausreichend begründbarer Datensatz bzw. keine Kombination identifiziert werden. Die gefundenen Einzeldatensätze werden separat dargestellt." })),
    r.further_datasets.length ? h("div", { class: "card" }, h("h3", { text: "Weitere relevante Datensätze" }),
      h("p", { class: "row__hint", text: "Thematisch passend, aber ohne dokumentierte Verknüpfung in den Vorschlägen. Nicht ausgeschlossen." }),
      h("ul", { class: "further" }, r.further_datasets.map((f) => h("li", {}, h("b", { text: f.abbreviation }), ` – ${f.name}. ${f.reason}`)))) : null,
    h("div", { class: "card card--flat" }, details("Wichtige Hinweise und offene Informationen",
      h("div", {}, h("strong", { text: "Hinweise" }), bullets(r.caveats.slice(1))),
      h("div", {}, h("strong", { text: "Offene Informationen" }), bullets(r.unknowns, "why--unk")))));
}
