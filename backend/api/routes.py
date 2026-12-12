"""HTTP-Routen. Die Geschäftslogik liegt in `backend.services`; hier nur Validierung und Weiterleitung."""

from __future__ import annotations

import json
import logging
from collections.abc import Iterator

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import StreamingResponse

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
        return services(request).analyzer.analyze(body.question, body.method)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.post("/analyze/stream")
def analyze_stream(body: AnalyzeRequest, request: Request) -> StreamingResponse:
    """Streamt die Ableitung als NDJSON: `preview` (nur Anzeige, unvollständig) und genau ein `final` (Profil).

    Vorschau-Zeilen sind kein Anforderungsprofil. Nur `final` ist ein vollständig validiertes Profil.
    """
    analyzer = services(request).analyzer

    def lines() -> Iterator[str]:
        try:
            for kind, payload in analyzer.analyze_stream(body.question, body.method):
                data = payload.model_dump(mode="json") if kind == "final" else payload
                yield json.dumps({"type": kind, "data": data}, ensure_ascii=False) + "\n"
        except Exception as exc:  # keine Details an den Nutzer; Ursache nur im Log
            log.error("Streaming-Analyse fehlgeschlagen (%s)", type(exc).__name__, exc_info=True)
            yield json.dumps({"type": "error", "detail": "Die Analyse ist fehlgeschlagen. Bitte erneut versuchen."}) + "\n"

    return StreamingResponse(lines(), media_type="application/x-ndjson",
                             headers={"Cache-Control": "no-store", "X-Accel-Buffering": "no"})


@router.post("/profile/refresh", response_model=RequirementProfile)
def refresh_profile(body: ProfileRequest) -> RequirementProfile:
    """Aktualisiert die Rückfragen nach Nutzeränderungen (Herkunft „vom Nutzer“ wird nicht überschrieben)."""
    return body.profile.refresh_open_questions()


@router.post("/search", response_model=SearchResponse)
def search(body: SearchRequest, request: Request) -> SearchResponse:
    s = services(request)
    outcome = s.search.search(body.profile, body.filters, limit=body.options.top_datasets,
                              method=body.options.search_method)
    return SearchResponse(search_mode=outcome.mode, query_terms=outcome.query_terms, datasets=outcome.cards,
                          excluded=outcome.excluded, notices=outcome.notices)


@router.post("/recommend", response_model=RecommendationResponse)
def recommend(body: SearchRequest, request: Request) -> RecommendationResponse:
    return services(request).recommender.recommend(body.profile, body.filters, body.options)
