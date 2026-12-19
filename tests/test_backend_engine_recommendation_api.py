"""Kompatibilitätsengine (NetworkX), Empfehlung und API-Endpunkte."""

from __future__ import annotations

import ast
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.config import Settings
from backend.container import build_services
from backend.main import create_app
from backend.models.options import RecommendOptions, SearchFilters
from backend.models.requirements import RequirementProfile, TimePeriod
from backend.models.results import Status
from backend.services.compatibility_engine import CompatibilityEngine
from tests.conftest import DATASETS, MAPPING, ROOT, raw_dataset

Q = "Welchen Einfluss haben regionale Hochwasserrisiken auf die Kreditvergabe deutscher Banken?"


# --------------------------------------------------------------------------- Engine
@pytest.fixture(scope="module")
def engine(catalog):
    return CompatibilityEngine(catalog)


def test_graph_model_has_dataset_identifier_and_mapping_edges(engine, catalog):
    kinds = {k for _, _, k in engine.graph.edges(data="kind")}
    assert kinds == {"uses", "mapping"}
    mapping_edges = [(u, v) for u, v, k in engine.graph.edges(data="kind") if k == "mapping"]
    assert len(mapping_edges) == 44  # alle dokumentierten Paare, ungerichtet
    assert sum(1 for _, d in engine.graph.nodes(data="kind") if d == "dataset") == len(catalog.datasets)


def test_direct_link_via_shared_identifier(engine, catalog):
    l = engine.link(catalog["VJKRE"], catalog["BISTA-MOF"])
    assert l.kind == "direct" and l.mapping_steps == 0
    assert l.shared_identifiers == ["BAID", "SYSNR"]
    assert [n.kind for n in l.paths[0].nodes] == ["dataset", "identifier", "dataset"]


def test_indirect_link_single_mapping_step(engine, catalog):
    l = engine.link(catalog["JANIFU-Geo 3"], catalog["iMIR"])
    assert (l.kind, l.mapping_steps) == ("indirect", 1)
    assert "JANIS_CD–LEI" in l.paths[0].description


def test_multi_step_chain_is_transparent_and_flagged(engine, catalog):
    l = engine.link(catalog["JANIFU-Geo 3"], catalog["VJKRE"])
    assert (l.kind, l.mapping_steps) == ("indirect", 2)
    labels = [n.label for n in l.paths[0].nodes]
    assert labels[0] == "JANIFU-Geo 3" and labels[-1] == "VJKRE" and "RIAD" in labels
    assert any("GES-002" in n and "2" in n for n in l.notes)


def test_missing_link_is_phrased_as_not_documented(engine, catalog):
    for a, b in [("PHF", "AUSTA"), ("PATSTAT", "AUSTA"), ("SHS-DB", "MiDi")]:
        l = engine.link(catalog[a], catalog[b])
        assert l.kind == "none" and l.mapping_steps is None and l.paths == []
        text = l.label + " ".join(l.notes)
        assert "nicht kombinierbar" not in text.replace("nicht, dass keine Kombination", "")
        assert "nicht dokumentiert" in text or "kein Pfad dokumentiert" in text or "nicht erkennbar" in text


def test_identifier_only_in_catalog_has_no_mapping_note(engine, catalog):
    l = engine.link(catalog["PATSTAT"], catalog["AUSTA"])
    assert any("ohne Eintrag in mapping.json" in n for n in l.notes)


def test_pair_checks_include_time_periodicity_unit_and_empirical_unknown(engine, catalog):
    p = engine.pair("VJKRE", "BISTA-MOF", RequirementProfile(research_question="Kredite von Banken"))
    keys = {c.key: c for c in p.checks}
    assert {"time", "periodicity", "unit", "geography", "empirical"} <= set(keys)
    assert keys["empirical"].status == Status.UNKNOWN
    assert keys["periodicity"].status == Status.LIMITED  # Quarterly vs. Annual: Aggregation, kein Ausschluss


def test_no_time_overlap_is_conflict(make_catalog):
    cat = make_catalog([raw_dataset("A", start_year=1990, end_year=1999, identifiers=["X"]),
                        raw_dataset("B", start_year=2005, end_year=2010, identifiers=["X"])])
    p = CompatibilityEngine(cat).pair("A", "B", RequirementProfile(research_question="irgendwas"))
    assert p.link.kind == "direct"  # Verknüpfung ist unabhängig von der Zeit
    assert next(c for c in p.checks if c.key == "time").status == Status.CONFLICT


