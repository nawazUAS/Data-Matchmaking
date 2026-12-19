"""Tests für Iteration 3: Intelligente Auswahl zwischen Einzel- und Datensatzkombinationen.

Prüft:
- Einzeldatensätze als gleichberechtigte Empfehlungskandidaten
- Bevorzugung von Einzeldatensätzen bei vollständiger Bedarfsabdeckung (Anti-Kombinations-Bias)
- Bevorzugung von Kombinationen bei echter inhaltlicher Komplementarität
- Unterstützung von Kombinationen ohne Identifier-Verknüpfung (kind='none') bei komplementären Bedarfen
- Ground-Truth-Fälle: GT_001, GT_002, GT_003, GT_011, GT_012, GT_017, GT_019, GT_022
"""

from __future__ import annotations

import json
from pathlib import Path
import tempfile
import pytest

from backend.config import Settings
from backend.container import build_services
from backend.models.options import RecommendOptions, SearchFilters
from backend.models.requirements import InformationNeed, RequirementProfile, Role
from tests.conftest import ROOT, raw_dataset


@pytest.fixture(scope="module")
def services():
    return build_services(Settings(openai_api_key=None, cache_dir=ROOT / ".cache" / "test-none"), use_openai=False)


def _build_test_services(datasets: list[dict], edges: list[list[str]] | None = None):
    d_path = Path(tempfile.mkdtemp()) / "datasets.json"
    m_path = Path(tempfile.mkdtemp()) / "mapping.json"
    d_path.write_text(json.dumps(datasets), encoding="utf-8")
    m_path.write_text(json.dumps(edges or []), encoding="utf-8")
    return build_services(Settings(openai_api_key=None, datasets_path=d_path, mapping_path=m_path), use_openai=False)


def test_single_need_single_matching_dataset_recommends_single():
    """Fall 1: Nur ein Informationsbedarf, ein passender Datensatz -> Einzelner Datensatz wird empfohlen."""
    raw_data = [
        raw_dataset("AUSTA", name="External Position Report of Banks cross-border claims", category="Banks", identifiers=["SYSNR"]),
        raw_dataset("OTHER", name="Unrelated Data", category="Other", identifiers=["SYSNR"]),
    ]
    sv = _build_test_services(raw_data)

    profile = RequirementProfile(
        research_question="cross-border bank claims and external positions",
        search_terms=["claims", "external", "position"],
        required_information=[
            InformationNeed(text="cross-border claims", search_terms=["claims", "external", "position"]),
        ],
    )
    r = sv.recommender.recommend(profile, SearchFilters(), RecommendOptions(top_datasets=5))
    assert r.primary_recommendation is not None
    assert r.primary_recommendation.recommendation_type == "single"
    assert len(r.primary_recommendation.members) == 1
    assert r.primary_recommendation.members[0].abbreviation == "AUSTA"
    assert "AUSTA" in r.primary_recommendation.title


def test_single_dataset_covering_all_needs_preferred_over_unnecessary_combination():
    """Fall A: Ein Datensatz deckt alle wesentlichen Informationsbedarfe ab -> Einzelner Datensatz wird bevorzugt."""
    edges = [["ID_A", "ID_B"]]
    raw_data = [
        raw_dataset("SUPER", name="Comprehensive Dataset for Trade Credit and Corporate Balance Sheets", category="Enterprises", identifiers=["ID_A"]),
        raw_dataset("EXTRA", name="Extra Balance Records only", category="Enterprises", identifiers=["ID_B"], periodicity="Quarterly"),
    ]
    sv = _build_test_services(raw_data, edges)

    profile = RequirementProfile(
        research_question="trade credit and balance sheets",
        search_terms=["credit", "trade", "balance", "sheets"],
        required_information=[
            InformationNeed(text="trade credit", search_terms=["credit", "trade"]),
            InformationNeed(text="balance sheets", search_terms=["balance", "sheets"]),
        ],
    )
    r = sv.recommender.recommend(profile, SearchFilters(), RecommendOptions(top_datasets=5))
    assert r.primary_recommendation is not None
    # SUPER deckt beide Bedarfe alleine ab -> MUSS Einzeldatensatz sein, keine künstliche Kombination mit EXTRA
    assert r.primary_recommendation.recommendation_type == "single"
    assert len(r.primary_recommendation.members) == 1
    assert r.primary_recommendation.members[0].abbreviation == "SUPER"


