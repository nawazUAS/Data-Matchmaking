# Project Documentation Rules (Non-Obvious Only)

- Es gibt jetzt Code: `matchmaking/` (Kernlogik, ohne Kenntnis der Ground Truth), `evaluation/` (liest `data/Ground_Truth.xlsx` nur lesend), `app.py` (Streamlit), `tests/`. Konzept und Herkunft der Entscheidungen: `docs/KONZEPT.md`; Bedienung: `README.md`.
- Daten liegen in `data/` (Katalog, Mapping, Ground Truth), Gespräche in `context/`. Die PDFs/Audio in `context/` sind Rohquellen; kanonisch ist `context/Gesprächs- und Interviewdokumentation.md` (Kapitel 4 = Synthese).
- Aussagen-Tags: `[A]` Paraphrase, `[Z]` Zitat, `[G]` Gruppe, `[D]` Ableitung der Dokumentation, `[U]` unsicher. Nur `[A]`/`[Z]` als Expertenaussage wiedergeben. In `docs/KONZEPT.md` ist je Entscheidung getrennt: Expertenaussage, eigene Ableitung `[D]`, Annahme.
- Transkriptfehler: „Vista DOM“ = BISTA-DOM, „Racket Lineage“ = Record Linkage, „RDSC“/„FDZ“ = FDSZ. RIAD-Langform ist unverifiziert.
- `mapping.json` enthält Identifikator-Paare, keine Datensatzbeziehungen. „Dokumentierte Verknüpfungsmöglichkeit“ ≠ erfolgreicher Join; „keine erkannt“ ≠ „nicht kombinierbar“.
- Evaluationsergebnisse (`evaluation/results/evaluation_report.md`) sind keine blinde Validierung: Das Lexikon wurde nach Kenntnis der Ground Truth geschrieben. Precision/F1 sind nur eine untere Schranke.
- Fehlendes `end_year` = „Ende nicht dokumentiert“, nicht „laufend“.
- Im Ground Truth ist `Wer prüft` die Zuständigkeit pro Fall; `gt_used_dataset` enthält informelle Kommentare.
- Bundesbank dient nur als Anwendungsbeispiel. Ziel ist ein übertragbarer Workflow für Economics/Finance.
