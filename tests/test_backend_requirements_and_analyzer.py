"""Anforderungsmodell und Forschungsfragenanalyse (LLM per Fake, Fallback, Bereinigung)."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from backend.models.llm_schema import (
    LLMAnalysis, LLMFrequency, LLMInformationNeed, LLMItem, LLMOpenQuestion, LLMTimePeriod,
)
from backend.models.requirements import (
    MAX_OPEN_QUESTIONS, FrequencyRequirement, Item, Origin, Periodicity, RequirementProfile, TimePeriod,
)
from backend.services.research_analyzer import (
    ResearchAnalyzer, preview_from_snapshot, profile_from_llm, profile_from_rules,
)

Q = "Welchen Einfluss haben regionale Hochwasserrisiken auf die Kreditvergabe deutscher Banken von 2010 bis 2020?"


def _llm(**kw) -> LLMAnalysis:
    base = dict(
        research_subjects=[LLMItem(text="Hochwasserrisiken", origin="explicit", confidence="high", rationale="")],
        research_objective=None,
        required_information=[LLMInformationNeed(
            text="Kreditvergabe", origin="explicit", confidence="high", rationale="", role="dependent",
            search_terms=["credit", "loans", "credit", "lending"])],
        observation_units=[LLMItem(text="Banken", origin="explicit", confidence="high", rationale="")],
        analysis_levels=[], geographic_scope=[], linkage_requirements=[],
        time_period=LLMTimePeriod(start=2010, end=2020, origin="explicit", confidence="high", rationale=""),
        frequency=LLMFrequency(values=[], origin="unknown", confidence="low", rationale=""),
        search_terms=["credit", "flood"], synonyms=["Darlehen"],
        open_questions=[LLMOpenQuestion(field="geographic_scope", question="Nur Deutschland?")],
        assumptions=[])
    base.update(kw)
    return LLMAnalysis(**base)


class FakeBackend:
    def __init__(self, result=None, error=None):
        self.result, self.error, self.calls = result, error, 0

    def analyze(self, question):
        self.calls += 1
        if self.error:
            raise self.error
        return self.result


# --------------------------------------------------------------------------- Modell
def test_time_period_validation():
    with pytest.raises(ValidationError):
        TimePeriod(start=2020, end=2010)
    with pytest.raises(ValidationError):
        TimePeriod(start=None, end=2010)
    assert not TimePeriod().known and TimePeriod().origin == Origin.UNKNOWN
    assert TimePeriod(start=2000).origin == Origin.USER  # eingegebene Jahre ohne Herkunft stammen vom Nutzer


def test_frequency_only_catalog_values():
    with pytest.raises(ValidationError):
        FrequencyRequirement(values=["Hourly"])
    f = FrequencyRequirement(values=[Periodicity.ANNUAL])
    assert f.known and f.origin == Origin.USER


def test_profile_rejects_overlong_question_and_empty_terms():
    with pytest.raises(ValidationError):
        RequirementProfile(research_question="x" * 2001)
    with pytest.raises(ValidationError):
        RequirementProfile(research_question=Q, search_terms=[""])


def test_open_questions_follow_unknown_fields_and_are_limited():
    p = RequirementProfile(research_question=Q).refresh_open_questions()
    assert len(p.open_questions) == MAX_OPEN_QUESTIONS
    p2 = RequirementProfile(research_question=Q, time_period=TimePeriod(start=2010, end=2020))
    assert "time_period" not in {q.field for q in p2.refresh_open_questions().open_questions}


def test_open_questions_only_cover_information_period_and_region():
    p = RequirementProfile(research_question=Q).refresh_open_questions()
    assert {q.field for q in p.open_questions} == {"required_information", "time_period", "geographic_scope"}


def test_llm_question_wording_is_kept_while_field_unknown():
    p = profile_from_llm(Q, _llm())
    assert [q.question for q in p.open_questions if q.field == "geographic_scope"] == ["Nur Deutschland?"]
    p.geographic_scope = [Item(text="Deutschland", origin=Origin.USER)]
    assert "geographic_scope" not in {q.field for q in p.refresh_open_questions().open_questions}


# --------------------------------------------------------------------------- LLM-Pfad
def test_llm_profile_keeps_origin_and_marks_inference():
    p = profile_from_llm(Q, _llm())
    assert p.analysis_mode == "llm"
    assert p.time_period.start == 2010 and p.time_period.origin == Origin.EXPLICIT
    need = p.required_information[0]
    assert need.role.value == "dependent"
    assert need.search_terms == ["credit", "loans", "lending"]  # dedupliziert


def test_llm_claim_of_explicit_is_downgraded_when_not_in_question():
    llm = _llm(research_subjects=[LLMItem(text="Zentralbankpolitik", origin="explicit", confidence="high", rationale="")])
    item = profile_from_llm(Q, llm).research_subjects[0]
    assert item.origin == Origin.INFERRED and item.confidence.value == "medium"


def test_llm_invalid_period_becomes_unknown_not_error():
    p = profile_from_llm(Q, _llm(time_period=LLMTimePeriod(start=1200, end=3000, origin="inferred", confidence="low", rationale="")))
    assert not p.time_period.known


def test_llm_reversed_end_year_is_dropped():
    p = profile_from_llm(Q, _llm(time_period=LLMTimePeriod(start=2020, end=2010, origin="inferred", confidence="medium", rationale="")))
    assert p.time_period.start == 2020 and p.time_period.end is None


def test_llm_schema_has_no_dataset_or_linkage_fields():
    names = set(LLMAnalysis.model_fields)
    assert not any(k in names for k in ("datasets", "identifiers", "mapping", "links", "recommendations"))


def test_analyzer_uses_backend_and_trims_question():
    fake = FakeBackend(_llm())
    p = ResearchAnalyzer(fake).analyze("   " + Q + "   ")
    assert p.analysis_mode == "llm" and fake.calls == 1 and p.research_question == Q


# --------------------------------------------------------------------------- Fallback
def test_without_backend_falls_back_to_rules_with_notice():
    p = ResearchAnalyzer(None).analyze(Q)
    assert p.analysis_mode == "rule_based"
    assert any("API-Key" in n for n in p.notices)
    assert p.time_period.start == 2010 and p.time_period.end == 2020
    assert {q.field for q in p.open_questions} <= {"geographic_scope", "required_information"}


def test_backend_failure_falls_back_without_leaking_error_text():
    p = ResearchAnalyzer(FakeBackend(error=RuntimeError("401 sk-secret-key"))).analyze(Q)
    assert p.analysis_mode == "rule_based"
    assert "sk-secret" not in p.model_dump_json()
    assert any("nicht verfügbar" in n for n in p.notices)


def test_too_short_question_is_rejected():
    with pytest.raises(ValueError):
        ResearchAnalyzer(None).analyze("  ab ")


def test_rule_profile_does_not_invent_unknown_values():
    p = profile_from_rules("Daten zu irgendetwas Unbestimmtem")
    assert not p.time_period.known and not p.frequency.known and not p.geographic_scope
    assert p.analysis_mode == "rule_based"


# --------------------------------------------------------------------------- Methodenwahl und Streaming
def test_rules_method_never_calls_llm_and_has_no_fallback_notice():
    fake = FakeBackend(_llm())
    p = ResearchAnalyzer(fake).analyze(Q, "rules")
    assert fake.calls == 0 and p.analysis_mode == "rule_based" and not p.notices


def test_llm_method_uses_llm_when_available():
    fake = FakeBackend(_llm())
    assert ResearchAnalyzer(fake).analyze(Q, "llm").analysis_mode == "llm" and fake.calls == 1


class StreamingFake:
    """Liefert unvollständige JSON-Schnappschüsse und zuletzt die vollständige Analyse."""

    def __init__(self, parts):
        self.parts = parts

    def analyze(self, question):
        return _llm()

    def stream(self, question):
        yield from self.parts


def test_stream_emits_previews_then_validated_final_profile():
    snaps = [
        '{"research_subjects":[{"text":"Hochwasser',
        '{"research_subjects":[{"text":"Hochwasserrisiken","origin":"explicit","confidence":"high","rationale":""}],'
        '"research_objective":null,"required_information":[{"text":"Kreditvergabe","origin":"explicit"',
        '{"research_subjects":[{"text":"Hochwasserrisiken","origin":"explicit","confidence":"high","rationale":""}],'
        '"research_objective":null,"required_information":[{"text":"Kreditvergabe","origin":"explicit","confidence":"high"',
    ]
    events = list(ResearchAnalyzer(StreamingFake([*snaps, _llm()])).analyze_stream(Q))
    kinds = [k for k, _ in events]
    assert kinds[-1] == "final" and kinds.count("final") == 1 and "preview" in kinds
    first_preview = next(d for k, d in events if k == "preview")
    assert first_preview["research_subjects"] == ["Hochwasserrisiken"]  # unvollständiger Text wird nicht gezeigt
    assert events[-1][1].analysis_mode == "llm"


def test_incomplete_stream_is_never_used_as_profile():
    part = '{"research_subjects":[{"text":"Hochwasserrisiken","origin":"explicit","confidence":"high","rationale":""}],'
    final = list(ResearchAnalyzer(StreamingFake([part])).analyze_stream(Q))[-1][1]
    assert final.analysis_mode == "rule_based" and any("nicht verfügbar" in n for n in final.notices)


def test_stream_error_falls_back_without_leaking():
    class Broken(StreamingFake):
        def stream(self, question):
            yield '{"research_subjects":[]'
            raise RuntimeError("401 sk-secret-key")

    events = list(ResearchAnalyzer(Broken([])).analyze_stream(Q))
    assert events[-1][0] == "final" and events[-1][1].analysis_mode == "rule_based"
    assert "sk-secret" not in events[-1][1].model_dump_json()


def test_stream_rules_method_and_missing_stream_return_only_final():
    assert [k for k, _ in ResearchAnalyzer(StreamingFake([_llm()])).analyze_stream(Q, "rules")] == ["final"]
    assert [k for k, _ in ResearchAnalyzer(FakeBackend(_llm())).analyze_stream(Q)] == ["final"]


def test_preview_ignores_unfinished_values():
    assert preview_from_snapshot('{"time_period":{"start":20') is None
    assert preview_from_snapshot('{"time_period":{"start":2010,"end":2020,"origin":"expl') is None  # origin offen
    p = preview_from_snapshot('{"time_period":{"start":2010,"end":2020,"origin":"explicit","conf')
    assert p == {"research_subjects": [], "required_information": [], "geographic_scope": [],
                 "time_period": {"start": 2010, "end": 2020}}
    assert preview_from_snapshot("kein json") is None


def test_openai_analyzer_stream_yields_snapshots_then_parsed_result():
    """OpenAIAnalyzer.stream gegen einen Fake-Client (kein Netzwerk): Snapshots (str), zuletzt LLMAnalysis."""
    from types import SimpleNamespace
    from backend.services.research_analyzer import OpenAIAnalyzer

    llm = _llm()

    class FakeStream:
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def __iter__(self):
            yield SimpleNamespace(type="chunk")
            yield SimpleNamespace(type="content.delta", snapshot='{"research_subjects":[')
            yield SimpleNamespace(type="content.delta", snapshot='{"research_subjects":[]')

        def get_final_completion(self):
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(refusal=None, parsed=llm))])

    analyzer = OpenAIAnalyzer.__new__(OpenAIAnalyzer)
    analyzer.model = "fake"
    analyzer._client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(stream=lambda **kw: FakeStream())))
    parts = list(analyzer.stream(Q))
    assert parts[:2] == ['{"research_subjects":[', '{"research_subjects":[]'] and parts[-1] is llm


def test_openai_analyzer_stream_refusal_raises():
    from types import SimpleNamespace
    from backend.services.research_analyzer import OpenAIAnalyzer

    class Refusing:
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def __iter__(self):
            return iter(())

        def get_final_completion(self):
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(refusal="nein", parsed=None))])

    analyzer = OpenAIAnalyzer.__new__(OpenAIAnalyzer)
    analyzer.model = "fake"
    analyzer._client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(stream=lambda **kw: Refusing())))
    with pytest.raises(ValueError):
        list(analyzer.stream(Q))
