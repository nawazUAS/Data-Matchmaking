# AGENTS.md

This file provides guidance to agents when working with code in this repository.

## Projekt und Befehle
- Seminarprojekt (Frankfurt UAS, Gruppe 6): Data-Matchmaking-Prototyp (Python/FastAPI, Vanilla-JS-Frontend, NetworkX, OpenAI optional für Analyse und Embeddings, eigenes BM25; keine DB/Cloud/Neo4j). Ohne `OPENAI_API_KEY` läuft ein definierter Fallback (Regelanalyse + nur BM25). Sprache: Doku/UI/Kommentare Deutsch, Code-Bezeichner Englisch. Spalten, Statuswerte und Texte der Daten nicht übersetzen.
- Python ≥ 3.11 nötig (Systempython ist 3.9). Es gibt ein venv `.venv/` (nicht committen). Alle Befehle mit `.venv/bin/python`:
  - Tests: `.venv/bin/python -m pytest tests -q`; einzeln: `... pytest tests/test_backend_search.py::test_name -q`
  - App: `.venv/bin/python -m backend` (nur `127.0.0.1:8000`, Port über `PORT`); Frontend wird von FastAPI aus `frontend/` ausgeliefert. Key in `.env` (siehe `.env.example`), nie committen.
  - Kein Linter konfiguriert. Abhängigkeiten sind gepinnt (`requirements*.txt`); vor Änderungen Pflege/Schwachstellen prüfen (`security.md`). `rank-bm25` ist wegen fehlender Pflege bewusst nicht im Einsatz (eigenes `BM25` in `backend/core/search.py`).
- Dokumentation: `README.md`, `docs/ARCHITEKTUR.md` (neues System), `docs/KI_ANWENDUNGSVERSTAENDNIS.md` (Komponenten, Nutzerverlauf, Edge Cases; zuerst lesen), `docs/KONZEPT.md` (Herkunft jeder Entscheidung: Expertenaussage vs. eigene Ableitung `[D]`).

## Code-Stil (aus dem Code abgeleitet, kein Formatter/Linter konfiguriert)
- Jedes Modul beginnt mit Docstring (Deutsch) und `from __future__ import annotations`; Typannotationen im Stil `list[dict]`, `X | None`; Datenmodelle: `@dataclass` in `backend/core/models.py` (nur Regelanalyse-Fallback), Pydantic in `backend/models/` (API und LLM-Schema).
- Fehler im Katalog: `CatalogError` (`backend/core/catalog.py`) mit deutscher Meldung, Ursache per `from exc` verketten; kein stilles Verwerfen ungültiger Daten.
- Frontend: ES-Module ohne Build; strikte CSP (`backend/main.py`) verbietet Inline-Skripte/-Styles und externe Ressourcen. DOM nur über `frontend/js/dom.js` (`h`/`s`, Textknoten), nie `innerHTML` (Test prüft das).
- Tests: OpenAI immer durch Fakes ersetzen (`build_services(..., use_openai=False)`, `FakeEmbedder`, `FakeBackend`); Tests dürfen kein Netzwerk brauchen. `tests/conftest.py` stellt `catalog`/`searcher` (session-scope, echte Daten, nur lesend), `make_catalog(datasets, edges)` und `raw_dataset(abbr, **overrides)` bereit; Mini-Kataloge dafür nutzen statt `data/*.json` zu ändern. `sys.path`-Setup dort, Importe danach mit `# noqa: E402`.

## Architektur-Regeln
- `backend/core/` enthält Katalog-Loader, BM25, Lexikon und regelbasierte Analyse (Fallback); es importiert nie aus `backend/services|api`.
- Kein Gesamtscore, keine „beste Kombination“. Rang = nur Suchreihenfolge bzw. Anzeigehilfe; der RRF-Fusionswert wird nie ausgegeben.
- LLM nur für Interpretation der Forschungsfrage (`backend/models/llm_schema.py` hat bewusst keine Felder für Datensätze/Identifikatoren/Mappings). Pfade, Suche und Prüfungen immer deterministisch in Python. API-Key nur über `backend/config.py` (Umgebung/.env), nie in Antworten, Logs oder Frontend; Fehlerdetails der API nicht an Nutzer durchreichen.
- Das System ist nicht evaluiert; Trefferqualität nie als geprüft darstellen.

## Fachliche Sprachregeln
- Fehlendes `end_year` = „Ende nicht dokumentiert“, **nicht** „laufend“. Laufend-Annahme nur über `Requirements.assume_open_end_ongoing` bzw. `SearchFilters.assume_open_end_ongoing` (abschaltbar, wird als Annahme ausgewiesen).
- `Status.UNKNOWN` (Katalog gibt keine Auskunft) ≠ `NOT_EVALUATED` (keine Anforderung) ≠ `CONFLICT` (`backend/models/results.py`); abweichende Einheit/Periodizität ist `LIMITED`, nicht `CONFLICT`.
- `LinkInfo.kind == "none"` heißt „keine dokumentierte Verknüpfungsmöglichkeit anhand der vorhandenen Metadaten erkannt“, nie „nicht kombinierbar“. Fehlende IDs bedeuten „nicht dokumentiert“, nicht „nicht vorhanden“.
- Empirische Qualität (Match Rate, Join-Verlust, Overlap) ist immer „nicht geprüft“. Nichts erfinden oder schätzen.

## Daten
- `data/datasets.json` (34 Einträge): Schlüssel `abbreviation` (case-sensitiv, mit Leerzeichen, z. B. `SHS-Base plus`).
- Optionale Felder, unregelmäßig: `end_year` (fehlt bei 15), `start_month`/`start_quartal` (alternativ), `end_month`, `url`, `parts`, `requiredRegistration` (fehlt/`null`), `requiredDocuments`, `extra*`.
- `data/mapping.json` (44 Paare): ungerichtete Identifikator-Paare, keine Datensatznamen; beide Richtungen aufnehmen. `["RIAD","BAID"]` ist die einzige Verbindung für `BAID`. Eine Kante belegt nur, dass eine Mapping-Tabelle existiert.
  - Nur im Katalog: `SYSNR`, `ISIN`, `PATSTAT_CD`. Nur im Mapping: `BVD_CD`, `DE_BAKISN_CD`, `EUTL_ID`, `SCHUFA_ID`. Sechs Datensätze ohne Identifikator: `BAKIS-M`, `BAKIS-W`, `PHF`, `FLS`, `BOP-HH`, `RWI-GEO-RED`.
- Inhaltliche Eignung ≠ Kombinierbarkeit.

## Kontextdokumente
- `context/Gesprächs-_und_Interviewdokumentation.md` ist die zentrale Wissensbasis. Tags: `[A]` Paraphrase, `[Z]` Zitat, `[G]` Gruppe, `[D]` Ableitung, `[U]` unsicher. `[D]`/`[U]` nie als Aussage des Gesprächspartners wiedergeben.
- Neue Gespräche gemäß Anhang C. Einzelgespräche (Kapitel 3) nicht umschreiben. Transkripte enthalten Erkennungsfehler („Vista DOM“ = BISTA-DOM). Ignorieren: `~$*`-Lockfiles, `.DS_Store`.

## Datenschutz
- Gesprächsinhalte betreffen Bundesbank-Interna: keine Weitergabe außerhalb des Projekts. Secrets nie ins Repo.
