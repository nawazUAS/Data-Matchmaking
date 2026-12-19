"""Tests für Iteration 4: Methodische Weiterentwicklung der Empfehlungslogik.

Prüft:
- P0.1: Echte fachliche Komplementarität bei unverbundenen Kombinationen
- P0.2: Multidimensionale Dominanz- und Redundanzprüfung (Zeit-/Frequenz-Vorteile erhalten)
- P0.3: Saubere Trennung von Suitability (inhaltliche Eignung) und Compatibility (technische Kompatibilität)
- P1.1: Differenzierung zeitlicher Eignung vs. Verknüpfungskompatibilität (getrennte Zeitabschnitte)
- P1.2 & P1.3: Sauberes Ranking und Evidenzmodell
- Grenz- und Negativszenarien 1 bis 10
"""

from __future__ import annotations

import json
from pathlib import Path
import tempfile
import pytest

from backend.config import Settings
from backend.container import build_services
from backend.models.options import RecommendOptions, SearchFilters
from backend.models.requirements import InformationNeed, RequirementProfile, Role, TimePeriod
from backend.models.results import Status, EmpiricalEvidence
from tests.conftest import raw_dataset


def _build_test_services(datasets: list[dict], edges: list[list[str]] | None = None):
    d_path = Path(tempfile.mkdtemp()) / "datasets.json"
    m_path = Path(tempfile.mkdtemp()) / "mapping.json"
    d_path.write_text(json.dumps(datasets), encoding="utf-8")
    m_path.write_text(json.dumps(edges or []), encoding="utf-8")
    return build_services(Settings(openai_api_key=None, datasets_path=d_path, mapping_path=m_path), use_openai=False)


def test_scenario_1_single_dataset_covers_all_needs_combo_adds_no_benefit():
    """Szenario 1: Ein einzelner Datensatz deckt alle Informationsbedarfe ab; eine größere Kombination bringt keinen zusätzlichen Nutzen."""
    raw_data = [
        raw_dataset("SINGLE_HERO", name="All-in-one Credit and Balance Sheet Data", category="Enterprises", identifiers=["ID_1"]),
        raw_dataset("EXTRA_RED", name="Superfluous Balance Data", category="Enterprises", identifiers=["ID_1"]),
    ]
    sv = _build_test_services(raw_data)

    profile = RequirementProfile(
        research_question="credit lending and balance sheets",
        search_terms=["credit", "lending", "balance", "sheets"],
        required_information=[
            InformationNeed(text="credit lending", search_terms=["credit", "lending"]),
            InformationNeed(text="balance sheets", search_terms=["balance", "sheets"]),
        ],
    )
    r = sv.recommender.recommend(profile, SearchFilters(), RecommendOptions(top_datasets=5))
    assert r.primary_recommendation is not None
    assert r.primary_recommendation.recommendation_type == "single"
    assert r.primary_recommendation.members[0].abbreviation == "SINGLE_HERO"
    combo_member_sets = [{m.abbreviation for m in c.members} for c in r.combinations]
    assert {"SINGLE_HERO", "EXTRA_RED"} not in combo_member_sets


