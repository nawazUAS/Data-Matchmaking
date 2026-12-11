"""Kombinationsprüfung: direkt/indirekt/keine, Zeit, Sprache („nicht kombinierbar“ ist verboten)."""

from __future__ import annotations

from matchmaking.catalog import TimeSpan
from matchmaking.combination import (
    assess_link,
    assess_pair,
    assess_set,
    assess_time,
    build_combinations,
)
from matchmaking.models import (
    EINGESCHRAENKT,
    ERFUELLT,
    LINK_DIREKT,
    LINK_INDIREKT,
    LINK_KEINE,
    NICHT_ERFUELLT,
    UNBEKANNT,
    Requirements,
)
from tests.conftest import raw_dataset


def _req(**kw) -> Requirements:
    return Requirements(question="test", **kw)


# --------------------------------------------------------------------------- Ebene 1
def test_direct_link_via_shared_identifier(catalog):
    link = assess_link(catalog["AUSTA"], catalog["VJKRE"], catalog)
    assert link.kind == LINK_DIREKT
    assert link.mapping_steps == 0
    assert set(link.shared_identifiers) == {"BAID", "SYSNR"}


def test_indirect_link_via_mapping_is_found_in_both_directions(catalog):
    # AnaCredit (RIAD) – AUSTA (BAID, SYSNR): nur über RIAD–BAID
    ab = assess_link(catalog["AnaCredit"], catalog["AUSTA"], catalog)
    ba = assess_link(catalog["AUSTA"], catalog["AnaCredit"], catalog)
    assert ab.kind == ba.kind == LINK_INDIREKT
    assert ab.mapping_steps == ba.mapping_steps == 1
    assert ab.paths == [["RIAD", "BAID"]]
    assert ba.paths == [["BAID", "RIAD"]]


def test_baid_reaches_riad_only_via_single_edge(catalog):
    link = assess_link(catalog["AUSTA"], catalog["CSDB"], catalog)  # BAID ↔ RIAD (CSDB hat RIAD)
    assert link.kind == LINK_INDIREKT
    assert any(p == ["BAID", "RIAD"] for p in link.paths)


def test_missing_identifiers_are_not_reported_as_not_combinable(catalog):
    link = assess_link(catalog["BAKIS-M"], catalog["JANIS-Ustan"], catalog)
    assert link.kind == LINK_KEINE
    assert link.mapping_steps is None
    text = " ".join(link.notes).lower()
    assert "keine identifikatoren" in text
    assert "nicht, dass keine kombination möglich" in text


def test_link_wording_never_says_not_combinable(catalog):
    assert "nicht kombinierbar" not in LINK_KEINE.lower()
    assert "dokumentierte" in LINK_KEINE.lower()
    for a in ("BAKIS-M", "PHF", "RWI-GEO-RED", "BOP-HH"):
        for b in ("BOP-F", "AUSTA", "PATSTAT"):
            link = assess_link(catalog[a], catalog[b], catalog)
            blob = (link.kind + " " + " ".join(link.notes)).lower()
            assert "nicht kombinierbar" not in blob
            assert "unmöglich" not in blob or "nicht" in blob  # nur in verneinter Form


def test_identifier_without_mapping_is_documented_as_not_documented(make_catalog):
    cat = make_catalog([
        raw_dataset("A", identifiers=["X1"], identifier_availabilities=["Original"]),
        raw_dataset("B", identifiers=["Y1"], identifier_availabilities=["Original"]),
    ], [["Q", "R"]])
    link = assess_link(cat["A"], cat["B"], cat)
    assert link.kind == LINK_KEINE
    blob = " ".join(link.notes)
    assert "nicht dokumentiert" in blob and "nicht: nicht vorhanden" in blob


def test_different_identifier_forms_get_a_note(make_catalog):
    cat = make_catalog([
        raw_dataset("A", identifiers=["X1"], identifier_availabilities=["Original"]),
        raw_dataset("B", identifiers=["X1"], identifier_availabilities=["Anonymized"]),
    ])
    link = assess_link(cat["A"], cat["B"], cat)
    assert link.kind == LINK_DIREKT
    assert any("keine gemeinsame Form" in n for n in link.notes)


