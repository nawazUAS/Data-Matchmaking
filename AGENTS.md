# AGENTS.md

This file provides guidance to agents when working with code in this repository.

## Commands
- **Environment**: Python ≥ 3.11 required (system Python is 3.9) → always use `.venv/bin/python`.
- **Run App**: `.venv/bin/python -m backend` (binds to `127.0.0.1`, port via `PORT`, default `8000`; serves `frontend/` too). Key in `.env` (see `.env.example`), never commit. Without `OPENAI_API_KEY` a defined fallback runs (rule analysis + BM25 only).
- **Run All Tests**: `.venv/bin/python -m pytest tests -q`
- **Run Single Test**: `.venv/bin/python -m pytest tests/test_backend_search.py::test_keyword_terms_drop_years_and_fillers -q`
- **Build/Lint**: None configured; frontend is native ES modules. Dependencies pinned in `requirements*.txt` (`rank-bm25` deliberately unused: own `BM25` in `backend/core/search.py`).
- **Docs**: read `docs/KI_ANWENDUNGSVERSTAENDNIS.md` first; `docs/KONZEPT.md` still names old paths (`matchmaking/`, Streamlit).

## Code Style & Conventions
- **Modules**: Every module begins with a German docstring, then `from __future__ import annotations`. `tests/conftest.py` sets `sys.path` first, later imports carry `# noqa: E402`. `backend/core/` never imports from `backend/services/` or `backend/api/`.
- **Language**: Code identifiers English; comments, docs, UI strings German. Never translate dataset keys, columns, status values, catalog texts.
- **Types**: Native typing (`list[dict]`, `X | None`).
- **Two model worlds**: `@dataclass` in `backend/core/models.py` (rule-analysis fallback only); Pydantic v2 in `backend/models/` (API + LLM schema). Two files named `recommendation.py`: `backend/core/` = fallback, `backend/services/` = active.
- **Errors**: Raise `CatalogError` (`backend/core/catalog.py`) with German message, chain `from exc`; never silently drop invalid catalog data. API key only via `backend/config.py`; never expose key details, API error details or stack traces to the client.
- **Frontend**: Strict CSP (`backend/main.py`) forbids inline JS/CSS and CDNs. DOM only via `frontend/js/dom.js` (`h()`, `s()`, text nodes); a test fails if any JS contains `innerHTML`.
- **Tests**: Never call live OpenAI (`build_services(..., use_openai=False)`, `FakeEmbedder`, `FakeBackend`). Fixtures in `tests/conftest.py`: `catalog`/`searcher` (session scope, real data, read-only), `make_catalog(datasets, edges)`, `raw_dataset(abbr, **overrides)` – never edit `data/*.json` for tests. Search terms English (`credit`, `bank`); catalog texts are English.

## Domain Rules (tests assert wording)
- **No overall score / "best combination"**: rank = search order only; RRF value never shown; hit quality never presented as verified. Match rate, join loss, overlap: always "nicht geprüft".
- **Missing `end_year`** = „Ende nicht dokumentiert“ (`TimeSpan.end_status`), **never** „laufend“. Ongoing only via `Requirements.assume_open_end_ongoing` / `SearchFilters.assume_open_end_ongoing`.
- **Status/labels**: Status only from `Status` in `backend/models/results.py`, link texts from `LABEL_*` in `backend/services/compatibility_engine.py`; no own strings. `UNKNOWN` (catalog silent) ≠ `NOT_EVALUATED` (no requirement) ≠ `CONFLICT`; differing unit/periodicity = `LIMITED`. `LinkInfo.kind == "none"` = „keine dokumentierte Verknüpfungsmöglichkeit anhand der Metadaten erkannt“, never „nicht kombinierbar“.
- **Identifiers**: Never invent. Only in catalog: `SYSNR`, `ISIN`, `PATSTAT_CD`. Only in mapping: `BVD_CD`, `DE_BAKISN_CD`, `EUTL_ID`, `SCHUFA_ID`. Without identifier: `BAKIS-M`, `BAKIS-W`, `PHF`, `FLS`, `BOP-HH`, `RWI-GEO-RED`. `data/mapping.json` is undirected identifier pairs (`IdentifierGraph` adds both directions), not dataset relations.
- **Dataset key** `abbreviation` is case-sensitive with spaces (`SHS-Base plus`). `end_year` missing in 15 of 34 entries.
- **LLM schema**: `backend/models/llm_schema.py` mirrors `backend/models/requirements.py` (OpenAI strict mode: no defaults/constraints); new profile fields go in both. LLM only interprets the research question; never add dataset/identifier/mapping fields.
- **Recommendation response**: `primary_recommendation` + `alternatives`; `combinations` = both concatenated (kept for compatibility). Supports single datasets (`recommendation_type="single"`, `min_set_size=1`) and combinations (sizes via `min_set_size`/`max_set_size`, count capped by `min(max_combinations, 1 + max_alternatives)`).
- **Privacy**: `context/` interview content is Bundesbank-internal; do not share outside the project.
