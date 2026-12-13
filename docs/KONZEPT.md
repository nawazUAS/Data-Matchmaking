# Konzept und Dokumentation: Data-Matchmaking (MVP)

Stand: 10.12.2026 · Seminarprojekt Frankfurt UAS, Gruppe 6

Dieses Dokument beschreibt Architektur, Bewertungslogik, Evaluation und die Herkunft der Entwurfsentscheidungen. Es unterscheidet durchgängig zwischen

- **Expertenaussage** (aus der Gesprächsdokumentation `context/Gesprächs-_und_Interviewdokumentation.md`, Kennzeichnung `[A]`/`[Z]`),
- **eigener Ableitung** (`[D]`: Entscheidung der Projektgruppe bzw. des Entwicklers, von niemandem so gesagt),
- **Annahme** (im Prototyp ausdrücklich getroffen und in der Ausgabe als solche ausgewiesen).

## 1. Ziel und Abgrenzung

Aus einer Forschungsfrage werden Datenanforderungen abgeleitet, passende Datensätze aus `data/datasets.json` gefunden, je Dimension bewertet und auf dokumentierte Kombinierbarkeit anhand der Metadaten und `data/mapping.json` geprüft. Die Ausgabe nennt Gründe, Einschränkungen und fehlende Informationen. Die Entscheidung bleibt beim Forschenden.

**Bewusst nicht Teil des MVP:** Joins auf Rohdaten, Match Rates, Embeddings oder LLM-Aufrufe, Datenbank, Cloud, Bewertung einzelner Variablen, ein Gesamtscore, eine „beste Kombination“.

Stack der Vorversion (Stand dieses Dokuments): Python ≥ 3.11, JSON, BM25 (eigene Implementierung) und regelbasierte Logik. Die Oberfläche wurde inzwischen durch FastAPI + Vanilla-JS ersetzt, die Pipeline um OpenAI, Embeddings und NetworkX erweitert; siehe [`ARCHITEKTUR.md`](ARCHITEKTUR.md). Alles läuft lokal an `127.0.0.1`.

## 2. Architektur

```mermaid
flowchart LR
    Q[Forschungsfrage] --> F1[Funktion 1<br/>question_analysis]
    F1 --> R[Requirements<br/>mit Herkunft]
    R --> F2a[Funktion 2a<br/>search: BM25 + Filter]
    CAT[(datasets.json)] --> F2a
    F2a --> F2b[Funktion 2b<br/>assessment: 8 Dimensionen]
    F2b --> F3[Funktion 3<br/>combination]
    MAP[(mapping.json)] --> F3
    F3 --> F4[Funktion 4<br/>recommendation + app.py]
    F4 --> OUT[Treffer, Kombinationen,<br/>Einschränkungen, fehlende Infos]
    GT[(Ground_Truth.xlsx)] -.nur lesend.-> EV[evaluation/]
    EV -.ruft auf.-> F4
```

| Modul | Aufgabe |
|---|---|
| `matchmaking/catalog.py` | Laden und Validieren; `TimeSpan` mit `end_status`; ungerichteter `IdentifierGraph` |
| `matchmaking/lexicon.py` | Konzeptlexikon (deutsch → englische Suchbegriffe), Trigger für Einheit, Frequenz, Region |
| `matchmaking/question_analysis.py` | Funktion 1: Anforderungen ableiten, Nutzerangaben übernehmen, Rückfragen |
| `matchmaking/search.py` | Funktion 2a: BM25 (Okapi, Lucene-IDF) und strukturierte Filter |
| `matchmaking/assessment.py` | Funktion 2b: Status je Dimension mit Begründung und Annahme |
| `matchmaking/combination.py` | Funktion 3: Verknüpfung (Ebene 1), Zeit und Struktur (Ebene 2), Empirik (Ebene 3) |
| `matchmaking/recommendation.py` | Funktion 4: Zusammenführung, Hinweise, fehlende Informationen |
| `evaluation/` | getrennte Evaluation gegen die Ground Truth (nur lesend) |

Die Abhängigkeit ist einseitig: `evaluation` importiert `matchmaking`, nie umgekehrt. Ein Test (`tests/test_evaluation_and_leakage.py`) erzwingt das und prüft zusätzlich, dass der Code in `matchmaking/` keine Ground-Truth-Datei referenziert.

## 3. Funktionen und Bewertungslogik

### 3.1 Funktion 1: Datenanforderungen

