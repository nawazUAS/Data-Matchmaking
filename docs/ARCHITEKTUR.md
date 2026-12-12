# Architektur des Data-Matchmaking-Prototyps

Ergänzt [`KONZEPT.md`](KONZEPT.md) (fachliche Herkunft der Entscheidungen). Dieses Dokument beschreibt das neue System aus Frontend, FastAPI-Backend, hybrider Suche und NetworkX-Kombinationserkennung.

## 1. Leitprinzipien

1. **LLM und deterministische Logik getrennt.** Das LLM interpretiert nur die Forschungsfrage. Suche, Verknüpfungspfade und Prüfungen laufen in Python auf dem Katalog. Das LLM-Schema (`backend/models/llm_schema.py`) hat kein Feld für Datensätze, Identifikatoren oder Mappings; ein Test erzwingt das.
2. **Keine Scheinsicherheit.** Jede Prüfung hat einen von fünf Status: `ok`, `limited`, `conflict`, `unknown` (Katalog gibt keine Auskunft), `not_evaluated` (keine Anforderung). Empirische Größen sind immer „nicht geprüft“.
3. **Kein Gesamtscore.** Reihenfolgen sind Anzeigehilfen. Der Fusionswert (RRF) wird nicht ausgegeben (Test).
4. **Nutzer entscheidet.** Das Profil ist vollständig editierbar, Annahmen sind abschaltbar und ausgewiesen.

## 2. Ablauf

```mermaid
flowchart LR
    Q[Forschungsfrage] --> A[research_analyzer<br/>OpenAI oder Regeln]
    A --> P[Anforderungsprofil<br/>editierbar, mit Herkunft]
    P --> S[dataset_search<br/>BM25 + Embeddings + Filter]
    S --> C[compatibility_engine<br/>NetworkX]
    C --> R[recommendation]
    R --> UI[Frontend]
    P -. Änderung .-> S
```

## 3. Komponenten

| Komponente | Datei | Aufgabe |
|---|---|---|
| Anforderungsmodell | `backend/models/requirements.py` | `RequirementProfile` mit `origin` (explicit/inferred/user/unknown), `confidence`, Rollen, Rückfragen (max. 4, priorisiert) |
| Forschungsfragenanalyse | `backend/services/research_analyzer.py` | OpenAI Chat Completions mit Structured Outputs (Pydantic-Schema). Ausgabe wird bereinigt (Längen, Duplikate, „explicit“ nur bei Vorkommen in der Frage, Jahre 1800–2100). Fallback `profile_from_rules` mit Hinweis |
| Embeddings | `backend/services/embeddings.py` | Dataset-Vektoren einmalig, Cache in `.cache/` (Hash je Text und Modell); 60 s Backoff nach Fehlern |
| Hybride Suche | `backend/services/dataset_search.py` | Filter → BM25 (Top 15) und Semantik (Top 10) → Reciprocal Rank Fusion (k = 60) → Begründungen, Prüfungen, Abdeckung je Informationsbedarf |
| Metadatenprüfungen | `backend/services/metadata_checks.py` | Zeit (Jahresebene), Frequenz, Einheit (Heuristik aus `category`), Raum, Identifikatoren |
| Kompatibilitätsengine | `backend/services/compatibility_engine.py` | Graph, Pfade, Join-Plan (Spannbaum), Graph-Teilansicht |
| Empfehlung | `backend/services/recommendation.py` | Hauptempfehlung (1 bis 3 Datensätze), wenige Alternativen, Platzierung aller Treffer, Hinweise, Einzeldatensätze mit Kombinierbarkeit |
| API | `backend/api/routes.py` | `/api/health`, `/api/catalog/options`, `/api/analyze`, `/api/analyze/stream` (NDJSON), `/api/profile/refresh`, `/api/search`, `/api/recommend` |
| Frontend | `frontend/` | Fünf Ansichten, SVG-Graph, kein Framework |

## 4. Hybride Suche

