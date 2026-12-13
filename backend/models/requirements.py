"""Anforderungsprofil (Datenbedarf) einer Forschungsfrage.

Jede Angabe trägt ihre Herkunft (`Origin`) und eine Sicherheitsstufe (`Confidence`):
- EXPLICIT: steht ausdrücklich in der Forschungsfrage,
- INFERRED: vom System (LLM oder Regeln) abgeleitet,
- USER:     vom Nutzer eingegeben oder bestätigt,
- UNKNOWN:  noch unbekannt (wird als Rückfrage angeboten).

Das Profil enthält bewusst keine Datensatznamen, Identifikatoren oder Verknüpfungen.
Diese stammen ausschließlich aus dem Katalog (`data/datasets.json`, `data/mapping.json`).
"""

from __future__ import annotations

from enum import StrEnum
from typing import Annotated, Literal

from pydantic import BaseModel, Field, StringConstraints, model_validator

Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=300)]
Term = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=80)]
Note = Annotated[str, StringConstraints(strip_whitespace=True, max_length=500)]


class Origin(StrEnum):
    EXPLICIT = "explicit"
    INFERRED = "inferred"
    USER = "user"
    UNKNOWN = "unknown"


class Confidence(StrEnum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class Role(StrEnum):
    DEPENDENT = "dependent"
    EXPLANATORY = "explanatory"
    CONTROL = "control"
    CONTEXT = "context"
    UNKNOWN = "unknown"


ROLE_LABELS: dict[str, str] = {
    Role.DEPENDENT: "Quelle für abhängige Variablen",
    Role.EXPLANATORY: "Quelle für erklärende Variablen",
    Role.CONTROL: "Quelle für Kontrollvariablen",
    Role.CONTEXT: "Ergänzende Kontextdaten",
}


class Periodicity(StrEnum):
    """Periodizitäten des Katalogs, die als gewünschte Frequenz auswählbar sind."""

    DAILY = "Daily"
    MONTHLY = "Monthly"
    QUARTERLY = "Quarterly"
    BI_ANNUAL = "Bi-annual"
    ANNUAL = "Annual"


QuestionField = Literal[
    "required_information", "time_period", "observation_units",
    "geographic_scope", "frequency", "analysis_levels",
]

# Rückfragen nur zu den Angaben, die die Datensuche tatsächlich steuern und die ein Forschender vor
# Kenntnis der Datensätze beantworten kann. Einheit, Ebene und Frequenz werden nicht erfragt.
# Reihenfolge = Priorität der Rückfragen; es werden höchstens MAX_OPEN_QUESTIONS gestellt.
QUESTION_PRIORITY: tuple[str, ...] = ("required_information", "time_period", "geographic_scope")
MAX_OPEN_QUESTIONS = 3
DEFAULT_QUESTIONS: dict[str, str] = {
    "required_information": "Welche Informationen bzw. Variablen sind für deine Untersuchung besonders relevant?",
    "time_period": "Für welchen Zeitraum benötigst du die Daten (von/bis Jahr)?",
    "observation_units": "Auf welcher Beobachtungseinheit sollen die Daten vorliegen "
                         "(z. B. Banken, Unternehmen, Haushalte, Regionen)?",
    "geographic_scope": "Soll sich die Untersuchung auf eine Region beschränken (z. B. Deutschland, Euroraum)?",
    "frequency": "Welche zeitliche Frequenz wird benötigt (täglich, monatlich, quartalsweise, jährlich)?",
    "analysis_levels": "Auf welcher Ebene soll analysiert werden "
                       "(z. B. einzelne Institute, Regionen, aggregiert)?",
}


class Item(BaseModel):
    """Eine einzelne Anforderungsangabe mit Herkunft und Sicherheit."""

    text: Text
    origin: Origin = Origin.INFERRED
    confidence: Confidence = Confidence.MEDIUM
    rationale: Note = ""


class InformationNeed(Item):
    """Benötigte Information/Variable. `role` nur, wenn aus der Frage ableitbar."""

    role: Role = Role.UNKNOWN
    search_terms: list[Term] = Field(default_factory=list, max_length=15)


class TimePeriod(BaseModel):
    start: int | None = Field(default=None, ge=1800, le=2100)
    end: int | None = Field(default=None, ge=1800, le=2100)
    origin: Origin = Origin.UNKNOWN
    confidence: Confidence = Confidence.LOW
    rationale: Note = ""

    @model_validator(mode="after")
    def _check(self) -> TimePeriod:
        if self.end is not None and self.start is None:
            raise ValueError("Ein Endjahr setzt ein Startjahr voraus.")
        if self.start is not None and self.end is not None and self.end < self.start:
            raise ValueError("Das Endjahr darf nicht vor dem Startjahr liegen.")
        if self.start is None:
            self.origin, self.confidence = Origin.UNKNOWN, Confidence.LOW
        elif self.origin == Origin.UNKNOWN:
            self.origin = Origin.USER
        return self

    @property
    def known(self) -> bool:
        return self.start is not None


class FrequencyRequirement(BaseModel):
    values: list[Periodicity] = Field(default_factory=list, max_length=5)
    origin: Origin = Origin.UNKNOWN
    confidence: Confidence = Confidence.LOW
    rationale: Note = ""

    @model_validator(mode="after")
    def _check(self) -> FrequencyRequirement:
        if not self.values:
            self.origin, self.confidence = Origin.UNKNOWN, Confidence.LOW
        elif self.origin == Origin.UNKNOWN:
            self.origin = Origin.USER
        return self

    @property
    def known(self) -> bool:
        return bool(self.values)


class OpenQuestion(BaseModel):
    field: QuestionField
    question: Text


class RequirementProfile(BaseModel):
    """Strukturiertes Anforderungsprofil (Ausgabe der Forschungsfragenanalyse, vom Nutzer editierbar)."""

    research_question: Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=2000)]
    research_subjects: list[Item] = Field(default_factory=list, max_length=15)
    research_objective: Item | None = None
    required_information: list[InformationNeed] = Field(default_factory=list, max_length=12)
    observation_units: list[Item] = Field(default_factory=list, max_length=10)
    analysis_levels: list[Item] = Field(default_factory=list, max_length=10)
    time_period: TimePeriod = Field(default_factory=TimePeriod)
    frequency: FrequencyRequirement = Field(default_factory=FrequencyRequirement)
    geographic_scope: list[Item] = Field(default_factory=list, max_length=10)
    linkage_requirements: list[Item] = Field(default_factory=list, max_length=10)
    search_terms: list[Term] = Field(default_factory=list, max_length=40)
    synonyms: list[Term] = Field(default_factory=list, max_length=40)
    open_questions: list[OpenQuestion] = Field(default_factory=list, max_length=10)
    assumptions: list[Text] = Field(default_factory=list, max_length=15)
    analysis_mode: Literal["llm", "rule_based", "manual"] = "manual"
    notices: list[Text] = Field(default_factory=list, max_length=10)

    def is_known(self, field: str) -> bool:
        value = getattr(self, field)
        if field in ("time_period", "frequency"):
            return value.known
        return bool(value)

    def refresh_open_questions(self) -> RequirementProfile:
        """Rückfragen nur zu weiterhin unbekannten Feldern (höchstens `MAX_OPEN_QUESTIONS`).

        Formulierungen des LLM bleiben erhalten, solange das Feld unbekannt ist.
        """
        vorhanden = {q.field: q.question for q in self.open_questions}
        neu: list[OpenQuestion] = []
        for field in QUESTION_PRIORITY:
            if self.is_known(field):
                continue
            neu.append(OpenQuestion(field=field, question=vorhanden.get(field, DEFAULT_QUESTIONS[field])))
            if len(neu) >= MAX_OPEN_QUESTIONS:
                break
        self.open_questions = neu
        return self
