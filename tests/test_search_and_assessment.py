"""BM25, Filter, Anforderungsableitung, Einzelbewertung, Empfehlung."""

from __future__ import annotations

import math

import pytest

from matchmaking.assessment import DIMENSIONS, assess_hits
from matchmaking.models import (
    ALLE_STATUS,
    ERFUELLT,
    HERKUNFT_ABGELEITET,
    HERKUNFT_ERGAENZT,
    HERKUNFT_UNBEKANNT,
    NICHT_BEWERTET,
    NICHT_ERFUELLT,
    UNBEKANNT,
    Field,
)
from matchmaking.question_analysis import (
    analyze_question,
    apply_user_input,
    build_query_terms,
    extract_period,
    open_questions,
)
from matchmaking.recommendation import find_indistinguishable, recommend
from matchmaking.search import BM25, Filters, Searcher, normalize_token

FRAGE = ("Wie wirkt sich die Verschuldung von Unternehmen auf die Kreditvergabe der Banken in Deutschland "
         "zwischen 2010 und 2020 aus?")


# --------------------------------------------------------------------------- BM25
def test_bm25_prefers_rarer_and_more_frequent_terms():
    docs = [["kredit", "bank"], ["bilanz", "unternehmen"], ["kredit", "kredit", "kredit", "bank"], ["x"]]
    bm = BM25(docs)
    assert bm.score(["kredit"], 2) > bm.score(["kredit"], 0) > 0
    assert bm.score(["kredit"], 1) == 0
    assert bm.score(["unbekannt"], 0) == 0
    assert all(v >= 0 for v in bm.idf.values()) and all(math.isfinite(v) for v in bm.idf.values())


def test_bm25_empty_collection_does_not_crash():
    bm = BM25([])
    assert bm.n == 0 and bm.avgdl == 0.0


def test_normalize_token():
    assert normalize_token("Banks") == "bank"
    assert normalize_token("loss") == "loss"
    assert normalize_token("gas") == "gas"


def test_search_is_reproducible(searcher):
    q = ["credit", "bank", "enterprise"]
    a = searcher.search(q)
    b = searcher.search(q)
    assert [(h.abbreviation, h.rank) for h in a.hits] == [(h.abbreviation, h.rank) for h in b.hits]


def test_datasets_without_hit_are_listed_not_dropped(catalog, searcher):
    r = searcher.search(["credit", "bank"])
    namen = {h.abbreviation for h in r.hits} | set(r.unmatched) | set(r.excluded)
    assert namen == {d.abbreviation for d in catalog.datasets}
    assert r.unmatched  # nicht alles trifft


def test_search_empty_query_returns_no_hits(searcher):
    r = searcher.search([])
    assert r.hits == [] and len(r.unmatched) == 34


def test_filters_exclude_with_reason(searcher):
    f = Filters(periodicities={"Daily"})
    r = searcher.search(["credit", "bank", "securities", "market"], f)
    assert r.excluded
    assert all("Periodizität" in g for g in r.excluded.values())
    assert all(searcher.catalog[h.abbreviation].periodicity == "Daily" for h in r.hits)


def test_filter_inactive_by_default():
    assert not Filters().active()
    assert Filters(categories={"Bank"}).active()


# --------------------------------------------------------------------------- Anforderungen
def test_analyze_question_marks_origin_and_unknowns():
    req = analyze_question(FRAGE)
    assert req.period.value == (2010, 2020) and req.period.origin == HERKUNFT_ABGELEITET
    assert req.region.known and req.units.known
    assert req.frequency.origin == HERKUNFT_UNBEKANNT and not req.frequency.known
    assert any("zeitliche Auflösung" in q for q in open_questions(req))


def test_apply_user_input_sets_origin_and_reset():
    req = analyze_question(FRAGE)
    apply_user_input(req, frequency=["Quarterly"], region=[])
    assert req.frequency.origin == HERKUNFT_ERGAENZT
    assert not req.region.known and req.region.origin == HERKUNFT_UNBEKANNT


def test_apply_user_input_unchanged_value_keeps_derived_origin():
    req = analyze_question(FRAGE)
    apply_user_input(req, period=req.period.value)
    assert req.period.origin == HERKUNFT_ABGELEITET


def test_apply_user_input_rejects_unknown_field():
    with pytest.raises(ValueError):
        apply_user_input(analyze_question(FRAGE), nonsense=1)