def test_partial_single_vs_complementary_pair_prefers_combination():
    """Fall B: Einzelner Datensatz deckt nur einen Teil ab, zwei andere ergänzen sich -> Kombination wird bevorzugt."""
    edges = [["ID_A", "ID_B"]]
    raw_data = [
        raw_dataset("A", name="Foreign Direct Investment Statistics", category="Enterprises", identifiers=["ID_A"]),
        raw_dataset("B", name="Firm Performance Financial Statements", category="Enterprises", identifiers=["ID_B"], periodicity="Quarterly"),
        raw_dataset("C", name="Alternative FDI Investment Data", category="Enterprises", identifiers=["ID_A"], periodicity="Monthly"),
    ]
    sv = _build_test_services(raw_data, edges)

    profile = RequirementProfile(
        research_question="impact of foreign direct investment on firm performance",
        search_terms=["investment", "performance", "fdi"],
        required_information=[
            InformationNeed(text="foreign direct investment", search_terms=["investment", "direct", "fdi"]),
            InformationNeed(text="firm performance", search_terms=["performance", "financial", "statements"]),
        ],
    )
    r = sv.recommender.recommend(profile, SearchFilters(), RecommendOptions(top_datasets=5))
    assert r.primary_recommendation is not None
    assert r.primary_recommendation.recommendation_type == "combination"
    assert {m.abbreviation for m in r.primary_recommendation.members} == {"A", "B"}
    assert r.primary_recommendation.kind == "indirect"


def test_no_artificial_combination_when_combo_adds_no_coverage():
    """Fall C: Kombination bietet keine zusätzliche Abdeckung -> Keine künstliche Kombination."""
    raw_data = [
        raw_dataset("A", name="Bank Credit Lending Statistics", category="Banks", identifiers=["ID_1"]),
        raw_dataset("B", name="Bank Credit Volume", category="Banks", identifiers=["ID_1"], periodicity="Monthly"),
    ]
    sv = _build_test_services(raw_data)

    profile = RequirementProfile(
        research_question="bank credit lending",
        search_terms=["credit", "lending", "bank"],
        required_information=[
            InformationNeed(text="bank credit", search_terms=["credit", "bank", "lending"]),
        ],
    )
    r = sv.recommender.recommend(profile, SearchFilters(), RecommendOptions(top_datasets=5))
    assert r.primary_recommendation is not None
    assert r.primary_recommendation.recommendation_type == "single"
    assert len(r.primary_recommendation.members) == 1
    assert r.primary_recommendation.members[0].abbreviation == "A"


def test_partial_coverage_best_available_with_open_needs():
    """Fall D: Kein Kandidat deckt alle Bedarfe ab -> Beste verfügbare Empfehlung mit offenen Bedarfen."""
    edges = [["ID_A", "ID_B"]]
    raw_data = [
        raw_dataset("A", name="Bank Lending Statistics", category="Banks", identifiers=["ID_A"]),
        raw_dataset("B", name="Firm Balance Sheets", category="Enterprises", identifiers=["ID_B"]),
    ]
    sv = _build_test_services(raw_data, edges)

    profile = RequirementProfile(
        research_question="bank lending, firm balance and environmental emissions",
        search_terms=["lending", "balance", "emissions"],
        required_information=[
            InformationNeed(text="bank lending", search_terms=["lending", "bank"]),
            InformationNeed(text="firm balance", search_terms=["balance", "firm"]),
            InformationNeed(text="environmental emissions", search_terms=["emissions", "pollution"]),
        ],
    )
    r = sv.recommender.recommend(profile, SearchFilters(), RecommendOptions(top_datasets=5))
    assert r.primary_recommendation is not None
    assert {m.abbreviation for m in r.primary_recommendation.members} == {"A", "B"}
    assert "environmental emissions" in r.primary_recommendation.uncovered_needs
    assert "Teilweise Abdeckung" in r.primary_recommendation.coverage_status


