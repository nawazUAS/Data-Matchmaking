// Ansichten: Start, Datenbedarf, Datensätze, Kombinationen, Empfehlung.
import { h, plural, safeUrl } from "./dom.js";
import { FREQ_LABELS, ORIGIN_LABELS, banners, bullets, checkList, details, idChips, statusPill } from "./ui.js";
import { renderGraph } from "./graph.js";

const EXAMPLES = [
  "Welchen Einfluss haben regionale Hochwasserrisiken auf die Kreditvergabe deutscher Banken?",
  "Wie wirkt sich die Geldpolitik der EZB auf die Zinsweitergabe der Banken an Unternehmen aus?",
  "Wie beeinflussen Direktinvestitionen die Produktivität von Unternehmen in Deutschland zwischen 2010 und 2020?",
  "Wie entwickelt sich die Vermögensverteilung privater Haushalte in Deutschland?",
];

const FREQS = ["Daily", "Monthly", "Quarterly", "Bi-annual", "Annual"];
const DEFAULT_QUESTIONS = {
  required_information: "Welche Informationen bzw. Variablen werden für die Untersuchung benötigt?",
  time_period: "Für welchen Zeitraum benötigen Sie Daten (von/bis Jahr)?",
  observation_units: "Auf welcher Beobachtungseinheit sollen die Daten vorliegen (z. B. Banken, Unternehmen, Haushalte)?",
  geographic_scope: "Welche geografische Abdeckung ist erforderlich (z. B. Deutschland, Euroraum)?",
  frequency: "Welche zeitliche Frequenz wird benötigt (täglich, monatlich, quartalsweise, jährlich)?",
  analysis_levels: "Auf welcher Ebene soll analysiert werden (z. B. einzelne Institute, Regionen, aggregiert)?",
};

// ---------------------------------------------------------------- Start
export function startView(ctx) {
  const ta = h("textarea", {
    id: "question", rows: "3", maxlength: "2000", "aria-label": "Forschungsfrage", dataset: { focus: "question" },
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
    h("p", { class: "hero__lead", text: "Beschreibe deine Forschungsfrage in eigenen Worten. Ich helfe dir, den Datenbedarf zu klären, passende Datensätze zu finden und zu prüfen, welche sich dokumentiert kombinieren lassen." }),
    ctx.state.error ? h("p", { class: "banner banner--error", role: "alert", text: ctx.state.error }) : null,
    h("div", { class: "ask" }, ta, h("div", { class: "ask__bar" }, count, go)),
    h("div", { class: "examples" },
      h("span", { class: "examples__label", text: "Oder starte mit einem Beispiel:" }),
      EXAMPLES.map((q) => h("button", { class: "example", type: "button", text: q,
        onclick: () => { ta.value = q; update(); ta.focus(); } }))),
    h("div", { class: "how" },
      h("div", { class: "how__item" }, h("h3", { text: "1 · Verstehen" }), h("p", { text: "Aus deiner Frage entsteht ein Anforderungsprofil. Du siehst, was abgeleitet wurde und was noch offen ist." })),
      h("div", { class: "how__item" }, h("h3", { text: "2 · Finden" }), h("p", { text: "Stichwort- und semantische Suche über den Datenkatalog, mit Begründung je Datensatz." })),
      h("div", { class: "how__item" }, h("h3", { text: "3 · Kombinieren" }), h("p", { text: "Dokumentierte Verknüpfungspfade zwischen Datensätzen, direkt oder über Mapping-Tabellen." }))));
}

// ---------------------------------------------------------------- Datenbedarf
function originClass(item) {
  const o = item.origin || "inferred";
  return `chip--${o}` + (item.confidence === "low" ? " chip--low" : "");
}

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
    return h("span", { class: `chip ${plain ? "chip--plain" : originClass(item)}`, title: plain ? "" : itemTitle(item) },
      plain ? null : h("span", { class: "chip__dot", "aria-hidden": "true" }),
      h("span", { class: "chip__text", text }),
      h("button", { class: "chip__x", type: "button", "aria-label": `${text} entfernen`, text: "×",
        onclick: () => { list.splice(i, 1); rerender(); } }));
  }));
  const input = h("input", { class: "input", type: "text", maxlength: "120", placeholder, "aria-label": placeholder, dataset: { focus: focusKey } });
  const add = () => {
    const text = input.value.trim().replace(/\s+/g, " ");
    if (!text) return;
    if (!list.some((x) => (plain ? x : x.text).toLowerCase() === text.toLowerCase())) list.push(make(text));
    rerender(focusKey);
  };
  input.addEventListener("keydown", (e) => { if (e.key === "Enter") { e.preventDefault(); add(); } });
  return h("div", { class: "row__body" }, list.length ? chips : null,
    h("div", { class: "add" }, input, h("button", { class: "btn", type: "button", text: "Hinzufügen", onclick: add })));
}

