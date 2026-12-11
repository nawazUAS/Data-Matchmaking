"""Evaluation des Prototyps gegen die Ground Truth (separate Komponente).

Aufruf (im Projektordner):
    .venv/bin/python -m evaluation.run_evaluation

Ablauf je Testfall:
1. Eingabe: nur `CaseInput` (Forschungsfrage/Vorhaben/Zeitraum). Keine Referenzdaten.
2. System: Anforderungsanalyse -> BM25-Suche -> Bewertung -> Kombinationsprüfung.
3. Vergleich mit der Referenz (`Reference`), die erst NACH dem Systemlauf geladen wird.

Es werden zwei Eingabevarianten ausgewertet:
- "frage":    nur `Forschungsfrageinput` (kurz, wie ein Nutzer eine Forschungsfrage eingibt)
- "vorhaben": `Vorhabeninput` + `Forschungsfrageinput` (ausführlicher Freitext)
Aus `Zeitraum` werden ausschließlich Jahreszahlen entnommen (kein Freitext), weil dieses
Feld in einzelnen Fällen Datensatznamen enthält.

Ausgabe: evaluation/results/{evaluation_report.md, cases.csv, pairs.csv, additional_suggestions.csv}
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path

from matchmaking.catalog import Catalog, load_catalog
from matchmaking.combination import assess_set
from matchmaking.lexicon import LEXICON_VERSION
from matchmaking.models import LINK_DIREKT, LINK_INDIREKT, LINK_KEINE, UNBEKANNT, Requirements
from matchmaking.question_analysis import analyze_question, apply_user_input, extract_period
from matchmaking.recommendation import recommend
from matchmaking.search import Searcher

from .documented_links import DOCUMENTED_LINKS, NICHT_VERKNUEPFT, VERKNUEPFT
from .ground_truth import CaseInput, Reference, load_case_inputs, load_references
from .metrics import effective_ranking, first_hit_rank, mean, metrics_at_k, reciprocal_rank

ROOT = Path(__file__).resolve().parent.parent
GT_PATH = ROOT / "data" / "Ground_Truth.xlsx"
DATASETS_PATH = ROOT / "data" / "datasets.json"
MAPPING_PATH = ROOT / "data" / "mapping.json"
OUT_DIR = ROOT / "evaluation" / "results"

KS = (3, 5, 10)
VARIANTS = ("frage", "vorhaben")


# --------------------------------------------------------------------------- Eingabe
def input_text(case: CaseInput, variant: str) -> str:
    if variant == "frage":
        return case.frage
    if variant == "vorhaben":
        return f"{case.vorhaben} {case.frage}"
    raise ValueError(variant)


def mentions_dataset(text: str, catalog: Catalog) -> list[str]:
    """Kürzel von Katalogdatensätzen, die im Eingabetext vorkommen (Leakage-Indikator).

    Case-sensitiv und mit Wortgrenzen, damit kurze Kürzel (z. B. „Ida“) nicht in
    normalen Wörtern gefunden werden. Gefunden werden Kürzel, nicht deren Langnamen.
    """
    treffer = []
    for d in catalog.datasets:
        if re.search(rf"(?<![\w-]){re.escape(d.abbreviation)}(?![\w-])", text):
            treffer.append(d.abbreviation)
    return treffer


def build_requirements(case: CaseInput, variant: str) -> Requirements:
    req = analyze_question(input_text(case, variant))
    zeitraum = extract_period(case.zeitraum)  # nur Jahreszahlen, kein Freitext
    if zeitraum.known:
        apply_user_input(req, period=zeitraum.value)
    return req


# --------------------------------------------------------------------------- Ergebnisse
@dataclass
class CaseResult:
    gt_id: str
    variant: str
    wertbar: bool
    soll: list[str]
    neutral: list[str]
    extern: list[str]
    ranking: list[str]  # BM25-Ranking nach Entfernen neutraler Varianten
    leakage_mentions: list[str]
    metrics: dict[int, object]
    rr: float
    first_hit: int | None
    ref_in_candidates: bool  # alle Soll-Datensätze unter den Kombinationskandidaten
    zeit_unbekannt_refs: list[str]  # Referenzdatensätze, deren Zeitstatus „unbekannt“ ist


def run_case(case: CaseInput, ref: Reference, catalog: Catalog, searcher: Searcher, variant: str) -> CaseResult:
    req = build_requirements(case, variant)
    rec = recommend(catalog, searcher, req, top_n=34)  # gesamtes Ranking für die Metriken
    roh = [a.abbreviation for a in rec.assessments]
    ranking = effective_ranking(roh, ref.soll, ref.neutral)
    wertbar = bool(ref.soll)
    kandidaten = [a.abbreviation for a in rec.assessments if not a.is_knockout][:8]
    zeit_unbek = [a.abbreviation for a in rec.assessments
                  if a.abbreviation in ref.soll and a.get("Zeitliche Abdeckung").status == UNBEKANNT]
    return CaseResult(
        gt_id=case.gt_id, variant=variant, wertbar=wertbar, soll=sorted(ref.soll), neutral=sorted(ref.neutral),
        extern=list(ref.extern), ranking=ranking,
        leakage_mentions=mentions_dataset(input_text(case, variant), catalog),
        metrics={k: metrics_at_k(ranking, ref.soll, k) for k in KS} if wertbar else {},
        rr=reciprocal_rank(ranking, ref.soll) if wertbar else 0.0,
        first_hit=first_hit_rank(ranking, ref.soll) if wertbar else None,
        ref_in_candidates=wertbar and all(s in kandidaten for s in ref.soll),
        zeit_unbekannt_refs=sorted(zeit_unbek))


def aggregate(results: list[CaseResult]) -> dict[str, float]:
    w = [r for r in results if r.wertbar]
    out: dict[str, float] = {"n": len(w)}
    for k in KS:
        out[f"recall@{k}"] = mean([r.metrics[k].recall for r in w])
        out[f"precision@{k}"] = mean([r.metrics[k].precision for r in w])
        out[f"f1@{k}"] = mean([r.metrics[k].f1 for r in w])
        out[f"hit@{k}"] = mean([1.0 if r.metrics[k].hit else 0.0 for r in w])
        out[f"full@{k}"] = mean([1.0 if r.metrics[k].full else 0.0 for r in w])
    out["mrr"] = mean([r.rr for r in w])
    ranks = [r.first_hit for r in w if r.first_hit is not None]
    out["median_first_hit"] = sorted(ranks)[len(ranks) // 2] if ranks else float("nan")
    return out


# --------------------------------------------------------------------------- Kombinationen
def evaluate_pairs(cases: list[CaseInput], refs: dict[str, Reference], catalog: Catalog, variant: str):
    """Dokumentierte Verknüpfungsmöglichkeit für alle Paare der Soll-Referenzsets (deskriptiv)."""
    labels = {(d.gt_id, frozenset((d.a, d.b))): d for d in DOCUMENTED_LINKS}
    zeilen = []
    for case in cases:
        ref = refs.get(case.gt_id)
        if not ref or len(ref.soll) < 2:
            continue
        req = build_requirements(case, variant)
        s = assess_set(sorted(ref.soll), catalog, req)
        for p in s.pairs:
            lab = labels.get((case.gt_id, frozenset((p.a, p.b))))
            zeilen.append({
                "gt_id": case.gt_id, "a": p.a, "b": p.b, "system_link": p.link.kind,
                "mapping_steps": "" if p.link.mapping_steps is None else p.link.mapping_steps,
                "shared_ids": ",".join(p.link.shared_identifiers),
                "zeit_status": p.time.status,
                "gt_label": lab.label if lab else "",
                "gt_beleg": lab.source if lab else "",
            })
    return zeilen


def summarize_pairs(zeilen: list[dict]) -> dict[str, object]:
    verk = [z for z in zeilen if z["gt_label"] == VERKNUEPFT]
    nicht = [z for z in zeilen if z["gt_label"] == NICHT_VERKNUEPFT]
    rest = [z for z in zeilen if not z["gt_label"]]
    erkannt = [z for z in verk if z["system_link"] in (LINK_DIREKT, LINK_INDIREKT)]
    return {
        "alle": len(zeilen), "verknuepft_gt": len(verk), "verknuepft_erkannt": len(erkannt),
        "nicht_verknuepft_gt": len(nicht),
        "nicht_verknuepft_system_keine": sum(1 for z in nicht if z["system_link"] == LINK_KEINE),
        "ohne_label": len(rest),
        "ohne_label_verteilung": {k: sum(1 for z in rest if z["system_link"] == k)
                                  for k in (LINK_DIREKT, LINK_INDIREKT, LINK_KEINE)},
        "verknuepft_verfehlt": [f"{z['gt_id']}: {z['a']} – {z['b']}" for z in verk if z not in erkannt],
    }


# --------------------------------------------------------------------------- Zusatzvorschläge
def additional_suggestions(case: CaseInput, ref: Reference, catalog: Catalog, searcher: Searcher,
                           variant: str, top_k: int = 5):
    """Top-k-Vorschläge, die nicht in der Soll-Menge sind (zur manuellen fachlichen Einordnung)."""
    req = build_requirements(case, variant)
    rec = recommend(catalog, searcher, req, top_n=34)
    roh = [a for a in rec.assessments if a.abbreviation in ref.soll or a.abbreviation not in ref.neutral]
    zeilen = []
    for rang, a in enumerate(roh[:top_k], start=1):
        if a.abbreviation in ref.soll:
            continue
        beste = None
        for s in sorted(ref.soll):
            lk = assess_set([a.abbreviation, s], catalog, req).pairs[0].link
            if beste is None or (lk.mapping_steps is not None and (beste[1] is None or lk.mapping_steps < beste[1])):
                beste = (s, lk.mapping_steps, lk.kind)
        zeilen.append({
            "gt_id": case.gt_id, "rang": rang, "datensatz": a.abbreviation, "name": a.name,
            "treffer_begriffe": ", ".join(a.matched_terms),
            "verknuepfung_zu_referenz": (f"{beste[2]} (zu {beste[0]})" if beste else "keine Referenz"),
            "fachliche_einschaetzung_manuell": "",
        })
    return zeilen


# --------------------------------------------------------------------------- Ausgabe
def _pct(x: float) -> str:
    return "n/a" if x != x else f"{x:.2f}"


def write_csv(path: Path, zeilen: list[dict]) -> None:
    if not zeilen:
        return
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(zeilen[0]))
        w.writeheader()
        w.writerows(zeilen)


def agg_table(title: str, agg: dict[str, float]) -> list[str]:
    rows = [f"**{title}** (n = {int(agg['n'])} wertbare Fälle)", "",
            "| k | Recall@k | Precision@k | F1@k | Trefferquote (≥1 Soll) | Vollständig (alle Soll) |",
            "|---|---|---|---|---|---|"]
    for k in KS:
        rows.append(f"| {k} | {_pct(agg[f'recall@{k}'])} | {_pct(agg[f'precision@{k}'])} | "
                    f"{_pct(agg[f'f1@{k}'])} | {_pct(agg[f'hit@{k}'])} | {_pct(agg[f'full@{k}'])} |")
    rows += ["", f"MRR: {_pct(agg['mrr'])}; Median-Rang des ersten Soll-Treffers: {agg['median_first_hit']}", ""]
    return rows


def main(argv: list[str] | None = None) -> int:
    argparse.ArgumentParser(description="Evaluation gegen Ground_Truth.xlsx").parse_args(argv)
    catalog = load_catalog(DATASETS_PATH, MAPPING_PATH)
    searcher = Searcher(catalog)
    cases = load_case_inputs(GT_PATH)  # nur Eingaben
    refs = load_references(GT_PATH, {d.abbreviation for d in catalog.datasets})  # Referenz, getrennt
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    alle: dict[str, list[CaseResult]] = {v: [] for v in VARIANTS}
    for v in VARIANTS:
        for c in cases:
            alle[v].append(run_case(c, refs[c.gt_id], catalog, searcher, v))

    # CSV je Fall
    fall_zeilen = []
    for v in VARIANTS:
        for r in alle[v]:
            z = {"variante": v, "gt_id": r.gt_id, "wertbar": r.wertbar, "soll": "; ".join(r.soll),
                 "neutral_offene_variante": "; ".join(r.neutral), "extern_nicht_auffindbar": "; ".join(r.extern),
                 "datensatz_in_eingabe_genannt": "; ".join(r.leakage_mentions),
                 "rang_erster_soll_treffer": r.first_hit or "", "top10": "; ".join(r.ranking[:10])}
            for k in KS:
                z[f"recall@{k}"] = f"{r.metrics[k].recall:.2f}" if r.wertbar else ""
                z[f"precision@{k}"] = f"{r.metrics[k].precision:.2f}" if r.wertbar else ""
            fall_zeilen.append(z)
    write_csv(OUT_DIR / "cases.csv", fall_zeilen)

    paare = {v: evaluate_pairs(cases, refs, catalog, v) for v in VARIANTS}
    write_csv(OUT_DIR / "pairs.csv", [{"variante": v, **z} for v in VARIANTS for z in paare[v]])

    zusatz = [{"variante": v, **z} for v in VARIANTS for c in cases
              for z in additional_suggestions(c, refs[c.gt_id], catalog, searcher, v) if refs[c.gt_id].soll]
    write_csv(OUT_DIR / "additional_suggestions.csv", zusatz)

    # Bericht
    L: list[str] = ["# Evaluationsbericht (automatisch erzeugt)", ""]
    n_ds = len(catalog.datasets)
    wertbar = [r for r in alle["frage"] if r.wertbar]
    nicht_wertbar = [r.gt_id for r in alle["frage"] if not r.wertbar]
    zufall = {k: k / n_ds for k in KS}
    L += [
        "## 1. Aufbau", "",
        f"- Katalog: {n_ds} Datensätze; Lexikonversion {LEXICON_VERSION}; Ground Truth: {len(cases)} Fälle.",
        f"- Wertbar (≥ 1 Soll-Treffer „Bestätigt (Katalog)“): {len(wertbar)}; nicht wertbar: {', '.join(nicht_wertbar) or '–'}.",
        "- Eingaben: nur `gt_cases` (Vorhaben, Forschungsfrage, Jahreszahlen aus Zeitraum). Referenz: nur `gt_datsets` "
        "(Dataset_ID, Zuordnungsstatus), getrennt geladen. Die Ground-Truth-Datei wird nicht verändert.",
        "- Soll = „Bestätigt (Katalog)“. Offene Katalogvarianten (z. B. `PAPER-BISTA` → BISTA-DOM/-MOF) sind neutral "
        "und werden vor der Berechnung aus dem Ranking entfernt. `EXT-`/`PAPER-` ohne Katalogbezug sind nicht auffindbar "
        "und gehen nicht in die Metriken ein.",
        "- Ranking = BM25-Suchrang (Funktion 2a). Die Einzelbewertung (Funktion 2b) ändert das Ranking nicht.",
        f"- Zufallsbasis (erwarteter Recall@k bei zufälliger Auswahl): "
        + ", ".join(f"k={k}: {zufall[k]:.2f}" for k in KS) + ".", "",
        "## 2. Quantitative Ergebnisse (Funktion 2: Wiederfinden der Referenzdatensätze)", "",
        "Precision und F1 sind nur eingeschränkt aussagekräftig: Die Ground Truth enthält nur die im Paper genannten "
        "Datensätze; zusätzliche Vorschläge können fachlich sinnvoll sein. Sie sind hier eine konservative untere "
        "Schranke. Der Recall ist das Hauptmaß.", ""]
    for v in VARIANTS:
        beschr = "nur Forschungsfrage" if v == "frage" else "Vorhaben + Forschungsfrage"
        L += agg_table(f"Variante „{v}“ ({beschr}) – alle wertbaren Fälle", aggregate(alle[v]))
        ohne = [r for r in alle[v] if not r.leakage_mentions]
        L += agg_table(f"Variante „{v}“ – nur Fälle ohne Datensatznennung im Eingabetext", aggregate(ohne))
        genannt = [r.gt_id for r in alle[v] if r.leakage_mentions]
        L += [f"Fälle mit Katalogkürzel im Eingabetext ({v}): "
              + (", ".join(f"{r.gt_id} ({', '.join(r.leakage_mentions)})" for r in alle[v] if r.leakage_mentions)
                 or "keine") + "", ""]
    L += ["## 3. Ergebnisse je Fall (Variante „frage“)", "",
          "| GT_ID | Soll | Neutral | Rang 1. Treffer | Recall@5 | Recall@10 | Top-5 |", "|---|---|---|---|---|---|---|"]
    for r in alle["frage"]:
        if not r.wertbar:
            L.append(f"| {r.gt_id} | – (nicht wertbar) | {', '.join(r.neutral) or '–'} | – | – | – | – |")
            continue
        L.append(f"| {r.gt_id} | {', '.join(r.soll)} | {', '.join(r.neutral) or '–'} | {r.first_hit or '–'} | "
                 f"{r.metrics[5].recall:.2f} | {r.metrics[10].recall:.2f} | {', '.join(r.ranking[:5])} |")
    L += ["", "## 4. Kombinationsprüfung (Funktion 3, deskriptiv)", "",
          "Es gibt in der Ground Truth kein Label „kombinierbar / nicht kombinierbar“. Geprüft wird deshalb nur, ob das "
          "System für Referenzpaare eine **dokumentierte Verknüpfungsmöglichkeit anhand der Metadaten** erkennt. "
          "„Im Paper verknüpft“ stammt aus Texten der Ground Truth (`evaluation/documented_links.py`) und belegt nicht, "
          "dass die Verknüpfung über die im Katalog dokumentierten Identifikatoren erfolgte. Es werden keine "
          "Match Rates oder Join-Verluste berechnet.", ""]
    s = summarize_pairs(paare["frage"])
    L += [
        f"- Paare in Referenzsets (≥ 2 Soll-Datensätze, {sum(1 for r in alle['frage'] if len(r.soll) >= 2)} Fälle): {s['alle']}.",
        f"- Davon im Paper ausdrücklich verknüpft: {s['verknuepft_gt']}; vom System als dokumentiert verknüpfbar "
        f"erkannt (direkt/indirekt): {s['verknuepft_erkannt']}. Nicht erkannt: {', '.join(s['verknuepft_verfehlt']) or '–'}.",
        f"- Im Paper ausdrücklich nicht verknüpft: {s['nicht_verknuepft_gt']}; System erkennt dort keine dokumentierte "
        f"Möglichkeit: {s['nicht_verknuepft_system_keine']} (konsistent, aber ohne Aussagekraft über Kombinierbarkeit).",
        f"- Paare ohne Label ({s['ohne_label']}): direkt {s['ohne_label_verteilung'][LINK_DIREKT]}, "
        f"indirekt {s['ohne_label_verteilung'][LINK_INDIREKT]}, "
        f"keine dokumentierte Möglichkeit erkannt {s['ohne_label_verteilung'][LINK_KEINE]}. "
        "Diese Verteilung ist **nicht** als Genauigkeit zu lesen.",
        "- Einzelergebnisse: `pairs.csv`.", "",
        "## 5. Qualitative Bewertung zusätzlicher Vorschläge", "",
        "`additional_suggestions.csv` listet je Fall die Top-5-Vorschläge, die nicht zur Soll-Menge gehören, mit "
        "Suchbegriff-Treffern und dokumentierter Verknüpfungsmöglichkeit zu den Referenzdatensätzen. Die Spalte "
        "`fachliche_einschaetzung_manuell` ist bewusst leer: Die fachliche Einordnung muss durch Fachpersonen "
        "erfolgen (GES-003/INT-001). Zusatzvorschläge werden **nicht** automatisch als falsch gewertet.", ""]
    n_zu = [r for r in alle["frage"] if r.wertbar]
    L += [f"- Vorschläge außerhalb der Soll-Menge in Top-5 (Variante „frage“): "
          f"{sum(1 for z in zusatz if z['variante'] == 'frage')} über {len(n_zu)} Fälle "
          f"(Ø {sum(1 for z in zusatz if z['variante'] == 'frage') / max(len(n_zu), 1):.1f} je Fall).", ""]
    L += ["## 6. Ausweisung fehlender Informationen und Unsicherheiten", "",
          "- Bei jeder Einzelbewertung ist die Dimension „Verfügbarkeit der Variablen“ immer „Unbekannt“ (kein "
          "Variablenverzeichnis im Katalog); räumliche Abdeckung ist immer „Unbekannt“ bzw. „Nicht bewertet“.",
          "- Fehlendes `end_year` wird als „Ende nicht dokumentiert“ geführt und führt bei gegebenem Zeitraum zu "
          "„Unbekannt“ statt „Erfüllt“.",
          "- Soll-Datensätze mit Zeitstatus „Unbekannt“ (Variante „frage“, wegen fehlendem `end_year`): "
          + (", ".join(f"{r.gt_id}: {', '.join(r.zeit_unbekannt_refs)}" for r in alle["frage"] if r.zeit_unbekannt_refs)
             or "keine") + ".",
          "- Match Rate, Join-Verlust und Anteil fehlender IDs werden in jeder Kombination als „nicht verfügbar“ ausgewiesen.",
          "", "## 7. Einschränkungen dieser Evaluation", "",
          f"- Kleine Stichprobe ({len(wertbar)} wertbare Fälle), eine Ground Truth aus veröffentlichten Papers; unvollständig bezüglich "
          "weiterer geeigneter Datensätze (Counterfactual-Problem, INT-001).",
          "- **Kein blinder Test:** Das Lexikon wurde nach Kenntnis der Ground Truth geschrieben (siehe "
          "`matchmaking/lexicon.py`) und danach nicht auf die Ergebnisse nachjustiert. Die Werte sind eine "
          "Plausibilitäts-/Entwicklungsmessung, keine unabhängige Validierung.",
          "- Teile der Forschungsfragen formulieren die Daten sehr nah am Katalog (z. B. Nennung von Kürzeln). "
          "Deshalb werden Ergebnisse auch ohne diese Fälle ausgewiesen (Abschnitt 2).",
          "- Das Ranking beruht auf Textübereinstimmung mit Namen/Kategorie/Teilbeständen. Inhalte der Datensätze "
          "(Variablen) sind nicht im Katalog; die Eignung wird daher nur grob erfasst.",
          "- Keine Bewertung durch Fachpersonen erfolgt (Kategorie C steht aus, vgl. Interviewdokumentation 4.13).", ""]
    (OUT_DIR / "evaluation_report.md").write_text("\n".join(L), encoding="utf-8")
    print("\n".join(L[:60]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