def test_scenario_2_single_and_combo_same_coverage_different_time_period():
    """Szenario 2: Ein einzelner Datensatz und eine Kombination decken dieselben Bedarfe ab, unterscheiden sich aber hinsichtlich des Zeitraums."""
    edges = [["ID_B", "ID_C"]]
    raw_data = [
        # Datensatz A: nur 2010-2020
        raw_dataset("A_SHORT", name="Short Time FDI and Performance", category="Enterprises", identifiers=["ID_A"],
                    start_year=2010, end_year=2020),
        # B und C zusammen: 2000-2020
        raw_dataset("B_LONG_FDI", name="Long Time FDI Statistics", category="Enterprises", identifiers=["ID_B"],
                    start_year=2000, end_year=2020),
        raw_dataset("C_LONG_PERF", name="Long Time Firm Performance", category="Enterprises", identifiers=["ID_C"],
                    start_year=2000, end_year=2020),
    ]
    sv = _build_test_services(raw_data, edges)

    profile = RequirementProfile(
        research_question="fdi and firm performance long term",
        search_terms=["fdi", "performance"],
        time_period=TimePeriod(start=2000, end=2020, known=True),
        required_information=[
            InformationNeed(text="fdi", search_terms=["fdi"]),
            InformationNeed(text="performance", search_terms=["performance"]),
        ],
    )
    r = sv.recommender.recommend(profile, SearchFilters(apply_time_filter=False), RecommendOptions(top_datasets=5))
    assert r.primary_recommendation is not None
    # B + C deckt 2000-2020 vollständig ab (TimeStatus OK), A_SHORT nur 2010-2020 (TimeStatus LIMITED)
    # B + C muss wegen besserer zeitlicher Eignung bevorzugt werden
    assert {m.abbreviation for m in r.primary_recommendation.members} == {"B_LONG_FDI", "C_LONG_PERF"}
    # A_SHORT bleibt als Alternative erhalten
    all_combos = [r.primary_recommendation] + r.alternatives
    assert any(c.recommendation_type == "single" and c.members[0].abbreviation == "A_SHORT" for c in all_combos)


def test_scenario_3_different_needs_unlinked_recommended():
    """Szenario 3: Zwei Datensätze decken unterschiedliche Informationsbedarfe ab und sind nicht verknüpfbar."""
    raw_data = [
        raw_dataset("SURVEY_HH", name="Household Expectation Survey", category="Households", identifiers=[]),
        raw_dataset("SURVEY_FIRM", name="Corporate Firm Expectation Survey", category="Enterprises", identifiers=[]),
    ]
    sv = _build_test_services(raw_data)

    profile = RequirementProfile(
        research_question="expectations of households and firms",
        search_terms=["expectations", "household", "firm"],
        required_information=[
            InformationNeed(text="household expectations", role=Role.EXPLANATORY, search_terms=["household", "expectations"]),
            InformationNeed(text="firm expectations", role=Role.DEPENDENT, search_terms=["firm", "expectations"]),
        ],
    )
    r = sv.recommender.recommend(profile, SearchFilters(), RecommendOptions(top_datasets=5))
    assert r.primary_recommendation is not None
    assert r.primary_recommendation.kind == "none"
    assert {m.abbreviation for m in r.primary_recommendation.members} == {"SURVEY_HH", "SURVEY_FIRM"}
    assert r.primary_recommendation.compatibility.link_kind == "none"
    assert r.primary_recommendation.compatibility.empirical_evidence == EmpiricalEvidence.NOT_TESTED


def test_scenario_4_no_genuine_complementarity_rejected():
    """Szenario 4: Ein Datensatz deckt bereits sämtliche Bedarfe ab; ein zweiter liefert keinen eigenständigen fachlichen Beitrag -> keine unverbundene Kombination."""
    raw_data = [
        raw_dataset("FULL_DATA", name="Full Household and Wealth Panel", category="Households", identifiers=[]),
        raw_dataset("PART_DATA", name="Small Household Wealth Fraction", category="Households", identifiers=[]),
    ]
    sv = _build_test_services(raw_data)

    profile = RequirementProfile(
        research_question="household wealth distribution",
        search_terms=["household", "wealth"],
        required_information=[
            InformationNeed(text="household wealth", search_terms=["household", "wealth"]),
        ],
    )
    r = sv.recommender.recommend(profile, SearchFilters(), RecommendOptions(top_datasets=5))
    assert r.primary_recommendation is not None
    assert r.primary_recommendation.recommendation_type == "single"
    assert r.primary_recommendation.members[0].abbreviation == "FULL_DATA"
    assert not any({m.abbreviation for m in c.members} == {"FULL_DATA", "PART_DATA"} for c in r.combinations)


