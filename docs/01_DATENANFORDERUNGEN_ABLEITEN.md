# Pipeline-Schritt 1: Ableitung strukturierter Datenanforderungen aus Forschungsfragen

Dieses Dokument beschreibt die fachliche Methodik und die technische Implementierung des **ersten Schritts** der *Data-Matchmaking*-Pipeline: Die automatische Analyse und Transformation unstrukturierter Freitext-Forschungsfragen in ein formal typisiertes, editierbares Anforderungsprofil (`RequirementProfile`).

---

## 1. Übersicht und Leitprinzipien

Die Anforderungsanalyse bildet das Bindeglied zwischen der wissenschaftlichen Fragestellung des Forschenden und den nachgelagerten Such- und Empfehlungsdiensten.

```
+-------------------------------------------------------------+
|                      Forschungsfrage                        |
|   (Freitext, max. 2000 Zeichen, z. B. auf Deutsch/Englisch) |
+-------------------------------------------------------------+
                               |
                               v
             +----------------------------------+
             |         Nutzerwahl:              |
             |       `method="llm"`             |
             |            oder                  |
             |      `method="rules"`            |
             +----------------------------------+
                               |
             +-----------------+-----------------+
             |                                   |
             v                                   v
   [LLM-basierte Analyse]              [Regelbasierte Analyse]
   (OpenAI Chat Completions            (Inhaltswörter, Tokenizer,
    mit Structured Outputs /            Regex, Konzeptlexikon
    Pydantic-Schema & Streaming)        `backend/core/lexicon.py`)
             |                                   |
             +-----------------+-----------------+
                               |
                               v
             +-----------------------------------+
             |       Validierung & Bereinigung   |
             |   (Origin, Confidence, Truncation)|
             +-----------------------------------+
                               |
                               v
             +-----------------------------------+
             |       RequirementProfile          |
             |  (editierbar durch den Forschenden|
             |   Rückfragen zu max. 3 Feldern)   |
             +-----------------------------------+
```

### Leitprinzipien der Anforderungsanalyse:
1. **Keine Datensatz-Halluzinationen**: Das Sprachmodell interpretiert *ausschließlich* die Forschungsfrage und deren semantischen Datenbedarf. Es kennt den Bundesbank-Katalog, Datensatznamen, Identifikatoren und Mapping-Tabellen nicht und besitzt dafür keine Felder im Schema.
2. **Deterministische Herkunftskennzeichnung (`Origin`)**: Jedes extrahierte Element wird serverseitig als `explicit` (wörtlich im Fragetext nachweisbar) oder `inferred` (fachlich abgeleitet) klassifiziert.
3. **Konfidenzstufen (`Confidence`)**: `high` (nur bei expliziter Nennung), `medium` (plausible fachliche Ableitung) oder `low` (heuristische Vermutung).
4. **Ausgewiesener Fallback**: Scheitert der LLM-Aufruf (fehlender API-Key, Timeout, Netzwerk- oder Validierungsfehler), schaltet das System transparent auf die regelbasierte Analyse um und weist dies in `notices` und `analysis_mode` aus.
5. **Prompt-Injection-Schutz**: Die Nutzereingabe wird in `<forschungsfrage>`-Tags gekapselt und im System-Prompt strikt als zu analysierendes Datenobjekt deklariert.
6. **Volle Nutzerkontrolle**: Das erzeugte Profil ist ein veränderbarer Vorschlag. Der Forschende kann alle Felder im UI anpassen, bevor die Suche ausgeführt wird.

---

## 2. LLM-basierte Analyse (`OpenAIAnalyzer`)

### 2.1 Modell & Schema-Spiegelung
Die LLM-Analyse nutzt die OpenAI Chat Completions API (`gpt-4o-mini` oder konfiguriertes Modell) mit **Structured Outputs** (`response_format=LLMAnalysis`).

Das Spiegelmodell [`backend/models/llm_schema.py`](backend/models/llm_schema.py:1) definiert das JSON-Schema für den OpenAI Strict Mode:
- **Keine Default-Werte oder Pydantic-Constraints** (vom OpenAI Strict Mode zwingend gefordert).
- **Parallele Pflege**: Neue Profilfelder müssen synchron in [`backend/models/requirements.py`](backend/models/requirements.py:1) und [`backend/models/llm_schema.py`](backend/models/llm_schema.py:1) gepflegt werden.

### 2.2 System-Prompt & Extraktionsregeln
Der System-Prompt ([`backend/services/research_analyzer.py`](backend/services/research_analyzer.py:52)) instruiert das Modell präzise:
- **`required_information`**: Konkrete Variablen und Informationsbedarfe. Jeder Bedarf erhält:
  - `role`: Ökonomisch-methodische Rolle:
    - `dependent`: Zu erklärende Zielgröße (z. B. Unternehmensgewinn, Kreditausfall).
    - `explanatory`: Erklärende / unabhängige Variable (z. B. geldpolitischer Schock, FDI).
    - `control`: Kontroll- und Kovariatenvariable (z. B. Unternehmensgröße, Branche).
    - `context`: Institutioneller oder makroökonomischer Rahmen.
    - `unknown`: Wenn Rolle unklar.
  - `search_terms`: 2–5 englische Fachbegriffe je Bedarf (da die Datensatzbeschreibungen im Metadatenkatalog in englischer Sprache vorliegen).