def test_open_end_makes_overlap_unknown_not_ok(make_catalog):
    cat = make_catalog([raw_dataset("A", start_year=2000, end_year=2010, identifiers=["X"]),
                        raw_dataset("B", start_year=2008, identifiers=["X"])])
    eng = CompatibilityEngine(cat)
    prof = RequirementProfile(research_question="irgendwas", time_period=TimePeriod(start=2009, end=2015))
    assert next(c for c in eng.pair("A", "B", prof).checks if c.key == "time").status == Status.UNKNOWN


def test_three_dataset_join_plan_chains_through_intermediate(make_catalog):
    cat = make_catalog(
        [raw_dataset("A", identifiers=["I1"]), raw_dataset("B", identifiers=["I1", "I2"]),
         raw_dataset("C", identifiers=["I2"]), raw_dataset("D")],
        [["I1", "I2"]])
    eng = CompatibilityEngine(cat)
    pairs = [eng.pair(a, b, RequirementProfile(research_question="x y z")) for a, b in [("A", "B"), ("A", "C"), ("B", "C")]]
    plan, comps = eng.join_plan(["A", "B", "C"], pairs)
    assert len(comps) == 1 and [s.mapping_steps for s in plan] == [0, 0]
    _, comps_d = eng.join_plan(["A", "D"], [eng.pair("A", "D", RequirementProfile(research_question="x y z"))])
    assert len(comps_d) == 2  # D hat keine dokumentierte Verbindung


def test_mapping_is_undirected(make_catalog):
    cat = make_catalog([raw_dataset("A", identifiers=["X"]), raw_dataset("B", identifiers=["Y"])], [["X", "Y"]])
    eng = CompatibilityEngine(cat)
    assert eng.link(cat["A"], cat["B"]).mapping_steps == eng.link(cat["B"], cat["A"]).mapping_steps == 1


# --------------------------------------------------------------------------- Empfehlung
@pytest.fixture(scope="module")
def services():
    return build_services(Settings(openai_api_key=None, cache_dir=ROOT / ".cache" / "test-none"), use_openai=False)


def test_recommendation_end_to_end_without_api_key(services):
    profile = services.analyzer.analyze(Q + " Zeitraum 2005 bis 2015.")
    r = services.recommender.recommend(profile, SearchFilters(), RecommendOptions(top_datasets=8, max_combinations=4, max_set_size=2))
    assert r.search_mode == "keywords_only" and r.datasets
    assert r.primary_recommendation is not None
    assert r.primary_recommendation.is_primary is True
    assert 1 <= len(r.combinations) <= 4
    assert r.combinations[0] == r.primary_recommendation
    for c in r.combinations:
        assert c.kind in ("direct", "indirect") and len(c.members) == 2
        assert c.pairs[0].link.paths, "Pfad muss nachvollziehbar sein"
        assert {n.kind for n in c.graph.nodes} == {"dataset", "identifier"}
        assert c.unknowns and c.reasons
    assert r.caveats[0].startswith("Diese Ausgabe ist eine Entscheidungsunterstützung")
    assert any("keine nachgewiesene Verknüpfung" in x for x in r.caveats)


def test_primary_recommendation_and_alternatives_structure(services):
    profile = services.analyzer.analyze(Q)
    r = services.recommender.recommend(profile, SearchFilters(), RecommendOptions(top_datasets=8, max_combinations=5, max_alternatives=3))
    assert r.primary_recommendation is not None
    assert r.primary_recommendation.is_primary is True
    assert "Hauptempfehlung" in r.primary_recommendation.title
    assert len(r.alternatives) <= 3
    for a in r.alternatives:
        assert a.is_primary is False
        assert "Alternative" in a.title
    assert r.combinations == [r.primary_recommendation] + r.alternatives


