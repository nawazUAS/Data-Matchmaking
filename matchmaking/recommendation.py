"""Funktion 4: Zusammenführung zu einer nachvollziehbaren Empfehlung.

Ausgegeben werden (1) die relevantesten Einzeldatensätze, (2) mögliche
Kombinationen, (3) Gründe, (4) Einschränkungen, (5) fehlende Informationen.
Es gibt keinen Gesamtscore und keine „beste Kombination“. Die Reihenfolge der
Kombinationen ist eine Anzeigehilfe (Verknüpfungsgruppe, Mapping-Schritte,
Zeitstatus, Suchrang) und kein Qualitätsurteil. Die Auswahl trifft der Forschende.
"""

from __future__ import annotations

from .assessment import assess_hits
from .catalog import Catalog
from .combination import build_combinations
from .models import Recommendation, Requirements
from .question_analysis import build_query_terms, open_questions
from .search import Filters, Searcher

HINWEIS_ENTSCHEIDUNG = (
    "Diese Ausgabe ist eine Entscheidungsunterstützung auf Basis der Katalog-Metadaten. Die finale "
    "Auswahl der Datengrundlage trifft der Forschende."
)

# Datensätze, die laut Katalog praktisch nicht unterscheidbar sind. Aus dem Katalog selbst
# abgeleitet (siehe `find_indistinguishable`), nicht hart codiert.


def find_indistinguishable(catalog: Catalog) -> list[tuple[str, str]]:
    """Paare mit identischer Periodizität, Kategorie, Identifikatoren und Zeitraum.

    Die Teilbestände (`parts`) müssen identisch sein oder bei einem Datensatz eine Teilmenge
    des anderen bilden (z. B. BISTA-MOF ⊂ BISTA-DOM).
    """
    paare = []
    ds = catalog.datasets
    for i, a in enumerate(ds):
        for b in ds[i + 1:]:
            pa = {p.get("abbreviation") for p in a.parts}
            pb = {p.get("abbreviation") for p in b.parts}
            if (a.periodicity == b.periodicity and a.category == b.category
                    and sorted(a.identifiers) == sorted(b.identifiers)
                    and a.time == b.time and (pa <= pb or pb <= pa)):
                paare.append((a.abbreviation, b.abbreviation))
    return paare


def recommend(catalog: Catalog, searcher: Searcher, req: Requirements, filters: Filters | None = None,
              top_n: int = 10, max_candidates: int = 8, max_set_size: int = 3) -> Recommendation:
    terms = build_query_terms(req)
    result = searcher.search(terms, filters)
    assessments = assess_hits(catalog, result, req, top_n=top_n)
    combos = build_combinations(catalog, assessments, req, max_candidates, max_set_size)

    unknowns: list[str] = []
    for q in open_questions(req):
        unknowns.append(f"Angabe fehlt: {q}")
    if not terms:
        unknowns.append("Aus der Frage konnten keine Suchbegriffe abgeleitet werden; bitte Themen/Variablen ergänzen.")
    unknowns.append("Variablenverfügbarkeit, Füllgrad und Population je Datensatz sind im Katalog nicht dokumentiert.")
    unknowns.append("Räumliche Abdeckung ist im Katalog nicht als Feld dokumentiert.")

    caveats = [HINWEIS_ENTSCHEIDUNG,
               "Dokumentierte Verknüpfungsmöglichkeit ≠ nachgewiesene erfolgreiche Verknüpfung. "
               "Es wurden keine Rohdaten verknüpft und keine Match Rates berechnet.",
               "Fehlende Identifikatoren im Katalog bedeuten nicht, dass eine Kombination grundsätzlich unmöglich ist; "
               "sie ist dann nur anhand der Metadaten nicht erkennbar."]
    if req.assume_open_end_ongoing:
        caveats.append("Annahme aktiv: Datensätze ohne end_year gelten als laufend (nicht im Katalog belegt).")
    ko = [a for a in assessments if a.is_knockout]
    if ko:
        caveats.append(f"{len(ko)} Datensatz/Datensätze mit K.-o. (kein dokumentierter zeitlicher Overlap) "
                       "wurden nicht in Kombinationen aufgenommen: " + ", ".join(a.abbreviation for a in ko) + ".")
    ununterscheidbar = {tuple(sorted(p)) for p in find_indistinguishable(catalog)}
    treffer = {a.abbreviation for a in assessments}
    for p in sorted(ununterscheidbar):
        if p[0] in treffer or p[1] in treffer:
            caveats.append(f"{p[0]} und {p[1]} sind anhand der Katalog-Metadaten nicht unterscheidbar; "
                           "die Wahl der Variante ist aus den Metadaten nicht entscheidbar.")
    if result.excluded:
        caveats.append(f"{len(result.excluded)} Datensätze wurden durch Filter ausgeschlossen.")
    return Recommendation(req, assessments, combos, unknowns, caveats)
