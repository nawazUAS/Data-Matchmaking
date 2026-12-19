# Pipeline-Schritt 3: Datensatzkombinationen, Eignungs- & Kompatibilitätsprüfung und Empfehlungslogik

Dieses Dokument beschreibt die methodischen Grundlagen und die technische Implementierung des **dritten Schritts** der *Data-Matchmaking*-Pipeline: Die Generierung, multidimensionale Eignungs- und Kompatibilitätsprüfung, Dominanzfilterung und das parzimonische Ranking von Datensatzkombinationen und Einzeldatensätzen.

---

## 1. Übersicht und mathematisches Graphmodell

Die Kompatibilitätsengine ([`backend/services/compatibility_engine.py`](backend/services/compatibility_engine.py:1)) pflegt ein ungerichtetes, bipartites Graphmodell in **NetworkX**:

### 1.1 Graph-Topologie
- **Knoten**:
  - `ds:<Kürzel>`: Datensatzknoten (z. B. `ds:MiDi`, `ds:JANIS-Ustan`).
  - `id:<Name>`: Identifikatorknoten (z. B. `id:SYSNR`, `id:ISIN`, `id:BVD_CD`).
- **Kanten**:
  - `ds` $\leftrightarrow$ `id` (Attribut `kind="uses"`): Datensatz nutzt diesen Identifikator.
  - `id` $\leftrightarrow$ `id` (Attribut `kind="mapping"`): Dokumentierte Mapping-Tabelle in `data/mapping.json` (wird ungerichtet in beide Richtungen angelegt).

```
[ Datensatz A ] --(uses)--> [ ID_1 ] --(mapping)--> [ ID_2 ] <-- (uses)-- [ Datensatz B ]
```

### 1.2 Verknüpfungstypen (`LinkInfo`)
1. **Direkt verknüpfbar (`kind="direct"`, `mapping_steps=0`)**:
   - Die Datensätze teilen mindestens einen gemeinsamen Identifikator ($I_A \cap I_B \neq \emptyset$).
2. **Indirekt verknüpfbar (`kind="indirect"`, `mapping_steps >= 1`)**:
   - Kürzester Pfad im Identifikator-Mapping-Graph (`all_shortest_paths`). Die Distanz entspricht der Anzahl der Mapping-Tabellen-Schritte.
3. **Keine Verknüpfung dokumentiert (`kind="none"`, `mapping_steps=None`)**:
   - Kein dokumentierter Pfad zwischen den Identifikatoren oder mindestens ein Datensatz besitzt keine dokumentierten Identifikatoren. *Wortlautkonvention: „keine dokumentierte Verknüpfungsmöglichkeit anhand der Metadaten erkannt“, niemals „nicht kombinierbar“.*

### 1.3 Minimaler Spannbaum für Mengen $\ge 2$ (`join_plan`)
Für jede Teilmenge von Datensätzen wird ein gewichteter Graph aufgebaut, dessen Kantengewichte den Mapping-Schritten entsprechen. Der minimale Spannbaum (`nx.minimum_spanning_tree`) liefert den sparsamsten Verknüpfungsplan sowie die Anzahl der Zusammenhangskomponenten (`comps`).

---

## 2. Kandidatengenerierung (Einzeldatensätze & Kombinationen)

Die Kandidatenbildung ([`backend/services/recommendation.py`](backend/services/recommendation.py:100)) erfolgt über alle Mengengrößen $1 \le \text{size} \le \text{max\_set\_size}$ (Standard: 1–3) aus den Top-$N$ Einzelkandidaten:

```
                   Kandidatengenerierung für size = 1..max_set_size
                                         |
                   +---------------------+---------------------+
                   |                                           |
                   v                                           v
            [ Größe size == 1 ]                        [ Größe size >= 2 ]
                   |                                           |
    +------------------------------+            +------------------------------+
    | - Prüfe Zeitkollision        |            | - Überspringe Zwillingspaare |
    | - Berechne `covered_count`   |            | - Prüfe Zeitkollision        |
    | - Mapping-Schritte = 0       |            |   (linked vs. unlinked)      |
    | - compat_order = (0, 0)      |            | - Bestimme `is_connected`    |
    | - Mengengröße = 1            |            +------------------------------+
    +------------------------------+                           |
                   |                             +-------------+-------------+
                   |                             |                           |
                   v                             v                           v
           [ Single-Kandidat ]            [ is_connected ]          [ NOT connected ]
                   |                             |                           |
                   |                      +--------------+            +--------------+
                   |                      | compat_order:|            | Prüfung auf  |
                   |                      | direct: (1,0)|            | inhaltliche  |
                   |                      | indir: (2, s)|            | Komplementa- |
                   |                      |              |            | rität        |
                   |                      |              |            | compat_order:|
                   |                      |              |            | (3, 0)       |
                   |                      +--------------+            +--------------+
                   |                             |                           |
                   +-----------------------------+---------------------------+
                                                 |
                                                 v
                                  [ Multidimensionale Dominanzprüfung ]
                                                 |
                                                 v
                                  [ Lexikografisches Ranking nach Key ]
                                                 |
                                                 v
                                  [ Primary + Alternativen (1..N) ]
```