const userItem = (text) => ({ text, origin: "user", confidence: "high", rationale: "" });
const userNeed = (text) => ({ ...userItem(text), role: "unknown", search_terms: [] });

function row(ctx, { label, hint, field, known, body }) {
  const p = ctx.state.profile;
  const q = !known && field ? ((p.open_questions || []).find((o) => o.field === field)?.question || DEFAULT_QUESTIONS[field]) : null;
  return h("div", { class: `row ${known ? "" : (field ? "row--open" : "")}` },
    h("div", { class: "row__label" }, label, hint ? h("span", { class: "row__hint", text: hint }) : null),
    h("div", { class: "row__body" }, q ? h("p", { class: "ask-q", text: q }) : null, body));
}

function timeEditor(ctx) {
  const p = ctx.state.profile;
  const tp = p.time_period;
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

function frequencyEditor(ctx) {
  const f = ctx.state.profile.frequency;
  return h("div", { class: "row__body" }, h("div", { class: "check-group" }, FREQS.map((v) => {
    const cb = h("input", { type: "checkbox", checked: f.values.includes(v), value: v });
    cb.addEventListener("change", () => {
      f.values = FREQS.filter((x) => (x === v ? cb.checked : f.values.includes(x)));
      f.origin = f.values.length ? "user" : "unknown";
      f.confidence = f.values.length ? "high" : "low";
      ctx.rerender();
    });
    return h("label", { class: "check" }, cb, FREQ_LABELS[v]);
  })));
}

export function profileView(ctx) {
  const st = ctx.state;
  const p = st.profile;
  const f = st.filters;
  const unknownCount = ["required_information", "time_period", "observation_units", "geographic_scope", "frequency", "analysis_levels"]
    .filter((k) => ctx.isUnknown(k)).length;

  const left = h("div", { class: "stack" },
    banners(p.notices, "warn"),
    st.error ? h("p", { class: "banner banner--error", role: "alert", text: st.error }) : null,
    h("div", { class: "question-card" }, h("small", { text: "Deine Forschungsfrage" }), h("p", { text: p.research_question }),
      p.research_objective ? h("p", { class: "row__hint", text: `Ziel: ${p.research_objective.text}` }) : null),
    h("div", { class: "card" }, h("div", { class: "req" },
      row(ctx, { label: "Forschungsgegenstand", hint: "Worum geht es?", known: p.research_subjects.length > 0,
        body: chipsEditor(ctx, p.research_subjects, { focusKey: "subjects", placeholder: "Gegenstand ergänzen", make: userItem }) }),
      row(ctx, { label: "Benötigte Informationen", hint: "Variablen, Messgrößen", field: "required_information", known: p.required_information.length > 0,
        body: chipsEditor(ctx, p.required_information, { focusKey: "info", placeholder: "Information ergänzen (z. B. Kreditvolumen)", make: userNeed }) }),
      row(ctx, { label: "Untersuchungseinheiten", hint: "Worauf liegen die Daten vor?", field: "observation_units", known: p.observation_units.length > 0,
        body: chipsEditor(ctx, p.observation_units, { focusKey: "units", placeholder: "Einheit ergänzen (z. B. Banken)", make: userItem }) }),
      row(ctx, { label: "Analyseebene", hint: "Auf welcher Ebene analysierst du?", field: "analysis_levels", known: p.analysis_levels.length > 0,
        body: chipsEditor(ctx, p.analysis_levels, { focusKey: "levels", placeholder: "Ebene ergänzen (z. B. Regionen)", make: userItem }) }),
      row(ctx, { label: "Zeitraum", hint: "Jahre", field: "time_period", known: p.time_period.start !== null, body: timeEditor(ctx) }),
      row(ctx, { label: "Frequenz", hint: "Zeitliche Auflösung", field: "frequency", known: p.frequency.values.length > 0, body: frequencyEditor(ctx) }),
      row(ctx, { label: "Geografische Abdeckung", field: "geographic_scope", known: p.geographic_scope.length > 0,
        body: chipsEditor(ctx, p.geographic_scope, { focusKey: "geo", placeholder: "Region ergänzen (z. B. Deutschland)", make: userItem }) }),
      row(ctx, { label: "Verknüpfungsbedarf", hint: "Was muss verbunden werden?", known: p.linkage_requirements.length > 0,
        body: chipsEditor(ctx, p.linkage_requirements, { focusKey: "linkage", placeholder: "Bedarf ergänzen (z. B. räumliche Zuordnung)", make: userItem }) })),
      h("div", { class: "legend" },
        h("span", { class: "l-explicit" }, h("i"), "steht in der Frage"), h("span", { class: "l-inferred" }, h("i"), "abgeleitet"),
        h("span", { class: "l-user" }, h("i"), "von dir ergänzt"), h("span", { text: "gestrichelt = geringe Sicherheit" }))),
    p.assumptions.length ? h("div", { class: "card card--flat" }, h("h3", { text: "Annahmen des Systems" }), bullets(p.assumptions)) : null,
    details("Suchbegriffe und Synonyme anpassen",
      h("p", { class: "row__hint", text: "Diese Begriffe steuern die Stichwortsuche. Der Datenkatalog ist überwiegend englisch." }),
      h("div", {}, h("strong", { text: "Suchbegriffe" }), chipsEditor(ctx, p.search_terms, { focusKey: "terms", placeholder: "Suchbegriff ergänzen", make: (t) => t, plain: true })),
      h("div", {}, h("strong", { text: "Synonyme / alternative Fachbegriffe" }), chipsEditor(ctx, p.synonyms, { focusKey: "syn", placeholder: "Synonym ergänzen", make: (t) => t, plain: true }))));

  const periods = (ctx.catalog?.periodicities || []).filter((x) => x);
  const side = h("aside", { class: "card side sticky", "aria-label": "Suche starten" },
    h("div", { class: "side__block" }, h("h3", { text: "Bereit für die Suche?" }),
      h("p", { text: unknownCount ? `${plural(unknownCount, "Angabe ist", "Angaben sind")} noch offen. Du kannst sie ergänzen oder trotzdem suchen; Unbekanntes wird in den Ergebnissen als unbekannt ausgewiesen.` : "Alle Angaben sind ausgefüllt." }),
      h("button", { class: "btn btn--primary btn--lg btn--block", type: "button", text: "Datensätze finden", onclick: () => ctx.search() })),
    h("div", { class: "side__block" }, h("h3", { text: "Einstellungen" }),
      h("label", { class: "toggle" }, h("input", { type: "checkbox", checked: f.apply_time_filter, onchange: (e) => { f.apply_time_filter = e.target.checked; } }),
        h("span", {}, "Zeitlich unpassende Datensätze ausblenden", h("small", { text: "Nur bei dokumentiert fehlender Überschneidung mit dem Zeitraum." }))),
      h("label", { class: "toggle" }, h("input", { type: "checkbox", checked: f.assume_open_end_ongoing, onchange: (e) => { f.assume_open_end_ongoing = e.target.checked; } }),
        h("span", {}, "Fehlendes Endjahr als „laufend“ annehmen", h("small", { text: "Annahme, nicht im Katalog belegt. Standard: Ende gilt als nicht dokumentiert." })))),
    periods.length ? h("div", { class: "side__block" }, h("h3", { text: "Periodizität eingrenzen" }),
      h("div", { class: "check-group" }, periods.map((per) => h("label", { class: "check" },
        h("input", { type: "checkbox", checked: f.periodicities.includes(per), onchange: (e) => {
          f.periodicities = e.target.checked ? [...f.periodicities, per] : f.periodicities.filter((x) => x !== per); } }),
        FREQ_LABELS[per] || per)))) : null);

  return h("div", {},
    h("div", { class: "section-head" }, h("div", {}, h("h2", { text: "So habe ich deine Frage verstanden" }),
      h("p", { text: "Prüfe die Angaben, ergänze Fehlendes und passe an, was nicht stimmt. Danach suche ich passende Datensätze." }))),
    h("div", { class: "grid-2" }, left, side),
    h("div", { class: "actions" }, h("button", { class: "btn", type: "button", text: "← Andere Frage", onclick: () => ctx.goto(1) }), h("span")));
}

// ---------------------------------------------------------------- Datensätze
function datasetCard(d) {
  const url = d.url ? safeUrl(d.url) : null;
  const by = d.found_by.map((m) => h("span", { class: `tag ${m === "keywords" ? "tag--kw" : "tag--sem"}`, text: m === "keywords" ? "Stichwort-Treffer" : "Semantisch passend" }));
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
      h("p", { text: "Die Reihenfolge folgt der Suche (Stichwort und Semantik) und ist kein Qualitätsurteil. Es gibt keinen Gesamtscore." })),
      h("div", { class: "actions__right" },
        h("button", { class: "btn", type: "button", text: "← Anforderungen anpassen", onclick: () => ctx.goto(2) }),
        found ? h("button", { class: "btn btn--primary", type: "button", text: "Kombinationen ansehen →", onclick: () => ctx.goto(4) }) : null)),
    banners(r.notices, "info"),
    h("div", { class: "summary-bar" }, h("span", {}, h("b", { text: found }), " Datensätze"), h("span", {}, h("b", { text: r.combinations.length }), " Kombinationen"),
      h("span", {}, "Suchmodus: ", h("b", { text: r.search_mode === "hybrid" ? "Stichwort + Semantik" : "nur Stichwort" })),
      r.excluded.length ? h("span", {}, h("b", { text: r.excluded.length }), " ausgeblendet") : null),
    found ? r.datasets.map(datasetCard) : h("div", { class: "card empty" }, h("h3", { text: "Nichts Passendes im Katalog gefunden" }),
      h("p", { text: "Ergänze Informationen oder Synonyme im Anforderungsprofil, lockere Filter oder formuliere die Frage um." })),
    r.excluded.length ? h("div", { class: "card card--flat" }, details(`${plural(r.excluded.length, "Datensatz", "Datensätze")} durch Filter ausgeblendet`,
      h("ul", { class: "excluded" }, r.excluded.map((e) => h("li", {}, h("b", { text: e.abbreviation }), ` – ${e.name}. ${e.reason}`))))) : null);
}


