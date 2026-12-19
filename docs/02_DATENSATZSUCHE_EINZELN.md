# Pipeline-Schritt 2: Suche, Filterung und Bewertung von Einzeldatensätzen

Dieses Dokument beschreibt die Verfahren zur Suche, Vorfilterung, Relevanzbewertung und Einzelempfehlung von Datensätzen im **zweiten Schritt** der *Data-Matchmaking*-Pipeline.

---

## 1. Übersicht und Datenfluss

Die Datensatzsuche ([`backend/services/dataset_search.py`](backend/services/dataset_search.py:1)) ermittelt aus dem Anforderungsprofil eine geordnete Liste relevanter Einzeldatensätze aus dem Bundesbank-Forschungsdatenkatalog (34 Datensätze).

```
   +-----------------------------------------------------------+
   |                  RequirementProfile                       |
   | (Suchbegriffe, Informationsbedarfe, Rollen, Zeit, Filter) |
   +-----------------------------------------------------------+
                                |
                                v
   +-----------------------------------------------------------+
   |            1. Strukturierte Vorfilterung                  |
   | (Kategorien, Frequenzen, Identifikatoren, Zeitfenster)    |
   | -> Ausgeschlossene Datensätze in `excluded` mit Grund     |
   +-----------------------------------------------------------+
                                |
                                v
             +------------------+------------------+
             |                                     |
             v                                     v
   +-------------------+                 +-------------------+
   |   2a. BM25-Suche  |                 | 2b. Embedding     |
   | (Exakte Terme,    |                 | (Semantische      |
   |  Katalogfelder,   |                 |  Vektornähe,      |
   |  IDF/TF-Scoring)  |                 |  Cosine-Sim)      |
   +-------------------+                 +-------------------+
             |                                     |
             +------------------+------------------+
                                |
                                v
   +-----------------------------------------------------------+
   |            3. Reciprocal Rank Fusion (RRF, k=60)          |
   |     Fusion der Ränge zur rein relativen Sortierung        |
   +-----------------------------------------------------------+
                                |
                                v
   +-----------------------------------------------------------+
   |            4. Bedarfs- und Rollen-Matching                |
   | (Prüfung, welche Informationsbedarfe ein Datensatz deckt) |
   +-----------------------------------------------------------+
                                |
                                v
   +-----------------------------------------------------------+
   |            5. Deterministische Metadatenprüfungen         |
   | (Zeit, Periodizität, Einheit, Geografie, IDs, Variablen)  |
   +-----------------------------------------------------------+
                                |
                                v
   +-----------------------------------------------------------+
   |                     DatasetCard                           |
   | (Relevanzbegründung, Abdeckung, Rollenhinweise, Checks)   |
   +-----------------------------------------------------------+
```

---

## 2. Suchbegriff-Generierung (`build_keyword_terms`)

Zur Formulierung der Suchanfrage werden deutsche und englische Terme aus mehreren Profilquellen zusammengeführt und normalisiert:
1. **Profilbegriffe & Synonyme**: `profile.search_terms` und `profile.synonyms`.
2. **Informationsbedarfe**: `need.text` sowie spezifische `need.search_terms` je Bedarf.
3. **Forschungsgegenstände**: `profile.research_subjects`.
4. **Konzeptlexikon-Expansion**: Automatische Übersetzung deutscher ökonomischer Begriffe in englische Katalog-Deskriptoren über [`concept_terms`](backend/services/research_analyzer.py:365).
5. **Katalogkürzel-Erkennung**: Wird ein offizielles Kürzel (z. B. `MiDi`, `AUSTA`, `BISTA-DOM`) im Fragetext erwähnt, wird es exakt in die Termliste aufgenommen.
6. **Beobachtungseinheiten**: Rückübersetzung gewünschter Einheiten (z. B. `Unternehmen` $\to$ `Enterprises`).

### Normalisierung (`_tokens`):
- Filterung von Zahlen (Jahreszahlen sind Filter, keine Textsuchbegriffe).
- Entfernung von Stopp- und Füllwörtern (`STOPWORDS_DE_EN`, `EXTRA_STOPWORDS`).

---

## 3. Suchverfahren und Fusionslogik

Der Nutzer kann das Suchverfahren über `SearchMethod` (`bm25`, `embedding`, `hybrid`) steuern:

### 3.1 BM25 (`backend/core/search.py`)
- Eigene, schlanke Implementierung des Okapi-BM25-Algorithmus ($k_1=1.5, b=0.75$).
- **Suchraum pro Datensatz**: Name, Kategorie, Kurzbeschreibung und Beschreibungen aller Teilbestände (`parts`).
- **Sicherheitskonform**: Keine externe, ungepflegte Abhängigkeit (gemäß Sicherheitsregelwerk).