def test_functional_coverage_overrides_direct_linkage(make_catalog):
    # A deckt "balance" ab, B deckt "investment" ab. A und B sind INDIREKT über Mapping verbunden.
    # C deckt ebenfalls nur "balance" ab und ist mit A DIREKT verbunden.
    edges = [["ID_A", "ID_B"]]
    cat = make_catalog(
        [
            raw_dataset("A", name="Enterprise Balance Sheets", identifiers=["ID_A"], description="balance sheets of enterprises"),
            raw_dataset("B", name="Foreign Direct Investment", identifiers=["ID_B"], description="foreign direct investment statistics"),
            raw_dataset("C", name="Corporate Balance Records", identifiers=["ID_A"], description="balance records of corporations"),
        ],
        edges,
    )
    sv = build_services(Settings(openai_api_key=None, datasets_path=_write(cat, "fc_d"), mapping_path=_write_map(edges)), use_openai=False)
    sv.recommender.engine = CompatibilityEngine(cat)

    from backend.models.requirements import InformationNeed
    p = RequirementProfile(
        research_question="impact of foreign direct investment on enterprise balance sheets",
        search_terms=["investment", "balance"],
        required_information=[
            InformationNeed(text="investment", origin="inferred", confidence="high", rationale=""),
            InformationNeed(text="balance", origin="inferred", confidence="high", rationale=""),
        ],
    )
    r = sv.recommender.recommend(p, SearchFilters(), RecommendOptions(top_datasets=5, max_set_size=2))
    assert r.primary_recommendation is not None
    # A+B (indirekt) deckt beide Bedarfe ab und MUSS vor A+C (direkt) gewinnen
    primary_members = {m.abbreviation for m in r.primary_recommendation.members}
    assert primary_members == {"A", "B"}
    assert r.primary_recommendation.kind == "indirect"


def test_three_dataset_combination_evaluated_when_configured(make_catalog):
    cat = make_catalog(
        [
            raw_dataset("A", name="Bank Credits", identifiers=["ID_1"], description="bank credit statistics"),
            raw_dataset("B", name="Firm Balance", identifiers=["ID_1", "ID_2"], description="firm balance sheets"),
            raw_dataset("C", name="Regional Climate", identifiers=["ID_2"], description="regional climate risk data"),
        ],
        [["ID_1", "ID_2"]],
    )
    sv = build_services(Settings(openai_api_key=None, datasets_path=_write(cat, "tri_d"), mapping_path=_write_map()), use_openai=False)
    sv.recommender.engine = CompatibilityEngine(cat)

    from backend.models.requirements import InformationNeed
    p = RequirementProfile(
        research_question="bank credits, firm balance and regional climate risks",
        search_terms=["credit", "balance", "climate"],
        required_information=[
            InformationNeed(text="credit", origin="inferred", confidence="high", rationale=""),
            InformationNeed(text="balance", origin="inferred", confidence="high", rationale=""),
            InformationNeed(text="climate", origin="inferred", confidence="high", rationale=""),
        ],
    )
    r = sv.recommender.recommend(p, SearchFilters(), RecommendOptions(top_datasets=5, max_set_size=3))
    assert r.primary_recommendation is not None
    assert len(r.primary_recommendation.members) == 3
    assert {m.abbreviation for m in r.primary_recommendation.members} == {"A", "B", "C"}


def test_gt001_midi_and_janis_ustan_is_recognized_and_prioritized(services):
    q = (
        "Welche Auswirkungen hat die Internationalisierung durch ausländische Direktinvestitionen (FDI) "
        "auf die wirtschaftliche Performance deutscher Unternehmen? Zeitraum 1999 bis 2018."
    )
    prof = services.analyzer.analyze(q)
    r = services.recommender.recommend(prof, SearchFilters(), RecommendOptions(top_datasets=8, max_set_size=3))
    assert r.primary_recommendation is not None
    all_combos = [r.primary_recommendation] + r.alternatives
    # MiDi und JANIS-Ustan / JANIKA müssen als valide indirekte Kombinationen erkannt und gegenüber fachfremden direkten Paaren priorisiert sein
    combos_with_midi = [c for c in all_combos if any(m.abbreviation == "MiDi" for m in c.members)]
    assert len(combos_with_midi) >= 1
    # Hauptempfehlung muss MiDi mit Unternehmensbilanzen (JANIKA oder JANIS-Ustan) kombinieren
    primary_abbrs = {m.abbreviation for m in r.primary_recommendation.members}
    assert "MiDi" in primary_abbrs
    assert primary_abbrs & {"JANIKA", "JANIS-Ustan"}


def test_lexicon_fdi_does_not_trigger_financial_statements_concept():
    from backend.services.research_analyzer import concept_terms
    fdi_terms = concept_terms("Direct Investment (FDI)")
    assert "direct" in fdi_terms and "microdatabase" in fdi_terms
    # Darf nicht fälschlich 'annual' oder 'statements' aus jahresabschluss triggern
    assert "annual" not in fdi_terms and "statements" not in fdi_terms

    perf_terms = concept_terms("Firm Performance / Financial Statements")
    assert "annual" in perf_terms and "statements" in perf_terms