def test_complementary_datasets_without_identifier_link_recommended_as_unconnected_combo():
    """Fall E: Inhaltlich komplementäre Datensätze ohne Identifier-Verbindung -> Kombination bleibt möglich, Verknüpfung als nicht nachgewiesen ausgewiesen."""
    raw_data = [
        raw_dataset("PANEL_HH", name="Household Population Survey", category="Households", identifiers=[]),
        raw_dataset("PANEL_FIRM", name="Corporate Firm Survey", category="Enterprises", identifiers=[]),
    ]
    sv = _build_test_services(raw_data)

    profile = RequirementProfile(
        research_question="inflation expectations of households and firms",
        search_terms=["household", "firm", "survey"],
        required_information=[
            InformationNeed(text="household population", search_terms=["household", "population"]),
            InformationNeed(text="corporate firms", search_terms=["corporate", "firm"]),
        ],
    )
    r = sv.recommender.recommend(profile, SearchFilters(), RecommendOptions(top_datasets=5))
    assert r.primary_recommendation is not None
    assert r.primary_recommendation.recommendation_type == "combination"
    assert {m.abbreviation for m in r.primary_recommendation.members} == {"PANEL_HH", "PANEL_FIRM"}
    assert r.primary_recommendation.kind == "none"
    assert any("Keine dokumentierte Verknüpfungsmöglichkeit" in lim for lim in r.primary_recommendation.limitations)


def test_direct_identifier_connection_recognized():
    """Direkte Identifier-Verbindung: Gemeinsamer Identifikator wird erkannt."""
    raw_data = [
        raw_dataset("A", name="Lending alpha", category="Banks", identifiers=["SHARED_ID"]),
        raw_dataset("B", name="Solvency beta", category="Enterprises", identifiers=["SHARED_ID"]),
    ]
    sv = _build_test_services(raw_data)

    profile = RequirementProfile(
        research_question="lending and solvency",
        search_terms=["lending", "solvency"],
        required_information=[
            InformationNeed(text="lending", search_terms=["lending"]),
            InformationNeed(text="solvency", search_terms=["solvency"]),
        ],
    )
    r = sv.recommender.recommend(profile, SearchFilters(), RecommendOptions(top_datasets=5))
    assert r.primary_recommendation is not None
    assert r.primary_recommendation.recommendation_type == "combination"
    assert r.primary_recommendation.kind == "direct"
    assert r.primary_recommendation.max_mapping_steps == 0


def test_indirect_identifier_connection_recognized():
    """Indirekte Identifier-Verbindung: Mapping-Verbindung wird erkannt."""
    edges = [["ID_ALPHA", "ID_BETA"]]
    raw_data = [
        raw_dataset("A", name="Foreign Investment alpha", category="Enterprises", identifiers=["ID_ALPHA"]),
        raw_dataset("B", name="Corporate Profitability beta", category="Enterprises", identifiers=["ID_BETA"], periodicity="Quarterly"),
    ]
    sv = _build_test_services(raw_data, edges)

    profile = RequirementProfile(
        research_question="foreign investment and corporate profitability",
        search_terms=["investment", "profitability"],
        required_information=[
            InformationNeed(text="foreign investment", search_terms=["investment"]),
            InformationNeed(text="corporate profitability", search_terms=["profitability"]),
        ],
    )
    r = sv.recommender.recommend(profile, SearchFilters(), RecommendOptions(top_datasets=5))
    assert r.primary_recommendation is not None
    assert r.primary_recommendation.recommendation_type == "combination"
    assert r.primary_recommendation.kind == "indirect"
    assert r.primary_recommendation.max_mapping_steps == 1


