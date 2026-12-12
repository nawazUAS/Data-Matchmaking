"""Anforderungsmodell und Forschungsfragenanalyse (LLM per Fake, Fallback, Bereinigung)."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from backend.models.llm_schema import (
    LLMAnalysis, LLMFrequency, LLMInformationNeed, LLMItem, LLMOpenQuestion, LLMTimePeriod,
)
from backend.models.requirements import (
    MAX_OPEN_QUESTIONS, FrequencyRequirement, Origin, Periodicity, RequirementProfile, TimePeriod,
)
from backend.services.research_analyzer import ResearchAnalyzer, profile_from_llm, profile_from_rules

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
        open_questions=[LLMOpenQuestion(field="frequency", question="Welche Frequenz?")],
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


def test_llm_question_wording_is_kept_while_field_unknown():
    p = profile_from_llm(Q, _llm())
    assert [q.question for q in p.open_questions if q.field == "frequency"] == ["Welche Frequenz?"]
    p.frequency = FrequencyRequirement(values=[Periodicity.MONTHLY])
    assert "frequency" not in {q.field for q in p.refresh_open_questions().open_questions}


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
    assert {q.field for q in p.open_questions} <= {"frequency", "analysis_levels", "geographic_scope", "observation_units", "required_information"}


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
