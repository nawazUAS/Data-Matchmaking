# AGENTS.md

This file provides guidance to agents when working with code in this repository.

## Projekt und Befehle
- Seminarprojekt (Frankfurt UAS, Gruppe 6): Data-Matchmaking-MVP (Python, Streamlit, eigenes BM25, regelbasiert, keine LLM-API/DB/Cloud). Sprache: Doku/UI/Kommentare Deutsch, Code-Bezeichner Englisch. Spalten, Statuswerte und Texte der Daten nicht übersetzen.
- Python ≥ 3.11 nötig (Systempython ist 3.9). Es gibt ein venv `.venv/` (nicht committen). Alle Befehle mit `.venv/bin/python`:
  - Tests: `.venv/bin/python -m pytest tests -q`; einzeln: `... pytest tests/test_combination.py::test_name -q`
  - Evaluation: `.venv/bin/python -m evaluation.run_evaluation` (schreibt `evaluation/results/`)
  - UI: `.venv/bin/streamlit run app.py` (nur `127.0.0.1`, siehe `.streamlit/config.toml`)
  - Kein Linter konfiguriert. Abhängigkeiten sind gepinnt (`requirements*.txt`); vor Änderungen Pflege/Schwachstellen prüfen (`security.md`). `openpyxl` und `rank-bm25` sind wegen fehlender Pflege bewusst nicht im Einsatz (eigener `evaluation/xlsx_reader.py`, eigenes `BM25` in `matchmaking/search.py`).
- Dokumentation: `README.md`, `docs/KONZEPT.md` (Herkunft jeder Entscheidung: Expertenaussage vs. eigene Ableitung `[D]`).

## Architektur-Regeln (Tests erzwingen sie)
- `matchmaking/` (Kernlogik) und `app.py` dürfen weder `evaluation` importieren noch die Ground Truth lesen (Leakage-Schutz). `evaluation` importiert `matchmaking`, nie umgekehrt.
- `load_case_inputs` (nur Eingabespalten) und `load_references` (nur Referenz) strikt getrennt halten. `Verwendung`, `Prüfhinweis`, `gt_used_dataset`, `Paper`, `Wer prüft` nie als Systemeingabe verwenden.
- Das Lexikon (`matchmaking/lexicon.py`) wurde nach Kenntnis der Ground Truth geschrieben und darf nicht auf deren Ergebnisse nachjustiert werden. Evaluationsergebnisse nie als „blinder Test“ darstellen.
- Kein Gesamtscore, keine „beste Kombination“. Rang = nur BM25-Suchreihenfolge bzw. Anzeigehilfe.

## Fachliche Sprachregeln
- Fehlendes `end_year` = „Ende nicht dokumentiert“, **nicht** „laufend“. Laufend-Annahme nur über `Requirements.assume_open_end_ongoing` (abschaltbar, wird als Annahme ausgewiesen).
- `UNBEKANNT` (Katalog gibt keine Auskunft) ≠ `NICHT_BEWERTET` (keine Anforderung) ≠ `NICHT_ERFUELLT`.
- `LINK_KEINE` heißt „keine dokumentierte Verknüpfungsmöglichkeit anhand der vorhandenen Metadaten erkannt“, nie „nicht kombinierbar“. Fehlende IDs bedeuten „nicht dokumentiert“, nicht „nicht vorhanden“.
- Empirische Qualität (Match Rate, Join-Verlust, Overlap) ist immer „nicht geprüft“. Nichts erfinden oder schätzen.

## Daten
- `data/datasets.json` (34 Einträge): Schlüssel `abbreviation` (= `Dataset_ID` in `Ground_Truth.xlsx`, case-sensitiv, mit Leerzeichen, z. B. `SHS-Base plus`).
- Optionale Felder, unregelmäßig: `end_year` (fehlt bei 15), `start_month`/`start_quartal` (alternativ), `end_month`, `url`, `parts`, `requiredRegistration` (fehlt/`null`), `requiredDocuments`, `extra*`.
- `data/mapping.json` (44 Paare): ungerichtete Identifikator-Paare, keine Datensatznamen; beide Richtungen aufnehmen. `["RIAD","BAID"]` ist die einzige Verbindung für `BAID`. Eine Kante belegt nur, dass eine Mapping-Tabelle existiert.
  - Nur im Katalog: `SYSNR`, `ISIN`, `PATSTAT_CD`. Nur im Mapping: `BVD_CD`, `DE_BAKISN_CD`, `EUTL_ID`, `SCHUFA_ID`. Sechs Datensätze ohne Identifikator: `BAKIS-M`, `BAKIS-W`, `PHF`, `FLS`, `BOP-HH`, `RWI-GEO-RED`.
- Inhaltliche Eignung ≠ Kombinierbarkeit.

## Ground_Truth.xlsx (nie verändern)
- Änderungen nur mit `office_read`/`office_edit`, Aufrufe strikt seriell (Backup automatisch). Der Evaluationscode liest sie rein lesend per stdlib.
- Sheets: `gt_cases` (22 Fälle), `gt_datsets` (Tippfehler im Namen, nicht umbenennen), `gt_evidence`, `gt_used_dataset` (Formeln `gt_datsets!$B$2:$B$55`), `gt_all_for_prompt`.
- Soll-Treffer nur `Zuordnungsstatus == "Bestätigt (Katalog)"` (42 Zeilen, 21 wertbare Fälle; GT_007 nicht wertbar, 15 Fälle mit ≥ 2 Soll-Datensätzen). `EXT-`/`PAPER-` nie Treffer. Offene Varianten (`PAPER-BISTA` = `BISTA-DOM` oder `BISTA-MOF`) sind neutral und werden aus dem Ranking entfernt.
- `Wer prüft` = Verantwortliche je `GT_ID`. Fremde Prüfhinweise nicht überschreiben.

## Kontextdokumente
- `context/Gesprächs- und Interviewdokumentation.md` ist die zentrale Wissensbasis. Tags: `[A]` Paraphrase, `[Z]` Zitat, `[G]` Gruppe, `[D]` Ableitung, `[U]` unsicher. `[D]`/`[U]` nie als Aussage des Gesprächspartners wiedergeben.
- Neue Gespräche gemäß Anhang C. Einzelgespräche (Kapitel 3) nicht umschreiben. Transkripte enthalten Erkennungsfehler („Vista DOM“ = BISTA-DOM). Ignorieren: `~$*`-Lockfiles, `.DS_Store`.

## Datenschutz
- Gesprächsinhalte und Ground Truth betreffen Bundesbank-Interna: keine Weitergabe außerhalb des Projekts. Secrets nie ins Repo.