- **BM25** (`backend/core/search.py`, eigene Implementierung) über Name, Kürzel, Kategorie und Teilbestände. Suchbegriffe: LLM-/Nutzerbegriffe, Synonyme, Konzeptlexikon (deutsch → englische Katalogbegriffe), Einheiten, ausdrücklich genannte Datensatzkürzel. Jahreszahlen und Füllwörter sind keine Suchbegriffe.
- **Embeddings** (OpenAI, Kosinus-Ähnlichkeit) über Katalogtexte und den Anforderungstext. Sie finden Datensätze ohne Wortüberschneidung. Ein einziger API-Aufruf bedient die Gesamtanfrage und die Anfragen je Informationsbedarf.
- **Fusion**: RRF `Σ 1/(60 + Rang)`. Ein Datensatz, den beide Verfahren finden, steht vorn. Die Karte zeigt, wodurch er gefunden wurde (Stichwort/Semantisch).
- **Filter** (Zeitraum, Periodizität, Identifikatoren, Kategorie) werden vor der Suche angewendet; Ausschlüsse werden mit Grund aufgelistet. Ein unbekanntes Ende schließt nie aus.
- **Ohne Key / bei API-Fehler**: `keywords_only`, ausgewiesen in `search_mode` und `notices`.
- **Erweiterbarkeit**: Die Suche greift über `Catalog`/`Dataset` auf den Katalog zu. Weitere Kataloge (Destatis, Eurostat, IAB) lassen sich über einen zusätzlichen Loader mit denselben Feldern anbinden; Embedding-Cache und Graph werden aus dem Katalog aufgebaut.

## 5. NetworkX-Modell

Ungerichteter Graph mit zwei Knotenarten und zwei Kantenarten:

- Knoten `ds:<Kürzel>` (Datensatz) und `id:<Name>` (Identifikator);
- Kante `uses`: Datensatz ↔ Identifikator (aus `datasets.json`);
- Kante `mapping`: Identifikator ↔ Identifikator (aus `mapping.json`, beide Richtungen).

Pfadsuche je Datensatzpaar:

1. **Direkt**: gemeinsame Identifikatoren (0 Mapping-Schritte). Gemeinsame Form (anonymisiert/original) wird geprüft, sonst Hinweis.
2. **Indirekt**: kürzeste Pfade im reinen Mapping-Teilgraphen zwischen den Identifikatoren beider Datensätze (`all_shortest_paths`, höchstens 3 Pfade angezeigt). Jeder Schritt ist eine dokumentierte Mapping-Tabelle; ab zwei Schritten weist ein Hinweis auf mögliche Informationsverluste hin (GES-002, nicht quantifizierbar).
3. **Keine erkannt**: Formulierung „nicht dokumentiert“, nie „nicht kombinierbar“. Identifikatoren ohne Mapping-Eintrag (z. B. `ISIN`, `SYSNR`, `PATSTAT_CD`) werden genannt.

Auf Mengenebene bestimmt ein minimaler Spannbaum über die Paarverknüpfungen den Join-Plan; Zusammenhangskomponenten zeigen getrennte Gruppen. Mengen aus drei Datensätzen sind möglich (`RecommendOptions.max_set_size` 2 bis 3, die UI sendet 3); in der Empfehlung müssen bei drei Datensätzen alle Paare dokumentiert verknüpfbar sein.

Ergänzende Prüfungen je Paar: gemeinsamer Zeitraum (Jahresebene, `conflict` nur bei dokumentiert fehlender Überschneidung), Periodizität (Unterschied = `limited`, Aggregation meist möglich, INT-001), Beobachtungseinheit (Heuristik aus `category`), Raum (immer `unknown`), tatsächliche Überschneidung (immer `unknown`).

## 6. Empfehlung

**Trennung der drei Fragen** (je eigene Komponente, keine Vermischung):

| Frage | Komponente | Ausgabe |
|---|---|---|
| Relevanz: Passt der Datensatz zur Forschungsfrage? | `dataset_search` (BM25, Embeddings, RRF) | Suchrang, Abdeckung je Informationsbedarf (Textindiz) |
| Individuelle Eignung: Passen Zeit, Frequenz, Einheit? | `metadata_checks` | Status `ok`/`limited`/`conflict`/`unknown`/`not_evaluated` je Datensatz |
| Kombinierbarkeit: Gibt es eine dokumentierte Verknüpfung? | `compatibility_engine` | `direct`/`indirect`/`none_derivable`/`not_assessable` (Linktexte `LABEL_*`) |

Die Mapping-Struktur beeinflusst weder den Suchrang noch die Auswahl der Treffer noch die Reihenfolge der Kandidaten. Eine dokumentierte Verknüpfung ist ausschließlich die *Voraussetzung*, mehrere Datensätze zu einer Datengrundlage zusammenzufassen.