- **`time_period`**: Start- und Endjahr als Integer; `null`, wenn nicht genannt oder eindeutig ableitbar.
- **`frequency`**: Gewünschte Datenfrequenz aus `Daily`, `Monthly`, `Quarterly`, `Bi-annual`, `Annual`.
- **`observation_units` / `analysis_levels`**: Trennung zwischen Beobachtungsebene (z. B. Banken, Unternehmen, Haushalte) und Analyseebene.
- **`open_questions`**: Maximal 3 präzise Rückfragen, beschränkt auf die wesentlichen Dimensionen `required_information`, `time_period` und `geographic_scope`.

### 2.3 Streaming und Vorschau (`preview_from_snapshot`)
Der Streaming-Endpunkt (`POST /api/analyze/stream`) liefert NDJSON-Events in Echtzeit:
1. `{"type": "preview", "data": {...}}`:
   - Erzeugt über [`preview_from_snapshot`](backend/services/research_analyzer.py:146) mittels `jiter.from_json(..., partial_mode="on")`.
   - Enthält ausschließlich bereits syntaktisch abgeschlossene Einträge (erkennbar am Vorhandensein des nachfolgenden Feldes `origin`).
   - Dient reinen UI-Visualisierungszwecken und wird niemals für Suchen oder Weiterverarbeitungen genutzt.
2. `{"type": "final", "data": {...}}`:
   - Das vollständig übertragene, validierte und bereinigte `RequirementProfile`.

### 2.4 Serverseitige Nachbereinigung (`profile_from_llm`)
Nach dem Empfang der LLM-Antwort führt das Backend eine deterministische Bereinigung durch:
- **Wortstammabgleich für `Origin.EXPLICIT`**: Eine Angabe darf nur dann `explicit` sein, wenn ihr Wortstamm tatsächlich im Text der Forschungsfrage vorkommt (`_origin()`). Andernfalls wird sie auf `inferred` herabgestuft.
- **Konfidenz-Korrektur**: Wenn `origin != explicit`, wird `Confidence.HIGH` automatisch auf `Confidence.MEDIUM` korrigiert.
- **Deduplizierung & Längenbegrenzung**: Begrenzung der Listenlängen (z. B. max. 12 Informationsbedarfe, max. 40 Suchbegriffe, max. 300 Zeichen pro Textfeld).
- **Plausibilisierung von Zeiträumen**: Jahre außerhalb von 1800–2100 oder Endjahre vor Startjahren werden verworfen.

---

## 3. Regelbasierte Analyse (`profile_from_rules`)

Die regelbasierte Analyse ([`backend/core/question_analysis.py`](backend/core/question_analysis.py:1)) arbeitet vollständig lokal, deterministisch und ohne externe API-Abhängigkeiten.

### 3.1 Komponenten & Ablauf:
1. **Tokenisierung & Normalisierung**:
   - Zerlegung in Kleinbuchstaben-Tokens via Regex `[a-zäöüß0-9\-]+`.
   - Filterung von deutschen und englischen Stoppwörtern (`STOPWORDS_DE_EN`) sowie fragespezifischen Füllwörtern (`EXTRA_STOPWORDS`).
2. **Konzeptlexikon (`backend/core/lexicon.py`)**:
   - Vordefinierte volkswirtschaftliche und finanzwirtschaftliche Konzeptknoten (`CONCEPTS`), z. B. `kredit`, `fdi`, `inflation`, `banken`, `zinsen`.
   - Jeder Treffer expandiert in autoritative, englische Fachtermini (`expansion`), die direkt in die Suchbegriffe einfließen.
3. **Trigger-Tabellen**:
   - **Beobachtungseinheiten** (`UNIT_TRIGGERS`): Zuordnung von Begriffen wie „Firma“, „Konzern“ $\to$ `Unternehmen`.
   - **Frequenzen** (`FREQUENCY_TRIGGERS`): Zuordnung von „monatlich“, „quartalsweise“ $\to$ Periodizitäten.
   - **Regionen** (`REGION_TRIGGERS`): Zuordnung von „deutschland“, „eurozone“ $\to$ geografischer Raum.
4. **Zeitraumextraktion (`extract_period`)**:
   - Regex-Erkennung von 4-stelligen Jahreszahlen (`1800`–`2099`).
   - Ausschluss historischer Dekadenmarker (z. B. „1920er“).
   - Erkennung von offenen Zeiträumen bei Signalwörtern wie „ab“, „seit“, „since“.

### 3.2 Ergebnis der Regelanalyse
Alle regelbasiert erzeugten Items erhalten die Herkunft `Origin.INFERRED` und `Confidence.LOW` bzw. `Confidence.MEDIUM`.

---

## 4. Transparenz, Rückfragen und Nutzerschnittstelle

### 4.1 Modus-Transparenz
Das resultierende `RequirementProfile` enthält:
- `analysis_mode`: `"llm"` oder `"rule_based"`.
- `notices`: Liste von Benutzerhinweisen (z. B. Grund für einen Fallback).
- `assumptions`: Dokumentierte Annahmen der Analyse.

### 4.2 Gezielte Rückfragen (`refresh_open_questions`)
Um den Forschenden nicht mit Formularen zu überlasten, generiert das System maximal 3 gezielte Rückfragen (`MAX_OPEN_QUESTIONS = 3`), priorisiert nach:
1. `required_information` (Variablen / Datenbedarf fehlen)
2. `time_period` (Zeitraum unbekannt)
3. `geographic_scope` (Untersuchungsraum unklar)

Alle weiteren Profilfelder (z. B. Beobachtungseinheiten, Frequenz) verbleiben im Datenmodell, werden jedoch nicht als aktive Formularfragen aufgedrängt.