// ---------------------------------------------------------------- Verknüpfung (Pfade der Hauptempfehlung und Alternativen)
function pathBlock(pair) {
  const l = pair.link;
  return h("div", { class: "pair" },
    h("h5", { text: `${pair.a} ↔ ${pair.b}` }),
    h("div", { class: "statusrow" }, h("span", { class: `kind kind--${l.kind === "none" ? "none" : l.kind}`, text: l.label })),
    l.paths.length ? h("ul", { class: "path" }, l.paths.map((p) => h("li", { class: "mini-path", text: `${p.description} (${p.mapping_steps === 0 ? "ohne Mapping-Tabelle" : plural(p.mapping_steps, "Mapping-Schritt", "Mapping-Schritte")})` }))) : null,
    h("ul", { class: "notes" }, l.notes.map((n) => h("li", { text: n }))),
    checkList(pair.checks, ["time", "periodicity", "unit", "geography"]));
}

function kindBadge(c) {
  if (c.kind === "none") return h("span", { class: "kind kind--single", text: "Einzeldatensatz" });
  const label = c.kind === "direct" ? "Direkt verknüpfbar (dokumentiert)" : `Indirekt · ${plural(c.max_mapping_steps, "Mapping-Schritt", "Mapping-Schritte")} (dokumentiert)`;
  return h("span", { class: `kind kind--${c.kind}`, text: label });
}

