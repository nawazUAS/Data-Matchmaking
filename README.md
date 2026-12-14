# Data-Matchmaking

Seminarprojekt Frankfurt UAS, Gruppe 6. Die Anwendung führt Forschende in Economics und Finance von einer **Forschungsfrage** zu **geeigneten Datensätzen** des Bundesbank-Forschungsdatenkatalogs und zu einer **begründeten Hauptempfehlung für eine gemeinsame Datengrundlage** (2 bis 3 Datensätze, dokumentiert verknüpfbar) mit Alternativen und transparent ausgewiesenem Bedarfsabdeckungsstatus.

Das System ist eine **Entscheidungsunterstützung auf Basis von Katalog-Metadaten**. Es gibt keinen Gesamtscore und keine „beste Kombination“; die Auswahl der Datengrundlage trifft der Forschende.

## Workflow

1. **Frage**: „Was möchtest du erforschen?“ – Forschungsfrage in natürlicher Sprache.
2. **Datenbedarf**: Du wählst die Methode zur Ableitung (LLM-basiert mit Streaming oder regelbasiert). Das Profil enthält Forschungsgegenstand, benötigte Informationen, Zeitraum und geografische Abdeckung; alle Angaben sind editierbar und keine blockiert die Suche. Fehlendes wird als gezielte Rückfrage (höchstens drei) angeboten.
3. **Datensätze**: Suchverfahren nach Wahl (BM25, Embedding oder Kombiniert = BM25 + Embeddings) mit Begründung, Zeitraum, Identifikatoren, Zugang und Prüfstatus je Datensatz.
4. **Verknüpfungen**: Direkte und indirekte Verknüpfungspfade (inklusive mehrstufiger Ketten) der vorgeschlagenen Datengrundlagen mit Graphdarstellung, zeitlichen und strukturellen Einschränkungen.
5. **Empfehlung**: Überschaubare Vorschläge mit Begründung, Einschränkungen und offenen Informationen; weitere relevante Datensätze ohne dokumentierte Verknüpfung bleiben sichtbar (nicht ausgeschlossen).

Änderungen im Datenbedarf lassen sich jederzeit vornehmen; die Suche wird dann erneut ausgeführt.

## Installation und Start

Voraussetzung: Python ≥ 3.11.

```bash
python3.13 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt     # nur Laufzeit: requirements.txt
cp .env.example .env                                 # optional: OPENAI_API_KEY eintragen
.venv/bin/python -m backend                          # http://127.0.0.1:8000
```

Der Server bindet ausschließlich an `127.0.0.1` (Port über `PORT` änderbar). `requirements.lock.txt` enthält den vollständigen, auf Schwachstellen geprüften Stand aller Pakete.

### OpenAI-API konfigurieren

| Variable | Bedeutung | Standard |
|---|---|---|
| `OPENAI_API_KEY` | Key für Forschungsfragenanalyse und Embeddings | – (nicht gesetzt) |
| `OPENAI_MODEL` | Modell für die Analyse (Structured Outputs) | `gpt-4.1-mini` |
| `OPENAI_EMBEDDING_MODEL` | Embedding-Modell | `text-embedding-3-small` |

Der Key wird nur serverseitig aus der Umgebung oder der lokalen `.env` gelesen (`backend/config.py`). Er wird nie an das Frontend ausgeliefert, nie geloggt und `.env` steht in der `.gitignore`.

**Ohne Key** funktioniert die Anwendung mit definiertem Fallback: regelbasierte Analyse (`backend/core/question_analysis.py`) und reine BM25-Suche. Die Oberfläche zeigt das an (Statusleiste und Hinweise). Fällt die API zur Laufzeit aus, greift derselbe Fallback; Fehlerdetails werden nicht an den Nutzer weitergegeben.

An OpenAI werden gesendet: die Forschungsfrage (Analyse), der abgeleitete Anforderungstext (Embedding der Suchanfrage) und die Katalogtexte (Name, Kategorie, Teilbestände) einmalig für die Dataset-Vektoren (lokal in `.cache/` zwischengespeichert).

## Tests

