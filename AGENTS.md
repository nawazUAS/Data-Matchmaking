# AGENTS.md

This file provides guidance to agents when working with code in this repository.

## Projekt und Befehle
- Seminarprojekt (Frankfurt UAS, Gruppe 6): Data-Matchmaking-Prototyp (FastAPI, Vanilla-JS-Frontend, NetworkX, OpenAI optional, eigenes BM25; keine DB/Cloud/Neo4j). Ohne `OPENAI_API_KEY` läuft ein definierter Fallback (Regelanalyse + nur BM25). Doku/UI/Kommentare Deutsch, Code-Bezeichner Englisch. Spalten, Statuswerte und Texte der Daten nicht übersetzen.
- Python ≥ 3.11 nötig (Systempython ist 3.9) → immer `.venv/bin/python` (venv nicht committen):
  - Tests: `.venv/bin/python -m pytest tests -q`; einzeln: `.venv/bin/python -m pytest tests/test_backend_search.py::test_name -q`
  - App: `.venv/bin/python -m backend` (fest `127.0.0.1`, Port über `PORT`, Default 8000); FastAPI liefert `frontend/` mit aus. Key in `.env` (siehe `.env.example`), nie committen.
  - Kein Linter/Formatter/Build konfiguriert. Abhängigkeiten gepinnt (`requirements*.txt`, `requirements.lock.txt`); neue Pakete nur nach Prüfung von Pflege/Schwachstellen (`security.md`). `rank-bm25` bewusst nicht im Einsatz (eigenes `BM25` in `backend/core/search.py`).
- Dokumentation: `docs/KI_ANWENDUNGSVERSTAENDNIS.md` zuerst lesen (Komponenten, Nutzerverlauf, Edge Cases); `docs/ARCHITEKTUR.md`; `docs/KONZEPT.md` (Herkunft jeder Entscheidung: Expertenaussage vs. Ableitung `[D]`; nennt teils alte Pfade `matchmaking/`, Streamlit).

## Code-Stil
- Jedes Modul: deutscher Docstring, dann `from __future__ import annotations`; Typen im Stil `list[dict]`, `X | None`.
- Zwei Modellwelten: `@dataclass` in `backend/core/models.py` (nur Regelanalyse-Fallback), Pydantic in `backend/models/` (API und LLM-Schema). Zwei Dateien heißen `recommendation.py` (`backend/core/` = Fallback, `backend/services/` = aktiv); `backend/core/` importiert nie aus `backend/services|api`.
- Katalogfehler: `CatalogError` (`backend/core/catalog.py`) mit deutscher Meldung, Ursache per `from exc`; ungültige Daten nie still verwerfen.
- Frontend: ES-Module ohne Build; strikte CSP (`backend/main.py`) verbietet Inline-JS/CSS und externe Ressourcen. DOM nur über `frontend/js/dom.js` (`h`/`s`, Textknoten), nie `innerHTML` (ein Test prüft das).
- Tests: OpenAI nie echt aufrufen, kein Netzwerk (`build_services(..., use_openai=False)`, `FakeEmbedder`, `FakeBackend`). `tests/conftest.py`: `catalog`/`searcher` (session-scope, echte Daten, nur lesend), `make_catalog(datasets, edges)`, `raw_dataset(abbr, **overrides)` – Mini-Kataloge statt `data/*.json` ändern. `sys.path`-Setup dort, Importe danach mit `# noqa: E402`. Katalogtexte sind englisch → Suchbegriffe englisch (`credit`, `bank`).