Die Frage wird regelbasiert in sechs Angaben zerlegt: Themenbereich, benötigte Variablen, Beobachtungseinheit, Zeitraum, zeitliche Auflösung, Untersuchungsraum. Jede Angabe trägt eine Herkunft: *aus Forschungsfrage abgeleitet*, *vom Nutzer ergänzt* oder *noch unbekannt*. Für unbekannte Angaben erzeugt `open_questions` gezielte Rückfragen. Der Nutzer kann alle Felder überschreiben; ein bestätigter abgeleiteter Wert behält die Herkunft „abgeleitet“. Die Extraktion ist unscharf und kann Fehler machen, deshalb ist sie immer sichtbar und änderbar.

Zusätzlich gibt es zwei Konfigurationsannahmen, die nicht Teil der Frage sind: den Zugangsmodus (`Idealfall` | `extern` | `intern`) und die Laufend-Annahme (siehe 3.4).

### 3.2 Funktion 2a: Suche

BM25 über `abbreviation`, `name`, `category` sowie Kürzel und Beschreibung der Teilbestände. Die Anfrage entsteht aus den Inhaltswörtern der Frage und den englischen Erweiterungen der erkannten Konzepte. Gleichstände werden alphabetisch aufgelöst, das Ergebnis ist reproduzierbar. Strukturierte Filter (Kategorie, Periodizität, Zugangsart, `availableTo`, Identifikator) schließen Datensätze mit Grund aus; der Ausschluss wird in der Ausgabe gemeldet. Datensätze ohne Treffer sind in `SearchResult.unmatched` erfasst und werden nicht stillschweigend verworfen.

Begründung für die Wahl: BM25 mit Query-Erweiterung ist transparent und ohne Trainingsdaten nachvollziehbar `[D]`. BM25 ist selbst implementiert, weil `rank-bm25` seit 2022 nicht mehr gepflegt wird (Pflegeregel in `security.md`).

### 3.3 Funktion 2b: Einzelbewertung

Acht Dimensionen, je mit genau einem Status und einer Begründung, **ohne Gesamtscore**:

| Dimension | Quelle im Katalog | Besonderheit |
|---|---|---|
| Thematische Eignung | BM25-Score relativ zum besten Treffer | nur Textübereinstimmung, keine inhaltliche Prüfung |
| Verfügbarkeit der Variablen | – | immer „Unbekannt“: kein Variablenverzeichnis im Katalog |
| Beobachtungseinheit | `category` | Heuristik, kein Katalogfeld |
| Zeitliche Abdeckung | `start_year`, `end_year` | Jahresebene; siehe 3.4 |
| Räumliche Abdeckung | – | „Unbekannt“ bzw. „Nicht bewertet“, nur Textindiz |
| Periodizität | `periodicity` | feinere Auflösung ist erfüllt (Annahme: Aggregation möglich), gröbere nicht |
| Identifikatoren | `identifiers`, `mapping.json` | Hinweis auf Verknüpfbarkeit |
| Datenzugang | `accessType`, `availableTo`, `requiredRegistration` | im Idealfall „Nicht bewertet“ |

Statuswerte: *Erfüllt*, *Eingeschränkt erfüllt*, *Nicht erfüllt*, *Unbekannt / nicht anhand der Metadaten beurteilbar*, *Nicht bewertet*. Es gilt: **Unbekannt** heißt, der Katalog gibt keine Auskunft; **Nicht bewertet** heißt, es gibt keine Anforderung. Beides ist nicht „nicht erfüllt“.

### 3.4 Zeit: „Ende nicht dokumentiert“

Der Katalog hat keine Laufend-Markierung. Ein fehlendes `end_year` (15 von 34 Datensätzen) heißt deshalb **„Ende nicht dokumentiert“**. Konsequenz: Reicht der Beginn aus, ist der Zeitstatus *Unbekannt*, nicht *Erfüllt*. Nur wenn der Nutzer ausdrücklich die Annahme „fehlendes Ende = laufend“ aktiviert (`Requirements.assume_open_end_ongoing`), wird so gerechnet; die Annahme steht dann in der Begründung und in den Einschränkungen. Standardmäßig ist sie aus. Monats- und Quartalsangaben (`start_month`, `start_quartal`) werden angezeigt, gehen aber nicht in den Status ein.

### 3.5 K.-o.-Regel

Nur die zeitliche Abdeckung ist K.-o.: Kein dokumentierter Overlap mit dem gesuchten Zeitraum schließt einen Datensatz von den Kombinationen aus. Er bleibt in der Einzelliste sichtbar, mit Begründung. Zugangsregeln und alle anderen Dimensionen sind nie K.-o.

