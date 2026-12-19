# Empfehlungslogik von Datensatzkombinationen: Detaillierte Dokumentation und Branch-Vergleich

Dieses Dokument dient als technische und methodische Referenz für Entwickler und KI-Assistenten. Es analysiert und vergleicht wertneutral die Algorithmen zur Bildung, Bewertung, Priorisierung und Auswahl von Datengrundlagen (Kombinationen vs. Einzeldatensätze) in den Branches:
- **`main`** (Iteration 2: Fokus auf verknüpfbare Mehrfachkombinationen)
- **`feature/intelligent-recommendation`** (Iteration 3: Intelligente Parzimonie, Einzeldatensätze und unverbundene Komplementärkombinationen)

---

## 1. Das gemeinsame mathematische & graphbasierte Fundament

Beide Branches basieren auf der identischen Kompatibilitätsengine ([`backend/services/compatibility_engine.py`](backend/services/compatibility_engine.py:1)), die ein ungerichtetes Graphmodell in **NetworkX** pflegt:

### 1.1 Graph-Topologie
- **Knoten**:
  - `ds:<Kürzel>` (Datensatzknoten, z. B. `ds:MiDi`, `ds:JANIS-Ustan`)
  - `id:<Name>` (Identifikatorknoten, z. B. `id:SYSNR`, `id:ISIN`, `id:BVD_CD`)
- **Kanten**:
  - `ds` $\leftrightarrow$ `id` (Attribut `kind="uses"`): Datensatz nutzt diesen Identifikator.
  - `id` $\leftrightarrow$ `id` (Attribut `kind="mapping"`): Dokumentierte Mapping-Tabelle in `mapping.json`.

```
[ Datensatz A ] --(uses)--> [ ID_1 ] --(mapping)--> [ ID_2 ] <-- (uses)-- [ Datensatz B ]
```

### 1.2 Verknüpfungstypen (`LinkInfo`)
1. **Direkt verknüpfbar (`kind="direct"`, `mapping_steps=0`)**:
   - Die Datensätze teilen mindestens einen identischen Identifikator ($I_A \cap I_B \neq \emptyset$).
2. **Indirekt verknüpfbar (`kind="indirect"`, `mapping_steps >= 1`)**:
   - Pfadsuche kürzester Wege im Mapping-Teilgraph (`all_shortest_paths`).
   - Die Distanz entspricht der Anzahl der Mapping-Tabellen-Schritte.
3. **Keine Verknüpfung dokumentiert (`kind="none"`, `mapping_steps=None`)**:
   - Kein dokumentierter Pfad zwischen den Identifikatoren oder mindestens ein Datensatz besitzt keine dokumentierten Identifikatoren.

### 1.3 Minimaler Spannbaum für Mengen $\ge 2$ (`join_plan`)
Für jede Teilmenge von Datensätzen wird ein gewichteter Graph aufgebaut, dessen Kantengewichte den Mapping-Schritten entsprechen. Der minimale Spannbaum (`nx.minimum_spanning_tree`) liefert den sparsamsten Verknüpfungsplan sowie die Anzahl der Zusammenhangskomponenten (`comps`).

---

## 2. Branch `main` (Iteration 2: Fokus auf verknüpfbare Kombinationen)

### 2.1 Zielsetzung & Parameter
Der Branch `main` war darauf ausgelegt, Forschenden primär **verknüpfbare Datensatzpaare und -tripel** vorzuschlagen.
- **Mengengröße**: `min_set_size = 2`, `max_set_size = 3` (in [`backend/models/options.py`](backend/models/options.py:1)).
- **Top-Suchraum**: Standardmäßig $N = 8$ beste Einzeldatensätze aus der Hybrid-Suche.

### 2.2 Filterregeln für Kandidaten
Eine Kombination $M \subseteq \{d_1, \dots, d_N\}$ mit $|M| \in [2, 3]$ wird in `main` wie folgt gefiltert:
1. **Twin-Ausschluss**: Paare von Zwillingsdatensätzen (z. B. `BISTA-DOM` und `BISTA-MOF`) werden übersprungen (`_twins`).
2. **Harte Zusammenhangsbedingung**: Es muss zwingend `len(comps) == 1` gelten. Datensätze ohne dokumentierte Verknüpfung (`kind="none"`) werden **vollständig verworfen**.
3. **Zeitkollisions-Ausschluss**: Führt die gemeinsame Zeitüberdeckung zu `Status.CONFLICT`, wird die Kombination verworfen.

