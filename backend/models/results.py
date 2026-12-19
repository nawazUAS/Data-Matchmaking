"""Ergebnisstrukturen der Suche und Empfehlung (API-Antworten).

Es gibt bewusst keinen Gesamtscore und keine „beste Kombination“. Reihenfolgen sind Anzeigehilfen.
`Status.UNKNOWN` (Katalog gibt keine Auskunft) ist nicht `Status.CONFLICT` (dokumentierter Widerspruch)
und nicht `Status.NOT_EVALUATED` (keine Anforderung vorhanden).
"""

from __future__ import annotations

from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, Field


class Status(StrEnum):
    OK = "ok"
    LIMITED = "limited"
    CONFLICT = "conflict"
    UNKNOWN = "unknown"
    NOT_EVALUATED = "not_evaluated"


class Check(BaseModel):
    key: str
    label: str
    status: Status
    detail: str


class Part(BaseModel):
    abbreviation: str
    description: str


class AccessInfo(BaseModel):
    access_type: str
    available_to: str
    registration: list[str] | None  # None = Angabe fehlt im Katalog
    personal_data: bool


class RoleHint(BaseModel):
    role: str
    label: str
    via: str  # Informationsbedarf, aus dem die Rolle stammt


class DatasetCard(BaseModel):
    rank: int
    abbreviation: str
    name: str
    category: str
    periodicity: str
    time_label: str
    start_year: int
    end_year: int | None
    end_documented: bool
    identifiers: list[str]
    identifier_forms: list[str]
    access: AccessInfo
    url: str | None
    parts: list[Part]
    found_by: list[Literal["keywords", "semantic"]]
    keyword_rank: int | None
    semantic_rank: int | None
    matched_terms: list[str]
    why: list[str]
    covers: list[str]
    roles: list[RoleHint]
    checks: list[Check]
    missing_info: list[str]


class ExcludedDataset(BaseModel):
    abbreviation: str
    name: str
    reason: str


class SearchResponse(BaseModel):
    search_mode: Literal["hybrid", "keywords_only", "semantic_only"]
    query_terms: list[str]
    datasets: list[DatasetCard]
    excluded: list[ExcludedDataset]
    notices: list[str]


# --------------------------------------------------------------------------- Kombinationen
class PathNode(BaseModel):
    kind: Literal["dataset", "identifier"]
    id: str
    label: str


class LinkPath(BaseModel):
    nodes: list[PathNode]
    mapping_steps: int
    description: str


class EmpiricalEvidence(StrEnum):
    NOT_TESTED = "not_tested"
    TESTED_SUCCESS = "tested_success"
    TESTED_PARTIAL = "tested_partial"
    TESTED_FAILED = "tested_failed"
    UNKNOWN = "unknown"


class SuitabilitySummary(BaseModel):
    covered_needs: list[str] = Field(default_factory=list)
    uncovered_needs: list[str] = Field(default_factory=list)
    coverage_status: str = ""
    time_status: Status = Status.NOT_EVALUATED
    time_label: str = ""
    time_detail: str = ""
    periodicity_status: Status = Status.NOT_EVALUATED
    periodicity_detail: str = ""
    unit_status: Status = Status.NOT_EVALUATED
    unit_detail: str = ""
    unit_is_heuristic: bool = True


class CompatibilitySummary(BaseModel):
    link_kind: Literal["single", "direct", "indirect", "none", "unknown"] = "none"
    link_label: str = ""
    mapping_steps: int | None = None
    shared_identifiers: list[str] = Field(default_factory=list)
    join_plan: list[JoinStep] = Field(default_factory=list)
    empirical_evidence: EmpiricalEvidence = EmpiricalEvidence.NOT_TESTED
    empirical_detail: str = ""


class LinkInfo(BaseModel):
    kind: Literal["direct", "indirect", "none", "unknown"]
    label: str
    mapping_steps: int | None
    shared_identifiers: list[str]
    paths: list[LinkPath]
    notes: list[str]


class PairInfo(BaseModel):
    a: str
    b: str
    link: LinkInfo
    checks: list[Check]


class JoinStep(BaseModel):
    a: str
    b: str
    mapping_steps: int


class Member(BaseModel):
    abbreviation: str
    name: str
    covers: list[str]
    roles: list[RoleHint]


class GraphNode(BaseModel):
    id: str
    label: str
    kind: Literal["dataset", "identifier"]


class GraphEdge(BaseModel):
    source: str
    target: str
    kind: Literal["uses", "mapping"]


class GraphView(BaseModel):
    nodes: list[GraphNode]
    edges: list[GraphEdge]


class Combination(BaseModel):
    id: str
    title: str
    recommendation_type: Literal["single", "combination"] = "combination"
    kind: Literal["direct", "indirect", "none"]
    kind_label: str
    members: list[Member]
    connectivity: str
    join_plan: list[JoinStep]
    max_mapping_steps: int | None
    pairs: list[PairInfo]
    checks: list[Check]
    reasons: list[str]
    limitations: list[str]
    unknowns: list[str]
    graph: GraphView
    is_primary: bool = False
    covered_needs: list[str] = Field(default_factory=list)
    uncovered_needs: list[str] = Field(default_factory=list)
    coverage_status: str = ""
    suitability: SuitabilitySummary = Field(default_factory=SuitabilitySummary)
    compatibility: CompatibilitySummary = Field(default_factory=CompatibilitySummary)


class FurtherDataset(BaseModel):
    abbreviation: str
    name: str
    reason: str


class RecommendationResponse(BaseModel):
    search_mode: Literal["hybrid", "keywords_only", "semantic_only"]
    query_terms: list[str]
    datasets: list[DatasetCard]
    excluded: list[ExcludedDataset]
    primary_recommendation: Combination | None = None
    alternatives: list[Combination] = Field(default_factory=list)
    combinations: list[Combination] = Field(default_factory=list)
    further_datasets: list[FurtherDataset]
    caveats: list[str]
    unknowns: list[str]
    notices: list[str] = Field(default_factory=list)
