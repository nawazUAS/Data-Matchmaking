# Data-Matchmaking (MVP)

Seminarprojekt Frankfurt UAS, Gruppe 6. Der Prototyp unterstützt Forschende in Economics und Finance dabei, aus einer Forschungsfrage passende und kombinierbare Datensätze des Bundesbank-Forschungsdatenkatalogs zu finden.

Das System ist eine **Entscheidungsunterstützung auf Basis von Katalog-Metadaten**. Es gibt keinen Gesamtscore und keine „beste Kombination“; die Auswahl trifft der Forschende.

## Funktionen

| Nr. | Funktion | Umsetzung |
|---|---|---|
| 1 | Datenanforderungen aus der Forschungsfrage ableiten | `matchmaking/question_analysis.py` (regelbasiert, Lexikon in `lexicon.py`). Jede Angabe trägt eine Herkunft: abgeleitet, vom Nutzer ergänzt oder noch unbekannt. Offene Punkte erscheinen als Rückfragen. |
| 2 | Datensätze finden und bewerten | `search.py` (BM25 und strukturierte Filter), `assessment.py` (acht Dimensionen mit Status und Begründung, kein Gesamtscore). |
| 3 | Kombinierbarkeit prüfen | `combination.py`. Ebene 1: dokumentierte Verknüpfungsmöglichkeit (direkt, indirekt oder keine erkannt). Ebene 2: Zeit, Periodizität, Einheit, Komplementarität. Ebene 3: empirische Qualität, immer „nicht geprüft“. |
| 4 | Empfehlung | `recommendation.py` und `app.py`: Treffer, Kombinationen, Gründe, Einschränkungen, fehlende Informationen. |

Nicht umgesetzt: Joins auf Rohdaten, Match Rates, Embeddings oder LLM, Bewertung der Variablenverfügbarkeit (der Katalog enthält kein Variablenverzeichnis). Diese Punkte werden in der Ausgabe ausdrücklich als „unbekannt“ bzw. „nicht geprüft“ ausgewiesen.

## Installation

Voraussetzung: Python ≥ 3.11 (Streamlit 1.68 verlangt das).

```bash
python3.13 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
```

`requirements.lock.txt` enthält den genauen Stand aller installierten Pakete.

## Start der Oberfläche

```bash
.venv/bin/streamlit run app.py
```

Der Server bindet nur an `127.0.0.1` (`.streamlit/config.toml`) und ist unter http://127.0.0.1:8501 erreichbar.

## Tests

```bash
.venv/bin/python -m pytest tests -q                                   # alle Tests
.venv/bin/python -m pytest tests/test_combination.py -q               # eine Datei
.venv/bin/python -m pytest tests/test_combination.py::test_direct_link_via_shared_identifier -q   # ein Test
```

Die Tests lesen die echten Dateien aus `data/` nur lesend. `tests/test_evaluation_and_leakage.py` prüft unter anderem, dass `matchmaking` und `app.py` nichts aus `evaluation` importieren und die Ground Truth nicht lesen.

## Evaluation

```bash
.venv/bin/python -m evaluation.run_evaluation
```

Erzeugt in `evaluation/results/`: `evaluation_report.md`, `cases.csv`, `pairs.csv`, `additional_suggestions.csv`. Die Evaluation liest `data/Ground_Truth.xlsx` ausschließlich lesend und getrennt von den Systemeingaben (Eingaben: `gt_cases`, Referenz: `gt_datsets`).

Kernergebnisse (Variante „Forschungsfrage“, 21 wertbare Fälle): Recall@3 / @5 / @10 = 0,60 / 0,77 / 0,89, Zufallsbasis 0,09 / 0,15 / 0,29. Details und Vorbehalte stehen im Bericht und in [`docs/KONZEPT.md`](docs/KONZEPT.md).

## Wichtige Einschränkungen

- **Kein blinder Test.** Das Lexikon wurde nach Kenntnis der Ground Truth geschrieben (Hinweis in `matchmaking/lexicon.py`). Die Ergebnisse sind eine Plausibilitätsmessung, keine unabhängige Validierung. Das Lexikon darf nicht auf die Ground Truth nachjustiert werden.
- Precision und F1 sind nur eine konservative untere Schranke: Zusatzvorschläge können fachlich sinnvoll sein. Die manuelle Einschätzung in `additional_suggestions.csv` ist bewusst leer.
- „Keine dokumentierte Verknüpfungsmöglichkeit anhand der Metadaten erkannt“ heißt **nicht** „nicht kombinierbar“. Sechs Datensätze haben im Katalog keine Identifikatoren.
- Fehlendes `end_year` bedeutet „Ende nicht dokumentiert“, nicht „laufend“. Die Laufend-Annahme ist eine abschaltbare Nutzerannahme in der Oberfläche.
- Eine Kante in `mapping.json` belegt nur, dass eine Mapping-Tabelle existiert, nicht deren Qualität.
- `BISTA-DOM` und `BISTA-MOF` sind anhand der Metadaten kaum unterscheidbar.

## Datenschutz

Die Gesprächsdokumentation in `context/` und die Ground Truth enthalten Bundesbank-Interna und dürfen nicht außerhalb des Projekts weitergegeben werden. Secrets gehören nie ins Repository (`.gitignore`).

## Struktur

```
app.py                  Streamlit-Oberfläche
matchmaking/            Kernlogik (kennt die Ground Truth nicht)
evaluation/             Evaluation gegen data/Ground_Truth.xlsx (nur lesend)
tests/                  pytest
data/                   datasets.json, mapping.json, Ground_Truth.xlsx (nicht verändern)
docs/KONZEPT.md         Konzept, Bewertungslogik, Evaluation, Quellenzuordnung
context/                Gesprächs- und Interviewdokumentation
```