### 2.3 Sortierschlüssel & Priorisierungsordnung (`main`)
Jeder zulässige Kombinationskandidat erhält ein 8-Tupel als Sortierschlüssel (aufsteigend sortiert, kleinere Werte gewinnen):

```python
key = (
    -covered_count,              # 1. Höchste Zahl abgedeckter Informationsbedarfe
    0 if has_comp_roles else (0 if complementary else 1), # 2. Rollen-/Kategorie-Komplementarität
    _TIME_ORDER[time_status],    # 3. Zeitstatus: OK (0) < LIMITED (1) < UNKNOWN (2)
    max_steps,                   # 4. Geringste Mapping-Distanz (0 vor 1 vor 2)
    _LINK_ORDER[combo.kind],     # 5. Link-Typ: direct (0) vor indirect (1)
    len(members),                # 6. Parzimonie: 2 Datensätze vor 3 Datensätzen
    sum(cards[m].rank for m in members), # 7. Summe der RRF-Suchränge (Tie-Breaker)
    members                      # 8. Lexikografischer Tie-Breaker
)
```

### 2.4 Anti-Redundanz-Filter (`main`)
```python
if any(s < ms and not (combo_covers - seen_covers.get(s, set())) for s in seen) and len(ms) > 2:
    continue
```
*Einschränkung in `main`*: Der Anti-Redundanz-Filter greift erst ab Tripeln (`len(ms) > 2`). Paare werden nicht gegen Einzeldatensätze gefiltert, da Einzeldatensätze gar nicht im Kandidatenpool enthalten sind.

### 2.5 Grenzen von `main`:
- **Kombinations-Bias**: Selbst wenn ein einzelner Datensatz (z. B. `AUSTA`) die gesamte Fragestellung alleine abdeckt, wird der Nutzer gezwungen, eine 2er-Kombination zu betrachten.
- **Ausschluss unverbundener Bedarfe**: Bei Fragestellungen, die getrennte Datenquellen erfordern (z. B. Haushaltsbefragung `BOP-HH` + Unternehmensbefragung `BOP-F` ohne gemeinsamen Schlüssel), liefert `main` ein leeres Ergebnis.

---

## 3. Branch `feature/intelligent-recommendation` (Iteration 3: Parzimonische & bedarfsorientierte Logik)

### 3.1 Zielsetzung & Neuerungen
Iteration 3 implementiert das Prinzip der **Parzimonie (Occam’s Razor)** und schließt methodische Lücken:
1. **Gleichberechtigte Einzeldatensätze**: Wenn 1 Datensatz ausreicht, wird kein künstlicher Zweitdatensatz hinzukombiniert.
2. **Unterstützung unverbundener Kombinationen (`kind="none"`)**: Wenn eine Fragestellung zwei getrennte Erhebungen benötigt, wird dies als inhaltliche Kombination vorgeschlagen (mit klarem Hinweis auf separate Nutzung).
3. **Mengengröße**: `min_set_size = 1`, `max_set_size = 3` (Default).

### 3.2 Kandidatengenerierung je Mengengröße