def test_gt001_midi_and_janis_ustan_indirect_mapping(services):
    """GT_001: MiDi + JANIS-Ustan – indirekte Mapping-Verbindung."""
    profile = RequirementProfile(
        research_question="Welche Auswirkungen hat die Internationalisierung durch ausländische Direktinvestitionen (FDI) auf die wirtschaftliche Performance deutscher Unternehmen?",
        search_terms=["internationalization", "fdi", "direct investment", "firm performance", "financial statements"],
        time_period={"start": 1999, "end": 2018, "known": True},
        required_information=[
            InformationNeed(text="Direct Investment (FDI)", role=Role.EXPLANATORY, search_terms=["fdi", "direct investment", "midi"]),
            InformationNeed(text="Firm Performance / Financial Statements", role=Role.DEPENDENT, search_terms=["balance sheet", "financial statements", "profitability", "janis", "janika"]),
        ],
    )
    r = services.recommender.recommend(profile, SearchFilters(), RecommendOptions(top_datasets=8))
    assert r.primary_recommendation is not None
    assert r.primary_recommendation.recommendation_type == "combination"
    primary_abbrs = {m.abbreviation for m in r.primary_recommendation.members}
    assert primary_abbrs == {"MiDi", "JANIS-Ustan"}
    assert r.primary_recommendation.kind == "indirect"


def test_gt002_austa_and_bista_dom_direct_connection(services):
    """GT_002: AUSTA + BISTA-DOM – direkte Verbindung über BAID."""
    profile = RequirementProfile(
        research_question="Wie wirkt sich die Übertragung von Wechselkursrisiken durch Devisentermingeschäfte auf die Kreditvergabe der Banken und die Investitionstätigkeit deutscher Unternehmen aus?",
        search_terms=["foreign exchange", "external position", "bank balance", "credit lending", "austa", "bista"],
        time_period={"start": 2015, "end": 2017, "known": True},
        required_information=[
            InformationNeed(text="Foreign Exchange Risk / External Position", search_terms=["external position", "foreign exchange", "austa"]),
            InformationNeed(text="Bank Balance Sheet / Capital", search_terms=["balance sheet", "capital", "bista"]),
        ],
    )
    r = services.recommender.recommend(profile, SearchFilters(), RecommendOptions(top_datasets=8))
    assert r.primary_recommendation is not None
    assert r.primary_recommendation.recommendation_type == "combination"
    primary_abbrs = {m.abbreviation for m in r.primary_recommendation.members}
    assert "AUSTA" in primary_abbrs
    assert primary_abbrs & {"BISTA-DOM", "BISTA-MOF"}
    assert r.primary_recommendation.kind == "direct"


def test_gt003_austa_single_dataset_no_combination(services):
    """GT_003: AUSTA – einzelner Datensatz, keine Kombination erforderlich."""
    profile = RequirementProfile(
        research_question="Wie beeinflussen Finanzsanktionen die Auslandspositionen und das grenzüberschreitende Kreditangebot deutscher Banken?",
        search_terms=["financial sanctions", "external position", "cross-border claims", "austa"],
        time_period={"start": 2002, "end": 2015, "known": True},
        required_information=[
            InformationNeed(text="External Positions / Cross-border Bank Lending", search_terms=["external position", "cross-border", "claims", "austa"]),
        ],
    )
    r = services.recommender.recommend(profile, SearchFilters(), RecommendOptions(top_datasets=8))
    assert r.primary_recommendation is not None
    assert r.primary_recommendation.recommendation_type == "single"
    assert len(r.primary_recommendation.members) == 1
    assert r.primary_recommendation.members[0].abbreviation == "AUSTA"


def test_gt011_gt012_bop_hh_and_bop_f_no_identifier_link(services):
    """GT_011 / GT_012: BOP-HH + BOP-F – keine dokumentierte Identifier-Verbindung."""
    profile = RequirementProfile(
        research_question="Wie hängen eigene Inflationserwartungen und die Erwartungen über die Inflationserwartungen anderer bei deutschen Haushalten und Unternehmen zusammen?",
        search_terms=["bop-hh", "bop-f", "inflation", "expectations"],
        required_information=[
            InformationNeed(text="Household Panel (BOP-HH)", search_terms=["bop-hh", "household"]),
            InformationNeed(text="Firm Panel (BOP-F)", search_terms=["bop-f", "firm"]),
        ],
    )
    r = services.recommender.recommend(profile, SearchFilters(), RecommendOptions(top_datasets=8))
    assert r.primary_recommendation is not None
    assert r.primary_recommendation.recommendation_type == "combination"
    primary_abbrs = {m.abbreviation for m in r.primary_recommendation.members}
    assert primary_abbrs == {"BOP-HH", "BOP-F"}
    assert r.primary_recommendation.kind == "none"