### 2.1 Zwillingsausschluss (`_twins`)
Paare von Zwillingsdatensätzen (z. B. `BISTA-DOM` und `BISTA-MOF`), die denselben Grunddatenbestand aus verschiedenen statistischen Perspektiven abbilden, werden nicht als Kombination vorgeschlagen.

### 2.2 Differenzierte Zeitprüfung: Verknüpfung vs. Getrennte Nutzung
- **Verbundene Kombination (`linked=True`, `is_connected=True`)**:
  - Erfordert eine zeitliche Schnittmenge $[\max(\text{start}), \min(\text{end})]$.
  - Ist das Schnittintervall leer, liegt ein echter Zeitkonflikt vor $\to$ `Status.CONFLICT` (Kandidat wird verworfen).
- **Unverbundene Kombination (`linked=False`, `is_connected=False`)**:
  - Dient der vergleichenden oder separaten Stichprobenanalyse (z. B. historischer vs. moderner Strukturvergleich).
  - Fehlende Überdeckung führt **nicht** zum K.-o., sondern zu `Status.LIMITED` (bzw. `Status.UNKNOWN` bei nicht vorgegebenem Zeitraum) mit dem Hinweis: *„Datensätze decken getrennte Zeiträume für separate/vergleichende Nutzung ab.“*

---

## 3. Komplementaritätslogik für unverbundene Kombinationen

Unverbundene Kombinationen (`kind="none"`) werden im Rahmen der Kandidatengenerierung zugelassen, wenn die beteiligten Datensätze inhaltlich komplementär sind ([`backend/services/recommendation.py:235`](backend/services/recommendation.py:235)):

$$\text{Zulassung} \iff \text{has\_comp\_roles} \lor (\text{complementary} \land \text{distinct\_covers})$$

### 3.1 Leitprinzip der Komplementaritätsprüfung
**Die Komplementaritätsprüfung verlangt keinen exklusiven Informationsbeitrag jedes einzelnen Datensatzes. Eine teilweise Überschneidung oder eine Teilmengenbeziehung zwischen den Bedarfsabdeckungen ist für sich genommen kein Ausschlussgrund.**

Insbesondere gilt:
- Ein Datensatzpaar wird **nicht** verworfen, bloß weil Datensatz $B$ nur eine Teilmenge der Bedarfe von Datensatz $A$ abdeckt.
- Ein Datensatz muss keinen zwingend exklusiven Informationsbedarf nachweisen, um als unverbundener Partner zugelassen zu werden.
- Unterscheiden sich die `covers`-Mengen der beteiligten Datensätze (`distinct_covers`) oder liegen komplementäre Kategorien/Rollen vor, wird die Kombination als gültiger Kandidat gebildet.