```
                   Füge Kandidaten für size = 1..max_set_size hinzu
                                        |
                  +---------------------+---------------------+
                  |                                           |
                  v                                           v
           [ Größe size == 1 ]                        [ Größe size >= 2 ]
                  |                                           |
   +------------------------------+            +------------------------------+
   | - Prüfe Zeitkollision        |            | - Überspringe Zwillingspaare |
   | - Berechne `covered_count`   |            | - Prüfe Zeitkollision        |
   | - Mapping-Schritte = 0       |            | - Bestimme `is_connected`    |
   | - Link-Typ = 0 (kein Join)   |            +------------------------------+
   | - Mengengröße = 1            |                           |
   +------------------------------+             +-------------+-------------+
                  |                             |                           |
                  v                             v                           v
          [ Single-Kandidat ]            [ is_connected ]          [ NOT connected ]
                  |                             |                           |
                  |                      +--------------+            +--------------+
                  |                      | max_steps:   |            | Nur wenn     |
                  |                      | 0, 1, 2...   |            | komplementär |
                  |                      | kind: direct |            | max_steps=99 |
                  |                      | oder indirect|            | kind="none"  |
                  |                      +--------------+            +--------------+
                  |                             |                           |
                  +-----------------------------+---------------------------+
                                                |
                                                v
                                 [ Globale Sortierung nach Key ]
                                                |
                                                v
                                [ Strenger Anti-Redundanz-Filter ]
                                                |
                                                v
                                 [ Primary + Alternativen (1..N) ]
```

#### A. Einzeldatensätze (`size == 1`)
- Erzeugt ein `Combination`-Objekt mit `recommendation_type="single"`, `kind="none"`, `kind_label="Einzeldatensatz"`.
- **Sortierschlüssel**:
  ```python
  key = (
      -covered_count,             # 1. Abgedeckte Bedarfe
      0,                          # 2. In sich konsistent
      _TIME_ORDER[time_status],   # 3. Zeitstatus
      0,                          # 4. 0 Mapping-Schritte (kein Join)
      0,                          # 5. Link-Ordnung 0 (kein Join-Verlust)
      1,                          # 6. Mengengröße = 1
      cards[m].rank,              # 7. RRF-Suchrang
      (m,),                       # 8. Identifikator
  )
  ```

#### B. Verbundene Kombinationen (`size >= 2`, `is_connected == True`)
- Identisch zu `main`: Mapping-Distanz $\in \{0, 1, 2\}$, `kind="direct"` oder `"indirect"`.
- Sortierschlüssel mit Mengengröße $2$ oder $3$.

#### C. Unverbundene Kombinationen (`size >= 2`, `is_connected == False`)
- **Zulassungsbedingung**: Werden nur gebildet, wenn eine echte inhaltliche Komplementarität vorliegt:
  $$\text{has\_comp\_roles} \lor (\text{complementary} \land \text{distinct\_covers})$$
- **Strafabstand im Ranking**:
  - `max_steps = 99` (wird hinter allen verknüpfbaren Kombinationen eingereiht).
  - `kind = "none"` (`_LINK_ORDER["none"] = 2`).
- Kennzeichnung:
  - `kind_label = "Keine dokumentierte Verknüpfung (N Datensätze)"`
  - Limitationen weisen ausdrücklich darauf hin, dass keine Zusammenführung auf Beobachtungsebene belegt ist.

### 3.3 Verschärfter Anti-Redundanz-Filter (`feature/intelligent-recommendation`)
```python
if any(s < ms and not (combo_covers - seen_covers.get(s, set())) for s in seen):
    continue
```
*Wesentlicher Unterschied*: Gilt für **alle** echten Teilmengenbeziehungen $s \subset ms$ ohne Einschränkung auf $|ms| > 2$.
- **Effekt**: Wenn Datensatz $A$ als Einzeldatensatz bereits Bedarf 1 und 2 abdeckt, wird ein Paar $\{A, B\}$, das ebenfalls nur Bedarf 1 und 2 abdeckt, **automatisch unterdrückt**.

### 3.4 Dynamische Begründungs- und Titelgenerierung
- **`recommendation_type == "single"`**:
  - Titel: `Hauptempfehlung – <Kürzel>`
  - Begründung hebt hervor: *„... deckt eigenständig ab (keine Verknüpfung mit weiteren Datensätzen erforderlich / keine Join-Verluste).“*
- **`kind == "none"`**:
  - Begründung weist transparent aus: *„... separate Nutzung / keine dokumentierte Identifier-Verknüpfung.“*

---

## 4. Systematische Gegenüberstellung der Branches