def test_gt017_phf_and_bop_hh_no_identifier_link(services):
    """GT_017: PHF + BOP-HH – keine dokumentierte Identifier-Verbindung."""
    profile = RequirementProfile(
        research_question="In welchem Zusammenhang steht die regionale Inflation während der deutschen Hyperinflationszeit der 1920er Jahre mit den heutigen Inflationserwartungen deutscher Haushalte?",
        search_terms=["phf", "bop-hh", "wealth", "inflation"],
        required_information=[
            InformationNeed(text="Household Finances Survey (PHF)", search_terms=["phf", "finances"]),
            InformationNeed(text="Online Panel (BOP-HH)", search_terms=["bop-hh", "online"]),
        ],
    )
    r = services.recommender.recommend(profile, SearchFilters(), RecommendOptions(top_datasets=8))
    assert r.primary_recommendation is not None
    all_combos = [r.primary_recommendation] + r.alternatives
    all_abbrs = {m.abbreviation for c in all_combos for m in c.members}
    assert "PHF" in all_abbrs and "BOP-HH" in all_abbrs


def test_gt019_bls_and_zista_direct_connection(services):
    """GT_019: BLS + ZISTA – direkte Verbindung."""
    profile = RequirementProfile(
        research_question="Welchen Beitrag leisten bankbezogene angebotsseitige Faktoren zur Erklärung des Rückgangs der Kreditvergabe deutscher Banken an nichtfinanzielle Unternehmen?",
        search_terms=["bank lending survey", "credit lending standards", "mfi interest rates", "bls", "zista"],
        time_period={"start": 2003, "end": 2005, "known": True},
        required_information=[
            InformationNeed(text="Bank Lending Survey Standards", search_terms=["bank lending survey", "bls"]),
            InformationNeed(text="MFI Interest Rates", search_terms=["mfi interest rates", "zista"]),
        ],
    )
    r = services.recommender.recommend(profile, SearchFilters(), RecommendOptions(top_datasets=8))
    assert r.primary_recommendation is not None
    assert r.primary_recommendation.recommendation_type == "combination"
    primary_abbrs = {m.abbreviation for m in r.primary_recommendation.members}
    assert primary_abbrs == {"BLS", "ZISTA"}
    assert r.primary_recommendation.kind == "direct"


def test_gt022_janika_and_anacredit_indirect_mapping(services):
    """GT_022: JANIKA + AnaCredit – indirekte Mapping-Verbindung."""
    profile = RequirementProfile(
        research_question="Wie hat sich die Bankkreditverschuldung deutscher nichtfinanzieller Unternehmen während der COVID-19-Pandemie entwickelt, insbesondere in stark betroffenen Wirtschaftsbranchen?",
        search_terms=["analytical credit datasets", "anacredit", "annual financial statements", "janika", "enterprises"],
        time_period={"start": 2019, "end": 2021, "known": True},
        required_information=[
            InformationNeed(text="Analytical Credit Datasets (AnaCredit)", search_terms=["analytical", "credit", "datasets", "anacredit"]),
            InformationNeed(text="Annual Financial Statements of Enterprises (JANIKA)", search_terms=["annual", "financial", "statements", "janika", "enterprises"]),
        ],
    )
    r = services.recommender.recommend(profile, SearchFilters(), RecommendOptions(top_datasets=8))
    assert r.primary_recommendation is not None
    assert r.primary_recommendation.recommendation_type == "combination"
    primary_abbrs = {m.abbreviation for m in r.primary_recommendation.members}
    assert primary_abbrs == {"JANIKA", "AnaCredit"}
    assert r.primary_recommendation.kind == "indirect"