def test_scenario_5_mapping_documented_empirical_join_unknown():
    """Szenario 5: Ein Mapping ist dokumentiert, aber der empirische Join-Erfolg ist unbekannt."""
    edges = [["ID_A", "ID_B"]]
    raw_data = [
        raw_dataset("DATA_A", name="Export Sales Data", category="Enterprises", identifiers=["ID_A"]),
        raw_dataset("DATA_B", name="Foreign Subsidiary Profit", category="Enterprises", identifiers=["ID_B"]),
    ]
    sv = _build_test_services(raw_data, edges)

    profile = RequirementProfile(
        research_question="export sales and foreign profits",
        search_terms=["export", "sales", "foreign", "profit"],
        required_information=[
            InformationNeed(text="export sales", search_terms=["export", "sales"]),
            InformationNeed(text="foreign profits", search_terms=["foreign", "profit"]),
        ],
    )
    r = sv.recommender.recommend(profile, SearchFilters(), RecommendOptions(top_datasets=5))
    assert r.primary_recommendation is not None
    assert r.primary_recommendation.kind == "indirect"
    assert r.primary_recommendation.compatibility.empirical_evidence == EmpiricalEvidence.NOT_TESTED
    assert "Nicht geprüft: Match Rate" in r.primary_recommendation.compatibility.empirical_detail


def test_scenario_6_no_mapping_documented_empirical_evidence_explicit():
    """Szenario 6: Es ist kein Mapping dokumentiert, aber die tatsächliche Verknüpfbarkeit wurde nicht untersucht."""
    raw_data = [
        raw_dataset("DS_X", name="Regional Real Estate Prices", category="Other", identifiers=[]),
        raw_dataset("DS_Y", name="Bank Mortgage Lending", category="Banks", identifiers=[]),
    ]
    sv = _build_test_services(raw_data)

    profile = RequirementProfile(
        research_question="real estate prices and mortgage lending",
        search_terms=["real", "estate", "mortgage", "lending"],
        required_information=[
            InformationNeed(text="real estate prices", role=Role.EXPLANATORY, search_terms=["real", "estate", "prices"]),
            InformationNeed(text="mortgage lending", role=Role.DEPENDENT, search_terms=["mortgage", "lending"]),
        ],
    )
    r = sv.recommender.recommend(profile, SearchFilters(), RecommendOptions(top_datasets=5))
    assert r.primary_recommendation is not None
    assert r.primary_recommendation.kind == "none"
    assert r.primary_recommendation.compatibility.empirical_evidence == EmpiricalEvidence.NOT_TESTED


def test_scenario_7_disjoint_time_periods_unlinked_comparative_use():
    """Szenario 7: Zwei Datensätze haben unterschiedliche Zeiträume und sollen getrennt für eine Vergleichsanalyse verwendet werden."""
    raw_data = [
        raw_dataset("HIST_PANEL", name="Historical Pre-Crisis Panel 2000 to 2008", category="Banks", identifiers=[],
                    start_year=2000, end_year=2008),
        raw_dataset("MODERN_PANEL", name="Modern Post-Crisis Panel 2012 to 2020", category="Enterprises", identifiers=[],
                    start_year=2012, end_year=2020),
    ]
    sv = _build_test_services(raw_data)

    profile = RequirementProfile(
        research_question="pre-crisis vs post-crisis banking and enterprise stability",
        search_terms=["crisis", "stability"],
        time_period=TimePeriod(start=2000, end=2020, known=True),
        required_information=[
            InformationNeed(text="pre-crisis banking", role=Role.EXPLANATORY, search_terms=["historical", "pre-crisis", "banking"]),
            InformationNeed(text="post-crisis enterprise", role=Role.DEPENDENT, search_terms=["modern", "post-crisis", "enterprise"]),
        ],
    )
    r = sv.recommender.recommend(profile, SearchFilters(), RecommendOptions(top_datasets=5))
    # Bei unverbundener Nutzung dürfen die disjunkten Zeiträume NICHT als harter CONFLICT verworfen werden!
    assert r.primary_recommendation is not None
    assert {m.abbreviation for m in r.primary_recommendation.members} == {"HIST_PANEL", "MODERN_PANEL"}
    assert r.primary_recommendation.suitability.time_status in (Status.OK, Status.LIMITED)


