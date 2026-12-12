# Project Coding Rules (Non-Obvious Only)

- Befehle nur über das venv (Python ≥ 3.11): `.venv/bin/python -m pytest tests -q`, `.venv/bin/python -m backend`. Systempython 3.9 reicht nicht.
- Nach jeder Änderung an `backend/` oder `frontend/` die Tests ausführen.
- Datensatz-Schlüssel ist `abbreviation`, case-sensitiv und mit Leerzeichen (`SHS-Base plus`).
- `mapping.json` ist ungerichtet (`IdentifierGraph` legt beide Richtungen an). Identifikatoren nie erfinden: `SYSNR`, `ISIN`, `PATSTAT_CD` nur im Katalog; `BVD_CD`, `DE_BAKISN_CD`, `EUTL_ID`, `SCHUFA_ID` nur im Mapping.
- Fehlendes `end_year` heißt „Ende nicht dokumentiert“ (`TimeSpan.end_status`), nicht „laufend“. Laufend nur über `Requirements.assume_open_end_ongoing`.
- Backend-Status nur über `backend/models/results.py` (`Status`), Linktexte aus `compatibility_engine.py` (`LABEL_*`), nie eigene Strings: „keine Verknüpfung erkannt“ darf nie als „nicht kombinierbar“ formuliert werden; Tests prüfen den Wortlaut.
- Frontend: CSP erlaubt nur eigene Dateien (kein Inline-JS/CSS, keine CDN). Neue UI-Texte nur per `h()`/Textknoten, nie `innerHTML`. Neue Felder im Profil in `backend/models/requirements.py`, Schema-Spiegel für OpenAI in `llm_schema.py` pflegen (strict mode: keine Defaults/Constraints).
- OpenAI in Tests nie echt aufrufen: Fakes (`FakeBackend`, `FakeEmbedder`) bzw. `build_services(use_openai=False)`.
- Testdaten für Suche: Katalogtexte sind englisch, Testbegriffe englisch wählen (`credit`, `bank`), nicht `kredit`.
- `write_file` benötigt immer den Parameter `path`.