### 3.2 Methodische Konsequenz
Die Zulassung einer unverbundenen Kombination bedeutet **nicht automatisch**, dass sie gegenüber einer Einzeldatensatz-Empfehlung überlegen ist. 
Die tatsächliche Bewertung, Priorisierung und Redundanzbereinigung erfolgt im nachgelagerten Schritt über die **multidimensionale Dominanzprüfung** und die **lexikografische Rangfolge**:
- Deckt Einzeldatensatz $A$ alle Bedarfe vollständig ab und bietet Datensatz $B$ keinen zusätzlichen Zeit- oder Frequenzvorteil, wird die Kombination $\{A, B\}$ durch den Dominanzfilter zugunsten der sparsameren Einzelempfehlung (Occam's Razor) unterdrückt.
- Bietet Datensatz $B$ jedoch einen echten Mehrwert (z. B. eine längere historische Zeitreihe für einen Teilbedarf), bleibt die Kombination $\{A, B\}$ als wissenschaftlich relevante Alternative erhalten.

---

## 4. Multidimensionale Dominanz- und Redundanzprüfung (`_strictly_dominates`)

Um Forschenden weder redundante Obermengen aufzudrängen noch wertvolle methodische Optionen zu unterschlagen, führt das System eine multidimensionale Pareto-Dominanzprüfung durch ([`backend/services/recommendation.py:377`](backend/services/recommendation.py:377)):

Kandidat $A$ dominiert Kandidat $B$ ($A \succ B$) genau dann, wenn:
1. $A$ alle Bedarfe von $B$ abdeckt ($\text{covers}(B) \subseteq \text{covers}(A)$),
2. $A$ im Zeitstatus und abgedeckten Intervall mindestens gleichwertig ist ($\text{time}(A) \le \text{time}(B)$),
3. $A$ in Frequenz/Granularität mindestens gleichwertig ist ($\text{freq}(A) \le \text{freq}(B)$),
4. und $A$ entweder eine echte Teilmenge von $B$ ist ($A \subset B$) oder $A$ bei gleicher Abdeckung parzimonischer ist ($|A| < |B|$).

**Wissenschaftlicher Mehrwert**: Bietet Kandidat $B$ einen längeren Untersuchungszeitraum oder eine feinere Periodizität (z. B. monatlich statt jährlich), wird $B$ **nicht unterdrückt**, sondern als methodische **Alternative** erhalten.

---

## 5. Konsequente Trennung von Eignung und Kompatibilität

Das Datenmodell trennt inhaltliche Eignung und relationale Kompatibilität strikt in zwei eigenständige Strukturen ([`backend/models/results.py:108`](backend/models/results.py:108)):

### 5.1 `SuitabilitySummary` (Inhaltliche Passung)
- `covered_needs`: Liste der belegten Informationsbedarfe.
- `uncovered_needs`: Explizit ausgewiesene offene Bedarfe.
- `coverage_status`: Vollständige, teilweise oder nicht belegte Abdeckung.
- `time_status`, `periodicity_status`, `unit_status`.
- `unit_is_heuristic = True`: Transparenter Hinweis, dass Beobachtungseinheiten mangels eigenem Katalogfeld heuristisch abgeleitet sind.

### 5.2 `CompatibilitySummary` (Relationale Verknüpfbarkeit)
- `link_kind`: `"single"`, `"direct"`, `"indirect"`, `"none"`, `"unknown"`.
- `link_label`: Ausführliche Statusbeschreibung aus `LABEL_*`.
- `mapping_steps`: Anzahl der Mapping-Tabellen-Schritte.
- `shared_identifiers`: Schnittmenge gemeinsamer Identifikatoren.
- `join_plan`: Sequenz konkreter Join-Schritte.
- `empirical_evidence`: `EmpiricalEvidence.NOT_TESTED` (Metadaten-Dokumentation $\neq$ geprüfter empirischer Join-Erfolg).

---

## 6. Lexikografisches Ranking & Priorisierungsordnung

Jeder zulässige Kandidat erhält einen 7-stufigen Sortierschlüssel. Kleinere Werte gewinnen:

```python
key = (
    -covered_count,              # 1. Höchste Zahl abgedeckter Informationsbedarfe
    comp_flag,                   # 2. Rollen- und Perspektivenkomplementarität (0 = ja, 1 = nein)
    _TIME_ORDER[time_status],    # 3. Zeitstatus: OK (0) < LIMITED (1) < UNKNOWN (2)
    compat_order,                # 4. Kompatibilitätsordnung:
                                 #    - Single: (0, 0)
                                 #    - Direct: (1, 0)
                                 #    - Indirect: (2, mapping_steps)
                                 #    - Unlinked: (3, 0)
    len(members),                # 5. Parzimonie: Weniger Datensätze gewinnen bei gleicher Eignung
    sum(cards[m].rank for m in members), # 6. Summe der RRF-Suchränge (Tie-Breaker)
    members                      # 7. Lexikografischer Tie-Breaker
)
```

### Strukturierung der Ausgabe (`RecommendationResponse`):
- `primary_recommendation`: Der Bestplatzierte nach obigem Sortierschlüssel.
- `alternatives`: Die nachfolgenden $K$ distinkten Kandidaten (gedeckelt durch `max_alternatives`).
- `combinations`: Die Verkettung aus Primary und Alternativen (zur Abwärtskompatibilität und für UI-Zähler).

---

## 7. Zentrale Regelmatrix

| ID | Regel | Bedingung | Ausgelöste Aktion | Betroffene Stelle | Fachliche Auswirkung |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **R01** | **Single Admission** | `size == 1 and time_status != Status.CONFLICT` | Erzeugt Single-Objekt mit `recommendation_type="single"` | `recommendation.py:173` | Einzeldatensätze nehmen parzimonisch am Ranking teil. |
| **R02** | **Twin Exclusion** | `pair in self._twins` | Überspringen (`continue`) | `recommendation.py:204` | Verhindert Kombination ununterscheidbarer Teilbestände. |
| **R03** | **Linked Time Check** | `is_connected=True and intersection == empty` | `time_status = Status.CONFLICT` $\to$ Verwerfen | `metadata_checks.py:82` | Schließt unvereinbare relationale Joins aus. |
| **R04** | **Unlinked Time Check**| `is_connected=False and intersection == empty` | `time_status = Status.LIMITED / UNKNOWN` | `metadata_checks.py:64` | Erhält vergleichende Datensätze über getrennte Zeiträume. |
| **R05** | **Complementary Admission** | `has_comp_roles or (complementary and distinct_covers)` | Zulassung als `kind="none"` Kandidat | `recommendation.py:239` | Lässt unverbundene Paare/Tripel bei unterscheidbaren Bedarfen oder Perspektiven zu (kein Zwang zu exklusiven Beiträgen). |
| **R06** | **Unconnected Rejection** | Identische Bedarfe und identische Kategorie ohne Rollen | Verwerfen (`continue`) | `recommendation.py:241` | Verhindert Schein-Kombinationen vollständig deckungsgleicher Datensätze. |
| **R07** | **Multidimensional Dominance** | `a` dominiert `b` in Abdeckung, Zeit und Frequenz | `b` wird unterdrückt | `recommendation.py:377` | Saubere Filterung echter Redundanzen zugunsten sparsamerer Lösungen. |
| **R08** | **Alternative Retention** | `b` bietet abweichenden Zeitraum/Frequenz | `b` bleibt als Alternative | `recommendation.py:388` | Erhält wertvolle methodische Optionen (z. B. längere Zeitreihen). |
| **R09** | **Lexicographic Ranking** | Sortierung nach 7-Stufen-Schlüssel | Bestimmt `primary` und `alternatives` | `recommendation.py:260` | Deterministische, nachvollziehbare Reihenfolge. |
| **R10** | **Evidence Demarcation** | Keine empirischen Joindaten | `empirical_evidence = NOT_TESTED` | `recommendation.py:580` | Transparenz über Grenzen der Metadaten. |

---

## 8. Validierte Ground-Truth- und Grenzszenarien

Das Verhalten der Empfehlungslogik ist durch **148 automatisierte Tests** (inkl. 22 Ground-Truth-Fällen und 12 Grenz-/Negativszenarien) abgesichert:

| Szenario / Ground Truth | Konstellation | Erwartetes & verifiziertes Ergebnis |
| :--- | :--- | :--- |
| **GT_001 (MiDi + JANIS-Ustan)** | FDI (`explanatory`) + Firm Performance (`dependent`) | Indirekte Kombination über BVD-Mapping (`kind="indirect"`). |
| **GT_002 (AUSTA + BISTA-DOM)** | Devisenrisiko + Bankbilanz | Direkte Verknüpfung über gemeinsamen Schlüssel `BAID` (`kind="direct"`). |
| **GT_003 (AUSTA Single)** | Sanktionen & Auslandspositionen | Parzimonische Einzelempfehlung (`recommendation_type="single"`). |
| **GT_011 / GT_012 (BOP-HH + BOP-F)** | Haushalts- & Unternehmensinflationserwartungen | Unverbundene Komplementärempfehlung (`kind="none"`). |
| **Szenario 7 (Zeitdisjunktheit)** | Historischer Vergleich über getrennte Zeiträume (`linked=False`) | Wird als `Status.LIMITED` erhalten (kein K.-o. bei unverbundener Nutzung). |
| **Szenario 11 (Teilmengen-Abdeckung)** | $A$ deckt $N_1, N_2$ (2010–2020) ab, $B$ deckt nur $N_1$ (2000–2020) ab | Unverbundene Kombination $\{A, B\}$ wird zugelassen und bleibt wegen Zeitvorteil von $B$ als Alternative erhalten. |
| **Szenario 12 (Teilmengen-Parzimonie)** | $A$ deckt $N_1, N_2$ (2000–2020) ab, $B$ deckt nur $N_1$ (2000–2020) ab | Single $A$ wird Primary; $\{A, B\}$ wird im Dominanzfilter sauber unterdrückt. |