def test_scenario_8_direct_link_observation_overlap_not_tested():
    """Szenario 8: Zwei Datensätze sind direkt verknüpfbar, aber die tatsächliche Beobachtungsüberschneidung ist unbekannt."""
    raw_data = [
        raw_dataset("DS_A", name="Corporate Balance Sheet Statistics", category="Enterprises", identifiers=["BAID"], periodicity="Annual"),
        raw_dataset("DS_B", name="Corporate Patent Citations Registry", category="Enterprises", identifiers=["BAID"], periodicity="Monthly"),
    ]
    sv = _build_test_services(raw_data)

    profile = RequirementProfile(
        research_question="corporate balance sheets and patent citations",
        search_terms=["balance", "patent"],
        required_information=[
            InformationNeed(text="balance sheets", search_terms=["balance", "sheets"]),
            InformationNeed(text="patent citations", search_terms=["patent", "citations"]),
        ],
    )
    r = sv.recommender.recommend(profile, SearchFilters(), RecommendOptions(top_datasets=5))
    assert r.primary_recommendation is not None
    assert r.primary_recommendation.recommendation_type == "combination"
    assert {m.abbreviation for m in r.primary_recommendation.members} == {"DS_A", "DS_B"}
    assert r.primary_recommendation.kind == "direct"
    assert r.primary_recommendation.compatibility.mapping_steps == 0
    assert r.primary_recommendation.compatibility.empirical_evidence == EmpiricalEvidence.NOT_TESTED


def test_scenario_9_same_coverage_different_periodicities_retained_as_alternative():
    """Szenario 9: Zwei Kandidaten haben dieselbe Informationsabdeckung, aber unterschiedliche Frequenzen -> beide als Alternativen erhalten."""
    raw_data = [
        raw_dataset("ANNUAL_DATA", name="Annual Corporate Tax", category="Enterprises", identifiers=["ID_1"],
                    periodicity="Annual"),
        raw_dataset("MONTHLY_DATA", name="Monthly Corporate Tax", category="Enterprises", identifiers=["ID_2"],
                    periodicity="Monthly"),
    ]
    sv = _build_test_services(raw_data)

    profile = RequirementProfile(
        research_question="corporate tax analysis",
        search_terms=["corporate", "tax"],
        required_information=[
            InformationNeed(text="corporate tax", search_terms=["corporate", "tax"]),
        ],
    )
    r = sv.recommender.recommend(profile, SearchFilters(), RecommendOptions(top_datasets=5))
    assert r.primary_recommendation is not None
    all_recos = [r.primary_recommendation] + r.alternatives
    abbrs = {c.members[0].abbreviation for c in all_recos if c.recommendation_type == "single"}
    assert "ANNUAL_DATA" in abbrs and "MONTHLY_DATA" in abbrs


def test_scenario_10_missing_metadata_no_false_conflict_or_dominance():
    """Szenario 10: Fehlende Metadaten (z. B. fehlendes end_year) dürfen keine falschen Konflikte oder Dominanzaussagen erzeugen."""
    raw_data = [
        raw_dataset("UNDOC_END", name="Financial Market Trading", category="Other", identifiers=["ID_1"],
                    start_year=2015, end_year=None),
        raw_dataset("DOC_END", name="Financial Market Liquidity", category="Other", identifiers=["ID_1"],
                    start_year=2015, end_year=2022),
    ]
    sv = _build_test_services(raw_data)

    profile = RequirementProfile(
        research_question="financial market trading and liquidity",
        search_terms=["trading", "liquidity"],
        time_period=TimePeriod(start=2015, end=2020, known=True),
        required_information=[
            InformationNeed(text="trading", search_terms=["trading"]),
            InformationNeed(text="liquidity", search_terms=["liquidity"]),
        ],
    )
    r = sv.recommender.recommend(profile, SearchFilters(), RecommendOptions(top_datasets=5))
    assert r.primary_recommendation is not None
    assert r.primary_recommendation.suitability.time_status in (Status.OK, Status.UNKNOWN)


