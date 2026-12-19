# Project Coding Rules (Non-Obvious Only)

- Befehle nur über das venv (Python ≥ 3.11): `.venv/bin/python -m pytest tests -q` (einzeln: `... tests/test_backend_search.py::test_keyword_terms_drop_years_and_fillers -q`), `.venv/bin/python -m backend`.
- Datensatz-Schlüssel ist `abbreviation`, case-sensitiv und mit Leerzeichen (`SHS-Base plus`).
- Identifikatoren nie erfinden: `SYSNR`, `ISIN`, `PATSTAT_CD` nur im Katalog; `BVD_CD`, `DE_BAKISN_CD`, `EUTL_ID`, `SCHUFA_ID` nur im Mapping. `mapping.json` ist ungerichtet (`IdentifierGraph` legt beide Richtungen an).
- Fehlendes `end_year` = „Ende nicht dokumentiert“ (`TimeSpan.end_status`), nicht „laufend“. Laufend nur über `Requirements.assume_open_end_ongoing`.
- Status nur aus `backend/models/results.py` (`Status`), Linktexte aus `LABEL_*` in `backend/services/compatibility_engine.py`, nie eigene Strings: „keine Verknüpfung erkannt“ nie als „nicht kombinierbar“ formulieren; Tests prüfen den Wortlaut.
- Frontend: Strikte CSP erlaubt nur eigene Dateien (kein Inline-JS/CSS, kein CDN). UI-Texte nur per `h()`/`s()`/Textknoten, nie `innerHTML`.
- Neue Profilfelder synchron in `backend/models/requirements.py` und im OpenAI-Schema-Spiegel `backend/models/llm_schema.py` pflegen (strict mode: keine Defaults/Constraints).
- `backend/core/recommendation.py` (Fallback) ≠ `backend/services/recommendation.py` (aktiv). `backend/core/` importiert nie aus `services|api`.
- OpenAI in Tests nie echt aufrufen: `FakeBackend`, `FakeEmbedder`, `build_services(use_openai=False)`. Suchbegriffe in Tests englisch (`credit`, `bank`, nicht `kredit`).
- Nutzerwahl steuert das Backend: `AnalyzeRequest.method` (`llm`|`rules`; `rules` ruft nie OpenAI auf) und `RecommendOptions.search_method` (`bm25`|`embedding`|`hybrid`). `embedding` ohne Key/bei Fehler wechselt nie still auf BM25, sondern liefert leere Treffer mit Hinweis. `search_mode` kennt `semantic_only`.
- `POST /api/analyze/stream` liefert NDJSON (`preview`/`final`/`error`). Nur `final` gilt als Profil; `preview` (`preview_from_snapshot`) zeigt nur abgeschlossene Einträge. Frontend: `analyzeStream` in `frontend/js/api.js`.
- `RecommendationResponse`: `primary_recommendation` + `alternatives`; `combinations` ist deren Verkettung (Kompatibilität, UI-Zähler nutzt sie). Unterstützt Einzeldatensätze (`recommendation_type="single"`, `min_set_size=1`) und Kombinationen.
- Rückfragen nur zu `required_information`, `time_period`, `geographic_scope` (`QUESTION_PRIORITY`, max. `MAX_OPEN_QUESTIONS`). Weitere Profilfelder (`observation_units`, `frequency`, …) bleiben im Modell, sind aber nicht im Formular.
- Logos liegen in `images/` und werden unter `/images` ausgeliefert (Bundesbank-Logo ist WebP trotz `.svg` im Namen). Tooltips sind reines CSS (`.help[data-tip]`).