function needLine(n) {
  const prio = { central: "zentral", supplementary: "ergänzend", unclassified: "Rolle offen" }[n.priority];
  return `${n.text} (${prio})`;
}

function memberCards(c) {
  return h("div", { class: "members" }, c.members.map((m) => h("div", { class: "member" },
    h("b", { text: m.name }), h("small", { text: m.abbreviation }),
    m.adds.length ? h("small", { text: `Beitrag: ${m.adds.join("; ")}` }) : h("small", { text: "Kein Informationsbedarf zuordenbar (Textindiz)." }),
    m.covers.length > m.adds.length ? h("small", { text: `Weitere mögliche Abdeckung: ${m.covers.filter((x) => !m.adds.includes(x)).join("; ")}` }) : null,
    m.roles.map((r) => h("span", { class: "role", text: r.label })))));
}

function needsBlock(c) {
  return h("div", { class: "cols-3" },
    h("div", {}, h("h4", { text: "Abgedeckte Informationsbedarfe" }),
      c.covered_needs.length ? bullets(c.covered_needs.map(needLine)) : h("p", { class: "row__hint", text: "Keiner (laut Textindiz zuordenbar)." })),
    h("div", {}, h("h4", { text: "Nicht abgedeckt" }),
      c.uncovered_needs.length ? bullets(c.uncovered_needs.map(needLine), "why--warn") : h("p", { class: "row__hint", text: "Alle angegebenen Bedarfe haben ein Textindiz." })),
    h("div", {}, h("h4", { text: "Auswahlkriterien (sichtbar)" }), bullets(c.selection_criteria)));
}