def test_scenario_11_unlinked_pair_with_subset_coverage_admitted_and_retained_if_time_advantage():
    """Szenario 11: Unverbundenes Paar mit Teilmengen-Abdeckung (B deckt nur Teilmenge von A ab, kein exklusiver Bedarf).

    Wird in der Komplementaritätsprüfung zugelassen. Da B einen längeren Zeitraum bietet,
    wird die Kombination {A, B} nicht durch A dominiert, sondern bleibt als Alternative erhalten.
    """
    raw_data = [
        raw_dataset("DS_A_SHORT", name="Credit and Balance Data Short Term", category="Enterprises", identifiers=[],
                    start_year=2010, end_year=2020),
        raw_dataset("DS_B_LONG", name="Long Term Credit Lending Data", category="Banks", identifiers=[],
                    start_year=2000, end_year=2020),
    ]
    sv = _build_test_services(raw_data)

    profile = RequirementProfile(
        research_question="credit lending and balance sheets over time",
        search_terms=["credit", "lending", "balance"],
        time_period=TimePeriod(start=2000, end=2020, known=True),
        required_information=[
            InformationNeed(text="credit lending", search_terms=["credit", "lending"]),
            InformationNeed(text="balance sheets", search_terms=["balance", "sheets"]),
        ],
    )
    r = sv.recommender.recommend(profile, SearchFilters(apply_time_filter=False), RecommendOptions(top_datasets=5))
    assert r.primary_recommendation is not None
    all_combos = [r.primary_recommendation] + r.alternatives
    combo_sets = [{m.abbreviation for m in c.members} for c in all_combos]
    # Die unverbundene Kombination {DS_A_SHORT, DS_B_LONG} wird zugelassen und bleibt als Alternative erhalten
    assert {"DS_A_SHORT", "DS_B_LONG"} in combo_sets


def test_scenario_12_unlinked_pair_subset_coverage_same_metadata_dominated_by_single():
    """Szenario 12: Unverbundenes Paar mit Teilmengen-Abdeckung bei identischen Metadaten.

    Die Kombination wird bei der Kandidatenbildung nicht wegen fehlender Exklusivität verworfen,
    sondern erst im Dominanzfilter sauber zugunsten des sparsameren Einzeldatensatzes (Parzimonie) unterdrückt.
    """
    raw_data = [
        raw_dataset("ALL_IN_ONE", name="All in One Firm Investment and Performance Data", category="Enterprises", identifiers=[],
                    start_year=2000, end_year=2020),
        raw_dataset("SUBSET_DATA", name="Only Performance Data", category="Enterprises", identifiers=[],
                    start_year=2000, end_year=2020),
    ]
    sv = _build_test_services(raw_data)

    profile = RequirementProfile(
        research_question="firm investments and performance",
        search_terms=["investments", "performance"],
        time_period=TimePeriod(start=2000, end=2020, known=True),
        required_information=[
            InformationNeed(text="investments", search_terms=["investments"]),
            InformationNeed(text="performance", search_terms=["performance"]),
        ],
    )
    r = sv.recommender.recommend(profile, SearchFilters(), RecommendOptions(top_datasets=5))
    assert r.primary_recommendation is not None
    assert r.primary_recommendation.recommendation_type == "single"
    assert r.primary_recommendation.members[0].abbreviation == "ALL_IN_ONE"
    # Dominanzfilter unterdrückt das redundante Paar {ALL_IN_ONE, SUBSET_DATA} sauber
    all_combos = [r.primary_recommendation] + r.alternatives
    combo_sets = [{m.abbreviation for m in c.members} for c in all_combos]
    assert {"ALL_IN_ONE", "SUBSET_DATA"} not in combo_sets
