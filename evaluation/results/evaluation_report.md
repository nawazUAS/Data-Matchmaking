# Evaluationsbericht (automatisch erzeugt)

## 1. Aufbau

- Katalog: 34 Datensätze; Lexikonversion 1.0; Ground Truth: 22 Fälle.
- Wertbar (≥ 1 Soll-Treffer „Bestätigt (Katalog)“): 21; nicht wertbar: GT_007.
- Eingaben: nur `gt_cases` (Vorhaben, Forschungsfrage, Jahreszahlen aus Zeitraum). Referenz: nur `gt_datsets` (Dataset_ID, Zuordnungsstatus), getrennt geladen. Die Ground-Truth-Datei wird nicht verändert.
- Soll = „Bestätigt (Katalog)“. Offene Katalogvarianten (z. B. `PAPER-BISTA` → BISTA-DOM/-MOF) sind neutral und werden vor der Berechnung aus dem Ranking entfernt. `EXT-`/`PAPER-` ohne Katalogbezug sind nicht auffindbar und gehen nicht in die Metriken ein.
- Ranking = BM25-Suchrang (Funktion 2a). Die Einzelbewertung (Funktion 2b) ändert das Ranking nicht.
- Zufallsbasis (erwarteter Recall@k bei zufälliger Auswahl): k=3: 0.09, k=5: 0.15, k=10: 0.29.

## 2. Quantitative Ergebnisse (Funktion 2: Wiederfinden der Referenzdatensätze)

Precision und F1 sind nur eingeschränkt aussagekräftig: Die Ground Truth enthält nur die im Paper genannten Datensätze; zusätzliche Vorschläge können fachlich sinnvoll sein. Sie sind hier eine konservative untere Schranke. Der Recall ist das Hauptmaß.

**Variante „frage“ (nur Forschungsfrage) – alle wertbaren Fälle** (n = 21 wertbare Fälle)

| k | Recall@k | Precision@k | F1@k | Trefferquote (≥1 Soll) | Vollständig (alle Soll) |
|---|---|---|---|---|---|
| 3 | 0.60 | 0.38 | 0.45 | 0.71 | 0.48 |
| 5 | 0.77 | 0.32 | 0.43 | 0.90 | 0.62 |
| 10 | 0.89 | 0.23 | 0.33 | 0.95 | 0.81 |

MRR: 0.60; Median-Rang des ersten Soll-Treffers: 2

**Variante „frage“ – nur Fälle ohne Datensatznennung im Eingabetext** (n = 21 wertbare Fälle)

| k | Recall@k | Precision@k | F1@k | Trefferquote (≥1 Soll) | Vollständig (alle Soll) |
|---|---|---|---|---|---|
| 3 | 0.60 | 0.38 | 0.45 | 0.71 | 0.48 |
| 5 | 0.77 | 0.32 | 0.43 | 0.90 | 0.62 |
| 10 | 0.89 | 0.23 | 0.33 | 0.95 | 0.81 |

MRR: 0.60; Median-Rang des ersten Soll-Treffers: 2

Fälle mit Katalogkürzel im Eingabetext (frage): keine

**Variante „vorhaben“ (Vorhaben + Forschungsfrage) – alle wertbaren Fälle** (n = 21 wertbare Fälle)

| k | Recall@k | Precision@k | F1@k | Trefferquote (≥1 Soll) | Vollständig (alle Soll) |
|---|---|---|---|---|---|
| 3 | 0.53 | 0.37 | 0.42 | 0.67 | 0.43 |
| 5 | 0.70 | 0.30 | 0.41 | 0.81 | 0.57 |
| 10 | 0.81 | 0.21 | 0.31 | 0.90 | 0.67 |

MRR: 0.61; Median-Rang des ersten Soll-Treffers: 2

**Variante „vorhaben“ – nur Fälle ohne Datensatznennung im Eingabetext** (n = 20 wertbare Fälle)

| k | Recall@k | Precision@k | F1@k | Trefferquote (≥1 Soll) | Vollständig (alle Soll) |
|---|---|---|---|---|---|
| 3 | 0.51 | 0.37 | 0.42 | 0.65 | 0.40 |
| 5 | 0.68 | 0.31 | 0.41 | 0.80 | 0.55 |
| 10 | 0.80 | 0.22 | 0.32 | 0.90 | 0.65 |

MRR: 0.62; Median-Rang des ersten Soll-Treffers: 2