def test_gt001_with_structured_needs_yields_full_coverage_and_midi_janis_ustan(services):
    from backend.models.requirements import InformationNeed, Role
    p_llm = RequirementProfile(
        research_question=(
            "Welche Auswirkungen hat die Internationalisierung durch ausländische Direktinvestitionen (FDI) "
            "auf die wirtschaftliche Performance deutscher Unternehmen? Zeitraum 1999 bis 2018."
        ),
        search_terms=["internationalization", "fdi", "direct investment", "firm performance", "financial statements"],
        time_period={"start": 1999, "end": 2018, "known": True},
        required_information=[
            InformationNeed(text="Direct Investment (FDI)", role=Role.EXPLANATORY, search_terms=["fdi", "direct investment", "midi"]),
            InformationNeed(text="Firm Performance / Financial Statements", role=Role.DEPENDENT, search_terms=["balance sheet", "financial statements", "profitability", "janis", "janika"]),
        ],
    )
    r = services.recommender.recommend(p_llm, SearchFilters(), RecommendOptions(top_datasets=8, max_set_size=3))
    assert r.primary_recommendation is not None
    assert r.primary_recommendation.is_primary is True
    # Hauptempfehlung muss MiDi mit JANIS-Ustan kombinieren
    primary_abbrs = {m.abbreviation for m in r.primary_recommendation.members}
    assert primary_abbrs == {"MiDi", "JANIS-Ustan"}
    assert set(r.primary_recommendation.covered_needs) == {"Direct Investment (FDI)", "Firm Performance / Financial Statements"}
    assert r.primary_recommendation.uncovered_needs == []
    assert "Vollständige Abdeckung" in r.primary_recommendation.coverage_status
    assert "Deckt alle 2 dokumentierten Informationsbedarfe" in r.primary_recommendation.reasons[0]


def test_no_composite_score_anywhere_in_output(services):
    r = services.recommender.recommend(services.analyzer.analyze(Q))
    dumped = r.model_dump_json().lower()
    for forbidden in ('"score"', "gesamtscore", "best_combination", "beste kombination", '"rrf'):
        assert forbidden not in dumped


def test_indistinguishable_variants_are_not_combined(services):
    r = services.recommender.recommend(services.analyzer.analyze("Bilanzstatistik von Banken Bilanzsumme"))
    for c in r.combinations:
        ms = {m.abbreviation for m in c.members}
        assert ms != {"BISTA-DOM", "BISTA-MOF"}
    assert any("nicht unterscheidbar" in x for x in r.caveats)


def test_datasets_without_link_stay_visible_as_further(make_catalog):
    cat = make_catalog([raw_dataset("A", name="Credit alpha", identifiers=["I1"]),
                        raw_dataset("B", name="Credit beta", identifiers=["I1"], periodicity="Monthly"),
                        raw_dataset("C", name="Credit gamma")])
    sv = build_services(Settings(openai_api_key=None, datasets_path=_write(cat, "d"), mapping_path=_write_map()), use_openai=False)
    p = RequirementProfile(research_question="credit", search_terms=["credit"])
    r = sv.recommender.recommend(p, options=RecommendOptions(min_set_size=2))
    assert [m.abbreviation for m in r.combinations[0].members] == ["A", "B"]
    assert [f.abbreviation for f in r.further_datasets] == ["C"]
    assert "nicht ausgeschlossen" in r.further_datasets[0].reason


def test_no_link_found_still_returns_result_and_hint(make_catalog):
    sv = build_services(Settings(openai_api_key=None, datasets_path=_write(None, "e"), mapping_path=_write_map()), use_openai=False)
    r = sv.recommender.recommend(RequirementProfile(research_question="credit", search_terms=["credit"]), options=RecommendOptions(min_set_size=2))
    assert r.combinations == [] and len(r.further_datasets) == 2
    assert any("keine Kombination mit dokumentierter Verknüpfungsmöglichkeit" in c for c in r.caveats)