Herkunft: Dass zeitlicher Overlap harte Voraussetzung ist, nennen die Gespräche (INT-001, GES-002) als Expertenaussage. Die konkrete Umsetzung als K.-o. auf Basis von Jahresangaben und die Beschränkung auf genau diese Dimension sind eine **eigene Ableitung `[D]`**; sie ist über `KNOCKOUT_DIMENSIONS` konfigurierbar.

### 3.6 Funktion 3: Kombinationsprüfung in drei Ebenen

**Ebene 1: dokumentierte Verknüpfungsmöglichkeit** (nicht: nachgewiesene Verknüpfung)

- *Dokumentiert direkt verknüpfbar*: gemeinsamer Identifikator. Zusatzhinweise bei fehlender gemeinsamer Form (anonymisiert/original).
- *Dokumentiert indirekt verknüpfbar*: kürzester Pfad über Mapping-Tabellen in `mapping.json`, mit Anzahl der Schritte. `mapping.json` wird als ungerichteter Graph gelesen (beide Richtungen).
- *Keine dokumentierte Verknüpfungsmöglichkeit anhand der vorhandenen Metadaten erkannt*.

Die dritte Aussage ist **nicht** „nicht kombinierbar“. Sechs Datensätze (BAKIS-M, BAKIS-W, PHF, FLS, BOP-HH, RWI-GEO-RED) haben im Katalog keine Identifikatoren; drei Identifikatoren (SYSNR, ISIN, PATSTAT_CD) stehen nur im Katalog, vier (BVD_CD, DE_BAKISN_CD, EUTL_ID, SCHUFA_ID) nur im Mapping. Fehlende Einträge bedeuten „nicht dokumentiert“, nicht „nicht vorhanden“. Die Formulierung ist in den Texten, der UI und in Tests abgesichert.

**Ebene 2: Rahmenbedingungen:** zeitlicher Overlap (mit dem Status aus 3.4, mindestens dokumentierter und möglicher Overlap getrennt), Periodizität, Beobachtungseinheit, Komplementarität (Textindiz: eigene Suchbegriff-Treffer je Datensatz), Zugang als Zusatzinformation. Geografische Kompatibilität ist „Unbekannt“.

**Ebene 3: empirische Qualität:** Match Rate, Join-Verlust, Anteil fehlender IDs und tatsächlicher Beobachtungs-Overlap sind „**nicht geprüft**“. Das Konzept sieht keine Joins auf Rohdaten vor; laut GES-002/INT-001 werden diese Werte bei der Bundesbank meist nicht veröffentlicht.

**Mengen** (2 bis 3 Datensätze, aus den bis zu 8 bestplatzierten Kandidaten ohne K.-o.): Ein Verknüpfungsplan (minimaler Spannbaum über die dokumentierten Verknüpfungen) zeigt, welche Paare direkt oder über wie viele Mapping-Tabellen verbunden sind. Fehlende Paare werden namentlich ausgewiesen.

**Anzeigereihenfolge:** Verknüpfungsgruppe, Mapping-Schritte, Zeitstatus, Summe der Suchränge. Das ist eine Sortierhilfe, kein Qualitätsurteil und kein Score.

### 3.7 Funktion 4: Empfehlung

`recommend()` liefert Einzeltreffer mit Statusmatrix, eine Hauptempfehlung (1 bis 3 Datensätze), wenige Alternativen, Einschränkungen (u. a. aktive Annahmen, K.-o.-Datensätze, Filterausschlüsse, nicht unterscheidbare Varianten wie BISTA-DOM/BISTA-MOF, BAKIS-M/BAKIS-W) und fehlende Informationen. „Nicht unterscheidbar“ wird aus dem Katalog abgeleitet (gleiche Periodizität, Kategorie, Identifikatoren, Zeitraum, Teilbestände identisch oder Teilmenge), nicht hart codiert.

## 4. Herkunft der Entwurfsentscheidungen