Fälle mit Katalogkürzel im Eingabetext (vorhaben): GT_018 (iMIR)

## 3. Ergebnisse je Fall (Variante „frage“)

| GT_ID | Soll | Neutral | Rang 1. Treffer | Recall@5 | Recall@10 | Top-5 |
|---|---|---|---|---|---|---|
| GT_001 | JANIS-Ustan, MiDi | – | 2 | 1.00 | 1.00 | JANIKA, MiDi, JANIS-Ustan, Ida, SIFCT |
| GT_002 | AUSTA | BISTA-DOM | 5 | 1.00 | 1.00 | JANIKA, GuV, JANIS-Ustan, Ida, AUSTA |
| GT_003 | AUSTA | – | 3 | 1.00 | 1.00 | SIFCT, SITS, AUSTA, VJKRE, BAKIS-M |
| GT_004 | BISTA-DOM, GuV, ZISTA | – | 1 | 0.67 | 1.00 | ZISTA, iMIR, GuV, MaMFI, MaMFI-FIL |
| GT_005 | MiFID | BISTA-DOM, BISTA-MOF | 17 | 0.00 | 0.00 | SIFCT, MiDi, SITS, JANIKA, JANIS-Ustan |
| GT_006 | CSDB | – | 3 | 1.00 | 1.00 | SHS-DB, SHS-Base plus, CSDB, IFS-Base, MiFID |
| GT_007 | – (nicht wertbar) | AnaCredit | – | – | – | – |
| GT_008 | MiDi, SITS | – | 3 | 1.00 | 1.00 | SIFCT, JANIKA, SITS, MiDi, JANIS-Ustan |
| GT_009 | CSDB, SHS-Base plus | – | 5 | 0.50 | 0.50 | Ida, JANIKA, SHS-DB, JANIS-Ustan, SHS-Base plus |
| GT_010 | CSDB, IFS-Base | – | 1 | 0.50 | 1.00 | IFS-Base, JANIKA, ZISTA, iMIR, SHS-DB |
| GT_011 | BOP-F, BOP-HH | – | 1 | 1.00 | 1.00 | BOP-HH, BOP-F, PHF, Ida, JANIKA |
| GT_012 | BOP-F, BOP-HH | – | 1 | 1.00 | 1.00 | BOP-HH, BOP-F, PHF, Ida, JANIKA |
| GT_013 | JANIS-Ustan, MiDi, SITS | – | 2 | 0.67 | 1.00 | JANIKA, JANIS-Ustan, SIFCT, Ida, SITS |
| GT_014 | SIFCT, SITS | – | 1 | 1.00 | 1.00 | SIFCT, SITS, AUSTA, AUSTANB, MaMFI-FIL |
| GT_015 | BAKIS-M, CSDB, JANIS-Ustan, MaMFI, SHS-Base plus, VJKRE | BISTA-DOM, BISTA-MOF | 4 | 0.33 | 0.67 | Ida, JANIKA, SHS-DB, VJKRE, BAKIS-M |
| GT_016 | MaMFI, VJKRE | BISTA-DOM, BISTA-MOF | 1 | 1.00 | 1.00 | MaMFI, MaMFI-FIL, Ida, JANIKA, VJKRE |
| GT_017 | BOP-HH, PHF | – | 1 | 1.00 | 1.00 | BOP-HH, PHF, BOP-F, FLS, JANIFU-Geo 3 |
| GT_018 | iMIR | – | 2 | 1.00 | 1.00 | ZISTA, iMIR, VJKRE, BAKIS-M, BLS |
| GT_019 | BLS, ZISTA | – | 6 | 0.00 | 1.00 | Ida, JANIKA, VJKRE, BAKIS-M, JANIS-Ustan |
| GT_020 | CSDB, SHS-DB | – | 1 | 1.00 | 1.00 | SHS-DB, SHS-Base plus, CSDB, IFS-Base, MiFID |
| GT_021 | RWI-GEO-RED | – | 1 | 1.00 | 1.00 | RWI-GEO-RED |
| GT_022 | AnaCredit, JANIKA | – | 5 | 0.50 | 0.50 | BAKIS-M, VJKRE, BISTA-MOF, Ida, JANIKA |

## 4. Kombinationsprüfung (Funktion 3, deskriptiv)

