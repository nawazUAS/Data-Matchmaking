"""Strukturierte Ausgabe des LLM (JSON-Schema für OpenAI Structured Outputs).

Bewusst schlank und ohne Constraints/Defaults gehalten, damit das Schema im strengen Modus der API
gültig ist. Die eigentliche Validierung und Begrenzung geschieht serverseitig beim Überführen in
`RequirementProfile` (`research_analyzer.profile_from_llm`).

Das LLM liefert ausschließlich Interpretation der Forschungsfrage. Es hat kein Feld für Datensätze,
Identifikatoren, Mapping-Beziehungen oder Verknüpfungen.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel


class LLMItem(BaseModel):
    text: str
    origin: Literal["explicit", "inferred"]
    confidence: Literal["high", "medium", "low"]
    rationale: str


class LLMInformationNeed(BaseModel):
    text: str
    origin: Literal["explicit", "inferred"]
    confidence: Literal["high", "medium", "low"]
    rationale: str
    role: Literal["dependent", "explanatory", "control", "context", "unknown"]
    search_terms: list[str]


class LLMTimePeriod(BaseModel):
    start: int | None
    end: int | None
    origin: Literal["explicit", "inferred", "unknown"]
    confidence: Literal["high", "medium", "low"]
    rationale: str


class LLMFrequency(BaseModel):
    values: list[Literal["Daily", "Monthly", "Quarterly", "Bi-annual", "Annual"]]
    origin: Literal["explicit", "inferred", "unknown"]
    confidence: Literal["high", "medium", "low"]
    rationale: str


class LLMOpenQuestion(BaseModel):
    field: Literal[
        "required_information", "time_period", "observation_units",
        "geographic_scope", "frequency", "analysis_levels",
    ]
    question: str


class LLMAnalysis(BaseModel):
    research_subjects: list[LLMItem]
    research_objective: LLMItem | None
    required_information: list[LLMInformationNeed]
    observation_units: list[LLMItem]
    analysis_levels: list[LLMItem]
    time_period: LLMTimePeriod
    frequency: LLMFrequency
    geographic_scope: list[LLMItem]
    linkage_requirements: list[LLMItem]
    search_terms: list[str]
    synonyms: list[str]
    open_questions: list[LLMOpenQuestion]
    assumptions: list[str]
