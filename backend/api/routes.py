"""HTTP-Routen. Die Geschäftslogik liegt in `backend.services`; hier nur Validierung und Weiterleitung."""

from __future__ import annotations

import logging

from fastapi import APIRouter, HTTPException, Request

from ..container import Services
from ..models.requirements import RequirementProfile
from ..models.results import RecommendationResponse, SearchResponse
from .schemas import (
    AnalyzeRequest, CatalogOptions, HealthResponse, ProfileRequest, SearchRequest,
)

log = logging.getLogger("matchmaking.api")
router = APIRouter(prefix="/api")


def services(request: Request) -> Services:
    return request.app.state.services


@router.get("/health", response_model=HealthResponse)
def health(request: Request) -> HealthResponse:
    s = services(request)
    return HealthResponse(
        status="ok", llm_configured=s.analyzer.llm_configured,
        semantic_search_configured=s.embeddings.configured,
        datasets=len(s.catalog.datasets),
        mapping_pairs=sum(len(v) for v in s.catalog.graph.adj.values()) // 2)


@router.get("/catalog/options", response_model=CatalogOptions)
def catalog_options(request: Request) -> CatalogOptions:
    c = services(request).catalog
    return CatalogOptions(categories=c.categories(), periodicities=c.periodicities(),
                          identifiers=sorted(c.catalog_identifiers), dataset_count=len(c.datasets))


@router.post("/analyze", response_model=RequirementProfile)
def analyze(body: AnalyzeRequest, request: Request) -> RequirementProfile:
    try:
        return services(request).analyzer.analyze(body.question)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.post("/profile/refresh", response_model=RequirementProfile)
def refresh_profile(body: ProfileRequest) -> RequirementProfile:
    """Aktualisiert die Rückfragen nach Nutzeränderungen (Herkunft „vom Nutzer“ wird nicht überschrieben)."""
    return body.profile.refresh_open_questions()


@router.post("/search", response_model=SearchResponse)
def search(body: SearchRequest, request: Request) -> SearchResponse:
    s = services(request)
    outcome = s.search.search(body.profile, body.filters, limit=body.options.top_datasets)
    return SearchResponse(search_mode=outcome.mode, query_terms=outcome.query_terms, datasets=outcome.cards,
                          excluded=outcome.excluded, notices=outcome.notices)


@router.post("/recommend", response_model=RecommendationResponse)
def recommend(body: SearchRequest, request: Request) -> RecommendationResponse:
    return services(request).recommender.recommend(body.profile, body.filters, body.options)