def test_time_conflict_combination_is_not_recommended(tmp_path):
    import json
    p = tmp_path / "d.json"
    p.write_text(json.dumps([raw_dataset("A", name="Credit a", start_year=1990, end_year=1999, identifiers=["I"]),
                             raw_dataset("B", name="Credit b", start_year=2005, end_year=2010, identifiers=["I"])]))
    m = tmp_path / "m.json"
    m.write_text("[]")
    sv = build_services(Settings(openai_api_key=None, datasets_path=p, mapping_path=m), use_openai=False)
    r = sv.recommender.recommend(RequirementProfile(research_question="credit", search_terms=["credit"]),
                                 SearchFilters(apply_time_filter=False),
                                 options=RecommendOptions(min_set_size=2))
    assert r.combinations == [] and len(r.datasets) == 2


def test_assumption_flag_is_disclosed(services):
    r = services.recommender.recommend(services.analyzer.analyze(Q), SearchFilters(assume_open_end_ongoing=True))
    assert any("Annahme aktiv" in c for c in r.caveats)


def _write(cat, name):
    import json, tempfile
    rows = [raw_dataset("A", name="Credit alpha"), raw_dataset("B", name="Credit beta")] if cat is None else \
        [d.raw for d in cat.datasets]
    f = Path(tempfile.mkdtemp()) / f"{name}.json"
    f.write_text(json.dumps(rows))
    return f


def _write_map(edges=None):
    import json, tempfile
    f = Path(tempfile.mkdtemp()) / "m.json"
    f.write_text(json.dumps(edges or []))
    return f


# --------------------------------------------------------------------------- API
@pytest.fixture(scope="module")
def client(services):
    return TestClient(create_app(services=services))


def test_health_reports_missing_key_without_exposing_it(client):
    j = client.get("/api/health").json()
    assert j["llm_configured"] is False and j["datasets"] == 34 and j["mapping_pairs"] == 44
    assert "key" not in " ".join(j).lower().replace("llm_configured", "")


def test_api_analyze_and_recommend_workflow(client):
    prof = client.post("/api/analyze", json={"question": Q}).json()
    assert prof["analysis_mode"] == "rule_based" and prof["notices"]
    prof["frequency"] = {"values": ["Quarterly"], "origin": "user", "confidence": "high", "rationale": ""}
    refreshed = client.post("/api/profile/refresh", json={"profile": prof}).json()
    assert "frequency" not in {q["field"] for q in refreshed["open_questions"]}
    r = client.post("/api/recommend", json={"profile": refreshed}).json()
    assert r["datasets"] and r["combinations"] and r["caveats"]


def test_api_search_returns_datasets_only(client):
    prof = client.post("/api/analyze", json={"question": Q}).json()
    r = client.post("/api/search", json={"profile": prof}).json()
    assert set(r) == {"search_mode", "query_terms", "datasets", "excluded", "notices"}


def test_api_analyze_method_selects_procedure(services, client, monkeypatch):
    calls = []
    monkeypatch.setattr(services.analyzer, "analyze", lambda q, m="llm": calls.append(m) or services.analyzer.__class__(None).analyze(q, "rules"))
    client.post("/api/analyze", json={"question": Q, "method": "rules"})
    client.post("/api/analyze", json={"question": Q})
    assert calls == ["rules", "llm"]
    assert client.post("/api/analyze", json={"question": Q, "method": "magic"}).status_code == 422


def test_api_search_method_is_validated_and_default_is_hybrid(client):
    prof = client.post("/api/analyze", json={"question": Q, "method": "rules"}).json()
    for m in ("bm25", "embedding", "hybrid"):
        assert client.post("/api/recommend", json={"profile": prof, "options": {"search_method": m}}).status_code == 200
    assert client.post("/api/recommend", json={"profile": prof, "options": {"search_method": "x"}}).status_code == 422
    from backend.models.options import RecommendOptions
    assert RecommendOptions().search_method == "hybrid"


def test_api_analyze_stream_ends_with_valid_profile(client):
    import json as _json
    r = client.post("/api/analyze/stream", json={"question": Q, "method": "rules"})
    assert r.status_code == 200 and r.headers["content-type"].startswith("application/x-ndjson")
    lines = [_json.loads(l) for l in r.text.splitlines() if l]
    assert [l["type"] for l in lines] == ["final"]
    assert RequirementProfile.model_validate(lines[0]["data"]).analysis_mode == "rule_based"
    assert client.post("/api/analyze/stream", json={"question": "ab"}).status_code == 422