def test_extract_period_variants():
    assert extract_period("2010 bis 2020").value == (2010, 2020)
    assert extract_period("seit 2015").value == (2015, None)
    assert extract_period("im Jahr 2012").value == (2012, 2012)
    assert not extract_period("keine Jahreszahl").known
    assert not extract_period("In den 1920er Jahren").known


def test_empty_question_gives_nothing_known_and_no_terms():
    req = analyze_question("   ")
    assert not any(getattr(req, n).known for n in ("topics", "variables", "units", "period", "frequency", "region"))
    assert build_query_terms(req) == []


# --------------------------------------------------------------------------- Einzelbewertung
def test_assessment_has_all_dimensions_and_valid_status(catalog, searcher):
    req = analyze_question(FRAGE)
    ass = assess_hits(catalog, searcher.search(build_query_terms(req)), req, top_n=10)
    assert ass
    for a in ass:
        assert [d.dimension for d in a.dimensions] == list(DIMENSIONS)
        assert all(d.status in ALLE_STATUS and d.reason for d in a.dimensions)
    assert not hasattr(ass[0], "total_score")


def test_time_dimension_unbekannt_for_missing_end(catalog, searcher):
    req = analyze_question(FRAGE)
    ass = {a.abbreviation: a for a in assess_hits(catalog, searcher.search(["credit", "bank", "bakis"]), req)}
    z = ass["BAKIS-M"].get("Zeitliche Abdeckung")
    assert z.status == UNBEKANNT
    assert "nicht dokumentiert" in z.reason
    assert not ass["BAKIS-M"].is_knockout


def test_time_dimension_ongoing_assumption_is_explicit(catalog, searcher):
    req = analyze_question(FRAGE)
    req.assume_open_end_ongoing = True
    ass = {a.abbreviation: a for a in assess_hits(catalog, searcher.search(["credit", "bank", "bakis"]), req)}
    z = ass["BAKIS-M"].get("Zeitliche Abdeckung")
    assert z.status == ERFUELLT
    assert "ANNAHME" in z.assumption


def test_knockout_only_for_time(catalog, searcher):
    req = analyze_question("Kredit Banken von 2025 bis 2026")
    ass = assess_hits(catalog, searcher.search(["credit", "bank", "anacredit"]), req)
    ko = [a for a in ass if a.is_knockout]
    assert ko
    for a in ko:
        assert all(r.startswith("Zeitliche Abdeckung") for r in a.knockout_reasons)
        assert a.get("Zeitliche Abdeckung").status == NICHT_ERFUELLT


def test_no_requirement_means_not_assessed_not_fulfilled(catalog, searcher):
    req = analyze_question("Kredit")
    ass = assess_hits(catalog, searcher.search(["credit", "bank"]), req, top_n=3)
    assert ass[0].get("Zeitliche Abdeckung").status == NICHT_BEWERTET


# --------------------------------------------------------------------------- Empfehlung
def test_recommend_smoke(catalog, searcher):
    rec = recommend(catalog, searcher, analyze_question(FRAGE))
    assert rec.assessments and rec.combinations
    assert any("Entscheidung" in c or "Forschende" in c for c in rec.caveats)
    assert any("Variablenverfügbarkeit" in u for u in rec.unknowns)
    assert not hasattr(rec, "best_combination")


def test_recommend_without_terms_reports_missing_information(catalog, searcher):
    rec = recommend(catalog, searcher, analyze_question(""))
    assert rec.assessments == [] and rec.combinations == []
    assert any("Suchbegriffe" in u for u in rec.unknowns)


def test_recommend_ongoing_assumption_is_listed_in_caveats(catalog, searcher):
    req = analyze_question(FRAGE)
    req.assume_open_end_ongoing = True
    assert any("Annahme aktiv" in c for c in recommend(catalog, searcher, req).caveats)


def test_indistinguishable_bista_variants_are_detected(catalog):
    paare = {tuple(sorted(p)) for p in find_indistinguishable(catalog)}
    assert ("BISTA-DOM", "BISTA-MOF") in paare


def test_filter_exclusion_is_reported(catalog, searcher):
    rec = recommend(catalog, searcher, analyze_question(FRAGE), Filters(periodicities={"Annual"}))
    assert any("durch Filter ausgeschlossen" in c for c in rec.caveats)
    assert all(catalog[a.abbreviation].periodicity == "Annual" for a in rec.assessments)


def test_field_known_property():
    assert not Field().known and not Field([]).known and Field(["x"]).known