function basisCard(c, ctx) {
  const main = c.role === "main";
  return h("article", { class: `card reco ${main ? "reco--main" : ""}` },
    h("div", { class: "reco__top" }, h("h3", { text: c.title }), kindBadge(c)),
    memberCards(c),
    c.added_value.length ? h("div", {}, h("h4", { text: "Fachlicher Mehrwert" }), bullets(c.added_value)) : null,
    c.differences_to_main.length ? h("div", {}, h("h4", { text: "Unterschiede zur Hauptempfehlung" }), bullets(c.differences_to_main)) : null,
    h("div", {}, h("h4", { text: "Warum diese Zusammenstellung" }), bullets(c.reasons)),
    needsBlock(c),
    h("div", {}, h("h4", { text: "Dokumentierte Verknüpfung" }), bullets(c.linkage),
      h("p", { class: "row__hint", text: "Dokumentiert heißt: Es existiert ein gemeinsamer Identifikator bzw. eine Mapping-Tabelle. Match Rate und Join-Qualität sind nicht geprüft." })),
    c.members.length > 1 ? renderGraph(c.graph, `Verknüpfungspfad: ${c.members.map((m) => m.abbreviation).join(" und ")}`) : null,
    h("div", { class: "cols-3" },
      h("div", {}, h("h4", { text: "Einschränkungen" }), c.limitations.length ? bullets(c.limitations, "why--warn") : h("p", { class: "row__hint", text: "Keine weiteren Einschränkungen aus den Metadaten erkennbar." })),
      h("div", {}, h("h4", { text: "Offene Fragen und Unsicherheiten" }), bullets(c.unknowns, "why--unk"))),
    c.pairs.length ? details("Verknüpfungspfade je Paar (technische Details)", c.pairs.map(pathBlock)) : null);
}

