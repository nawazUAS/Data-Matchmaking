"""API-Schemas (Request/Response) der HTTP-Schnittstelle."""

from __future__ import annotations

from typing import Annotated

from pydantic import BaseModel, Field, StringConstraints

from ..models.options import RecommendOptions, SearchFilters
from ..models.requirements import RequirementProfile


class AnalyzeRequest(BaseModel):
    question: Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=2000)]


class ProfileRequest(BaseModel):
    profile: RequirementProfile


class SearchRequest(BaseModel):
    profile: RequirementProfile
    filters: SearchFilters = Field(default_factory=SearchFilters)
    options: RecommendOptions = Field(default_factory=RecommendOptions)


class HealthResponse(BaseModel):
    status: str
    llm_configured: bool
    semantic_search_configured: bool
    datasets: int
    mapping_pairs: int


class CatalogOptions(BaseModel):
    categories: list[str]
    periodicities: list[str]
    identifiers: list[str]
    dataset_count: int
