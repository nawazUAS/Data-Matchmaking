# Project Architecture Rules (Non-Obvious Only)

- Pipeline: Forschungsfrage → `research_analyzer` (OpenAI oder Regeln) → editierbares `RequirementProfile` → `dataset_search` (BM25 + Embeddings, RRF, Filter) → `compatibility_engine` (NetworkX: `ds:`/`id:`-Knoten, `uses`/`mapping`-Kanten) → `recommendation`. Die Entscheidung bleibt beim Forschenden; keine „beste Kombination“, kein Gesamtscore.
- Hybride Fallbacks sind Pflicht: ohne Key/API-Fehler `keywords_only` und Regelanalyse, ausgewiesen in `search_mode`/`notices`. Embedding-Fehler lösen 60 s Backoff aus (`EmbeddingIndex`).
- Eignung und Kombinierbarkeit strikt trennen. Kombinierbarkeit heißt nur „dokumentierte Verknüpfungsmöglichkeit“ (direkt / indirekt über Mapping / keine erkannt). Keine Joins auf Rohdaten, keine Match Rates, keine erfundenen Identifikatoren.
- K.-o. nur für die zeitliche Abdeckung (`KNOCKOUT_DIMENSIONS`, eigene Ableitung `[D]` aus INT-001/GES-002). Zugangsregeln sind nie K.-o.; Idealfall = voller Zugriff, `availableTo`/`accessType` nur Zusatzinformation.
- Fehlendes `end_year` = „Ende nicht dokumentiert“ → Zeitstatus `UNBEKANNT`. Laufend-Annahme nur ausdrücklich und abschaltbar.
- Fehlende Information ausweisen statt unterstellen: Variablenverzeichnis, räumliche Abdeckung, Füllgrad, Overlap, Match Rate sind im Katalog nicht vorhanden.
- BM25 selbst implementiert (`backend/core/search.py`) wegen der 6-Monats-Pflegeregel (`security.md`); alle Pakete gepinnt und mit `pip-audit` geprüft, neue nur nach Prüfung von Pflege, Lizenz und Schwachstellen. Dienste nur an `127.0.0.1`.
- Erweiterung um weitere Kataloge (Destatis, Eurostat, IAB): über zusätzliche Loader mit den Feldern von `Dataset`; Embedding-Cache und Graph entstehen aus dem Katalog. Mengen aus 3 Datensätzen sind in der Engine vorhanden (`max_set_size`), die UI nutzt zunächst 2.
- Katalog hat 34 Datensätze; nicht alle sind über das Mapping verknüpfbar (6 ohne Identifikator).
- Methodik: Design Science Research. Experten-Feedback (Kategorie C) steht noch aus.