export function combinationsView(ctx) {
  const r = ctx.state.result;
  const shown = [r.main_recommendation, ...r.alternatives].filter(Boolean);
  const multi = shown.filter((c) => c.members.length > 1);
  return h("div", { class: "stack" },
    h("div", { class: "section-head" }, h("div", {}, h("h2", { text: multi.length ? "Dokumentierte Verknüpfungen der vorgeschlagenen Datengrundlagen" : "Keine Verknüpfung nötig bzw. erkannt" }),
      h("p", { text: "Die Verknüpfbarkeit beschreibt, was die Metadaten dokumentieren (Identifikatoren, Mapping-Tabellen). Sie bestimmt nicht, welche Datengrundlage empfohlen wird, und ist keine Aussage über Match Rate oder Überschneidung der Beobachtungen." })),
      h("div", { class: "actions__right" },
        h("button", { class: "btn", type: "button", text: "← Datensätze", onclick: () => ctx.goto(3) }),
        h("button", { class: "btn btn--primary", type: "button", text: "Empfehlung ansehen →", onclick: () => ctx.goto(5) }))),
    multi.length ? multi.map((c) => h("article", { class: "card ccard" },
      h("div", { class: "ccard__head" }, h("h3", { text: c.title }), kindBadge(c)),
      renderGraph(c.graph, `Verknüpfungspfad: ${c.members.map((m) => m.abbreviation).join(" und ")}`),
      bullets(c.linkage),
      details("Pfade je Paar und technische Details", c.pairs.map(pathBlock)))) :
      h("div", { class: "card empty" }, h("h3", { text: "Die vorgeschlagene Datengrundlage besteht aus einem Datensatz" }),
        h("p", { text: "Fehlende dokumentierte Verknüpfungen bedeuten nicht, dass eine Kombination unmöglich ist. Siehe die weiteren Einzeldatensätze in der Empfehlung." })));
}

// ---------------------------------------------------------------- Empfehlung
function furtherCard(f) {
  return h("li", {}, h("b", { text: f.abbreviation }), ` – ${f.name}. ${f.reason}`,
    f.combinability_label ? h("div", { class: "row__hint", text: `Kombinierbarkeit: ${f.combinability_label}.` }) : null);
}

export function recommendationView(ctx) {
  const r = ctx.state.result;
  const main = r.main_recommendation;
  return h("div", { class: "stack" },
    h("div", { class: "section-head" }, h("div", {}, h("h2", { text: "Unsere Empfehlung" }),
      h("p", { text: "Ein begründeter Vorschlag für eine Datengrundlage, keine objektiv optimale Lösung. Die Entscheidung triffst du." })),
      h("div", { class: "actions__right" },
        h("button", { class: "btn", type: "button", text: "← Anforderungen anpassen", onclick: () => ctx.goto(2) }),
        h("button", { class: "btn btn--primary", type: "button", text: "Neue Frage", onclick: () => ctx.reset() }))),
    h("p", { class: "decision", text: r.caveats[0] }),
    h("h3", { class: "block-title", text: "A · Empfohlene Datengrundlage" }),
    main ? basisCard(main, ctx) : h("div", { class: "card empty" }, h("h3", { text: "Keine Datengrundlage vorgeschlagen" }),
      h("p", { text: "Prüfe die gefundenen Datensätze einzeln oder passe die Anforderungen an." })),
    r.alternatives.length ? h("h3", { class: "block-title", text: "B · Alternative Datenkonstellationen" }) : null,
    r.alternatives.map((c) => basisCard(c, ctx)),
    r.further_datasets.length ? h("h3", { class: "block-title", text: "C · Weitere relevante Einzeldatensätze" }) : null,
    r.further_datasets.length ? h("div", { class: "card" },
      h("p", { class: "row__hint", text: "Diese Datensätze sind relevant, aber nicht Teil der empfohlenen Datengrundlage. Ihre Kombinierbarkeit ist eine eigene Angabe und bewertet ihre Relevanz nicht." }),
      h("ul", { class: "further" }, r.further_datasets.map(furtherCard))) : null,
    h("div", { class: "card card--flat" }, details("Wichtige Hinweise und offene Informationen",
      h("div", {}, h("strong", { text: "Hinweise" }), bullets(r.caveats.slice(1))),
      h("div", {}, h("strong", { text: "Offene Informationen" }), bullets(r.unknowns, "why--unk")))));
}