### 3.2 Semantische Suche (`EmbeddingIndex`)
- Erzeugt Vektoreinbettungen via `text-embedding-3-small`.
- Berechnet Cosine Similarity zwischen der aggregierten Profilanfrage und den vorab gecachten Datensatz-Einbettungen.
- **Caching**: Persistente Speicherung der Embeddings in SQLite (`.cache/embeddings.db`).
- **Ausfallsicherheit**: Schlägt die API fehl oder fehlt der Key, wechselt das System bei explizit gewählter Vektorsuche nie still auf BM25, sondern liefert leere Treffer mit transparentem Hinweis. Bei Fehlern tritt ein 60-Sekunden-Backoff in Kraft.

### 3.3 Reciprocal Rank Fusion (RRF)
Im Standardmodus (`hybrid`) werden die Ränge beider Verfahren fusioniert:

$$\text{RRF-Score}(d) = \sum_{m \in \{\text{BM25}, \text{Embedding}\}} \frac{1}{k + r_m(d)} \quad \text{mit } k = 60$$

**Wichtige Eigenschaft**: Der RRF-Wert dient ausschließlich der internen Sortierung. Er wird im UI **nie als Prozentwert oder Gesamtscore angezeigt**, um keinen falschen Eindruck eines quantitativ geprüften Qualitätsurteils zu erwecken.

---

## 4. Strukturierte Vorfilterung & K.-o.-Kriterien

Vor der Textsuche filtert `_filter` die Datensätze deterministisch:
- **Kategorien & Periodizitäten**: Abgleich mit Auswahllisten.
- **Identifikatoren**: Erfordert das Vorhandensein bestimmter Identifier im Katalog.
- **Zeitfilter (K.-o.-Kriterium)**:
  - Liegt der gewünschte Zeitraum vollständig außerhalb der dokumentierten Datensatzlaufzeit, wird der Datensatz hart ausgeschlossen.
  - **Behandlung fehlender Endjahre**: Bei 15 von 34 Datensätzen fehlt im Katalog das `end_year`. Dies bedeutet formal „Ende nicht dokumentiert“ (`TimeSpan.end_status`), **nicht** „laufend“. Nur wenn der Nutzer die Option `assume_open_end_ongoing=True` wählt, wird das fehlende Endjahr als bis heute reichend interpretiert.

---

## 5. Relevanzkarten (`DatasetCard`) & Einzelbewertung

Für jeden Treffer wird eine Relevanzkarte erstellt:

### 5.1 Bedarfsabdeckung (`_coverage`)
Das System prüft je Informationsbedarf (`InformationNeed`), ob ein Datensatz als Quelle infrage kommt:
- **BM25-Bedarfssuche**: Ein Datensatz deckt einen Bedarf ab, wenn sein BM25-Score mindestens $50\,\%$ des Maximalscores für diesen Bedarf erreicht (`COVER_BM25_REL = 0.5`).
- **Semantische Bedarfssuche**: Ergänzung durch die Top-3 semantischen Treffer für diesen spezifischen Bedarf (`COVER_SEMANTIC_TOP = 3`).

### 5.2 Rollenzuordnung (`_roles`)
Wurde im Anforderungsprofil eine methodische Rolle für einen Bedarf definiert (`dependent`, `explanatory`, `control`, `context`), wird diese Rolle an den Datensatz propagiert (`RoleHint`).

### 5.3 Deterministische Metadatenprüfungen (`metadata_checks.py`)
Jeder Datensatz wird nach 6 Dimensionen geprüft und erhält einen Ampelstatus (`OK`, `LIMITED`, `UNKNOWN`, `CONFLICT`):
1. **`time`**: Zeitliche Überdeckung.
2. **`frequency`**: Übereinstimmung der Frequenz (z. B. Quartalsdaten vs. Jahresdaten $\to$ `LIMITED`).
3. **`unit`**: Passung der Beobachtungseinheit (heuristisch aus Kategorie abgeleitet, als solche gekennzeichnet).
4. **`geography`**: Status immer `UNKNOWN`, da räumliche Abdeckung im Katalog nicht strukturiert vorliegt.
5. **`identifier`**: Verfügbarkeit dokumentierter Identifikatoren (`SYSNR`, `ISIN`, `PATSTAT_CD` etc.).
6. **`variables`**: Variablenverzeichnis (im Katalog nicht vorhanden $\to$ Hinweis).

---

## 6. Ausgabe als Einzelempfehlung (`recommendation_type="single"`)

Erfüllt ein einzelner Datensatz die Anforderungen der Forschungsfrage eigenständig, kann er in Schritt 3 als eigenständige Hauptempfehlung ausgegeben werden:
- **Titel**: `Hauptempfehlung – <Kürzel>` (z. B. *Hauptempfehlung – AUSTA*).
- **Lead-Reason**: Expliziter Hinweis auf Parzimonie:
  > *„Als Hauptempfehlung priorisiert: Deckt alle X dokumentierten Informationsbedarfe der Forschungsfrage eigenständig ab (keine Verknüpfung mit weiteren Datensätzen erforderlich).“*
- **Transparenz**:
  - `covered_needs`: Liste der belegten Bedarfe.
  - `uncovered_needs`: Explizit ausgewiesene offene Bedarfe.
  - `coverage_status`: Vollständige, teilweise oder nicht belegte Abdeckung.
  - Kein Verknüpfungsgraph (GraphView enthält nur den Einzelknoten).