def test_chain_length_is_reported(make_catalog):
    cat = make_catalog([
        raw_dataset("A", identifiers=["I1"]),
        raw_dataset("B", identifiers=["I3"]),
    ], [["I1", "I2"], ["I2", "I3"]])
    link = assess_link(cat["A"], cat["B"], cat)
    assert link.kind == LINK_INDIREKT and link.mapping_steps == 2
    assert any("2 aufeinanderfolgende" in n for n in link.notes)


# --------------------------------------------------------------------------- Zeit
def _span(start, end=None):
    return TimeSpan(start, end, "", "")


def test_missing_end_year_gives_unbekannt_without_assumption():
    t = assess_time([_span(2000), _span(2005, 2015)], _req())
    assert t.status == UNBEKANNT
    assert "nicht dokumentiert" in t.reason
    assert "ANNAHME" not in t.reason


def test_ongoing_assumption_only_with_flag():
    spans = [_span(2000), _span(2005, 2015)]
    ohne = assess_time(spans, _req())
    mit = assess_time(spans, _req(assume_open_end_ongoing=True))
    assert ohne.status == UNBEKANNT
    assert mit.status == ERFUELLT
    assert "ANNAHME" in mit.reason


def test_time_full_partial_none():
    from matchmaking.models import Field
    req = _req(period=Field((2010, 2020)))
    assert assess_time([_span(2000, 2024), _span(2005, 2022)], req).status == ERFUELLT
    assert assess_time([_span(2000, 2015), _span(2005, 2022)], req).status == EINGESCHRAENKT
    assert assess_time([_span(2000, 2005), _span(2008, 2012)], req).status == NICHT_ERFUELLT
    assert assess_time([_span(2000, 2024), _span(2021, 2022)], req).status == NICHT_ERFUELLT


def test_disjoint_spans_are_not_fulfilled_even_without_period():
    assert assess_time([_span(2000, 2005), _span(2010, 2012)], _req()).status == NICHT_ERFUELLT


# --------------------------------------------------------------------------- Mengen
def test_pair_has_empirical_level_not_checked(catalog):
    p = assess_pair(catalog["AUSTA"], catalog["VJKRE"], catalog, _req())
    assert p.empirical.startswith("Nicht geprüft")
    assert "Match Rate" in p.empirical


def test_set_with_missing_link_has_careful_wording(catalog):
    s = assess_set(["AUSTA", "VJKRE", "BAKIS-M"], catalog, _req())
    assert s.link_group == LINK_KEINE
    assert ("BAKIS-M" in a or "BAKIS-M" in b for a, b in s.missing_pairs)
    assert "keine Aussage, dass eine Kombination grundsätzlich unmöglich" in s.connectivity
    assert any("BAKIS-M" in u and "keine Identifikatoren" in u for u in s.unknowns)


def test_set_direct_group(catalog):
    s = assess_set(["AUSTA", "VJKRE"], catalog, _req())
    assert s.link_group == LINK_DIREKT and s.max_mapping_steps == 0
    assert s.join_plan == [("AUSTA", "VJKRE", 0)]


def test_set_indirect_group_and_three_members(catalog):
    s = assess_set(["AnaCredit", "AUSTA", "VJKRE"], catalog, _req())
    assert s.link_group == LINK_INDIREKT and s.max_mapping_steps == 1
    assert len(s.join_plan) == 2


def test_set_unknowns_mention_unmapped_identifiers(make_catalog):
    cat = make_catalog([raw_dataset("A", identifiers=["ZZ"]), raw_dataset("B", identifiers=["ZZ"])])
    s = assess_set(["A", "B"], cat, _req())
    assert any("ohne Eintrag in mapping.json" in u for u in s.unknowns)


def test_build_combinations_is_deterministic_and_excludes_knockouts(catalog, searcher):
    from matchmaking.assessment import assess_hits
    from matchmaking.models import Field
    from matchmaking.question_analysis import analyze_question, build_query_terms

    req = analyze_question("Kredit Bank Unternehmen Bilanz")
    req.period = Field((2010, 2020))
    res = searcher.search(build_query_terms(req))
    ass = assess_hits(catalog, res, req, top_n=12)
    erste = build_combinations(catalog, ass, req)
    zweite = build_combinations(catalog, ass, req)
    assert [c.members for c in erste] == [c.members for c in zweite]
    ko = {a.abbreviation for a in ass if a.is_knockout}
    assert all(not (set(c.members) & ko) for c in erste)
    sizes = {len(c.members) for c in erste}
    assert sizes <= {2, 3}
