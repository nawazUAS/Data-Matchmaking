# Project Architecture Rules (Non-Obvious Only)

- Pipeline (umgesetzt): Forschungsfrage → `question_analysis` (Anforderungen mit Herkunft) → `search` (BM25 + Filter) → `assessment` (8 Dimensionen, kein Gesamtscore) → `combination` (Ebene 1 Verknüpfung, Ebene 2 Rahmen, Ebene 3 empirisch = immer „nicht geprüft“) → `recommendation`/`app.py`. Die Entscheidung bleibt beim Forschenden; keine „beste Kombination“.
- Abhängigkeit einseitig: `evaluation` → `matchmaking`, nie umgekehrt. Die Ground Truth darf nicht in die Systemeingabe gelangen (Tests erzwingen das). `CaseInput` enthält nur Eingabespalten.
- Eignung und Kombinierbarkeit strikt trennen. Kombinierbarkeit heißt nur „dokumentierte Verknüpfungsmöglichkeit“ (direkt / indirekt über Mapping / keine erkannt). Keine Joins auf Rohdaten, keine Match Rates, keine erfundenen Identifikatoren.
- K.-o. nur für die zeitliche Abdeckung (`KNOCKOUT_DIMENSIONS`, eigene Ableitung `[D]` aus INT-001/GES-002). Zugangsregeln sind nie K.-o.; Idealfall = voller Zugriff, `availableTo`/`accessType` nur Zusatzinformation.
- Fehlendes `end_year` = „Ende nicht dokumentiert“ → Zeitstatus `UNBEKANNT`. Laufend-Annahme nur ausdrücklich und abschaltbar.
- Fehlende Information ausweisen statt unterstellen: Variablenverzeichnis, räumliche Abdeckung, Füllgrad, Overlap, Match Rate sind im Katalog nicht vorhanden.
- Evaluation: Soll nur `Bestätigt (Katalog)`; `EXT-`/`PAPER-` nicht auffindbar; offene Varianten (BISTA-DOM/-MOF) neutral. Hauptmaß Recall@k (Zufallsbasis mitführen); Precision/F1 nur untere Schranke (Counterfactual-Problem). Ergebnisse sind kein blinder Test; das Lexikon nicht nachjustieren.
- BM25 selbst implementiert und Streamlit gepinnt wegen der 6-Monats-Pflegeregel (`security.md`); keine neuen Pakete ohne Prüfung von Pflege, Lizenz und Schwachstellen. Dienste nur an `127.0.0.1`.
- Katalog hat 34 Datensätze; nicht alle sind über das Mapping verknüpfbar (6 ohne Identifikator).
- Methodik: Design Science Research. Experten-Feedback (Kategorie C) steht noch aus.