| Entscheidung | Herkunft |
|---|---|
| Direkter Join über denselben Identifikator ist besser als indirekt; längere Ketten bedeuten mehr Informationsverlust | Expertenaussage (GES-002) |
| Gleicher Identifikator garantiert keinen Overlap; Anteil fehlender IDs ist ein Prüfmerkmal | Expertenaussage |
| Zeitlicher Overlap ist harte Voraussetzung, Frequenzunterschiede meist lösbar | Expertenaussage (INT-001) |
| Missings und Overlap werden meist nicht veröffentlicht → fehlende Information kenntlich machen | Expertenaussage |
| Raster mit Schwellen statt Gesamtscore; Zugriffsregeln zunächst im Idealfall | Expertenaussage |
| Eingeschränkte Datensätze zeigen statt ausblenden; Empfehlungen überschaubar halten | Expertenaussage |
| Evaluation über publizierte Papers, Schnittmenge als Hauptmaß, Zusatzvorschläge prüfen (Counterfactual-Problem) | Expertenaussage |
| K.-o. nur für die Zeit, Umsetzung auf Jahresebene | eigene Ableitung `[D]` |
| Konkrete Schwelle 50 % des besten BM25-Scores für „Erfüllt“ bei der Thematik | eigene Ableitung `[D]`, nur Textindikator |
| Beobachtungseinheit aus `category` | eigene Heuristik `[D]` |
| Aggregation feiner → gröber gilt als erfüllt | Annahme (INT-001: „meist lösbar“), in der Ausgabe ausgewiesen |
| Drei Ebenen der Kombinationsprüfung, Verknüpfungsplan | eigene Ableitung `[D]` |
| Hauptempfehlung aus 1 bis 3 Datensätzen, nur mit eigenem Bedarfsbeitrag je Datensatz und dokumentierter Verknüpfung aller Paare | eigene Ableitung `[D]` (Hauptvariable als K.-o. INT-001, Substitute/Ergänzung INT-002) |
| Mapping bestimmt nie Rang oder Auswahl, nur Zulässigkeit und Beschreibung (direkt besser als indirekt gilt für die Verknüpfungsqualität, GES-002) | eigene Ableitung `[D]`; kein Gesamtscore: Expertenaussage GES-005 |
| Alternativen (höchstens 3) nur mit nachvollziehbarem Mehrwert; Einzeldatensätze unabhängig sichtbar | eigene Ableitung `[D]`; überschaubare Zahl INT-001, Zusatzvorschläge INT-002 |
| BM25 mit Lexikon statt Embeddings | Projektentscheidung `[D]` |

Aussagen mit `[D]` oder `[U]` in der Gesprächsdokumentation werden nicht als Expertenaussage wiedergegeben.

## 5. Evaluation

### 5.1 Aufbau

`python -m evaluation.run_evaluation`

- **Eingaben** je Fall (`CaseInput`): nur Vorhaben, Forschungsfrage, Zeitraum (nur Jahreszahlen) und Gegenstand aus `gt_cases`.
- **Referenz** (`Reference`): nur `Dataset_ID` und `Zuordnungsstatus` aus `gt_datsets`. Beides wird getrennt geladen; das System sieht nie die Referenz.
- **Soll-Treffer:** nur `Bestätigt (Katalog)`. `EXT-`/`PAPER-` sind nie Treffer und nicht auffindbar.
- **Neutral:** offene Katalogvarianten (`PAPER-BISTA` → BISTA-DOM oder BISTA-MOF, „Katalogzuordnung offen“, „Katalogvariante offen“). Sie zählen weder als Treffer noch als Fehlvorschlag und werden vor der Berechnung aus dem Ranking entfernt.
- **Wertbar:** 21 von 22 Fällen. GT_007 hat nur einen offenen Datensatz (AnaCredit) und bleibt außen vor.
- 15 Fälle haben ≥ 2 bestätigte Datensätze (GT_001, 004, 008–017, 019, 020, 022) und liefern Paare für die Kombinationsprüfung.
- Die Ground-Truth-Datei wird nie verändert (Test prüft den Hash). Gelesen wird mit einem eigenen stdlib-Reader (`evaluation/xlsx_reader.py`), weil `openpyxl` nicht mehr aktiv gepflegt wird. Das weicht bewusst von der Projektregel „nur `office_read`/`office_edit`“ ab; der Zugriff ist rein lesend.

### 5.2 Ergebnisse (Lexikon v1.0, Variante „Forschungsfrage“, n = 21)

| k | Recall@k | Precision@k | Trefferquote (≥ 1 Soll) | Zufallsbasis Recall |
|---|---|---|---|---|
| 3 | 0,60 | 0,38 | 0,71 | 0,09 |
| 5 | 0,77 | 0,32 | 0,90 | 0,15 |
| 10 | 0,89 | 0,23 | 0,95 | 0,29 |

MRR 0,60; Median-Rang des ersten Soll-Treffers 2. Variante „Vorhaben + Frage“: Recall@5 = 0,70, Recall@10 = 0,81. Nur GT_018 nennt ein Katalogkürzel (iMIR) im Eingabetext; ohne diesen Fall ändert sich das Bild kaum. Schwache Fälle: GT_005 (MiFID erst auf Rang 17), GT_019, GT_015, GT_009, GT_022. Die vollständigen Zahlen stehen in `evaluation/results/evaluation_report.md`.