```bash
.venv/bin/python -m pytest tests -q                                              # alle Tests (kein Netzwerk, kein API-Key nötig)
.venv/bin/python -m pytest tests/test_backend_search.py -q                       # eine Datei
.venv/bin/python -m pytest tests/test_backend_search.py::test_fusion_ranks_items_found_by_both_methods_first -q   # ein Test
```

OpenAI wird in Tests durch Fakes ersetzt. Die Tests lesen `data/` nur lesend.

## Architektur (Kurzfassung)

```
frontend/               HTML, CSS, Vanilla-JS (ES-Module, keine Build-Pipeline, kein Inline-Code wegen CSP)
backend/
  main.py, __main__.py  FastAPI-App, Security-Header, Start (127.0.0.1)
  api/                  Routen und Schemas (nur Validierung und Weiterleitung)
  models/               Pydantic: Anforderungsprofil, LLM-Schema, Optionen, Ergebnisse
  services/
    research_analyzer.py   Forschungsfrage -> Profil (OpenAI Structured Outputs, Regel-Fallback)
    embeddings.py          Embedding-Index mit lokalem Cache und Backoff
    dataset_search.py      BM25 + Embeddings, Fusion (RRF), strukturierte Filter, Begründungen
    metadata_checks.py     Zeit, Frequenz, Einheit, Raum: deterministische Prüfungen
    compatibility_engine.py  NetworkX-Graph, direkte/indirekte Pfade, Join-Plan
    recommendation.py      Hauptempfehlung, Alternativen und Einzeldatensätze (Relevanz, Eignung, Kombinierbarkeit getrennt)
  container.py, config.py  Verdrahtung und Konfiguration
  core/                  Katalog-Loader, BM25, Lexikon, regelbasierte Analyse (Fallback ohne OpenAI)
tests/                  pytest
data/                   datasets.json, mapping.json (nicht verändern)
docs/                   ARCHITEKTUR.md, KI_ANWENDUNGSVERSTAENDNIS.md, KONZEPT.md (Konzept, Bewertungslogik)
context/                Gesprächs- und Interviewdokumentation
```

Details: [`docs/ARCHITEKTUR.md`](docs/ARCHITEKTUR.md). Ausführliches Anwendungsverständnis (Komponenten, Nutzerverlauf, Edge Cases): [`docs/KI_ANWENDUNGSVERSTAENDNIS.md`](docs/KI_ANWENDUNGSVERSTAENDNIS.md). Fachliche Herkunft der Entscheidungen: [`docs/KONZEPT.md`](docs/KONZEPT.md).

## Wichtige Einschränkungen

- **Nur Metadaten.** Es werden keine Rohdaten verknüpft und keine Match Rates, Overlaps oder Missing-Value-Raten berechnet; sie sind immer „nicht geprüft“.
- „Keine dokumentierte Verknüpfungsmöglichkeit anhand der Metadaten erkannt“ heißt **nicht** „nicht kombinierbar“. Sechs Datensätze haben im Katalog keine Identifikatoren.
- Fehlendes `end_year` bedeutet „Ende nicht dokumentiert“, nicht „laufend“. Die Laufend-Annahme ist eine abschaltbare, ausgewiesene Nutzerannahme.
- Eine Kante in `mapping.json` belegt nur, dass eine Mapping-Tabelle existiert, nicht deren Qualität. Längere Ketten sind nicht unmöglich, aber mit mehr Unsicherheit verbunden.
- Der Katalog enthält kein Variablenverzeichnis, keine Beobachtungseinheit und keine räumliche Abdeckung. Die Einheit wird nur heuristisch aus `category` abgeleitet; Variablen- und Raumverfügbarkeit sind „unbekannt“.
- `BISTA-DOM` und `BISTA-MOF` sind anhand der Metadaten kaum unterscheidbar und werden nicht miteinander kombiniert.
- Das System wurde nicht gegen eine Referenz evaluiert; die Trefferqualität ist nicht geprüft.

## Datenschutz

Die Gesprächsdokumentation in `context/` enthält Bundesbank-Interna und dürfen nicht außerhalb des Projekts weitergegeben werden. An OpenAI gehen nur Forschungsfrage, abgeleitete Anforderungen und Katalogtexte und keine Gesprächsinhalte. Secrets gehören nie ins Repository.