Es gibt in der Ground Truth kein Label „kombinierbar / nicht kombinierbar“. Geprüft wird deshalb nur, ob das System für Referenzpaare eine **dokumentierte Verknüpfungsmöglichkeit anhand der Metadaten** erkennt. „Im Paper verknüpft“ stammt aus Texten der Ground Truth (`evaluation/documented_links.py`) und belegt nicht, dass die Verknüpfung über die im Katalog dokumentierten Identifikatoren erfolgte. Es werden keine Match Rates oder Join-Verluste berechnet.

- Paare in Referenzsets (≥ 2 Soll-Datensätze, 15 Fälle): 33.
- Davon im Paper ausdrücklich verknüpft: 8; vom System als dokumentiert verknüpfbar erkannt (direkt/indirekt): 7. Nicht erkannt: GT_015: BAKIS-M – JANIS-Ustan.
- Im Paper ausdrücklich nicht verknüpft: 2; System erkennt dort keine dokumentierte Möglichkeit: 2 (konsistent, aber ohne Aussagekraft über Kombinierbarkeit).
- Paare ohne Label (23): direkt 11, indirekt 7, keine dokumentierte Möglichkeit erkannt 5. Diese Verteilung ist **nicht** als Genauigkeit zu lesen.
- Einzelergebnisse: `pairs.csv`.

## 5. Qualitative Bewertung zusätzlicher Vorschläge

`additional_suggestions.csv` listet je Fall die Top-5-Vorschläge, die nicht zur Soll-Menge gehören, mit Suchbegriff-Treffern und dokumentierter Verknüpfungsmöglichkeit zu den Referenzdatensätzen. Die Spalte `fachliche_einschaetzung_manuell` ist bewusst leer: Die fachliche Einordnung muss durch Fachpersonen erfolgen (GES-003/INT-001). Zusatzvorschläge werden **nicht** automatisch als falsch gewertet.

- Vorschläge außerhalb der Soll-Menge in Top-5 (Variante „frage“): 71 über 21 Fälle (Ø 3.4 je Fall).

## 6. Ausweisung fehlender Informationen und Unsicherheiten

- Bei jeder Einzelbewertung ist die Dimension „Verfügbarkeit der Variablen“ immer „Unbekannt“ (kein Variablenverzeichnis im Katalog); räumliche Abdeckung ist immer „Unbekannt“ bzw. „Nicht bewertet“.
- Fehlendes `end_year` wird als „Ende nicht dokumentiert“ geführt und führt bei gegebenem Zeitraum zu „Unbekannt“ statt „Erfüllt“.
- Soll-Datensätze mit Zeitstatus „Unbekannt“ (Variante „frage“, wegen fehlendem `end_year`): GT_001: JANIS-Ustan, MiDi, GT_008: MiDi, SITS, GT_009: SHS-Base plus, GT_011: BOP-F, BOP-HH, GT_012: BOP-F, BOP-HH, GT_013: JANIS-Ustan, MiDi, SITS, GT_014: SIFCT, SITS, GT_015: BAKIS-M, JANIS-Ustan, SHS-Base plus, GT_018: iMIR, GT_020: SHS-DB.
- Match Rate, Join-Verlust und Anteil fehlender IDs werden in jeder Kombination als „nicht verfügbar“ ausgewiesen.

## 7. Einschränkungen dieser Evaluation

- Kleine Stichprobe (21 wertbare Fälle), eine Ground Truth aus veröffentlichten Papers; unvollständig bezüglich weiterer geeigneter Datensätze (Counterfactual-Problem, INT-001).
- **Kein blinder Test:** Das Lexikon wurde nach Kenntnis der Ground Truth geschrieben (siehe `matchmaking/lexicon.py`) und danach nicht auf die Ergebnisse nachjustiert. Die Werte sind eine Plausibilitäts-/Entwicklungsmessung, keine unabhängige Validierung.
- Teile der Forschungsfragen formulieren die Daten sehr nah am Katalog (z. B. Nennung von Kürzeln). Deshalb werden Ergebnisse auch ohne diese Fälle ausgewiesen (Abschnitt 2).
- Das Ranking beruht auf Textübereinstimmung mit Namen/Kategorie/Teilbeständen. Inhalte der Datensätze (Variablen) sind nicht im Katalog; die Eignung wird daher nur grob erfasst.
- Keine Bewertung durch Fachpersonen erfolgt (Kategorie C steht aus, vgl. Interviewdokumentation 4.13).