def test_api_validation_errors_do_not_echo_input(client):
    secret = "GEHEIMER-TEXT" * 200
    r = client.post("/api/analyze", json={"question": secret})
    assert r.status_code == 422 and "GEHEIMER" not in r.text
    assert client.post("/api/analyze", json={"question": "ab"}).status_code == 422
    bad = {"profile": {"research_question": "abc", "time_period": {"start": 2020, "end": 2010}}}
    assert client.post("/api/recommend", json=bad).status_code == 422


def test_api_rejects_unknown_frequency_and_oversized_options(client):
    p = {"research_question": "abc def", "frequency": {"values": ["Hourly"]}}
    assert client.post("/api/recommend", json={"profile": p}).status_code == 422
    p2 = {"research_question": "abc def"}
    assert client.post("/api/recommend", json={"profile": p2, "options": {"top_datasets": 500}}).status_code == 422


def test_api_internal_error_is_generic(services, monkeypatch):
    def boom(*a, **k):
        raise RuntimeError("Traceback sk-secret /Users/x")
    monkeypatch.setattr(services.recommender, "recommend", boom)
    c = TestClient(create_app(services=services), raise_server_exceptions=False)
    r = c.post("/api/recommend", json={"profile": {"research_question": "abc def"}})
    assert r.status_code == 500 and "secret" not in r.text and "Traceback" not in r.text


def test_security_headers_and_static_frontend(client):
    r = client.get("/")
    assert r.status_code == 200 and "Data Matchmaking" in r.text
    assert "script-src 'self'" in r.headers["content-security-policy"]
    assert r.headers["x-content-type-options"] == "nosniff"
    assert client.get("/api/health").headers["cache-control"] == "no-store"
    assert client.get("/docs").status_code in (404, 200) and client.get("/openapi.json").status_code == 404


def test_logos_are_served_unchanged(client):
    for name, mime in (("Frankfurt_University_of_Applied_Sciences_logo.svg", "image/svg+xml"),
                       ("Deutsche_Bundesbank_logo.svg.webp", "image/webp")):
        r = client.get(f"/images/{name}")
        assert r.status_code == 200 and r.headers["content-type"].startswith(mime)
        assert r.content == (ROOT / "images" / name).read_bytes()


def test_frontend_does_not_contain_api_key_or_inline_code():
    import re
    for f in (ROOT / "frontend").rglob("*"):
        if f.is_file():
            text = f.read_text(encoding="utf-8")
            assert "OPENAI_API_KEY" not in text and "api_key" not in text.lower()
            assert not re.search(r"sk-[A-Za-z0-9_-]{16,}", text)
    html = (ROOT / "frontend" / "index.html").read_text(encoding="utf-8")
    assert "onclick=" not in html and "<style" not in html
    assert html.count("<script") == 1 and 'src="js/main.js"' in html
    for js in (ROOT / "frontend" / "js").glob("*.js"):
        assert "innerHTML" not in js.read_text(encoding="utf-8"), js.name


# --------------------------------------------------------------------------- Trennung Evaluation / Produktivlogik
def _imports(path: Path) -> set[str]:
    out: set[str] = set()
    for n in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(n, ast.Import):
            out |= {a.name for a in n.names}
        elif isinstance(n, ast.ImportFrom):
            out.add(("." * n.level) + (n.module or ""))
    return out


def test_backend_does_not_import_evaluation():
    for py in (ROOT / "backend").rglob("*.py"):
        for name in _imports(py):
            assert not name.lstrip(".").startswith("evaluation"), f"{py} importiert {name}"


def _code_without_docstrings(path: Path) -> str:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for n in ast.walk(tree):
        if isinstance(n, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            first = n.body[0] if n.body else None
            if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant) and isinstance(first.value.value, str):
                n.body = n.body[1:] or [ast.Pass()]
    return ast.unparse(tree).lower()


def test_backend_code_does_not_reference_ground_truth():
    for py in (ROOT / "backend").rglob("*.py"):
        code = _code_without_docstrings(py)
        for forbidden in ("ground_truth", ".xlsx", "gt_datsets", "openpyxl", "recall@", "precision", "f1_score"):
            assert forbidden not in code, f"{py.name}: {forbidden}"


def test_data_files_are_unchanged_by_tests():
    import json
    assert len(json.loads(DATASETS.read_text())) == 34 and len(json.loads(MAPPING.read_text())) == 44
