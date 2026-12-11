# Project Coding Rules (Non-Obvious Only)

- Befehle nur über das venv (Python ≥ 3.11): `.venv/bin/python -m pytest tests -q`, `.venv/bin/python -m evaluation.run_evaluation`, `.venv/bin/streamlit run app.py`. Systempython 3.9 reicht nicht.
- Nach jeder Änderung an `matchmaking/`, `app.py` oder `evaluation/` die Tests ausführen. `tests/test_evaluation_and_leakage.py` bricht, wenn `matchmaking`/`app.py` etwas aus `evaluation` importieren oder Ground-Truth-Dateien referenzieren (Docstrings ausgenommen).
- Katalog-Join immer über `abbreviation` ↔ `Dataset_ID`, case-sensitiv und mit Leerzeichen (`SHS-Base plus`).
- `mapping.json` ist ungerichtet (`IdentifierGraph` legt beide Richtungen an). Identifikatoren nie erfinden: `SYSNR`, `ISIN`, `PATSTAT_CD` nur im Katalog; `BVD_CD`, `DE_BAKISN_CD`, `EUTL_ID`, `SCHUFA_ID` nur im Mapping.
- Fehlendes `end_year` heißt „Ende nicht dokumentiert“ (`TimeSpan.end_status`), nicht „laufend“. Laufend nur über `Requirements.assume_open_end_ongoing`.
- Statuskonstanten und Linktexte aus `matchmaking/models.py` verwenden, nie eigene Strings: `LINK_KEINE` darf nie als „nicht kombinierbar“ formuliert werden; Tests prüfen den Wortlaut.
- Streamlit 1.68: `width="stretch"` statt `use_container_width`. UI-Tests laufen über `streamlit.testing.v1.AppTest` (Widget-Keys `von_{analyse_id}` usw. in `app.py`).
- Testdaten für BM25: Katalogtexte sind englisch, Testbegriffe englisch wählen (`credit`, `bank`), nicht `kredit`.
- Evaluation: Soll nur `Bestätigt (Katalog)`; `EXT-`/`PAPER-` nie Treffer; offene Varianten neutral (aus Ranking entfernen). Lexikon nicht auf die Ground Truth nachjustieren. `evaluation/results/` ist generiert, nach Logikänderungen neu erzeugen.
- `Ground_Truth.xlsx` nie schreiben. Für Änderungen nur `office_read`/`office_edit`, strikt seriell; Sheet `gt_datsets` (Tippfehler) nicht umbenennen, `gt_used_dataset`-Formeln nutzen `$B$2:$B$55`.
- `write_file` benötigt immer den Parameter `path`.