**Kombinationsprüfung (deskriptiv):** Die Ground Truth hat kein Label „kombinierbar / nicht kombinierbar“. Aus Texten der Ground Truth wurden zehn Verknüpfungshinweise manuell erfasst (`evaluation/documented_links.py`, nur für die Evaluation). Von 33 Referenzpaaren sind 8 im Paper ausdrücklich verknüpft; das System erkennt 7 davon als dokumentiert verknüpfbar (nicht erkannt: GT_015 BAKIS-M – JANIS-Ustan, beide ohne passende Identifikatoren). Zwei im Paper ausdrücklich nicht verknüpfte Paare (BOP-HH–BOP-F, PHF–BOP-HH) haben auch im System keine dokumentierte Möglichkeit. Die 23 Paare ohne Label verteilen sich auf direkt 11, indirekt 7, keine erkannt 5. Das ist **keine Genauigkeit**.

### 5.3 Ehrliche Einordnung

1. **Kein blinder Test.** Das Lexikon wurde nach Kenntnis der Ground Truth geschrieben (Bestandsaufnahme). Es soll nicht aus ihr abgeleitet sein und wurde nach dem Erstlauf nicht nachjustiert, aber einzelne Begriffe können von den Fallformulierungen beeinflusst sein. Das Ergebnis ist eine Entwicklungs- und Plausibilitätsmessung, keine unabhängige Validierung. **Das Lexikon darf nicht auf die Ground Truth nachjustiert werden**; für eine belastbare Aussage wäre ein Test mit neuen, unabhängig formulierten Fällen nötig.
2. **Leakage-Schutz.** Strukturell getrennte Ladefunktionen, keine Referenzspalten in `CaseInput`, `matchmaking` kennt die Ground Truth nicht (Tests). Nicht ausgeschlossen: Die Forschungsfragen sind teils nah an den Katalogtexten formuliert (Kürzel-Check `mentions_dataset`).
3. **Precision und F1 sind eine konservative untere Schranke.** Die Ground Truth enthält nur die im Paper genannten Datensätze; Zusatzvorschläge können fachlich sinnvoll sein (Counterfactual-Problem, INT-001). `additional_suggestions.csv` listet 71 Zusatzvorschläge in den Top-5; die Spalte `fachliche_einschaetzung_manuell` ist bewusst leer und muss durch Fachpersonen gefüllt werden.
4. Kleine Stichprobe (21 Fälle), Ground Truth aus veröffentlichten Papers.
5. Das Ranking misst Textübereinstimmung mit Katalogtexten, nicht Inhalte der Datensätze.
6. Keine Bewertung durch Fachpersonen erfolgt.

## 6. Einschränkungen des Prototyps

- Kein Variablenverzeichnis, keine räumliche Abdeckung, kein Füllgrad, keine Beobachtungseinheit als Katalogfeld.
- Eine Mapping-Kante belegt nur die Existenz einer Mapping-Tabelle, nicht Qualität oder Match Rate.
- `periodicity` von BISTA-DOM/-MOF lautet „Annual“, der Name aber „Monthly …“. Die Varianten sind anhand der Metadaten kaum unterscheidbar.
- Query-Erweiterung deckt nur das Lexikon ab; Fachbegriffe außerhalb werden nur über direkte Wortübereinstimmung gefunden. Das Katalogvokabular ist englisch, Fragen sind meist deutsch.
- Zugriffsregeln sind kasuistisch; im Idealfall werden sie nicht als Ausschluss gewertet.
- Die Antragsdaten-Weitergabe ist rechtlich ungeklärt; es werden nur veröffentlichte Papers verwendet.

## 7. Qualitätssicherung

`pytest` (81 Tests): Katalogverarbeitung und Pflichtfelder, Mapping beidseitig (BAID nur über RIAD), „Ende nicht dokumentiert“ und Laufend-Annahme nur mit Flag, Wortlaut „keine dokumentierte Verknüpfungsmöglichkeit“, direkte und indirekte Pfade, BM25-Reproduzierbarkeit, Datensätze ohne Treffer, Metriken auf Mini-Beispielen, Neutralität offener Varianten, GT_007 nicht wertbar, Leakage (Importe, Eingabefelder, unveränderte Ground-Truth-Datei) (der frühere UI-Durchlauf mit Streamlit `AppTest` entfiel mit dem Wechsel auf FastAPI; die neuen Backend-/API-Tests sind in `ARCHITEKTUR.md` und `tests/test_backend_*.py` beschrieben).