## Architektur-Regeln
- Kein Gesamtscore, keine „beste Kombination“. Rang = nur Suchreihenfolge; RRF-Fusionswert wird nie ausgegeben.
- LLM nur für die Interpretation der Forschungsfrage (`backend/models/llm_schema.py` hat bewusst keine Felder für Datensätze/Identifikatoren/Mappings; strict mode: keine Defaults/Constraints, neue Profilfelder in `backend/models/requirements.py` und im Schema-Spiegel pflegen). Pfade, Suche, Prüfungen deterministisch in Python.
- API-Key nur über `backend/config.py`; nie in Antworten/Logs/Frontend, API-Fehlerdetails nicht an Nutzer durchreichen.
- Nutzerwahl im UI steuert das Backend: Ableitung `AnalyzeRequest.method` (`llm`|`rules`, Streaming über `POST /api/analyze/stream`, NDJSON `preview`/`final`/`error`, nur `final` gilt als Profil) und Suchverfahren `RecommendOptions.search_method` (`bm25`|`embedding`|`hybrid`; ausdrücklich gewähltes `embedding` ohne Key liefert Hinweis statt stillem BM25-Fallback, `search_mode` = `semantic_only`). Logos aus `images/` unter `/images` (Bundesbank-Logo ist WebP). Formularfelder: Gegenstand, Informationen, Zeitraum, Raum; Rückfragen nur dazu (`QUESTION_PRIORITY`).
- Trefferqualität nie als geprüft darstellen (System nicht evaluiert).

## Fachliche Sprachregeln (Tests prüfen den Wortlaut)
- Fehlendes `end_year` = „Ende nicht dokumentiert“ (`TimeSpan.end_status`), **nicht** „laufend“. Laufend nur über `Requirements.assume_open_end_ongoing` bzw. `SearchFilters.assume_open_end_ongoing` (abschaltbar, als Annahme ausgewiesen).
- Status nur aus `backend/models/results.py` (`Status`), Linktexte aus `LABEL_*` in `backend/services/compatibility_engine.py`; keine eigenen Strings. `UNKNOWN` (Katalog schweigt) ≠ `NOT_EVALUATED` (keine Anforderung) ≠ `CONFLICT`; abweichende Einheit/Periodizität = `LIMITED`.
- `LinkInfo.kind == "none"` = „keine dokumentierte Verknüpfungsmöglichkeit anhand der Metadaten erkannt“, nie „nicht kombinierbar“. Fehlende IDs = „nicht dokumentiert“.
- Match Rate, Join-Verlust, Overlap: immer „nicht geprüft“; nichts erfinden/schätzen. Inhaltliche Eignung ≠ Kombinierbarkeit.

## Daten
- `data/datasets.json` (34 Einträge): Schlüssel `abbreviation`, case-sensitiv, mit Leerzeichen (`SHS-Base plus`). Optionale, unregelmäßige Felder: `end_year` (fehlt bei 15), `start_month`/`start_quartal` (alternativ), `end_month`, `url`, `parts`, `requiredRegistration` (fehlt/`null`), `requiredDocuments`, `extra*`.
- `data/mapping.json` (44 Paare): Identifikator-Paare ohne Datensatznamen, ungerichtet (`IdentifierGraph` legt beide Richtungen an). Eine Kante belegt nur, dass eine Mapping-Tabelle existiert. `["RIAD","BAID"]` ist die einzige Verbindung für `BAID`.
- Identifikatoren nie erfinden: nur im Katalog `SYSNR`, `ISIN`, `PATSTAT_CD`; nur im Mapping `BVD_CD`, `DE_BAKISN_CD`, `EUTL_ID`, `SCHUFA_ID`. Ohne Identifikator: `BAKIS-M`, `BAKIS-W`, `PHF`, `FLS`, `BOP-HH`, `RWI-GEO-RED`.

## Kontext und Datenschutz
- `context/Gesprächs-_und_Interviewdokumentation.md` ist die zentrale Wissensbasis. Tags: `[A]` Paraphrase, `[Z]` Zitat, `[G]` Gruppe, `[D]` Ableitung, `[U]` unsicher; `[D]`/`[U]` nie als Aussage des Gesprächspartners wiedergeben. Neue Gespräche gemäß Anhang C; Kapitel 3 nicht umschreiben. Transkriptfehler: „Vista DOM“ = BISTA-DOM. Ignorieren: `~$*`, `.DS_Store`.
- Gesprächsinhalte sind Bundesbank-Interna: nicht außerhalb des Projekts weitergeben. Secrets nie ins Repo.
