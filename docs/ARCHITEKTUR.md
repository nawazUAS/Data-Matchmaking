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
| Empfehlung | `backend/services/recommendation.py` | Kombinationen (Größe 2, bis 3 möglich), Auswahl, Hinweise, weitere Datensätze |
| API | `backend/api/routes.py` | `/api/health`, `/api/catalog/options`, `/api/analyze`, `/api/profile/refresh`, `/api/search`, `/api/recommend` |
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

Auf Mengenebene bestimmt ein minimaler Spannbaum über die Paarverknüpfungen den Join-Plan; Zusammenhangskomponenten zeigen getrennte Gruppen. Mengen aus drei Datensätzen sind implementiert (`RecommendOptions.max_set_size`, UI nutzt zunächst 2).

Ergänzende Prüfungen je Paar: gemeinsamer Zeitraum (Jahresebene, `conflict` nur bei dokumentiert fehlender Überschneidung), Periodizität (Unterschied = `limited`, Aggregation meist möglich, INT-001), Beobachtungseinheit (Heuristik aus `category`), Raum (immer `unknown`), tatsächliche Überschneidung (immer `unknown`).

## 6. Empfehlung

Es werden nur Kombinationen vorgeschlagen, die (a) dokumentiert verknüpfbar sind, (b) keinen dokumentierten Zeitwiderspruch haben und (c) nicht aus zwei laut Katalog ununterscheidbaren Varianten bestehen. Anzeigereihenfolge: Verknüpfungsart, Mapping-Schritte, Komplementarität (unterschiedliche Kategorie bzw. Abdeckung), Zeitstatus, Suchrang – kein Qualitätsurteil. Rollen (abhängig/erklärend/Kontrolle/Kontext) erscheinen nur, wenn das LLM sie für einen Informationsbedarf ableiten konnte und der Datensatz ihn laut Textindiz abdeckt.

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