**Hauptempfehlung.** Kandidaten sind Einzeldatensätze und Mengen aus 2 bis 3 Datensätzen. Eine Menge ist nur zulässig, wenn (a) jeder Datensatz mindestens einen Informationsbedarf abdeckt, den kein anderer der Menge abdeckt (inhaltlicher Beitrag), (b) alle Paare dokumentiert verknüpfbar sind (ein Pfad über einen Zwischendatensatz genügt bei drei Datensätzen nicht), (c) keine laut Katalog ununterscheidbaren Varianten gemeinsam vorkommen und (d) kein dokumentierter Zeitwiderspruch besteht. Die Reihenfolge ist lexikographisch nach sichtbaren Kriterien (`MAIN_CRITERIA`): Abdeckung zentraler Bedarfe, Sparsamkeit, ergänzende Bedarfe und individuelle Eignung, erst dann Suchreihenfolge. Es gibt keinen gewichteten Gesamtscore. Verknüpfungsart, Zahl der Mapping-Schritte, Zahl gemeinsamer Identifikatoren und Graphnähe gehen nicht ein (eigene Ableitung `[D]`, gestützt auf INT-001 für die Hauptvariable und GES-005 für „keine Gewichtung“).

**Alternativen** (höchstens 3, `ALT_CRITERIA`): decken mindestens dieselben Bedarfe ab wie die Hauptempfehlung und bieten nachvollziehbaren Mehrwert (zusätzlicher Bedarf, oder dokumentiert andere Kategorie/Periodizität/Zeitraum). Je Alternative werden `added_value` und `differences_to_main` ausgegeben. `max_combinations` ist die Obergrenze für Hauptempfehlung plus Alternativen.

**Einzeldatensätze.** Jeder gefundene Datensatz erscheint in `placements` (`main`/`alternative`/`individual`). Alle nicht in der Hauptempfehlung enthaltenen stehen in `further_datasets`, mit Kombinierbarkeit gegenüber der Hauptempfehlung. „Keine Verknüpfung erkannt“ (`none_derivable`) und „nicht beurteilbar, weil Identifikatoren fehlen“ (`not_assessable`) werden unterschieden und nie als „nicht kombinierbar“ formuliert (GES-002: Direkt besser als indirekt gilt nur als Beschreibung der Verknüpfung).

**Keine Erweiterung ohne Grund.** Deckt ein Datensatz bereits alle zuordenbaren Bedarfe ab, bleibt die Hauptempfehlung ein Einzeldatensatz. Lässt sich kein Bedarf zuordnen, wird der höchstplatzierte Treffer als Einzeldatensatz ausgegeben, ohne Ergänzung.

Rollen (abhängig/erklärend/Kontrolle/Kontext) liegen nur vor, wenn das LLM sie ableiten konnte; ohne LLM zählen alle Bedarfe als zentral. Die Zuordnung Datensatz ↔ Bedarf ist ein Textindiz auf Katalogtexten, keine Variablenprüfung. Ground Truth wird von der Produktivlogik nicht gelesen; `placements` und `needs` sind nur für eine spätere unabhängige Evaluation vorbereitet.

## 7. Sicherheit

- Key nur serverseitig (`backend/config.py`), nie in Antworten, Logs oder `repr`.
- Bindung an `127.0.0.1`. Strikte CSP (`default-src 'self'`, keine Inline-Skripte/-Styles), `nosniff`, `X-Frame-Options: DENY`, `no-referrer`; keine externen Ressourcen.
- Eingabevalidierung per Pydantic (Längen, Wertebereiche, Enumerationen); Validierungsfehler spiegeln keine Eingaben zurück; unerwartete Fehler liefern eine generische Meldung (Details nur im Server-Log).
- Frontend baut DOM ausschließlich über Textknoten (kein `innerHTML`); externe Links nur mit `http(s)` und `rel="noopener noreferrer"`.
- Prompt-Injection: Die Frage steht in abgegrenzten Tags, die Ausgabe ist durch das Schema begrenzt und wird bereinigt; das LLM kann keine Verknüpfungen erzeugen.
- Es gibt keine Nutzerverwaltung (außerhalb des Umfangs, lokaler Prototyp).

## 8. Grenzen und nächste Schritte

- Variablenverzeichnis, Beobachtungseinheit und räumliche Abdeckung fehlen im Katalog; Prüfungen bleiben `unknown`.
- Die Qualität der Analyse hängt vom Modell ab; ohne Key ist die Regelanalyse gröber. Eine systematische Evaluation des neuen Systems steht aus und ist nicht Teil dieses Umbaus.
- Kein Streaming/Parallelisierung der API-Aufrufe; ausreichend für den lokalen Prototyp.