| Dimension | Branch `main` (Iteration 2) | Branch `feature/intelligent-recommendation` (Iteration 3) |
| :--- | :--- | :--- |
| **`min_set_size`** | `2` (nur Paare/Tripel) | `1` (Einzeldatensätze & Paare/Tripel) |
| **Einzeldatensätze als Empfehlung** | Nicht möglich (nur unter „weitere Datensätze“) | Gleichberechtigt als `recommendation_type="single"` |
| **Entscheidung bei 100 % Abdeckung durch 1 Datensatz** | Erzwingt künstlichen Partner-Datensatz | Empfiehlt exakt den Einzeldatensatz (Parzimonie) |
| **Datensätze ohne Identifier-Verknüpfung** | Werden als Kombination verworfen (`comps != 1`) | Zulässig als `kind="none"`, wenn inhaltlich komplementär |
| **Mapping-Distanz bei unverbundenen Paaren** | Nicht existent (verworfen) | `max_steps = 99` (hinter verbundenen Paaren) |
| **Anti-Redundanz-Regel** | Nur für Tripel ($|ms| > 2$) | Für alle Mengen ($s \subset ms$), verhindert unnötige Paare |
| **Titelstruktur der Hauptempfehlung** | Immer `Hauptempfehlung – <Verknüpfungsart>` | `Hauptempfehlung – <Kürzel>` (Single) bzw. `<Verknüpfungsart>` (Combo) |
| **Lead-Reasons** | Stets auf Zusammenführung bezogen | Differenziert nach Single, Verknüpft und Unverbunden |

---

## 5. Validierte Ground-Truth-Fallstudien

Die Tests in [`tests/test_iteration3_intelligent_recommendation.py`](tests/test_iteration3_intelligent_recommendation.py:1) verifizieren das Verhalten:

1. **GT_001 (MiDi + JANIS-Ustan)**:
   - *Bedarf*: FDI (`explanatory`) + Firm Performance (`dependent`).
   - *Verhalten*: `MiDi` allein deckt Performance nicht ab $\to$ Empfiehlt Kombination `{"MiDi", "JANIS-Ustan"}` (`kind="indirect"`).
2. **GT_002 (AUSTA + BISTA-DOM)**:
   - *Bedarf*: Devisenrisiko + Bankbilanz.
   - *Verhalten*: Direkte Verknüpfung über `BAID` $\to$ Empfiehlt Kombination `{"AUSTA", "BISTA-DOM"}` (`kind="direct"`).
3. **GT_003 (AUSTA Single)**:
   - *Bedarf*: Finanzsanktionen und Auslandspositionen.
   - *Verhalten in `main`*: Falscher Zwang zu einem zweiten Datensatz.
   - *Verhalten in Iteration 3*: Empfiehlt `AUSTA` als `recommendation_type="single"`.
4. **GT_011 / GT_012 (BOP-HH + BOP-F)**:
   - *Bedarf*: Inflationserwartungen von Haushalten und Unternehmen.
   - *Verhalten in `main`*: Leere Empfehlungsliste (kein gemeinsamer Identifier).
   - *Verhalten in Iteration 3*: Empfiehlt unverbundene Kombination `{"BOP-HH", "BOP-F"}` (`kind="none"`).

---

## 6. Leitfaden für KI-Assistenten bei zukünftigen Anpassungen

Wenn eine KI die Empfehlungslogik weiterentwickeln oder modifizieren soll, sind folgende Invarianten zu beachten:

1. **Prioritätsfolge nicht invertieren**:
   - Die fachliche Informationsabdeckung (`-covered_count`) muss stets vor technischen Kriterien (Mapping-Schritte) stehen.
   - Die Parzimonie (Occam’s Razor: $|members|$) darf nur bei gleicher Informationsabdeckung greifen.
2. **Keine Erfindung von Verknüpfungsqualitäten**:
   - `kind="none"` darf niemals als „nicht kombinierbar“ bezeichnet werden.
   - Es dürfen keine Match Rates oder Join-Erfolgsquoten simuliert werden.
3. **Pydantic- und Frontend-Synchronisation**:
   - Bei Erweiterung von `Combination` müssen [`backend/models/results.py`](backend/models/results.py:1) und [`frontend/js/views.js`](frontend/js/views.js:1) (Funktion `combinationCard`) synchron gehalten werden.
   - Das Strict-CSP-Prinzip im Frontend verbietet `innerHTML`.
