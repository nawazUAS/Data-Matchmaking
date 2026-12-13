# Gesprächs- und Interviewdokumentation

**Projekt:** Seminar Digitale Transformation · M.Sc. Wirtschaftsinformatik · Frankfurt University of Applied Sciences · Gruppe 6 (Emmanuel David, Nawaz Ali Hanif, Arvand Hashemi, Julian Reis, Niraj Rao)

**Arbeitstitel:** „Von der Forschungsfrage zur Datengrundlage: Ein Workflow zur Identifikation und Bewertung kombinierbarer Datensätze“

**Stand:** Version 1.1 vom 11.12.2026. Erfasst sind GES-001, GES-002, GES-003, GES-004, GES-005, INT-001 und INT-002.

## Hinweise zur Nutzung und zu den Konventionen dieser Datei

Diese Datei ist die zentrale, fortlaufend erweiterte Wissensgrundlage zu allen Gesprächen des Projekts. Sie ist so angelegt, dass eine KI ohne Zugriff auf die Originaltranskripte die Inhalte, Argumentationen, Erfahrungen, Probleme und Erkenntnisse nachvollziehen kann. Die Einzelgespräche (Kapitel 3) bleiben unverändert erhalten; die gesprächsübergreifende Synthese steht in Kapitel 4 und verweist immer auf die Gesprächs-IDs.

**Kennzeichnung der Aussagearten (gilt im gesamten Dokument):**

- **\[A\]** Aussage des Gesprächspartners, sinngemäß wiedergegeben (Paraphrase).
- **\[Z\]** Wörtliches Zitat. Nur verwendet, wenn der Wortlaut im Transkript eindeutig vorliegt. Alles ohne \[Z\] ist Paraphrase.
- **\[G\]** Aussage oder Position der Projektgruppe (Studierende) im Gespräch.
- **\[D\]** Ableitung, Interpretation oder Schlussfolgerung dieser Dokumentation. Das war im Gespräch nicht so gesagt und ist als Vorschlag für die Projektarbeit zu verstehen.
- **\[U\]** Unsichere Stelle. Das Transkript ist an dieser Stelle lückenhaft, mehrdeutig oder offensichtlich fehlerhaft erkannt.

**Hinweise zur Quellenqualität:**

- Alle Transkripte sind automatisch erzeugt (u. a. TurboScribe-Hinweis in den Interviewtranskripten). Sie enthalten Erkennungsfehler, insbesondere bei Eigennamen, Datensatz- und Identifikatorbezeichnungen und bei Sprecherwechseln.
- Namen von Gesprächspartnern (Pol Van Rijn, Dominik Boddin) stammen aus den Dateinamen, nicht aus den Transkripten. Datumsangaben von GES-001, GES-002 und INT-001 stammen ebenfalls aus den Dateinamen.
- Der Name des Gesprächspartners von INT-002 (Cornelius Kruse) wird im Transkript genannt. Das Datum von INT-002 (08.12.2026) ist eine Angabe der Gruppe, das Datum von GES-005 (10.12.2026) steht auch im Dateinamen.
- Das Transkript von INT-002 bricht nach 30 Minuten ab; das Ende des Interviews fehlt. Das Transkript von INT-002 hat keine Sprecherlabels.

- In den Transkripten von GES-002 und INT-001 gibt es keine oder nur teilweise Sprecherlabels. Die Zuordnung von Aussagen zu Personen ist daher teils erschlossen.
- „Gabriel“ bzw. „Gabriela“ in den Transkripten ist die Betreuerin Prof. Gabriela Alves Werb, Ph.D.

**Zur Kapitelnummerierung:** Die Arbeitsanweisung nennt die gesprächsübergreifende Synthese „Kapitel 5“, weil ihre eigene Gliederung „4.“ für die Strukturvorgabe verwendet. In dieser Datei ist die Synthese durchgehend als **Kapitel 4** nummeriert. Inhaltlich entspricht sie dem geforderten Kapitel „Aggregierte Erkenntnisse über alle Gespräche“.

**Fortschreibung:** Neue Gespräche werden als Abschnitt 3.n mit der unten beschriebenen Grundstruktur angehängt, in der Übersicht (Kapitel 2) ergänzt und in Kapitel 4 eingearbeitet. Eine Checkliste steht im Anhang C.

## 1. Projektkontext und Zielsetzung

### 1.1 Arbeitsrahmen

Die Arbeit entsteht im Seminar „Digitale Transformation“ des Masterstudiengangs Wirtschaftsinformatik (Fachbereich 2: Informatik und Ingenieurwissenschaften) an der Frankfurt University of Applied Sciences. Betreuerin und Prüferin ist Prof. Gabriela Alves Werb, Ph.D. Die Gruppe 6 besteht aus fünf Personen. Laut Exposé ist ein Bearbeitungszeitraum von acht Wochen vorgesehen. Das Exposé ist auf den 08.11.2026 datiert. Das Thema hat einen Bezug zur Deutschen Bundesbank (Logo auf dem Exposé; Gesprächspartner aus dem Bundesbank-Umfeld; die Bundesbank dient als Anwendungsbeispiel, ist aber laut Gruppe nicht die Begrenzung des Ansatzes, siehe GES-002).

### 1.2 Problemstellung (Stand Exposé)

Empirische Untersuchungen in den Wirtschafts- und Finanzwissenschaften erfordern in der Regel die Zusammenführung mehrerer Datenquellen, weil ein einzelner Datensatz selten alle relevanten Informationen enthält. Das Exposé nennt als Beispiel die Verknüpfung geografischer Informationen über Hochwasserrisiken mit Bankkreditdaten (Faiella & Natoli, 2018). Die Auswahl einer geeigneten Datengrundlage ist anspruchsvoll: Daten stammen von verschiedenen Anbietern und unterscheiden sich in Inhalt und Struktur. Die im Exposé zitierte Literatur beschreibt, dass Forschende Schwierigkeiten haben, Forschungsfragen in konkrete Datenanforderungen zu übersetzen und passende Datensätze zu identifizieren. Uneinheitliche Variablenbezeichnungen, lückenhafte Metadaten und fehlende Angaben zur zeitlichen und geografischen Aufteilung erschweren die Suche. Forschende müssen deshalb bewerten, ob ein Datensatz inhaltlich relevant ist und ob er sich mit weiteren Datenquellen kombinieren lässt.

Als bestehende Ansätze nennt das Exposé unter anderem Google Dataset Search (metadatenbasierte Auffindbarkeit), den Ansatz von Färber und Leisinger (2021, Datensatzempfehlung als überwachte Textklassifikation auf Basis von Problembeschreibungen), DataFinder (Viswanathan et al., 2023, Empfehlung aus natürlichsprachlichen Beschreibungen), den Data Set Knowledge Graph (Färber & Lamprecht, 2021) sowie LLM-basierte Ansätze (Li et al., 2025). Als offene Lücke wird formuliert, dass diese Stränge nicht zu einem durchgängigen Prozess von der Forschungsfrage bis zur begründeten Empfehlung einer kombinierbaren Datengrundlage verbunden sind.

### 1.3 Forschungsfrage und Forschungsziel

**Forschungsfrage (Exposé, sinngemäß):** Inwiefern können Forschende in den Wirtschafts- und Finanzwissenschaften dabei unterstützt werden, zunächst konkrete Datenanforderungen aus einer Forschungsfrage abzuleiten und auf dieser Grundlage geeignete sowie miteinander kombinierbare Datenquellen zu identifizieren und zu bewerten?

**Forschungsziel:** Konzeption und prototypische Umsetzung eines Workflows, der ausgehend von einer natürlichsprachlich formulierten Forschungsfrage (1) strukturierte Datenanforderungen ableitet, (2) potenziell relevante Datensätze bzw. Datenquellen identifiziert, (3) deren inhaltliche Eignung bewertet, (4) deren potenzielle Kombinierbarkeit bewertet und (5) eine nachvollziehbare, begründete Empfehlung für eine Datengrundlage ausgibt. Der angestrebte Beitrag liegt darin, bislang getrennt betrachtete Aufgaben zu verbinden und nicht nur die Relevanz einzelner Datensätze, sondern ihre gemeinsame Verwendbarkeit zu betrachten.

**Zentrale Unterscheidung:** Inhaltliche Eignung eines einzelnen Datensatzes ist nicht gleich Kombinierbarkeit mehrerer Datenquellen. Ein Datensatz kann relevant sein, ohne sich sinnvoll mit einem anderen verknüpfen zu lassen (etwa wegen fehlender gemeinsamer Identifikatoren, fehlendem zeitlichem Overlap oder unterschiedlicher Beobachtungseinheit).

### 1.4 Dimensionen der Bewertung

Der Workflow soll nach Arbeitsanweisung und Exposé u. a. folgende Dimensionen berücksichtigen: benötigte Variablen und inhaltliche Merkmale; Beobachtungseinheiten und Analyseebenen; zeitliche Abdeckung und Granularität; geografische Abdeckung und Granularität; vorhandene Identifikatoren und Verknüpfungsmerkmale; Datenstruktur und Format; Verfügbarkeit und Qualität der Metadaten; potenzielle Einschränkungen bei gemeinsamer Verwendung. Aus den Gesprächen kommen weitere Kandidaten hinzu (Füllgrad/Missings, Zugriffs- und Vertraulichkeitsregeln, Verfügbarkeit von Mapping-Tabellen), siehe Kapitel 4.

### 1.5 Methodik und Projektphasen

Die Arbeit folgt einem gestaltungsorientierten Ansatz (Design Science Research, Hevner et al., 2004): Konzeption, prototypische Umsetzung, Evaluation. Das Exposé sieht folgende Phasen vor: (1) Literaturrecherche zu Data Discovery, Dataset Recommendation und Datenkompatibilität; (2) Anforderungsanalyse, ergänzt durch Gespräche mit Forschenden oder Datenexpertinnen und -experten; (3) Konzeption eines mehrstufigen Workflows (Forschungsfrage in strukturierte Datenanforderungen, Identifikation anhand von Metadaten, Kompatibilitätsbewertung, Kenntlichmachung unklarer Fälle); (4) prototypische Umsetzung mit öffentlich zugänglichen Datenangeboten (Eurostat, Destatis, Deutsche Bundesbank infrage kommend), regelbasierten und metadatenbasierten Verfahren, gegebenenfalls Sprachmodellen; (5) Evaluation. Für die Evaluation nennt das Exposé zwei Optionen: Option 1 – ausgewählte Forschungsfragen mit Expertenfeedback zu Eignung, Plausibilität und Vollständigkeit; Option 2 – Benchmarking gegen bestehende Verfahren wie Keyword-Suche, ggf. mit experimentellem Design.

### 1.6 Rolle der Gespräche im Projekt

Gespräche sollen praktische Anforderungen erheben (Kategorie A), fachlichen Austausch und Hinweise liefern (Kategorie B) und später die Konzeption und den Prototyp validieren (Kategorie C). Die Betreuerin empfahl im Exposé-Feedback (GES-003), Experten sowohl in der Konzeptionsphase (Vorgehen, Gedankenweg und Schwierigkeiten von Forschenden) als auch in der Entwicklungsphase (Passung zum mentalen Modell, Edge Cases) einzubinden.

### 1.7 Zweck dieser Dokumentation

Die Datei soll (a) die Gesprächsinhalte dauerhaft und kontextreich festhalten, (b) deren Bezug zum Workflow und zu den Anforderungen herstellen, (c) Übereinstimmungen, Widersprüche und Lücken zwischen den Gesprächen sichtbar machen und (d) bei späteren Aufgaben (Literaturrecherche, Anforderungsanalyse, Konzeption, Prototyp, Evaluation, Textarbeit) als Wissensgrundlage dienen, ohne dass die Originaltranskripte nötig sind.

### 1.8 Projektstand zum Dokumentationszeitpunkt (11.12.2026)

**\[D\]** Aus den Gesprächen ergibt sich folgender Stand: Die Gruppe hat das Exposé eingereicht (08.11.2026) und Feedback erhalten. Sie erhebt Anforderungen über Expertengespräche, hat von der Bundesbank einen Metadaten-JSON-Katalog und Mapping-Tabellen erhalten (GES-002), hat begonnen, Bundesbank-Discussion-Papers als Ground Truth auszuwerten (GES-004), und plant eine Evaluation anhand veröffentlichter Papers mit bekannten Datensatzkombinationen (GES-002, GES-003, INT-001). Die Konzeptions- und Prototypphase ist noch nicht abgeschlossen. Gespräche der Kategorie C haben noch nicht stattgefunden.
**Fortschreibung 11.12.2026 \[D\]:** Inzwischen liegt ein zweites Experteninterview vor (INT-002). Laut GES-005 entwirft die Gruppe derzeit das Konzept; danach folgen Entwicklung und Evaluation, ergänzt um Feedback von Fachleuten. Als nächster Meilenstein steht die Zwischenpräsentation an.

## 2. Übersicht aller Gespräche

| ID      | Datum                      | Gesprächspartner / Funktion                                                                                                                                            | Institution         | Kategorie | Thematischer Schwerpunkt                                                                                                                      | Status                                       |
| ------- | -------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------- | --------- | --------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------- |
| GES-001 | 20.10.2026 (lt. Dateiname) | Prof. Gabriela Alves Werb, Ph.D., Betreuerin und Prüferin                                                                                                              | Frankfurt UAS       | B         | Auftaktmeeting: Problemhintergrund, Unterschiede zwischen Disziplinen, Vorgehensvorschlag, Stakeholder, Evaluationsideen, Gruppenorganisation | geführt, dokumentiert                        |
| GES-002 | 09.11.2026 (lt. Dateiname) | Pol Van Rijn (Name lt. Dateiname), Informatiker bei der Bundesbank, Bearbeiter des überarbeiteten Antragsformulars und Datenkatalogs \[U: Abteilung, vermutlich FDSZ\] | Deutsche Bundesbank | B         | Metadaten-JSON, Identifikatoren, Mapping-Tabellen, Join-Ketten, Data Reports, Erfolgsmessung, Zugriffsbeschränkungen                          | geführt, dokumentiert                        |
| GES-003 | undatiert, nach 08.11.2026 | Prof. Gabriela Alves Werb, Ph.D. (Verfasserschaft angenommen), schriftliches Feedback im Exposé-PDF                                                                    | Frankfurt UAS       | B         | Feedback zu Problemstellung, Forschungszielen, Methodik, Evaluation, Gliederung                                                               | Unterlage liegt vor, dokumentiert            |
| GES-004 | 16.11.2026 (lt. Dateiname) | Prof. Gabriela Alves Werb, Ph.D.                                                                                                                                       | Frankfurt UAS       | B         | Betreuungsgespräch nach Exposé: Ansprechpartner, interne Antragsdaten, geplante Expertengespräche, Bewertungskriterien, DSR-Feedback-Loop     | geführt, dokumentiert                        |
| INT-001 | 01.12.2026 (lt. Dateiname) | Dominik Boddin (Name lt. Dateiname), Volkswirt, stellv. Gruppenleiter Survey- und Unternehmensdaten, forscht selbst mit den Daten                                      | Deutsche Bundesbank | A         | Datensuchprozess, Datenanforderungen, Verknüpfungsqualität, Missings, Zeitgranularität, Kompromisse, Evaluationsidee                          | geführt, dokumentiert (zwei Transkriptteile) |
| INT-002 | 08.12.2026 | Cornelius Kruse, Doktorand, Datennutzer des Forschungsdaten- und Servicezentrums (Bankenaufsicht und -regulierung) | Goethe-Universität Frankfurt | A | Datensuche, Datenanforderungen, Matching, Granularität, Auswahlkriterien, Proxys, Systemanforderungen, Evaluation | geführt, dokumentiert (Transkript nach 30 Minuten abgebrochen) |
| GES-005 | 10.12.2026 | Prof. Gabriela Alves Werb, Ph.D. | Frankfurt UAS | B | Forschungsbeitrag, Bewertungsdimensionen, Metriken für Datensatzmengen, Mindesteingaben, Umfang, Zwischenpräsentation | geführt, dokumentiert |

## 3. Einzelne Gespräche

Jedes Gespräch folgt derselben Grundstruktur (Metadaten, dann Abschnitte x.1 bis x.7). Die Reihenfolge ist chronologisch nach Gesprächsdatum, das undatierte schriftliche Feedback (GES-003) steht vor dem Meeting vom 16.11.2026 (GES-004), auf das es sich vermutlich bezieht **\[U\]**.

---

### 3.1 GES-001 – Auftaktmeeting mit der Betreuerin: Problemhintergrund und Vorgehensrahmen

**Metadaten**

- **Gesprächs-ID:** GES-001
- **Gesprächsdatum:** 20.10.2026 (aus dem Dateinamen; im Transkript nicht genannt)
- **Gesprächspartner:** Prof. Gabriela Alves Werb, Ph.D. (Sprecherin „Alves“)
- **Funktion / fachlicher Hintergrund:** Professorin, Betreuerin und Prüferin der Arbeit; Initiatorin der Themenstellung; kennt die Forschungslogik in Informatik und Wirtschaftswissenschaften, hat Zugang zu Kontakten im Umfeld der Bundesbank (Forschungsdaten- und Servicezentrum, Forschende) und zu einer intern gepflegten Liste von Papers mit Bundesbank-Daten.
- **Institution:** Frankfurt University of Applied Sciences
- **Gesprächskategorie:** B (Betreuungs- und Auftaktgespräch, kein Interviewleitfaden)
- **Interviewformat:** Informelles Fachgespräch mit Impulsvortrag der Betreuerin und Fragerunde der Studierenden
- **Teilnehmende aus unserer Gruppe:** mehrere Gruppenmitglieder („Studenten“, im Transkript ohne Namen); Fragen wurden von mindestens zwei Personen gestellt; eine Person schrieb mit.
- **Quelle:** Alves_Werb_Auftakt_Transkript_20-10-26.pdf (strukturierte Fassung der automatischen Transkription, Fragen als Q1–Q5 markiert; 6 Seiten)

#### 3.1.1 Zielsetzung und Gesprächskontext

Das Gespräch ist das Auftaktmeeting zum Projekt. Die Betreuerin erläuterte den Hintergrund der Themenstellung, skizzierte einen möglichen Vorgehensrahmen und beantwortete vorbereitete Fragen der Gruppe. Es fand ganz zu Beginn der Projektphase statt, vor der Literaturrecherche und vor dem Exposé. Im Mittelpunkt standen die Fragen, wie Forschende in den Wirtschaftswissenschaften an Daten kommen, wie ein Assistenzworkflow aussehen könnte, was aus der bestehenden Literatur nutzbar ist und wen die Gruppe wann in die Arbeit einbeziehen kann.

#### 3.1.2 Thematische Inhalte und Gesprächsverlauf

**(a) Hintergrund: Wie Forschung zu Daten kommt – Unterschiede zwischen Disziplinen**

**\[A\]** Forschung ist ein Zusammenspiel aus einer interessanten Frage und einem Vorgehen, idealerweise gekoppelt mit Daten, die zur Lösung genutzt werden können. Wie das abläuft, unterscheidet sich je nach Disziplin.

**\[A\]** In der Informatik gibt es oft ein etabliertes Vorgehen für ein Problem, zum Beispiel die Erkennung von Bildinhalten. Jemand entwickelt eine Methode und kuratiert dabei einen Datensatz, der mitveröffentlicht wird. Nachfolgende Arbeiten verwenden diesen Datensatz als Benchmark und versuchen, bessere Ergebnisse darauf zu erzielen. Es gibt also einen Target-Datensatz, und viele Arbeiten arbeiten mit genau einem Datensatz.

**\[A\]** In den Wirtschaftswissenschaften (BWL, VWL) gibt es dagegen häufig kein fertiges Datenset zum Problem. Die Beschaffung oder Kuratierung der Daten ist oft selbst Teil der Forschungsleistung. Forschende überlegen, wie sie einen Datensatz erheben oder aus mehreren bestehenden Daten einen passenden zusammensetzen. Manche Daten sind öffentlich nicht verfügbar. Dann muss man zum Beispiel selbst eine Umfrage durchführen, andere Erhebungsmethoden anwenden oder sich an ein Forschungsdatenzentrum wenden, um Zugriff zu bekommen.

**\[A\]** Es gibt fast nie den einen Ort, an dem man sich alles „zusammenbasteln“ kann (sinngemäß „Data Shop“). Ein Forschungsdatenzentrum hat Daten, aber mit Zugangsbeschränkungen. Häufig müssen Forschende zusätzlich eigene Daten mitbringen (zugekaufte Daten oder selbst aus öffentlichen Quellen erhobene Daten). Alles muss zusammengeführt werden. Der Weg ist daher mühsam.

**(b) Motivation der Aufgabe**

**\[A\]** Die Leitfrage lautet: Könnte man Forschende ein Stück weit unterstützen, wenn sie ihre Forschungsfrage in wenigen Sätzen oder einem Absatz formulieren? Ab dieser Formulierung könnte man sie begleiten, das Mindestset an benötigten Informationen bestimmen, das Ganze einigermaßen strukturieren und vorschlagen, welche Daten zur Beantwortung nötig wären und wo sie zu bekommen sind.

**\[A\]** Eine zweite Kernfrage lautet: Kann man die Daten überhaupt verknüpfen? Beispiel: Daten zur Gesamtwirtschaft liegen auf einer ganz anderen Ebene als Daten zu Wertpapieren, Unternehmen oder Haushalten. Um verschiedene Variablen in einem Datensatz zu haben, braucht es eine Art der Verknüpfung. Manchmal passt das nicht, weil die Daten auf unterschiedlichen Ebenen liegen oder die Zeiträume und Frequenzen verschieden sind (jährlich, monatlich, täglich).

**(c) Vorgeschlagener Vorgehensrahmen für die Gruppe**

**\[A\]** Die Betreuerin schlug drei Schritte vor und betonte, nicht alle Probleme müssten gelöst werden:

- **Prozess verstehen:** Wie funktioniert der Prozess, als Forschende Daten zu finden, welche Bestandteile hat er, welche Fragen muss man sich stellen?
- **Bestehende Methoden sichten:** Das Problem ist nicht neu, auch andere Disziplinen haben es angegangen. Die Folien enthalten Hinweise auf Forschungspapiere. Diese sind vermutlich nicht „Plug and Play“, aber man kann prüfen, was übernommen werden kann und was fehlt. Daraus ergibt sich der eigene Beitrag. Möglicherweise lässt sich ein Teil mit bestehendem Vorgehen „abhaken“, und die Gruppe fokussiert sich auf einen verbleibenden offenen Punkt. Das könne die Gruppe besser beurteilen, wenn sie tiefer im Thema ist.
- **Verschiedene Akteure einbinden:** Weil das Thema aus mehreren Perspektiven betrachtet werden kann, soll die Gruppe im Verlauf mit unterschiedlichen Akteuren sprechen können.

**(d) Stakeholder und Perspektiven**

**\[A\]** Genannt wurden Personen aus dem Forschungsdaten- und Servicezentrum (FDSZ), die den Datenzugangsprozess betreuen und die „Gatekeeper“ der Bundesbank-Datensätze sind, sowie Forschende. Bei Forschenden soll unterschieden werden zwischen (i) Forschenden in der Bundesbank oder im ESCB (Europäisches System der Zentralbanken), die andere Zugriffsrechte haben, und (ii) externen Forschenden, etwa von Universitäten.

**\[A\]** Vermutung der Betreuerin: Interne Forschende (ESCB) versuchen zuerst, ihre Frage mit internen Datensätzen zu lösen, um nicht nach außen zu gehen. Für Forschende von Universitäten ist die Menge möglicher Daten „im Prinzip unendlich“; sie können, müssen aber nicht mit Bundesbank-Daten arbeiten, daher sei der Prozess vielleicht ganz anders. Die Betreuerin kann Kontakte herstellen und bietet an, weitere Stakeholder-Typen anzuleiten.

**(e) Fragen der Gruppe und Antworten**

**Q1 – Nutzbarkeit bestehender Ansätze und Abgrenzung der Domäne.**

**\[G\]** Die Gruppe verstand, dass nicht alle Ansätze in die Lösung integriert werden müssen, sondern einer als Grundlage dienen kann und an einer Lücke (z. B. zwischen Knowledge Graphs und Dataset Search) angesetzt werden kann.

**\[A\]** Die Betreuerin bestätigte: Aus ihrer Sicht sei keiner der Ansätze die optimale Lösung, sonst wäre das Problem schon gelöst. Es gebe eine Kollektion verschiedener Ansätze. Google Dataset Search liefere zu eingegebenen Keywords eine Liste von Datensätzen, deren Metadaten passen. Das beantworte nicht die Frage, wie man ein Problem löst, und sei „ziemlich weit“ von dem entfernt, was hier gebraucht wird. Der Dataset Knowledge Graph verbinde Datensätze mit Metadaten und Publikationen und werde vor allem genutzt, um zu sehen, wer mit ähnlichen Datensätzen veröffentlicht. Oft seien das aber Papers mit einem einzigen Datensatz. Das sei in der Informatik üblich, in den Sozialwissenschaften dagegen nicht. Deshalb seien viele Ansätze nicht Plug and Play.

**\[G\]** Die Gruppe hielt fest, dass der Fokus auf Economics und Finance liegt und nicht auf KI-Forschungsfragen. Die Betreuerin erläuterte die Begründung dahinter (sinngemäß): Die meisten Papers in KI und Informatik arbeiten mit solchen einzelnen Benchmark-Datensätzen. Die Gruppe sah darin „schon eine Lücke“ **\[U: Der Satzzusammenhang ist im Transkript abgebrochen\]**.

**Q2 – Forschungsfragen: vorgegeben oder selbst entwickelt?**

**\[A\]** Die Gruppe darf sich zunächst selbst Forschungsfragen überlegen. Für die Evaluation sieht die Betreuerin mehrere Wege: (1) Die Gruppe kuratiert selbst einen Datensatz aus Veröffentlichungen, die mit Bundesbank-Daten erstellt wurden. (2) Die Betreuerin kann nach der intern gepflegten Liste solcher Papers fragen. Da die Papers veröffentlicht seien, sei die Liste vermutlich kein Geheimnis. Die Betreuerin relativiert das („Klammern dazwischen“), weil Bundesbank-Datenbestände aus verschiedenen Gründen Lücken haben können. (3) Die Forschungsfrage steht nicht tabellarisch in einer solchen Liste, lässt sich aber aus Abstract oder Paper entnehmen (Forschungsfrage, verwendete Datensätze). (4) Im ungünstigsten Fall geht die Gruppe von den Datensätzen aus, die im FDSZ verfügbar sind. Auf der FDSZ-Webseite gibt es eine Liste der Datensätze, die Forschende erhalten können. Dann kann man z. B. in Google Scholar nach Papers suchen, die diese Datensätze zitieren, und sich die Liste selbst kuratieren.

**Q3 – Begriff „Evaluate“ / FDSZ.**

**\[A\]** Die Gruppe fragte nach der Bedeutung der Abkürzung (im Transkript „RDSC“). Die Betreuerin erklärte: Forschungsdaten Service Zentrum (FDSZ). Sie räumte ein, den Begriff in den Folien definieren zu sollen.

**(f) Einbindung von Forschenden im Projektverlauf**

**\[A\]** Die Gruppe kann überlegen, wen sie in welcher Phase einbezieht. Denkbar: Gespräche mit Forschenden in der Anfangsphase, aber auch am Ende, wenn ein guter Prototyp vorliegt und unter realen Bedingungen getestet werden soll. Forschende könnten den Prototyp „durchklicken“ und Rückmeldung geben, für welche Art von Fragen er gut und für welche weniger gut funktioniert.

**(g) Gruppenorganisation**

**\[A\]** Die Gruppe ist relativ groß. Die Betreuerin hält es für wichtig, eine Arbeitsweise zu klären (Verantwortlichkeiten, Arbeitspakete) und sie zurückzumelden. Änderungen im Verlauf sind in Ordnung, wichtig ist, darüber zu sprechen. Bei größeren Gruppen ist der Koordinationsaufwand deutlich höher als bei Zweier- oder Dreiergruppen.

**Q4/Q5 – Ansprechpartner und Zeitplan.**

**\[G\]** Die Gruppe fragte nach Akteuren bzw. einem groben Gesprächsplan. **\[A\]** Die Betreuerin bat um einen groben Zeitplan, bis wann welcher Input gewünscht ist (nicht bis Semesterende nötig), mit etwas Vorlauf, dann organisiert sie die Ansprechpartner. **\[G\]** Die Gruppe verstand: Es gibt keine dauerhaft zugeordneten Ansprechpartner wie bei anderen Gruppen, sondern themenbezogen werden bei Bedarf Stakeholder vermittelt. **\[A\]** Genau so; bei Bedarf an engerem Kontakt in den nächsten zwei Wochen, etwa zu einem Forschenden oder einer Person aus dem FDSZ, stellt die Betreuerin ihn her. Die Betreuerin steht außerdem selbst für Austausch zur Verfügung.

#### 3.1.3 Zentrale Aussagen und Einschätzungen

- **\[A\]** In den Wirtschaftswissenschaften ist die Datenzusammenstellung häufig selbst Teil der Forschungsleistung; es gibt selten einen Datensatz, der „fertig“ zur Frage passt.
- **\[A\]** Der Weg zu den Daten ist mühsam, weil Daten an verschiedenen Orten liegen, Zugangsbarrieren bestehen und eigene Daten ergänzt werden müssen.
- **\[A\]** Daten liegen oft auf unterschiedlichen Ebenen (Gesamtwirtschaft, Wertpapiere, Unternehmen, Haushalte) und in unterschiedlicher Frequenz. Daher braucht man eine Verknüpfungsmöglichkeit.
- **\[A\]** Die Aufgabe des Workflows: von einer kurzen textuellen Forschungsfrage über ein Mindestset an Informationen zu Datenvorschlägen und einer Einschätzung der Verknüpfbarkeit.
- **\[Z\]** „… keiner davon jetzt die optimale Lösung für dieses Problem, sonst wäre das Problem schon gelöst“ (Einschätzung der bestehenden Ansätze).
- **\[A\]** Google Dataset Search ist keywordbasiert über Metadaten und deshalb weit von einer Problemlösung entfernt; der Dataset Knowledge Graph zeigt eher, wer mit ähnlichen Daten publiziert. Beides unterstellt häufig Papers mit nur einem Datensatz, was in den Sozialwissenschaften unüblich ist.
- **\[A\]** Interne (Bundesbank/ESCB) und externe Forschende haben vermutlich unterschiedliche Prozesse. Interne dürften zunächst intern suchen.
- **\[A\]** Für die Evaluation können veröffentlichte Papers mit Bundesbank-Daten als Referenz dienen; eine Liste führt die Bundesbank intern.
- **\[A\]** Forschende sollten zu Beginn (Prozessverständnis) und am Ende (Test unter realen Bedingungen) einbezogen werden können.

#### 3.1.4 Identifizierte Probleme und Herausforderungen

- **Beschaffung statt Auswahl:** Nicht immer existieren passende öffentliche Daten; teils sind eigene Erhebungen nötig. Der Workflow adressiert nur den Teil, der aus vorhandenen Quellen bedient werden kann **\[D\]**.
- **Verteilte Datenlandschaft mit Zugangshürden:** Es gibt keine zentrale Anlaufstelle; Forschungsdatenzentren haben Zugriffsberechtigungen, Forschende müssen Eigenes mitbringen.
- **Unterschiedliche Ebenen und Frequenzen:** Daten zu Gesamtwirtschaft, Wertpapieren, Unternehmen und Haushalten liegen auf verschiedenen Ebenen; Zeitspannen und Frequenzen weichen ab. Eine Verknüpfung ist nicht selbstverständlich.
- **Schwache Passung bestehender Werkzeuge:** Keyword-/Metadatensuche beantwortet keine Problemlösungsfrage; Knowledge-Graph-Ansätze bauen auf Einzeldatensatz-Papers auf.
- **Unvollständige Referenzdaten:** Die Liste der Papers mit Bundesbank-Daten kann Lücken haben; Forschungsfragen sind nicht tabellarisch erfasst.
- **Organisation:** Große Gruppe, hoher Koordinationsaufwand.

#### 3.1.5 Erkenntnisse und Implikationen für unser Projekt

Die folgenden Punkte sind Ableitungen **\[D\]**, getrennt von den Aussagen oben.

- **Ableitung von Datenanforderungen:** Das „Mindestset an Informationen“ aus einem kurzen Forschungsfragetext ist ein expliziter Auftrag an die Konzeption: Es ist zu definieren, welche Informationen (z. B. Einheiten, Variablen, Zeitraum, Region) mindestens aus einer Forschungsfrage extrahiert bzw. nachgefragt werden müssen.
- **Datensuche und Identifikation:** Die Abgrenzung gegenüber Google Dataset Search (Keyword-Match auf Metadaten) und dem Dataset Knowledge Graph (Einzeldatensatz-Fokus) sollte in der Literatur- und Lückenanalyse explizit herausgearbeitet werden.
- **Bewertung der Dateneignung:** Dateneignung muss auch bedeuten, ob Daten überhaupt zugänglich sind (Zugriffsrechte) oder selbst erhoben werden müssten; das Exposé thematisiert dies bislang kaum.
- **Bewertung der Kombinierbarkeit:** Ebene (Beobachtungseinheit) und zeitliche Auflösung sind laut Betreuerin die typischen Brüche; sie gehören zu den Mindestdimensionen.
- **Gestaltung des Workflows:** Der Workflow ist als begleitender, strukturierender Assistent gedacht, nicht als reine Suchmaschine; Nutzer führen und entscheiden.
- **Evaluation:** Veröffentlichte Papers mit Bundesbank-Daten und eine Kuratierung über FDSZ-Datensatzliste plus Zitationssuche (Google Scholar) bilden eine realistische Ground-Truth-Quelle. Später kann eine Testrunde mit Forschenden folgen (Kategorie C).
- **Zielgruppen:** Interne und externe Forschende sollten als getrennte Nutzergruppen betrachtet werden, mit potenziell verschiedenen Suchstrategien (Hypothese der Betreuerin).

#### 3.1.6 Offene Fragen und weiterer Klärungsbedarf

- Wie unterscheiden sich Datensuchprozesse interner und externer Forschender tatsächlich (die Betreuerin äußerte nur Vermutungen)? Das ist in den geplanten Interviews INT-002 bis INT-006 zu klären.
- Wie vollständig und aktuell ist die intern geführte Liste der Papers mit Bundesbank-Daten, und darf die Gruppe sie nutzen? (Folgt in GES-004: Zugriff auf interne Projektsammlung wird skeptisch gesehen.)
- Welcher Teil des Problems ist durch bestehende Ansätze bereits gelöst, und worauf fokussiert sich der eigene Beitrag? Die Betreuerin erwartet, dass die Gruppe dies nach Einarbeitung selbst bestimmt.
- Der Gedankengang zur Begründung des Wirtschaftsfokus (AI/CS vs. Econ/Finance) ist im Transkript nicht vollständig erfasst **\[U\]**.
- Arbeitsorganisation der Gruppe: Rückmeldung an die Betreuerin war zugesagt; Ergebnis ist hier nicht dokumentiert.

#### 3.1.7 Besonders relevante Aussagen für die weitere Arbeit

- **Literaturrecherche:** Vergleich der Ansätze entlang der Unterscheidung „Relevanzsuche für einen Datensatz“ (Google Dataset Search, DataFinder) versus „Kombination mehrerer Datenquellen für sozialwissenschaftliche Fragen“ (Lücke). Dabei auch die Disziplinunterschiede (Informatik mit Benchmark-Datensatz, Wirtschaftswissenschaften mit Datenkonstruktion) als Begründung der Lücke nutzen.
- **Anforderungsanalyse:** Mindestinformationsset aus Forschungsfragen; Ebene, Zeit und Frequenz als Verknüpfungsbarrieren; Zugangsbarrieren.
- **Workflow-Konzeption:** Strukturierende Begleitung statt reiner Suche; Unterscheidung von Nutzergruppen (intern/extern).
- **Evaluation:** Papers mit Bundesbank-Daten als Test-Cases; Rückmeldung von Forschenden in einer späten Projektphase.

---

### 3.2 GES-002 – Fachgespräch mit einem Informatiker der Bundesbank: Antragsformular, Datenkatalog (JSON), Identifikatoren und Mapping-Tabellen

**Metadaten**

- **Gesprächs-ID:** GES-002
- **Gesprächsdatum:** 09.11.2026 (aus dem Dateinamen „AUD-20261109-WA0022“, einer Audioaufnahme; im Transkript nicht genannt). Das Gespräch fand einen Tag nach dem Datum des Exposés (08.11.2026) statt.
- **Gesprächspartner:** Pol Van Rijn (Name aus dem Dateinamen der Transkriptdatei „Pol_Van_Rijn_Bundesbank_09_11_2026.pdf“). Im Folgenden „der Gesprächspartner“.
- **Funktion / fachlicher Hintergrund:** Informatiker bei der Deutschen Bundesbank, arbeitet an der Überarbeitung des Antragsformulars für den Datenzugang, an einem maschinenlesbaren Datenkatalog (JSON) und an der LLM-gestützten Aufbereitung der Data Reports. Er sagt von sich selbst, er sei kein Ökonom und habe wenig domänenspezifisches Wissen über die Datensätze. Organisatorisch gehört er zum Umfeld des Forschungsdatenzentrums bzw. FDSZ **\[U: Abteilung nicht explizit genannt\]**. Er hat der Gruppe vorab den Metadaten-JSON zugeschickt.
- **Institution:** Deutsche Bundesbank
- **Gesprächskategorie:** B (fachlicher Austausch, kein einheitlicher Interviewleitfaden)
- **Interviewformat:** Informelles Fachgespräch per Videokonferenz mit Bildschirmfreigabe (der Gesprächspartner zeigt das Antragsformular und den Datenkatalog); das Du wurde im Gespräch angeboten.
- **Teilnehmende aus unserer Gruppe:** mehrere Gruppenmitglieder, im Transkript ohne Namen und ohne Sprecherlabels. Die Beiträge der Gruppe sind im Folgenden aus dem Kontext zugeordnet.
- **Quelle:** Pol_Van_Rijn_Bundesbank_09_11_2026.pdf (TurboScribe-Transkript, 8 Seiten, ohne Sprecherlabels)

#### 3.2.1 Zielsetzung und Gesprächskontext

Das Gespräch diente dazu, dem Gesprächspartner das Projekt vorzustellen, den von ihm gelieferten Metadaten-JSON-Katalog und die damit verbundenen Verknüpfungslogiken zu verstehen und Rat zu Bewertungs- und Erfolgskriterien zu bekommen. Es fand in der Phase der Anforderungsanalyse unmittelbar nach Einreichung des Exposés statt. Der Gesprächspartner war zunächst unsicher, was genau das Ziel der Gruppe sei; ein großer Teil des Gesprächs klärte deshalb die Zielstellung. Daneben gab er Hinweise zu verfügbaren Daten und zur Frage, was an Referenzdaten (Forschungsfragen mit zugehörigen Datensätzen) bereitgestellt werden kann.

#### 3.2.2 Thematische Inhalte und Gesprächsverlauf

**(a) Projektvorstellung durch die Gruppe**

**\[G\]** Die Gruppe beschrieb ihre Aufgabe: Forschung in Economics und Finance soll dabei unterstützt werden, zu einer Forschungsfrage passende Datensätze zu finden, die möglichst miteinander kombinierbar sind. Geplant ist eine Art Verarbeitungspipeline oder ein Agent. Die Forschungsfrage wird im Chatfenster eingegeben, der Agent identifiziert daraus Kriterien bzw. Variablen, sucht per Keyword-Suche oder semantisch im Netz nach passenden Datensätzen und prüft diese anhand eines noch zu definierenden Kriterienkatalogs auf (1) Passung zur Forschungsfrage und (2) Kombinierbarkeit untereinander. Die Entscheidung bleibt beim Anwender.

**\[G\]** Die Gruppe stellte klar, dass sie keine maßgeschneiderte Lösung für die Bundesbank bauen will, sondern primär für Forschende. Die Bundesbank ist ein Beispiel und liefert wertvollen Input; die Gruppe ist nicht auf die Datensätze beschränkt, die man mit bestimmten Benutzerberechtigungen sehen kann, und braucht keine Einblicke in vertrauliche Daten. Sie möchte eine Meta-Perspektive eines Ökonomen auf Bewertungskriterien und auf die Art, wie gesucht wird.

**\[G\]** Begründung der Mehrdatensatz-Perspektive: Außerhalb der Informatik reicht selten ein Datensatz, Ökonomen und Finanzforschende brauchen meist mehrere. Deshalb muss geprüft werden, ob gefundene Datensätze kombinierbar sind.

**(b) Der überarbeitete Antrag und der JSON-Datenkatalog**

**\[A\]** Der JSON-Katalog stammt aus dem Antragsformular, das der Gesprächspartner überarbeitet. Bisher reichen Forschende ein PDF ein. Das führt häufig zu Rückfragen und einem „Ping-Pong“ mit nachzureichenden Antragsunterlagen. Außerdem sind nicht alle Antragstellenden berechtigt: Für Bachelorarbeiten kann das Datenzentrum keine Kapazitäten bereitstellen, Masterarbeiten sind möglich, brauchen aber ein bestätigendes Dokument der Betreuung **\[U: Wortlaut „PDF-Form vom Besreuer“\]**.

**\[A\]** Das neue Formular wird dynamisch aus dem JSON berechnet, der den gesamten Datenkatalog abbildet. Forschende wählen Datensätze aus, müssen begründen, warum sie diese nutzen wollen, und können weitere Datensätze hinzufügen. Der JSON enthält u. a. Datensatznamen, Identifikatoren, Zeiträume und unterschiedliche Berechtigungs-/Zugriffsstufen.

**\[A\]** Der Katalog macht deutlich, dass Datensätze verknüpfbar sind, entweder direkt über einen gemeinsamen Identifikator oder indirekt über eine Mapping-Tabelle. Daraus wird ein Graph gebaut, der zeigt, welche Datensätze direkt und welche nur über Mapping-Tabellen verbunden sind. Die Mapping-Tabellen selbst hatte er der Gruppe noch nicht geschickt; er sagt zu, sie zu senden.

**(c) Identifikatoren und Mapping-Tabellen**

**\[A\]** Der Gesprächspartner erläuterte auf Nachfrage der Gruppe einige Identifikatoren **\[U: Die Eigennamen sind im Transkript teils fehlerhaft erkannt, z. B. „Byte“, „Sys-Nummer“, „Eterna-Systemen“, „ARIMUS“, „Büro von DIKE ID“\]**: Es gibt einen Bank-Identifikator, der in internen Systemen verwendet wird. Liegen Datensätze in anonymisierter Form vor, wird er in eine „Sys-Nummer“ umgewandelt. RIAD ist ein EU-weit verwendeter Standard-Identifikator (im Transkript ausgeschrieben als „Registrar of Institutions and Affiliate Data Identifier“; die offizielle Bezeichnung lautet vermutlich „Register of Institutions and Affiliates Data“ und ist zu verifizieren). Weitere Identifikatoren sind datensatzspezifisch. Mapping-Tabellen verbinden unter anderem eine interne ID mit einer Bureau-van-Dijk-ID **\[U\]** oder mit RIAD.

**\[A\]** Problemstellung am Beispiel: Möchte man Kreditinformationen mit Bilanzdaten (Balance Sheets) vergleichen, funktioniert das nur, wenn man die Identifikatoren der beiden Datensätze (z. B. RIAD und eine interne Bank-ID bzw. Sys-Nummer) über eine Mapping-Tabelle verknüpfen kann.

**\[G\]** Die Gruppe ergänzte, dass genau hier ihre Arbeit ansetzt: Im Katalog sieht man Periode, Jahr und Zugriffsarten. Aus der Forschungsfrage soll abgeleitet werden, ob Kombinierbarkeit hinsichtlich Zeit, Ort, Frequenz und Zugriff gegeben ist, und das soll dem Nutzer als mögliche Kombinierbarkeit empfohlen werden. Das sei die Kernarbeit.

**(d) Join-Ketten und Informationsverlust**

**\[A\]** Haben zwei Datensätze denselben Identifikator, können sie direkt und ohne Mapping-Tabelle verbunden werden; im besten Fall besteht eine fast vollständige Abdeckung und man kann nahezu komplett mappen. Geht man über eine externe Mapping-Tabelle, entstehen höhere Verluste und man weiß nicht sicher, wie weit sich die Datensätze tatsächlich überlappen. Je länger die Verknüpfungskette (z. B. Datensatz A über B zu C), desto unwahrscheinlicher wird ein sinnvolles Ergebnis; jeder Join birgt Informationsverlust.

**\[G\]** Die Gruppe fasste zusammen: Ein Kriterium ist, ob Datensätze physisch jointbar sind und bis zu welchem Grad das noch sinnvoll ist, weil jeder Join Informationsverlust bedeutet. Der Gesprächspartner stimmte zu („genau“).

**(e) Data Reports, LLM-Parsing und Missings**

**\[A\]** Die Bundesbank veröffentlicht auf ihrer Webseite „Data Reports“ als PDFs, die beschreiben, was für Datensätze vorliegen. Der Gesprächspartner arbeitet daran, diese PDFs mithilfe von LLMs in Markdown zu überführen und zusätzlich eine Beschreibung der eigentlichen Datensätze (Datentypen, Bedeutung jeder Variable) zu erzeugen, um daraus einen Katalog zu bauen. Daraus ist ablesbar, über welche Variablen und Identifikatoren ein Datensatz verfügt. Diese maschinenlesbare Form ist deutlich besser nutzbar als PDF.

**\[A\]** Im selben Zug sollen auch Missings berechnet werden. Hypothese: Auch wenn zwei Datensätze denselben Identifikator führen, ist offen, ob sie sich tatsächlich überlappen. Ein Hinweis darauf ist der Anteil fehlender Identifikatoren; sind z. B. in einem Datensatz 80 % des Identifikators missing, bekommt man kein richtiges Mapping.

**\[A\]** Auch die Zeit zählt: Im Beispiel deckt ein Datensatz („BLS“ **\[U\]**) nur die Jahre 2003 bis 2005 ab, ein anderer („Vista DOM“ **\[U\]**) die Jahre 1999 bis 2024. Es überlappen sich nur drei Jahre; weitere Jahre kann man nicht mappen, weil sie im einen Datensatz nicht existieren.

**(f) Erfolgsmessung und Bewertungskriterien**

**\[G\]** Die Gruppe fragte, wie der Erfolg einer Pipeline gemessen werden sollte, und nannte mögliche Benchmarks: Keyword-Suche, KI-Suche, Knowledge Graphs. Kriterien, die die Gruppe bereits im Blick hat: Missings, Füllvolumen, wie viel Prozent der Datensätze sich decken, ob Datensätze überhaupt joinable sind. Sie bat um Hinweise auf Kriterien, auf die „Branchenfremde“ nicht kommen würden.

**\[A\]** Der Gesprächspartner antwortete, er sei Informatiker und könne wenig zu domänenspezifischen Kriterien sagen. Er könne die Gruppe an einen Kollegen weiterleiten, der sich besser auskenne. Zwei Hindernisse: Die Datensätze werden von verschiedenen Personen betreut und erstellt, und sie sind aufgrund ihres Schutzes nicht für alle zugänglich. Das ergebe sich auch aus den unterschiedlichen Berechtigungsstufen im JSON.

**\[G\]** Die Gruppe erläuterte: Einfache Fälle (z. B. Füllgrad 80 % vs. 5 %) bräuchten kein Domänenwissen. Interessant seien Einsichten, welche Variablen aus Forschungsfragen herausgefiltert werden sollten, um daraus Keywords für die Suche abzuleiten, und wie Ökonomen suchen. Sie bat um Kontakt zu einem Kollegen bzw. einem Ökonomen.

**\[G\]** Aufgrund der Rechenleistung sei es nicht möglich, jeden Datensatz individuell zu bewerten. Deshalb ist ein Raster mit Schwellenwerten (z. B. für Füllgrad) nötig, das einen Grad der Kombinierbarkeit ausgibt. Die Entscheidung liegt beim Anwender.

**(g) Einschätzung des Gesprächspartners zur Zielklarheit und zu Referenzdaten**

**\[A\]** Die Datenlage bei der Bundesbank sei nicht gut durchsuchbar. Wichtige Informationsquellen seien die Reports auf der Webseite, mit denen die Bundesbank nach außen sagt, welche Daten es gibt; man muss erst wissen, wovon die Daten handeln. Wie gut Datensätze miteinander verknüpft sind, wisse man nicht, denn die Anzahl der Missings werde bei der Bundesbank häufig nicht berechnet bzw. veröffentlicht, und der Overlap zwischen Datensätzen sei nicht veröffentlicht. Es sei daher schwer, das anhand der aktuellen Datenlage zu sagen.

**\[A\]** Er empfand die Fragestellung der Gruppe als noch nicht klar genug und riet zu einem klaren Fokus, auf welche Daten sich die Arbeit bezieht. Er riet außerdem zu einer messbaren Evaluation **\[U: Der Satz ist im Transkript sprachlich verstümmelt\]**.

**\[A\]** Vorschlag zur Messbarkeit: Mit einem Experten der Bundesbank könnte man entweder Forschungsfragen generieren oder man bekommt Zugriff darauf, welche Forschungsfragen es bereits gab und welche Datensätze dafür beantragt wurden. Das sei eine Ground Truth: Für diese Forschungsfragen wurden diese Datensätze beantragt; dann kann man mit einem Metadatensystem prüfen, wie nahe die Empfehlung der Pipeline kommt. Das sei ziemlich messbar.

**\[A\]** Zusätzlich solle sich die Gruppe nicht auf genaue Modalitäten festlegen (z. B. Zugriffsrechte), sondern zunächst betrachten, was unter idealen Umständen machbar wäre: Ein Forscher mit Zugriff auf alles und einer Forschungsfrage – wie würde er die Datensätze verknüpfen? Das lasse sich gut messen. Bei Zugriffen komme es sehr auf den Einzelfall an, es gebe harte Regeln, aber auch Ausnahmen, und das sei „für eine Seminararbeit gar nicht so geeignet“ (sinngemäß).

**(h) Rückmeldung der Gruppe und Absprachen**

**\[G\]** Der JSON habe der Gruppe geholfen: Er zeige, dass Verknüpfung über Identifikatoren funktioniert und welche Datensätze über Tags miteinander kombinierbar sind. Ein Gruppenmitglied hat eine Kompatibilitätsmatrix erstellt, welche Datensätze bzw. Tags am meisten miteinander kombinierbar sind. Darauf könne die Bewertung aufbauen.

**\[G\]** Die Gruppe bat um eine Übersicht bereits bearbeiteter Forschungsfragen mit den dafür verwendeten Datensätzen als Benchmark.

**\[A\]** Der Gesprächspartner muss das mit der Betreuerin (Prof. Alves Werb) und seinem Vorgesetzten klären. Für bereits öffentliche Papers sei eine Weitergabe vermutlich möglich. Wenn Forschende mit einer Forschungsfrage zur Bundesbank kommen, dürfe man diese wahrscheinlich nicht ohne Weiteres weitergeben; ob das rechtlich geht, wisse er nicht. Er schickt der Gruppe die Mapping-Tabellen, mit denen sich weiter recherchieren lässt. Er bedauerte, dass er zu spät zum Termin kam.

#### 3.2.3 Zentrale Aussagen und Einschätzungen

- **\[Z\]** „ich bin selbst auch kein Ökonom, also ich bin Informatiker“ (Selbstverortung; Konsequenz: Bewertungskriterien aus ökonomischer Sicht müssen von anderen kommen).
- **\[A\]** Identifikatoren bestimmen die Verknüpfbarkeit: Gleicher Identifikator ermöglicht nahezu verlustfreien Join; Verknüpfung über externe Mapping-Tabellen ist verlustreicher und unsicherer.
- **\[A\]** Je länger die Join-Kette, desto schlechter die Aussicht auf ein brauchbares Ergebnis.
- **\[A\]** Ein gleicher Identifikator garantiert keine Überlappung: Anteil fehlender Identifikatoren und zeitliche Überlappung sind Prüfmerkmale.
- **\[A\]** Bundesbank-Datensätze sind schwer durchsuchbar; Data Reports (PDF) sind die wichtigste öffentliche Informationsquelle; Missings und Overlaps zwischen Datensätzen werden bislang kaum berechnet oder veröffentlicht.
- **\[A\]** Eine LLM-basierte Überführung der Data Reports in strukturierte Kataloge (Markdown, Variablenbeschreibungen, Identifikatoren, Missing-Berechnung) wird bei der Bundesbank selbst verfolgt.
- **\[A\]** Die Gruppe sollte ihre Fragestellung und die Datenbasis klar eingrenzen und ein messbares Evaluationsdesign auf Basis von Forschungsfragen mit bekannten Datensätzen wählen.
- **\[A\]** Zugriffs- und Berechtigungsfragen sind kasuistisch und für eine Seminararbeit eher ungeeignet; die Gruppe soll zunächst den Idealfall (voller Zugriff) betrachten.
- **\[A\]** Antrags- und Forschungsfragendaten der Antragstellenden können wegen Vertraulichkeit/rechtlicher Fragen eventuell nicht weitergegeben werden; bei veröffentlichten Papers ist es unproblematischer.

#### 3.2.4 Identifizierte Probleme und Herausforderungen

- **Suche und Auffindbarkeit:** Datenlage nicht gut durchsuchbar; Information steckt in PDF-Reports; kein zentraler maschinenlesbarer Katalog nach außen (noch in Entwicklung).
- **Fehlende Metadaten zur Verknüpfungsqualität:** Missings werden häufig nicht berechnet, der Overlap zwischen Datensätzen ist nicht veröffentlicht. Verknüpfungsqualität ist ex ante kaum belegbar.
- **Heterogene Identifikatoren:** Unterschiedliche IDs (Bank-ID, Sys-Nummer, RIAD, weitere) erfordern Mapping-Tabellen. Unklar bleibt die tatsächliche Überlappung bei Mapping über externe Tabellen.
- **Join-Ketten:** Mehrstufige Verknüpfungen erhöhen Informationsverlust und Unsicherheit.
- **Zeitliche Überlappung:** Datensätze mit unterschiedlichen Zeiträumen (z. B. 2003–2005 vs. 1999–2024) schränken die Verknüpfung ein.
- **Zugriff und Zuständigkeit:** Datensätze werden von verschiedenen Personen betreut; Zugriff ist nicht für alle möglich; unterschiedliche Berechtigungsstufen.
- **Antragsprozess:** PDF-basierte Anträge führen zu Rückfragen und Ping-Pong; Berechtigungsfragen (Bachelor/Master) werden erst im Antrag geprüft.
- **Referenzdaten:** Weitergabe von Forschungsfragen und beantragten Datensätzen rechtlich ungeklärt.
- **Zielklarheit des Projekts:** Aus Sicht des Gesprächspartners war der Projektfokus noch nicht scharf genug.

#### 3.2.5 Erkenntnisse und Implikationen für unser Projekt

Die folgenden Punkte sind Ableitungen **\[D\]**.

- **Anforderungen an die Ableitung von Datenanforderungen:** Aus der Forschungsfrage sind nicht nur Variablen, sondern auch die Beobachtungseinheit (Bank, Unternehmen, Haushalt) und damit der erforderliche Identifikatortyp abzuleiten, weil sich daran die Verknüpfbarkeit entscheidet. Außerdem sollten Schlüsselvariablen für Keyword-Ableitungen modelliert werden.
- **Anforderungen an die Datensuche und Identifikation:** Datenkataloge (z. B. der Bundesbank-JSON, Data Reports als Markdown) sind eine realistische Suchbasis; die Workflow-Stufe „Identifikation“ kann auf einem strukturierten Metadatenkatalog arbeiten statt auf freiem Web-Crawling. Die Kombination aus Keyword-Suche und semantischer Suche hat die Gruppe selbst geplant.
- **Kriterien zur Bewertung der Dateneignung:** Füllgrad der Variablen und Anteil fehlender Identifikatoren sind relevante, aber derzeit selten publizierte Merkmale. Der Workflow sollte kenntlich machen, wenn solche Informationen fehlen, statt sie zu unterstellen.
- **Kriterien zur Bewertung der Kombinierbarkeit:** Direkt (gleicher Identifikator) vs. indirekt (Mapping-Tabelle) als Hauptkategorie; Länge der Join-Kette; zeitliche Überlappung der Jahre; Frequenz; Anteil fehlender Identifikatoren. Ein Graph-/Kompatibilitätsmatrix-Ansatz (siehe Kompatibilitätsmatrix der Gruppe) wirkt anschlussfähig.
- **Anforderungen an die Darstellung von Ergebnissen:** Eine abgestufte Aussage zur Kombinierbarkeit („zu dem und dem Grad“) mit Begründung; Entscheidung beim Nutzer.
- **Anforderungen an die Gestaltung des Workflows:** Pauschalisierung über ein Raster mit Schwellenwerten, um Rechenaufwand zu begrenzen; klare Eingrenzung des Datenuniversums (Bundesbank als Beispiel, Übertragbarkeit als Ziel).
- **Anforderungen an die spätere Evaluation:** Referenz über Forschungsfragen mit bekannten verwendeten bzw. beantragten Datensätzen; Auswertung, wie nah die Pipeline-Empfehlung an dieser Ground Truth liegt; Idealfallbetrachtung ohne Zugriffsrestriktionen.
- **Trennung zu den Aussagen:** Dass die Kombination aus Keyword- und semantischer Suche, die Kompatibilitätsmatrix und der Rasteransatz Teil der Gruppenplanung sind, ist Gruppenposition \[G\], nicht Rat des Gesprächspartners.

#### 3.2.6 Offene Fragen und weiterer Klärungsbedarf

- Sind Forschungsfragen mit beantragten Datensätzen (aus Anträgen) weitergebbar? Die Klärung mit der Betreuerin und dem Vorgesetzten des Gesprächspartners steht aus (vgl. GES-004: die Betreuerin sieht die Nutzung interner Antragsdaten skeptisch).
- Welche Bewertungskriterien würden Ökonomen anlegen? Der angebotene Kontakt zu einem Kollegen ist noch nicht erfolgt (geplant, noch ohne ID; die früher vorgemerkte ID GES-005 ist jetzt anderweitig vergeben).
- Wie präzise sind die im Katalog genannten Zeiträume und Identifikatoren? Die Datensatz- und ID-Bezeichnungen sind im Transkript teils unsicher und sollten mit dem JSON und den Mapping-Tabellen abgeglichen werden.
- Wie lassen sich Missings und Overlap ex ante schätzen, wenn die Bundesbank sie nicht veröffentlicht? Hier knüpft INT-001 an (Erfahrungswerte, Dashboard-Wunsch).
- Wie wird die Abgrenzung der Arbeit (Bundesbank als Beispiel vs. generischer Ansatz, externe Quellen) konkret gezogen? Das Exposé-Feedback (GES-003) fragt ebenfalls danach.
- Der genaue Aufbau und die Tag-Systematik des JSON sind in der Gruppe zu dokumentieren **\[D\]**.

#### 3.2.7 Besonders relevante Aussagen für die weitere Arbeit

- **Anforderungsanalyse/Konzeption:** Verknüpfbarkeit ist zweistufig zu prüfen: formal (Identifikatoren, Mapping, Join-Kette) und faktisch (Überlappung, fehlende IDs, Zeit).
- **Konzeption/Prototyp:** Strukturierte Kataloge aus Data Reports (LLM-Parsing in Markdown) sind ein machbarer Weg zu Metadaten; Missing-Berechnung ist ein offenes Feld.
- **Evaluation:** Ground Truth über Forschungsfragen mit bekannten Datensätzen, zunächst unter Idealbedingungen.
- **Abgrenzung:** Zugriffsregeln nicht zum Kern der Seminararbeit machen; klaren Fokus festlegen.
- **Begründung der Relevanz:** Der Bundesbank-Prozess (PDF-Anträge, Ping-Pong, unklare Verknüpfungsqualität) zeigt den praktischen Bedarf einer strukturierten, maschinenlesbaren Datenbeschreibung.

---

### 3.3 GES-003 – Schriftliches Betreuungsfeedback zum Exposé (Kommentare im Exposé-PDF)

**Metadaten**

- **Gesprächs-ID:** GES-003
- **Gesprächsdatum:** nicht angegeben. Das Exposé ist auf den 08.11.2026 datiert; das Feedback lag vermutlich spätestens zum Meeting am 16.11.2026 (GES-004, „Meeting nach Exposé“) vor **\[U\]**.
- **Gesprächspartner:** Der Verfasser der Kommentare ist im Dokument nicht genannt. Aus Anrede („Sie“), Rolle (Prüferin) und Verweisen („wie in der Präsentation“) wird Prof. Gabriela Alves Werb, Ph.D. angenommen **\[U\]**.
- **Funktion / fachlicher Hintergrund:** Betreuerin und Prüferin.
- **Institution:** Frankfurt University of Applied Sciences
- **Gesprächskategorie:** B (fachlicher Austausch in schriftlicher Form)
- **Interviewformat:** Schriftliche Randkommentare im Exposé-PDF, kein mündliches Gespräch. Es gibt daher keine Gesprächsdynamik, aber eine klare Positionierung der Prüferin zu Problemstellung, Zielen, Methodik, Evaluation und Gliederung.
- **Interviewende / Teilnehmende aus unserer Gruppe:** Gruppe 6 als Verfasserin des Exposés (Emmanuel David, Nawaz Ali Hanif, Arvand Hashemi, Julian Reis, Niraj Rao).
- **Quelle:** Gruppe_6_Exposé_DataMatchmaking_Feedback.pdf (Exposé vom 08.11.2026 mit Kommentaren)

**Hinweis zur Zuordnung:** Die Kommentare liegen in der Textextraktion gesammelt je Seite und ohne verlässliche Verankerung vor. Die Zuordnung zu einzelnen Textstellen ist deshalb aus Reihenfolge und Inhalt abgeleitet und mit **\[U\]** versehen, wo sie nicht eindeutig ist. Die Kommentare sind als Paraphrasen wiedergegeben.

#### 3.3.1 Zielsetzung und Gesprächskontext

Das Feedback bewertet die erste Fassung des Exposés (Problemstellung, Forschungsziele, Methodik, Zeitplan, vorläufige Gliederung). Es steht am Übergang von der Literatur- und Problemanalyse zur Konzeptionsphase und lenkt die Gruppe auf Schärfung der Forschungslücke, Eingrenzung des Datenuniversums, Evaluationsdesign und Einbindung von Experten. Das Feedback ist nicht auf den Datensuchprozess von Forschenden gerichtet, sondern auf den Aufbau der Arbeit; es enthält aber mehrere Hinweise, die für die Konzeption und die Gespräche der Kategorien A und C unmittelbar relevant sind.

#### 3.3.2 Thematische Inhalte und Gesprächsverlauf

**(a) Problemstellung (Exposé Kapitel „Problemstellung“, Seite 1–2)**

- **Formales:** Die Kapitelnummerierung ist verrutscht („Das hätte eine 1 sein sollen“). Ein Satz ist im Aufbau unklar. An einer Stelle fehlt eine Quelle („Quelle?“).
- **Relevanz:** Die Prüferin fragt, was passiert, wenn das Problem nicht gelöst wird, und welche Konsequenzen das hat. **\[D\]** Die Relevanz ist damit als Konsequenzargumentation nachzuschärfen.
- **Fortschritt:** Im Vergleich zur früheren Problemstellung sei die Forschungslücke etwas klarer geworden; die Relevanz müsse noch nachgeschärft werden.

**(b) Forschungslücke und Forschungsziele (Seite 2)**

- Zur Aussage, offen sei, wie bestehende Ansätze zu einem durchgängigen Prozess verbunden werden können, fragt die Prüferin zugespitzt: Heißt das, die Lösung ist schon vorhanden und muss nur in einem durchgängigen Prozess strukturiert werden? Oder braucht man doch eine neue Lösung, weil die bestehenden zu kurz greifen? **\[D\]** Die Gruppe muss klarer begründen, warum bestehende Ansätze für das Problem nicht ausreichen.
- Terminologie: Sind „Datensätze“ gleich „Datenquellen“? Die Prüferin verweist darauf, dass in der Präsentation (Auftakt) dies bereits Thema war. Begriffe sind konsistent zu definieren.
- Zur Zielformulierung fragt sie, ob die Gruppe auch ein Bewertungsschema vorschlagen und validieren möchte.
- Es bleibe aus der Narrative unklar, wodurch sich die beiden Literaturstränge unterscheiden (Relevanz für die Forschungsfrage vs. Verknüpfbarkeit). Teile wiederholen sich (die Prüferin stellt fest, dass Aussagen auf einer Seite in ähnlicher Form zweimal erscheinen).
- Die Prüferin fragt, ob es sich um einen Workflow handelt oder ob die Gruppe eher ein bestehendes Rahmenwerk erweitert, etwa das Datagraphy-Framework von Petit und Vuillerme (eine der eigenen Quellen) um die Datenverknüpfung. **\[D\]** Die Positionierung zwischen „neuer Workflow“ und „Erweiterung eines Rahmenwerks“ ist offen.

**(c) Methodik: Gespräche mit Experten (Kapitel 4.1)**

- Zur geplanten Einbindung von Gesprächen lobt die Prüferin den Plan („Finde ich sehr gut“) und bittet die Gruppe zu signalisieren, wann sie damit starten möchte.
- Aus ihrer Sicht sollten Experten an zwei Stellen eingebunden werden: **in der Konzeptionsphase** (wie durchlaufen sie den Prozess, wie ist ihr Gedankengang, welche Schwierigkeiten gibt es) und **in der Entwicklungsphase** (spiegelt das Vorgehen das mentale Modell der Forschenden wider, wie verhält es sich mit Edge Cases usw.). Das entspricht der Aufteilung in die Kategorien A und C dieser Dokumentation.

**(d) Methodik: Workflow-Konzeption (Kapitel 4.2)**

- „Was ist das Universum bzw. wo sind die Grenzen? Beziehen Sie sich auf externe Datenbanken oder nur Bundesbank-Daten?“ (sinngemäß). Das Datenuniversum muss abgegrenzt werden.
- Falls es eine Bewertung der Kompatibilität gibt: Wird sie anhand der Dimensionen aggregiert bzw. bepunktet, oder sind es Ja/Nein-Kriterien? Das Bewertungsschema ist zu spezifizieren.
- Die Konzeption soll auch die „ideale Anfrage“ enthalten, also anhand der abgeleiteten Anforderungsdimensionen erläutern, welche Aspekte Teil der Forschungsfrage-Beschreibung sein sollen. **\[D\]** Damit wird die Eingabeseite des Workflows (Anfrageformat) zum expliziten Konzeptionsgegenstand.

**(e) Prototypische Umsetzung (Kapitel 4.3)**

- Zur Auswahl der Datenangebote (Eurostat, Destatis, Bundesbank) nach „thematischer Relevanz und verfügbaren Metadaten“ merkt die Prüferin an, das sei zumindest teilweise eine Antwort auf die Universumsfrage, eine klare Eingrenzung wäre aber sinnvoll. Sie fragt: Thematische Relevanz zu welchen Fragen? Sind eher bestimmte Fragen die Ausgangslage?
- Die Nennung der technischen Umsetzung (regelbasiert, metadatenbasiert, LLM) gehöre noch zur Methodik. Technische Umsetzung wäre z. B. die Entscheidung für Python oder R.

**(f) Evaluation (Kapitel 4.4)**

- Die Prüferin schlägt vor, die Evaluation anhand bereits veröffentlichter Papers mit Bundesbank-Daten durchzuführen und diese als Test Cases zu verwenden. Experten könnten zur erweiterten Evaluation eingebunden werden, etwa so: Datensatz X wurde vorgeschlagen, wäre das auch eine mögliche Quelle gewesen, und warum ja oder nein?
- Zur Option 2 (Benchmarking mit Keyword-Suche) fragt sie, ob die Gruppe damit nicht beim State of the Art der Suche nach einem einzelnen Datensatz wäre. **\[U\]** Die Verankerung dieses Kommentars ist nicht ganz eindeutig; inhaltlich bezieht er sich auf den Vergleich mit Keyword-Suche. Zu einer Stelle notiert sie zudem knapp „Ok, hier ist die Antwort“ **\[U: Bezug unklar\]**.
- Zu Design Science Research merkt sie an, dass auch Rigor in Form eines Loops zur Literatur Platz finden solle, zum Beispiel: Wie evaluieren andere Papers ihr Vorgehen?

**(g) Zeitplan und Gliederung**

- Zur vorläufigen Gliederung: Einleitung und Fazit haben in der Regel keine Unterkapitel; 1.1 und 1.2 sollen später entfallen.
- Sind die Kapitel 2.1 und 2.2 nicht ebenfalls „Stand der Forschung“ bzw. „bestehende Ansätze“?
- Bei einem Punkt der Gliederung (vermutlich Bewertungskriterien, Kapitel 3.2 oder Evaluationsdesign 5.1) merkt sie an: „Welche und wie Sie diese bewerten werden“ **\[U: Verankerung unklar\]**, also welche Kriterien und wie sie bewertet werden.
- Zu Kapitel 5.3 (Vergleich mit schlagwortbasierter Datensuche): Das könne aus ihrer Sicht wegfallen, weil bereits bekannt sei, dass eine Keyword-Suche die Datenintegration gar nicht berücksichtigen kann.

#### 3.3.3 Zentrale Aussagen und Einschätzungen

- **\[A\]** Die Forschungslücke ist gegenüber der ersten Problemstellung klarer, die Relevanz ist aber noch nicht ausreichend begründet (Konsequenzen des ungelösten Problems fehlen).
- **\[A\]** Es ist noch nicht klar genug, warum bestehende Lösungen nicht reichen und was der eigene Beitrag ist: neuer Workflow, Rahmenwerk-Erweiterung oder Integration bestehender Teile.
- **\[A\]** Die Unterscheidung „Relevanz für die Forschungsfrage“ vs. „Verknüpfbarkeit“ ist im Text noch nicht deutlich genug herausgearbeitet.
- **\[A\]** Der Plan, Experten einzubinden, ist gut. Sie sollten in der Konzeption (Prozess, Gedankenweg, Schwierigkeiten) und in der Entwicklung (mentales Modell, Edge Cases) befragt werden.
- **\[A\]** Das Datenuniversum (extern vs. nur Bundesbank) und das Bewertungsschema (aggregiert/bepunktet vs. Ja/Nein) sind zu klären.
- **\[A\]** Die Konzeption soll eine „ideale Anfrage“ beschreiben.
- **\[A\]** Vorschlag zur Evaluation: veröffentlichte Papers mit Bundesbank-Daten als Test Cases; Experten zur erweiterten Evaluation („wäre Datensatz X auch eine mögliche Quelle gewesen?“).
- **\[A\]** DSR verlangt auch Rigor, also einen Rückbezug zur Literatur, wie andere ihr Vorgehen evaluieren.
- **\[A\]** Ein Vergleich mit Keyword-Suche ist wenig aussagekräftig, weil Keyword-Suche die Datenintegration nicht berücksichtigt; der Vergleich könnte entfallen.

#### 3.3.4 Identifizierte Probleme und Herausforderungen

Das Feedback beschreibt Schwächen im Exposé, keine Datensuchprobleme der Praxis:

- Unscharfe Relevanzbegründung (keine Konsequenzbeschreibung).
- Unklare Abgrenzung von bestehender Literatur und eigenem Beitrag; Wiederholungen und uneinheitliche Begriffe (Datensatz/Datenquelle).
- Offene Abgrenzung des Datenuniversums.
- Unspezifiziertes Bewertungsschema (Gewichtung, Skalen, Schwellenwerte).
- Evaluationsdesign mit methodischen Schwächen (Keyword-Vergleich wenig aussagekräftig, Ground-Truth-Quelle noch nicht festgelegt).
- Strukturelle Mängel in der Gliederung (Unterkapitel in Einleitung/Fazit, Überschneidung von 2.1/2.2/2.3).

#### 3.3.5 Erkenntnisse und Implikationen für unser Projekt

Ableitungen **\[D\]**:

- **Ableitung von Datenanforderungen:** Das Konzept sollte eine „ideale Anfrage“ definieren, d. h. welche Angaben eine Forschungsfrage-Beschreibung enthalten muss (Einheit, Variablen, Zeit, Region, Granularität). Das ist zugleich ein Eingabeformat-Requirement.
- **Datensuche und Identifikation:** Das Datenuniversum ist verbindlich festzulegen (Bundesbank als Beispiel vs. Eurostat/Destatis usw.). Die Begründung sollte aus der Perspektive der Forschungsfragen folgen („thematische Relevanz zu welchen Fragen?“).
- **Eignungskriterien:** Das Bewertungsschema muss die Frage beantworten, ob Kriterien binär (Ja/Nein, K.-o.-Kriterien) oder abgestuft/aggregiert sind. Das passt zu den Hinweisen aus GES-004 (K.-o.-Kriterien vs. nice-to-have) und GES-002 (Raster mit Schwellenwerten).
- **Kombinierbarkeit:** Die Betonung, dass Keyword-Suche die Datenintegration nicht abdeckt, stützt die Kernthese der Arbeit (Eignung ≠ Kombinierbarkeit).
- **Darstellung:** Kenntlich machen, wenn eine Einschätzung nicht eindeutig möglich ist (steht bereits im Exposé).
- **Workflow-Gestaltung:** Positionierung klären: neuer Workflow oder Erweiterung eines Rahmenwerks (z. B. Datagraphy) um Datenverknüpfung.
- **Evaluation:** Published Papers mit Bundesbank-Daten als Test Cases; Experten beurteilen zusätzliche Vorschläge qualitativ; DSR-Rigor durch Literatur zu Evaluationsmethoden; Keyword-Benchmark nur als optionaler, nicht zentraler Baustein.
- **Gesprächsplanung:** Die Zweiteilung der Expertenbeteiligung (Konzeption vs. Entwicklung) bildet die Grundlage der Kategorien A und C. Die Gruppe soll der Betreuerin den Startzeitpunkt der Gespräche signalisieren.

#### 3.3.6 Offene Fragen und weiterer Klärungsbedarf

- Wie positioniert sich die Gruppe zwischen „neuem Workflow“ und „Rahmenwerk-Erweiterung“ (Petit & Vuillerme)?
- Wie ist das Datenuniversum abgegrenzt (Bundesbank-Daten, Eurostat, Destatis, weitere wie IAB aus INT-001)?
- Welches Bewertungsschema wird verwendet (Ja/Nein, Skala, Aggregation, Gewichtung)?
- Welche Papers dienen als Test Cases, und wie werden sie ausgewählt?
- Wie evaluieren vergleichbare Papers (DSR-Rigor-Loop)? Dies ist noch zu recherchieren.
- Ist die Zuordnung einzelner Kommentare im PDF korrekt? Bei Unklarheit ist das Original-PDF zu prüfen.

#### 3.3.7 Besonders relevante Aussagen für die weitere Arbeit

- **Literaturrecherche:** Evaluationsmethoden in Dataset-Recommendation-Papers; Petit & Vuillerme (Datagraphy) als Vergleichsrahmen.
- **Anforderungsanalyse:** Ideale Anfrage; Entscheidungslogik (Ja/Nein vs. Score).
- **Konzeption:** Klare Eingrenzung des Universums; Verzicht auf unnötige Komplexität.
- **Evaluation:** Test Cases aus veröffentlichten Bundesbank-Papers; Experten für Plausibilität zusätzlicher Vorschläge; Keyword-Vergleich nicht zwingend.
- **Textarbeit:** Konsequenzen des ungelösten Problems formulieren; Begriffe vereinheitlichen; Gliederung anpassen (keine Unterkapitel in Einleitung und Fazit).

---

### 3.4 GES-004 – Betreuungsgespräch nach dem Exposé: Ansprechpartner, interne Antragsdaten, Expertengespräche und Bewertungskriterien

**Metadaten**

- **Gesprächs-ID:** GES-004
- **Gesprächsdatum:** 16.11.2026 (aus dem Dateinamen „Alves_Werb-Meeting_nach_expose16-11-26“)
- **Gesprächspartner:** Prof. Gabriela Alves Werb, Ph.D. (im Transkript „Speaker 0“; Zuordnung aus Dateiname und Inhalt)
- **Funktion / fachlicher Hintergrund:** Betreuerin und Prüferin; vermittelt Kontakte in die Bundesbank; kennt das interne Tool bzw. die Sammlung der Forschungsanträge und Datenanträge.
- **Institution:** Frankfurt University of Applied Sciences
- **Gesprächskategorie:** B
- **Interviewformat:** Kurzes informelles Betreuungsgespräch (ca. sechs Minuten fachlicher Inhalt; danach Raumwechsel und Nebengespräche ohne Projektbezug)
- **Interviewende / Teilnehmende aus unserer Gruppe:** ein Gruppenmitglied als Sprecher (im Transkript „Speaker 1“, Name nicht genannt); weitere Personen im Hintergrund
- **Quelle:** Alves_Werb-Meeting_nach_expose16-11-26.pdf (5 Seiten; Seiten 4–5 enthalten nur Nebengeräusche und Privatgespräche ohne Projektbezug und werden nicht ausgewertet)

#### 3.4.1 Zielsetzung und Gesprächskontext

Das Gespräch ist ein Betreuungsmeeting nach der Abgabe des Exposés. Es klärt, wer Hauptansprechpartner ist, ob die Gruppe auf interne Bundesbank-Antragsdaten als Evaluationsgrundlage zurückgreifen kann, wie die geplanten Expertengespräche aussehen und welche Art von Bewertungskriterien die Gruppe von den Experten erwartet. Außerdem wird eine organisatorische Frage (Overleaf-Lizenzen) besprochen.

#### 3.4.2 Thematische Inhalte und Gesprächsverlauf

**(a) Betreuung und Ansprechpartner**

**\[A\]** Die Betreuerin ermutigt die Gruppe, Fragen zu stellen. Sie sei weiterhin die Hauptansprechpartnerin und die Gruppe bekomme denselben Betreuungsumfang wie alle anderen. Die Gruppe solle keine Angst haben, dass die Nutzung der Betreuung sich schlecht auswirkt; schlechter wäre es, „blind in eine Richtung“ zu laufen und zu hoffen, dass es stimmt (sinngemäß).

**\[G\]** Die Gruppe hatte angenommen, dass die Hauptkommunikation zu Ansprechpartnern über eine andere Person laufe, und hatte die Betreuerin deshalb nicht kontaktiert. **\[A\]** Die Betreuerin stellt klar: Das sei ein Missverständnis; die andere Person (im Transkript „er“) könne lediglich Input geben, weil sie sich mit einem ähnlichen Thema befasst hat **\[U: nicht eindeutig, wer gemeint ist; möglicherweise der Gesprächspartner aus GES-002\]**. Für alles Weitere bleibt sie Hauptansprechpartnerin.

**\[A\]** Wenn die Gruppe weitere Ansprechpartner braucht (Forschende, später ggf. Personen, die interne Projekte betreuen), kann die Betreuerin das organisieren. Falls die Gruppe jetzt Kontakt mit anderen Forschenden aufnehmen möchte, organisiert sie eine Gruppe von Gesprächspartnern. Die Gruppe sagt zu, ihr dazu per E-Mail zu schreiben.

**(b) Interne Antragsdaten als mögliche Datengrundlage**

**\[A\]** Die Betreuerin spricht den Zugriff auf die interne Sammlung von Forschungsprojekten und Anträgen an (Forschungsfragen und die Daten, die die Antragstellenden erhalten haben). Der Satz ist im Transkript sprachlich verstümmelt **\[U\]**; sinngemäß: Ein Zugriff über sie werde wahrscheinlich nicht funktionieren, weil intern ein sehr langer Weg mit allen Genehmigungen nötig wäre. Die Bundesbank sei hier „leider sehr empfindlich“.

**\[A\]** Unabhängig davon bezweifelt sie, dass diese Sammlung eine gute Datengrundlage wäre. Ein Antrag werde früh gestellt und „lebe weiter“. Projekte entwickeln sich, die Forschungsfrage oder das Ziel ändern sich, aber es sei selten, dass Antragstellende zurückgehen und den Antrag anpassen. Sie sagen stattdessen sinngemäß: Wir haben die Daten schon, wir machen weiter. Das Projekt kann in eine ganz andere Richtung gehen. Sie würde daher „nicht so meine Hand ins Feuer“ für die Datenqualität legen; zumindest die Aktualität sei fraglich.

**\[A\]** Stattdessen sei der Weg über die Publikationen „das beste Ground Truth“, das die Gruppe haben könne. Es bedeute etwas mehr Arbeit, weil man jeweils in die Publikation gehen müsse. Die Gruppe hat damit bereits mit den Discussion Papers der Bundesbank begonnen. Die Betreuerin empfiehlt, zusätzlich Papers zu berücksichtigen, die nicht auf der Bundesbank-Seite erscheinen. Das seien Externe, die an anderen Fragestellungen arbeiten.

**(c) Geplante Expertengespräche**

**\[G\]** Als nächsten Schritt möchte die Gruppe Expertengespräche führen, um für die Konzeption Bewertungskriterien kennenzulernen und zu wissen, woran sie konkret arbeiten soll.

**\[A\]** Die Betreuerin will versuchen, zwei interne und zwei externe Forschende zu organisieren. Außerdem will sie versuchen, eine Person zu gewinnen, die im Datenservicezentrum arbeitet und selbst viel mit den Daten forscht und damit beide Perspektiven kennt.

**\[G\]** Die Gruppe konkretisiert, was sie braucht: keinen Experimentvergleich mit bestehenden Ansätzen, sondern jemanden, mit dem man über Bewertungskriterien für den fertigen Workflow sprechen kann. Beispiel der Gruppe: Ein Datensatz hat neun von zehn benötigten Werten, enthält aber nur Kleinbanken, während die Untersuchung auf Großbanken-Ebene liegt oder generell Großbanken bevorzugt. Die Gruppe will wissen, worauf bei der Filterbildung der Fokus liegen soll. **\[A\]** Die Betreuerin präzisiert: Welche Kriterien sind K.-o.-Kriterien, welche eher „nice to have“?

**\[G\]** Es gehe darum, möglichst allgemein zu wissen, ob ein Datensatz überhaupt infrage kommt, bevor entschieden werden kann, ob Datensätze kombinierbar sind. Das seien die richtigen Informationen für die „kleine Arbeit“ (Seminararbeit).

**\[A\]** Die Betreuerin ordnet das konzeptionell als Design Science Research ein: Die Gruppe holt sich einen Feedback-Loop von den Menschen, die das später tatsächlich nutzen.

**(d) Organisatorisches: Overleaf**

**\[G\]** Die Gruppe fragt, ob es Overleaf-Lizenzen für mehr als zwei Personen mit Shared Documents gibt. **\[A\]** Nach ihrem Kenntnisstand gibt es keine Campuslizenz. Sie will bei einem Kollegen nachfragen und Bescheid geben. Die Gruppe schreibt ihr dazu noch eine E-Mail. Dieser Punkt ist für die inhaltliche Arbeit nicht relevant.

#### 3.4.3 Zentrale Aussagen und Einschätzungen

- **\[A\]** Die Betreuerin ist weiterhin Hauptansprechpartnerin; weitere Ansprechpartner (Forschende, Projektbetreuende) vermittelt sie auf Bedarf.
- **\[A\]** Zugriff auf interne Forschungsanträge ist unwahrscheinlich und wäre wegen interner Genehmigungen sehr aufwendig; die Bundesbank ist hier empfindlich.
- **\[A\]** Die Sammlung interner Anträge wäre auch inhaltlich keine verlässliche Datengrundlage: Anträge werden früh gestellt und selten angepasst, wenn sich Projekt und Forschungsfrage ändern; Aktualität und Qualität sind fraglich.
- **\[Z\]** „das beste Ground Truth, was Sie haben können“ (zu den Publikationen). Es erfordert Mehraufwand, weil man auf die Publikation gehen muss.
- **\[A\]** Ergänzend zu Bundesbank-Discussion-Papers sollten externe Papers einbezogen werden, die nicht auf der Bundesbank-Webseite erscheinen.
- **\[A\]** Geplant sind zwei interne und zwei externe Forschende sowie eine Person aus dem Datenservicezentrum mit eigener Forschung.
- **\[A\]** Zur Bewertung sollen K.-o.-Kriterien und „nice to have“-Kriterien unterschieden werden.
- **\[A\]** Im Sinne von DSR soll es einen Feedback-Loop mit tatsächlichen Nutzern geben.

#### 3.4.4 Identifizierte Probleme und Herausforderungen

- **Zugang zu Referenzdaten:** Interne Antragsdaten sind organisatorisch kaum erreichbar (Genehmigungen, Empfindlichkeit).
- **Datenqualität der Antragsdaten:** Anträge veralten, weil Projekte ihre Richtung ändern, ohne den Antrag zu aktualisieren (Aktualität fraglich).
- **Mehraufwand bei Publikationen:** Forschungsfrage und genutzte Datensätze müssen aus Publikationen manuell herausgelesen werden.
- **Verzerrung durch Bundesbank-Fokus:** Die Auswertung nur der Bundesbank-Discussion-Papers deckt externe Nutzungen nicht ab.
- **Koordination:** Missverständnis zur Kommunikation mit Ansprechpartnern; Kommunikationsaufwand der großen Gruppe.

#### 3.4.5 Erkenntnisse und Implikationen für unser Projekt

Ableitungen **\[D\]**:

- **Datenanforderungen:** Das Beispiel „neun von zehn Variablen vorhanden, aber nur Kleinbanken“ zeigt, dass aus der Forschungsfrage auch die **Population bzw. Stichprobenabdeckung** (z. B. Bankgröße, Segment) abgeleitet werden muss, nicht nur Variablenlisten.
- **Datensuche:** Ein erstes Screening vor der Kombinierbarkeitsprüfung („kommt der Datensatz überhaupt infrage?“) ist als eigene Stufe des Workflows zu modellieren.
- **Eignungskriterien:** Es braucht eine Klassifikation der Kriterien in K.-o.-Kriterien und „nice to have“. Beispiele für Kandidaten: zentrale Variable fehlt, Population passt nicht, kein Zeitoverlap (hier als Hypothese, gestützt durch INT-001).
- **Kombinierbarkeit:** Die Eignungsprüfung geht der Kombinierbarkeitsprüfung voraus (Aussage der Gruppe).
- **Darstellung:** Die Nutzer sollen nachvollziehen können, welche Kriterien erfüllt, welche K.-o. und welche optional sind **\[D\]**.
- **Gestaltung:** Feedback-Loop mit Nutzern gehört zur DSR-Konzeption (später Kategorie C).
- **Evaluation:** Publikationsbasierte Ground Truth als primärer Weg; Erweiterung um externe Papers, damit nicht nur Bundesbank-nahe Fragestellungen abgebildet werden.

#### 3.4.6 Offene Fragen und weiterer Klärungsbedarf

- Wer ist die im Transkript mit „er“ gemeinte Person, die Input zu einem ähnlichen Thema geben kann **\[U\]**?
- Gibt es eine Einigung zwischen der Betreuerin und dem Bundesbank-Kontakt aus GES-002 zur Weitergabe der Forschungsfragen mit Datensätzen? Die Aussagen beider Seiten sind nicht deckungsgleich (siehe Kapitel 4.11).
- Wann starten die Expertengespräche, und wie werden interne/externe Forschende ausgewählt? Ein grober Zeitplan wurde der Betreuerin zugesagt (vgl. GES-001).
- Wie ist Overleaf zu organisieren (Betreuerin recherchiert)?

#### 3.4.7 Besonders relevante Aussagen für die weitere Arbeit

- **Evaluation:** Publikationen als Ground Truth, inklusive externer Papers; interne Antragsdaten nicht verlässlich und kaum zugänglich.
- **Konzeption:** K.-o.-Kriterien vs. nice-to-have; Eignungsscreening vor Kombinierbarkeit; Population/Stichprobe als Dimension.
- **Gesprächsplanung:** 2 interne + 2 externe Forschende + 1 FDSZ-Person mit Forschung; DSR-Feedback-Loop.

---

### 3.5 INT-001 – Experteninterview zum Datensuchprozess mit einem Bundesbank-Datenexperten (Survey- und Unternehmensdaten)

**Metadaten**

- **Gesprächs-ID:** INT-001
- **Gesprächsdatum:** 01.12.2026 (aus den Dateinamen „1_1_Dominik_Boddin_01_12_2026“ und „1_2_Dominik_Boddin_01_12_2026“)
- **Gesprächspartner:** Dominik Boddin (Name aus den Dateinamen; im Transkript nicht genannt)
- **Funktion / fachlicher Hintergrund:** Volkswirt; Studium in Kiel (die Angaben zu weiteren Stationen sind im Transkript unverständlich **\[U\]**); seit 2019 bei der Bundesbank; im Team Survey- und Unternehmensdaten als stellvertretender Gruppenleiter tätig (im Transkript „stellvertretender Hauptgruppenleiter“ **\[U\]**). Sein Team ist zuständig für Firmendaten sowie Haushalts- und Firmenbefragungen und macht diese Daten für Forschende an Universitäten und anderen Forschungseinrichtungen zugänglich. Er nutzt die Daten zugleich für eigene Forschung (Wirkung von Geldpolitik, Internationalisierung u. a.), meist in Koautorschaft mit Professoren an Universitäten oder Forschungseinrichtungen.
- **Institution:** Deutsche Bundesbank
- **Gesprächskategorie:** A (Experteninterview zum Datensuchprozess)
- **Interviewformat:** Leitfadengestütztes Experteninterview mit bewusst offenen Fragen, per Videokonferenz; Fragen wurden nach Themenblöcken auf mehrere Gruppenmitglieder verteilt. Der Gesprächspartner antwortete bewusst „zweischichtig“: aus eigener Erfahrung und aus der Erfahrung der Nutzenden seiner Daten.
- **Interviewende / Teilnehmende aus unserer Gruppe:** Emmanuel („Manu“) David leitet die Fragen ein; weitere Fragen und Zwischenfragen stammen von weiteren Gruppenmitgliedern (im Transkript u. a. „Armand“ \[wahrscheinlich Arvand Hashemi\], „Julian“, „Niraj“; die Namen „Lars“ und „Harland“ passen zu keinem Gruppenmitglied und sind vermutlich Erkennungsfehler **\[U\]**).
- **Quelle:** 1_1_Dominik_Boddin_01_12_2026.pdf (Teil 1: Einleitung bis Fragenblock Metadaten; 9 Seiten) und 1_2_Dominik_Boddin_01_12_2026.pdf (Teil 2: überlappend ab Kompromissen/Proxy bis Ende; 7 Seiten). Beide Teile sind TurboScribe-Transkripte ohne Sprecherlabels, der Beginn von Teil 2 wiederholt die letzte Antwort von Teil 1. Das Interview endete etwa zehn Minuten früher als geplant.

#### 3.5.1 Zielsetzung und Gesprächskontext

Das Interview gehört zur Phase der Anforderungsanalyse (Kategorie A) und soll erfassen, wie Forschende von einer Forschungsfrage zu einer geeigneten Datengrundlage kommen: Wie werden Datenanforderungen formuliert, wie werden Datenquellen gesucht und bewertet, wie wird Kombinierbarkeit beurteilt, welche Probleme treten auf und welche Informationen fehlen. Außerdem wurden der Evaluationsansatz der Gruppe (Benchmarking gegen publizierte Studien als Ground Truth) und technische Verständnisfragen zu Identifikatoren und Record Linkage besprochen. Das Interview fand nach dem Exposé-Feedback und nach dem Meeting vom 16.11.2026 statt und wurde über die Betreuerin vermittelt (der Gesprächspartner erwähnt, dass sie das Projekt kurz erwähnt hat).

**Perspektivhinweis:** Der Gesprächspartner betont zu Beginn, dass seine eigene Perspektive nicht repräsentativ ist. Er forscht überwiegend mit Bundesbank-Daten, kennt sie aus dem Tagesgeschäft und muss daher selten nach Daten suchen. Er spricht deshalb auch als Datenanbieter über die Erfahrungen der Nutzenden. Seine Sicht ist zudem **datengetrieben** (er kennt Verknüpfungsmöglichkeiten und entwickelt Fragen mit Koautoren) und auf **große Mikrodatensätze** der Bundesbank bezogen. Alle Aussagen sind in diesem Licht zu lesen.

#### 3.5.2 Thematische Inhalte und Gesprächsverlauf

**(a) Einstieg und Projektverständnis**

**\[A\]** Der Gesprächspartner stellt sich vor (siehe Metadaten). Auf die Frage, was er über das Projekt weiß, fasst er zusammen: Es geht darum, Forschende dabei zu unterstützen, die Daten zu finden, die sie für Forschungsfragen brauchen, und wie man dabei vorgehen kann. Die Gruppe bestätigt dies als ihren Kenntnisstand.

**\[G\]** Die Interviewführung: bewusst offene Fragen, damit der Gesprächspartner frei und authentisch antworten kann; bei Nachdenkbedarf intuitiv antworten.

**(b) Vorgehen von der Forschungsfrage zur Datengrundlage (Erfahrungshintergrund)**

**\[A\]** Es gibt zwei Einstiegsrichtungen. Die **datengetriebene** Richtung ist bei ihm häufig: Er sieht Datensätze und Verknüpfungsmöglichkeiten, und daraus entwickelt sich zusammen mit Koautoren (meist Professoren) eine Forschungsfrage. Sie wissen, was in der Literatur offen ist. Die **fragegetriebene** Richtung hält er für relevanter für das Projekt: Es gibt eine Forschungsfrage, und man überlegt, was man zur Untersuchung bräuchte.

**\[A\]** Beispiel einer fragegetriebenen Arbeit: Auswirkung von Geldpolitik auf das Kreditnahmeverhalten von Haushalten. Man betrachtet zuerst die **Entitätsseite**: Von wem brauche ich Informationen (hier: mindestens zwei Ebenen, Banken und Haushalte)? Auf welcher Ebene liegen die Daten bei der Bundesbank vor? Wie müsste man sie verknüpfen? Das kann über vorhandene **Mapping-Tabellen** geschehen. Im Beispiel gab es keine unmittelbare Verknüpfung von Bank- und Haushaltsdaten. Deshalb wurde „um die Ecke“ gearbeitet: Bekannt war, in welchen Landkreisen die Haushalte wohnen, und dass Sparkassen und Genossenschaftsbanken (z. B. Sparkasse, Volksbank) kreisscharf operieren. Die Sparkasse Frankfurt sei nur in Frankfurt tätig. Gibt ein Haushalt in Frankfurt als Hausbank die Sparkasse an, ist darüber ein Match hergestellt.

**(c) Datensuche für Forschende ohne Domänenwissen**

**\[G\]** Die Gruppe bat um den Blick eines Forschenden außerhalb des Bundesbank-Ökosystems und ohne Kenntnis der Datenverfügbarkeit (induktiver Weg).

**\[A\]** Er würde heute die Forschungsfrage einfach in eine KI geben und fragen, welche Daten es dazu in Deutschland gibt. Das funktioniere „gar nicht so schlecht“, man bekomme vernünftige Antworten. Ansonsten gehe er so vor: Welche **Einheiten** werden gebraucht (Firmen, Banken, Haushalte)? Wie kann man sie verknüpfen? Welche **Informationen** möchte man haben? Im volkswirtschaftlichen Bereich gebe es in Deutschland nicht viele datenbereitstellende Institutionen: die **Bundesbank**, das **Statistische Bundesamt** und das **IAB** (Institut für Arbeitsmarkt- und Berufsforschung). Daher sei naheliegend, zuerst auf deren Webseiten zu schauen, Kontakt aufzunehmen oder idealerweise die **Data Reports** zu lesen und zu prüfen, ob die benötigten Variablen vorhanden sind. Aus eigener Erfahrung funktioniere es mittlerweile relativ gut, einen Data Report in eine KI einzugeben und zu fragen, ob bestimmte Variablen vorhanden sind. Man erhalte relativ verlässliche Antworten.

**\[A\]** Zuordnungslogik: Geht es um Banken, ist die Bundesbank ein naheliegender Kandidat. Bei Arbeitsmarkt, Löhnen und Ähnlichem ist man eher beim IAB. Bei anderen Themen ist es meist das Statistische Bundesamt. Zusätzlich nennt er die Google-Suche.

**(d) Anforderungen, die zu Beginn oft unklar sind**

**\[G\]** Gefragt wurde, welche Anforderungen zu Beginn nicht klar festgelegt werden können, obwohl sie für sauberes Arbeiten nötig wären.

**\[A\]** Selbst wenn man Datensätze identifiziert hat, weiß man nicht unbedingt ad hoc, wie gut die **Verknüpfungsqualität** ist: wie viele Treffer es zwischen den Datensätzen gibt und wie viele Einheiten übrig bleiben. Zweite Dimension: ob die benötigten Variablen **gefüllt** sind, ob es Missings oder nicht berichtete Werte gibt. Beides sieht man oft erst später, wenn man mit den eigentlichen Daten arbeitet.

**(e) Verknüpfungsqualität und die Rolle von Identifikatoren**

**\[G\]** Zwischenfrage: Woran lässt sich ableiten, ob die Verknüpfungsqualität besser oder schlechter ist? Spielt der Identifier die ausschlaggebende Rolle oder auch Inhalt, Zeit, Raum?

**\[A\]** In seiner Einheit gibt es ein **Record-Linkage-Team**. Es sucht anhand von Stammdaten (Adressen, Namen u. a.) in verschiedenen Datensätzen nach Verknüpfungen. Bei der Bundesbank ist normalerweise nicht das Problem, dass IDs fehlen: Hat man in beiden Datensätzen dieselbe ID, kann man mehr oder weniger eins zu eins matchen. Das Problem ist, dass es je nach Erhebung **verschiedene IDs** gibt und man nicht weiß, welche zu welcher gehört. Dann ordnet das Record Linkage über Adressen und Namen zu.

**\[A\]** Schwierig zu beurteilen sei der Fall ohne Treffer: Man weiß nicht, ob es keine echten Treffer gibt oder ob schlecht verknüpft wurde. Besser beurteilbar sei die Qualität bei vorhandenen Treffern. Dort kann man Angaben abgleichen, die in beiden Datensätzen vorkommen, etwa Beschäftigung oder Wirtschaftszweig, und prüfen, ob sie übereinstimmen. Das gibt eine Idee der Matching-Qualität. Für die Nicht-Treffer müsse man Schritt für Schritt nachsehen, ob die Maschine etwas übersehen hat.

**(f) Bewertung auf Basis von Metadaten und Vorabschätzung der Überlappung**

**\[G\]** Frage: Inwiefern kann man allein anhand von Metadaten bewerten, wie viele Matches es gibt? Datensätze können sich gut anhören, aber man kann nicht prüfen, wie gut sie sich eignen.

**\[A\]** Das sei etwas, das ausbaufähig ist. Man sieht bei der Bundesbank IDs und Mapping-Tabellen und weiß daher, welche Datensätze theoretisch verknüpfbar sind. Wie viele Einheiten das abdeckt und wie viele der benötigten Variablen gefüllt sind, sehe man aber erst an den eigentlichen Daten. Vorher könne man nach **Erfahrungswerten** zur Abdeckung fragen. Bei den allermeisten Datensätzen gebe es so viele Einheiten, dass es unproblematisch ist; es gebe aber Ausnahmen. Den finalen Overlap sehe man immer erst am Datensatz; er werde vorher nicht bereitgestellt. **Metadaten reichen nur für einen ersten Eindruck**: eine Vorauswahl von Datensätzen, die anhand der Metadaten passen. Danach müsse man Zeit aufwenden, die Daten explizit anzusehen und eventuelle Fehlgriffe zu erkennen. Das sei „das Zeitaufwendigste“, wenn man erst bei den eigentlichen Daten ist.

**\[A\]** Vorab-Heuristik am Beispiel: Ein Datensatz mit Jahresabschlüssen hat etwa 80.000 Beobachtungen pro Jahr. Ein Kreditdatensatz enthält alle Kredite mit einem Volumen über 25.000 Euro (für Firmen relativ niederschwellig). Daraus entsteht ein Gefühl, dass bei 80.000 bis 100.000 Firmen eine gewisse Zahl an Treffern mit Krediten über 25.000 Euro zu erwarten ist. Dazu kommt Erfahrung, dass das Matching in diesem Fall relativ gut funktioniert, eine Information, die man Nutzenden bereitstellen kann. Andererseits gibt es Fälle, die man sofort sieht: Das Kreditregister beginnt 2018; ein Datensatz, der 2015 endet, klingt theoretisch gut verknüpfbar, hat aber bei Betrachtung der Zeitdimension **keinen Overlap** und funktioniert deshalb nicht.

**(g) Einfluss der Datenverfügbarkeit auf die Forschungsfrage**

**\[G\]** Frage: Beeinflusst das Wissen um Datenverfügbarkeit die Forschungsfrage, oder bleibt man strikt bei ihr?

**\[A\]** Bei ihm stark, weil er aus der Datenrichtung kommt und die Daten sehr gut kennt; die Koautoren an der Universität kennen aktuelle Literaturlücken. Bei den meisten Nutzenden, die von Universitäten kommen, beobachtet er: Sie starten mit ein bis zwei Datensätzen. Auf dem Weg stellt sich oft heraus, dass es weitere Datensätze gibt, die man hinzunehmen sollte. Auch später im Projekt, etwa nach Einreichung des Papers, wenn **Referees** Prüfungen anregen, werden häufig weitere Datensätze oder Informationen nötig. Ergänzungen kommen also häufig vor.

**(h) Umgang mit fehlenden Informationen, Imputation und Schwellenwerte**

**\[G\]** Frage: Wie geht man vor, wenn ein Datensatz inhaltlich passt, aber wichtige Informationen fehlen? Imputationsstrategien? Schwellenwerte, ab denen man den Datensatz nicht mehr verwendet?

**\[A\]** Bei Bundesbank-Daten handele es sich meist um große Datensätze. Dass Nutzende in Probleme laufen, weil sie zu wenige Daten haben, komme selten vor. Imputation versuche er zu vermeiden. Allenfalls fülle man bei zehn Jahren Beobachtung ein fehlendes Jahr 7 mit dem Mittelwert aus Jahr 6 und 8; nicht im größeren Stil, um große Missings zu füllen.

**\[A\]** Schwellenwerte gibt es, aber nicht pauschal. Mit nur wenigen hundert Beobachtungen sei es statistisch schwierig, signifikante Schätzungen zu bekommen, und ohne Signifikanz könne man „nicht vernünftig publizieren“ (sinngemäß). Es hänge von der **Zielgruppe** ab: Für eine Fallstudie reiche weniger, für VWL-Journals brauche man mehr. Zwei Extrembeispiele: Im Projekt zu Geldpolitik, Haushaltskrediten und Konsum liegt man bei etwa 1.500 bis 1.800 Beobachtungen („nicht viel, aber das funktioniert noch ganz gut“). Im Projekt zu finanziellen Auswirkungen von Unternehmenskrisen auf Arbeiter sind es 240 bis 250 Millionen Beobachtungen auf Arbeiterebene. Im dreistelligen Bereich werde es schwierig, im zweistelligen fast unmöglich. Hinzu kommen **Vertraulichkeitsanforderungen**: Bei der Bundesbank müssen in der Regel mindestens fünf Beobachtungen hinter einem Datenpunkt stehen, der herausgeht, damit keine Einzelbeobachtungen offengelegt werden.

**(i) Risiken bei gemeinsamen Identifikatoren mit unterschiedlicher Bedeutung**

**\[G\]** Frage: Welche Risiken entstehen, wenn zwei Datensätze gemeinsame Identifikatoren haben, aber unterschiedliche Sachverhalte oder Einheiten bezeichnen? Wie prüft man das?

**\[A\]** Bei der Bundesbank ist das kein großes Risiko, und Nutzende müssen das nicht selbst tun, weil es vorgelagert durch das Record-Linkage-Team geschieht. Bei **verschiedenen IDs** wird die Zuordnung angegeben, teilweise mit Hinweis auf **Mehrfachzuordnungen**. Diese können verschiedene Gründe haben, etwa unterschiedliche Entitäten oder dass in einem Datensatz eine Übernahme einer Firma erfasst ist, im anderen nicht, sodass ein Datensatz auf zwei Entitäten zeigt. Nutzende sehen das und können sich entscheiden, solche Fälle aus Sicherheitsgründen auszuschließen. Bei **derselben ID** sei das Risiko praktisch nicht vorhanden, weil dieselbe Erhebungseinheit der gleichen Firma bzw. Bank dieselbe ID vergibt. Zusätzlich kann man per Abgleich gleicher Informationen (Wirtschaftszweig, Beschäftigung) grob prüfen.

**(j) Kompromisse bei nicht erfüllten Anforderungen (Proxy, Ersatzvariable)**

**\[G\]** Frage: Welche Kompromisse sind möglich, wenn ein Datensatz nicht alle Anforderungen erfüllt?

**\[A\]** Es gibt „Killer“: Fehlt die **Hauptvariable** oder ist sie nicht gefüllt, wird es schwierig. Bei **Kontrollvariablen** gibt es verschiedene Wege. Beispiel: Statt Gewinn kann man Umsatz nehmen, wenn dieser besser gefüllt ist. Da die meisten Datensätze umfangreich sind, gibt es oft Alternativen. Oder man steigt auf einen anderen Datensatz um, der Ähnliches zeigt und mehr Einheiten abdeckt. Er sei kein großer Freund von Imputation. Ein **Proxy** sei eine Option, aber eher für **Kontrollvariablen** als für die untersuchte Variable selbst.

**(k) Wichtige Metadaten für Suche und Kombinierbarkeit**

**\[A\]** Für die Kombinierbarkeit ist zuerst die **Einheit** wichtig (gleiche Ebene oder unterschiedliche Ebenen). Dann die **IDs** in den Datensätzen und die vom Record-Linkage-Team bereitgestellten **Mapping-Tabellen**: Auch wenn nicht dieselben IDs vorliegen, kann man über Mapping-Tabellen verknüpfen. Man muss also die Datensätze ansehen, welche IDs enthalten sind, und prüfen, welche Mapping-Tabellen angeboten werden. Zusätzlich hilfreich sind Metadaten dazu, **wie gut welche Variablen befüllt sind**. Manche Datensätze haben diese Information, andere nicht. Es sei wichtig, nicht auf eine Variable zu stoßen, die so gut wie leer ist.

**(l) Zeitliche Überlappung und Granularität**

**\[G\]** Frage: Was gilt bei Monats- vs. Jahresdaten und bei unterschiedlichen Zeiträumen (z. B. 2010–2020 vs. 2015–2020)?

**\[A\]** „Es kommt darauf an.“ Wenn ein Datensatz 2018 beginnt und der andere 2015 endet, wird es schwierig; IDs können gleich sein, aber es fehlen Beobachtungen zum gleichen Zeitpunkt. Man will einen **zeitlichen Overlap**. Die **Granularität** (Monat, Quartal, Jahr) sei meist ein sekundäres Problem. Man kann hochaggregieren (Jahresdurchschnitte) oder runtergehen und die Jahreswerte zwölfmal auf Monatsebene einsetzen. Dann muss man statistisch bereinigen, weil dieselbe Beobachtung zwölfmal vorkommt, aber es gibt Wege. Solange alles innerhalb derselben Jahre liegt, ist es unproblematisch; ohne jahresübergreifenden Overlap wird es schwierig.

**\[G\]** Nachfrage: Durch Aggregation entsteht Informationsverlust. Was hat Priorität?

**\[A\]** Meist seien die Datensätze lang, sodass sich vieles ausmittelt. Aggregation sei „kein No-Go“, aber man müsse darauf achten, nicht Sondereffekte zu verlieren. Beispiel: Beim Beginn des Ukrainekriegs (Februar/März) sieht man Effekte auf Monats- oder Quartalsebene, die in Jahresmitteln untergehen. Bei Papers, die einen Schock und seine Effekte untersuchen, will man auf Monats-/Quartalsebene bleiben und eher die Jahresdaten herunterbrechen. Bei anderen Fragen aggregiert man Monats- und Quartalsdaten hoch. Innerhalb einer Forschungsfrage wird das Vorgehen eher **explorativ** geklärt: Man probiert eher beides aus und berichtet im Zweifel beides, oder sieht, dass eine Option nicht funktioniert, und verfolgt die andere weiter.

**(m) Wunsch an den Workflow: Umgang mit unvollständigen Datensätzen und Ergebnisdarstellung**

**\[G\]** Frage: Sollen Datensätze mit fehlenden Feldern gar nicht erst vorgeschlagen werden, mit Hinweis markiert werden oder anders bereitgestellt werden?

**\[A\]** In der idealen Welt will man beides haben: Information darüber, **wie viele Treffer** beim Verknüpfen übrig bleiben, und **wie gut einzelne Variablen gefüllt** sind. Er würde nicht sagen, dass solche Datensätze nicht vorgeschlagen werden sollten. Idealerweise erhält der Nutzende die Information zur **Abdeckung** und entscheidet selbst, ob sie für sein Ziel reicht. Das sei „das Optimum“.

**\[A\]** Auf Nachfrage nach weiteren Informationen jenseits der Abdeckung: Abdeckung sei „schon ein Hauptkriterium“. Als Wunschbild bei der Bundesbank beschreibt er ein **Dashboard**: Man klickt Datensätze an, sieht gemeinsame Beobachtungen und Treffer (ggf. heruntergebrochen), wählt dann Variablen aus und sieht pro Variable die Abdeckung und optional die Abdeckung in Kombination. Abdeckung und Überschneidbarkeit seien die wichtigsten Merkmale der gemeinsamen Verwendung. Ex ante sei das aber schwierig, weil im Hintergrund eine Verknüpfung laufen müsste.

**(n) Evaluation des Workflows: Ground Truth und zusätzliche Vorschläge**

**\[G\]** Erläuterung des Evaluationsplans: Als Ground Truth dienen die in publizierten Studien tatsächlich verwendeten Datensätze; die Pipeline wird daran gemessen. Frage (Niraj): Wie sollen Datensätze behandelt werden, die zur Studie passen würden, aber nicht verwendet wurden?

**\[A\]** Das sei „counterfactual“: Man wisse nie, was passiert wäre, wenn zusätzliche Datensätze verwendet worden wären. Er würde nicht davon ausgehen, dass es besser gewesen wäre, sie zu nehmen. Wichtiger sei: Wie gut kann man vorhersagen, welche Datensätze genommen wurden? Sie sollten in der **Schnittmenge der Empfehlungen** auftauchen. Zusätzlich lässt sich auswerten, **wie viele sonstige Datensätze** genannt werden und ob sie **inhaltlich Sinn** machen. Wenn drei Datensätze verwendet wurden und die Pipeline 20 vorschlägt, ist die Empfehlung fraglich: „ein bisschen mit Kanonen auf Spatzen geschossen“ **\[Z\]**, irgendwann treffe man. Möglich, aber wohl zu weitgehend, sei auch eine Prüfung, ob die zugrunde liegenden Papers publiziert sind, als Qualitätsindikator.

**\[G\]** Frage: Gibt es eine bessere Evaluationsidee? Das Problem sei, dass ungenutztes Potenzial auf beiden Seiten fehle (bei Studie und Pipeline).

**\[A\]** Er glaubt nicht. Es gebe keine „Single Source of Truth“; die einzige Testgruppe sei, was tatsächlich gemacht wurde, weil man hypothetische Kombinationen nicht testen kann. Das Vorgehen sei richtig, zusätzlich solle man prüfen, dass nicht genommene, aber vorgeschlagene Datensätze „nicht völlig abstrus“ sind. Ergänzende Idee: Prüfen, ob die von der Pipeline vorgeschlagene **Datensatzkombination** in irgendeinem anderen Projekt schon einmal in dieser Kombination verwendet wurde. Das sei nicht sehr genau, aber ein Indikator für Plausibilität.

**(o) Technische Verständnisfragen: Identifier und Record Linkage**

**\[G\]** Die Gruppe hat von Bundesbank-Kollegen eine Mapping-Tabelle mit Identifiern der gelisteten Datensätze erhalten und fragt, was die Identifier aussagen und wie sie technisch verknüpfbar sind. Der Begriff „Record Linkage“ (im Transkript als „Racket Lineage/Linkage“ erkannt) sei der Gruppe nicht bekannt.

**\[A\]** Record Linkage ist die Einheit, die klärt, welche ID in Datensatz A zu welcher ID in Datensatz B derselben Einheit entspricht, basierend auf Verfahren, über deren Details er selbst nicht viel sagen kann. Eine ID soll auf der Ebene des jeweiligen Datensatzes eine statistische Einheit (z. B. eine Firma oder eine Bank) eindeutig identifizieren. Eine weitergehende Bedeutung habe sie im Normalfall nicht.

#### 3.5.3 Zentrale Aussagen und Einschätzungen

- **\[A\]** Der Prozess läuft in der Praxis in zwei Richtungen: datengetrieben (Daten und Verknüpfungsmöglichkeiten inspirieren die Frage) und fragegetrieben (Frage definiert den Datenbedarf). Für das Projekt hält er die fragegetriebene Richtung für relevanter.
- **\[A\]** Der Einstieg erfolgt über die **Entität**: Welche Einheiten (Firmen, Banken, Haushalte) werden benötigt, wer hat Daten auf dieser Ebene, wie lassen sie sich verknüpfen, welche Informationen sollen enthalten sein?
- **\[A\]** Fehlt eine direkte Verknüpfung, arbeitet man über Zusatzwissen und Hilfsmerkmale (Beispiel Landkreis und Kreisprinzip von Sparkassen/Genossenschaftsbanken).
- **\[A\]** In Deutschland gibt es im volkswirtschaftlichen Bereich nur wenige zentrale Datenanbieter: Bundesbank, Statistisches Bundesamt, IAB. Die Suche beginnt dort (Webseite, Kontakt, Data Reports).
- **\[A\]** Generative KI wird bereits genutzt: sowohl als Einstieg („welche Daten gibt es in Deutschland zu dieser Frage?“) als auch zum Prüfen von Data Reports auf bestimmte Variablen. Beides liefere „relativ verlässliche“ Antworten (eigene Erfahrung).
- **\[A\]** Die größten Unsicherheiten zu Beginn sind **Verknüpfungsqualität** (Trefferzahl, verbleibende Einheiten) und **Befüllung der Variablen** (Missings). Beides sieht man meist erst mit den echten Daten.
- **\[A\]** Bei gleicher ID ist ein 1:1-Match möglich; das Problem sind unterschiedliche IDs, die über Record Linkage (Adressen, Namen) zugeordnet werden. Fehlende Treffer sind schwerer zu beurteilen als vorhandene Treffer (Plausibilitätsabgleich über gemeinsame Merkmale wie Wirtschaftszweig, Beschäftigung).
- **\[A\]** Metadaten reichen nur für einen „ersten Eindruck“. Den finalen Overlap sieht man erst in den Daten, und die Datenprüfung ist der zeitaufwendigste Schritt. Erfahrungswerte zur Abdeckung können vorab erfragt werden.
- **\[A\]** Zeitlicher Overlap ist eine harte Voraussetzung; unterschiedliche Frequenzen sind meist lösbar (Aggregation oder Disaggregation), solange die Jahre überlappen.
- **\[A\]** Nutzende starten oft mit einem bis zwei Datensätzen und ergänzen später weitere, auch auf Anregung von Referees.
- **\[A\]** Imputation wird möglichst vermieden; ein Proxy kommt eher für Kontrollvariablen infrage. Fehlt die Hauptvariable, ist der Datensatz kaum nutzbar.
- **\[A\]** Stichprobengröße: im dreistelligen Bereich schwierig, im zweistelligen fast unmöglich; die Mindestgröße ist publikations- und publikumsabhängig. Vertraulichkeitsregel: mindestens fünf Beobachtungen pro ausgegebenem Datenpunkt.
- **\[Z\]** „Großer Freund von Imputieren bin ich jetzt eigentlich nicht.“
- **\[Z\]** „Abdeckung ist schon ein Hauptkriterium.“ (Abdeckung und Überschneidbarkeit gelten als wichtigste Merkmale der gemeinsamen Verwendung.)
- **\[A\]** Gewünscht wird eine Ergebnisdarstellung mit Abdeckungsinformationen (Trefferzahl nach Verknüpfung, Füllgrad pro Variable); die Entscheidung trifft der Nutzende. Ein Dashboard mit Vorab-Verknüpfung ist eine Wunschvorstellung.
- **\[A\]** Evaluationsansatz der Gruppe (publizierte Studien als Ground Truth) ist sinnvoll; zusätzliche Vorschläge sollten plausibel und in überschaubarer Zahl sein; Kombinationsplausibilität kann über gemeinsame Verwendung in anderen Projekten geprüft werden.

#### 3.5.4 Identifizierte Probleme und Herausforderungen

- **Übersetzung der Forschungsfrage in Datenanforderungen:** Nicht explizit als Problem beschrieben. Der Gesprächspartner beschreibt jedoch, dass er die Anforderungen entitätsbasiert denkt und dass Nutzende ihre Datenbasis im Projektverlauf erweitern (zunächst ein bis zwei Datensätze), was zeigt, dass der Datenbedarf zu Beginn selten vollständig bekannt ist **\[D\]**.
- **Suche nach Datenquellen:** Außerhalb des eigenen Ökosystems ist unklar, wo man suchen soll. Als Lösungen nennt er Anbieter-Webseiten, Data Reports, Kontakt und KI-Unterstützung.
- **Fehlende Vorab-Information zur Verknüpfungsqualität:** Trefferzahl und finaler Overlap sind vorab nicht bereitgestellt; man erkennt sie erst am echten Datensatz; Nicht-Treffer sind nicht klar interpretierbar (kein echter Match vs. schlechtes Linkage).
- **Fehlende Information zur Befüllung von Variablen:** Missings und nicht berichtete Werte erkennt man spät; nicht für alle Datensätze liegen Befüllungsinformationen vor.
- **Bewertung der Eignung:** Metadaten allein reichen nicht; der Prüfaufwand an den echten Daten ist hoch (Fehlgriffe möglich).
- **Unterschiedliche IDs:** Verschiedene Erhebungen vergeben unterschiedliche IDs; Zuordnung erfordert Record Linkage und kann Mehrfachzuordnungen enthalten (z. B. durch Übernahmen).
- **Zeitliche Probleme:** Fehlender Jahres-Overlap (Beispiel: Kreditregister ab 2018 vs. Datensatz bis 2015); Granularitätsunterschiede erfordern statistische Behandlung (Aggregation, zwölffache Wiederholung) und können Sondereffekte verwischen (Beispiel Ukrainekrieg).
- **Stichprobengröße und Vertraulichkeit:** Wenige hundert Beobachtungen erschweren signifikante Ergebnisse; Mindestgruppengröße fünf für Ausgaben.
- **Nachträglicher Datenbedarf:** Referees verlangen zusätzliche Analysen; weitere Datensätze müssen spät eingebunden werden.
- **Evaluation:** Counterfactual-Problem (unbekannt, ob andere Datensätze besser gewesen wären); keine Single Source of Truth.

#### 3.5.5 Erkenntnisse und Implikationen für unser Projekt

Ableitungen **\[D\]**, getrennt von den Aussagen oben:

- **Anforderungen an die Ableitung von Datenanforderungen:** (1) Die Ableitung sollte **entitätsorientiert** starten: Beobachtungseinheiten und Analyseebenen (Bank, Firma, Haushalt, Arbeitnehmende) und deren Beziehungen aus der Forschungsfrage erkennen. (2) Zusätzlich sind **Verknüpfungsüberlegungen** (benötigte Verbindungsebene, ggf. Hilfsmerkmale wie Region) Teil der Anforderungen. (3) Die Anforderungen sollten **Mindestanforderungen** (Hauptvariable, Zeitraum, Mindestzahl Beobachtungen) von **Ersetzbarem** (Kontrollvariablen, Proxys) unterscheiden. (4) Anforderungen können sich im Projektverlauf erweitern; der Workflow sollte iterierbar sein (Nachfordern weiterer Quellen).
- **Anforderungen an die Datensuche und Identifikation:** Anbieterlogik (Entität → Anbieter) als Heuristik; Data Reports/Variablenlisten als Prüfobjekte; IAB als weiterer Anbieter neben Bundesbank, Destatis und Eurostat in das Datenuniversum aufnehmen oder bewusst ausschließen; LLM-gestützte Lektüre von Data Reports ist eine praxisnahe Technik.
- **Kriterien zur Bewertung der Dateneignung:** Hauptvariable vorhanden und gefüllt (K.-o.), Befüllungsgrad, Stichprobengröße (Größenordnung, Vertraulichkeitsgrenzen), Zeitraum, Population. Ersetzbarkeit nicht-zentraler Variablen kann als abgestufte Eignung abgebildet werden (volle Eignung, Eignung mit Proxy).
- **Kriterien zur Bewertung der Kombinierbarkeit:** Gleiche Einheit/Ebene; gemeinsame ID oder verfügbare Mapping-Tabelle/Record-Linkage-Ergebnis; Hinweis auf Mehrfachzuordnungen; **zeitlicher Overlap** als hartes Kriterium; Frequenzunterschiede als weiches Kriterium mit zwei Lösungswegen (Aggregation/Disaggregation) und Hinweis auf Forschungsfragen mit Ereignisbezug (Granularität kann dann kritisch werden); erwartete Trefferzahl als Heuristik aus Einheitengrößen.
- **Anforderungen an die Darstellung und Begründung:** Datensätze mit Einschränkungen nicht ausschließen, sondern mit Abdeckungs- und Füllgradinformation vorschlagen; Entscheidung beim Nutzenden. Unsicherheit ehrlich ausweisen, wenn Overlap oder Füllgrad nicht aus Metadaten ableitbar sind (Metadaten = erster Eindruck).
- **Anforderungen an die Gestaltung des Workflows:** Zweistufig denken: Metadatenbasiertes Screening (Vorauslese) und anschließende datenbasierte Prüfung als gesondert gekennzeichneter, aufwendiger Schritt. Erfahrungswerte zu Abdeckung als optionale Metadatenquelle.
- **Anforderungen an die spätere Evaluation:** Recall/Trefferquote in Bezug auf die tatsächlich verwendeten Datensätze; Begrenzung und inhaltliche Plausibilität zusätzlicher Vorschläge (Anzahl, Sinnhaftigkeit, Verwendung der Kombination in anderen Projekten); Beachtung des Counterfactual-Problems in der Methodendiskussion; optional Publikationsstatus der Referenzpapers als Qualitätsindikator.
- **Einordnung der Perspektive:** Der Gesprächspartner repräsentiert die Sicht eines Datenanbieters und datengetriebenen Forschers mit sehr großen Mikrodaten. Daraus kann nicht auf kleine Datensätze oder Forschende ohne Domänenzugang verallgemeinert werden (siehe Kapitel 4.11).

#### 3.5.6 Offene Fragen und weiterer Klärungsbedarf

- Wie gehen externe Forschende ohne Bundesbank-Hintergrund tatsächlich vor? Der Gesprächspartner spricht als Datenanbieter und stützt sich auf Beobachtungen und eigene Praxis. **In INT-002 bis INT-005 vertiefen.**
- Wie werden Datenanforderungen konkret aus der Forschungsfrage abgeleitet (Schrittfolge, Dokumentation)? Das Interview behandelt eher den Einstieg über Entitäten und Verknüpfungen. **Vertiefen: Welche Fragen stellen sich Forschende vor der Datensuche?**
- Welche konkreten Erfahrungswerte zu Abdeckung gibt es, und wie können sie als Metadaten erfasst werden?
- Welche Rolle spielen Metadatenstandards, Kataloge, Suchmaschinen und Literaturrecherche (Zitationen von Datensätzen) bei der Suche? Wurde nur am Rande angesprochen.
- Wie verlässlich sind KI-gestützte Auskünfte zu Datenverfügbarkeit (Aussage beruht auf persönlicher Erfahrung, keine systematische Prüfung)?
- Wie viele Datensätze sind in der Praxis üblich (INT-001 nennt nur, dass Nutzende oft mit ein bis zwei Datensätzen starten, und ein hypothetisches Beispiel mit drei verwendeten Datensätzen; eine belastbare Größenordnung zur Beurteilung zusätzlicher Vorschläge fehlt)?
- Gibt es Datensatzkombinationen, die die Bundesbank selbst als typisch ansieht, und lassen sich diese als Referenz nutzen?
- Der Personentitel („stellvertretender Hauptgruppenleiter“) und die Angaben zu Studium und Promotion im Transkript sind unvollständig und zu verifizieren **\[U\]**.
- Ist INT-001 zugleich die geplante Person „FDSZ und Forschung“ (INT-006)? Mit der Betreuerin klären.

#### 3.5.7 Besonders relevante Aussagen für die weitere Arbeit

- **Literaturrecherche:** Entitätsorientierte Datensuche; Rolle von Data Reports und LLMs bei der Variablenprüfung; Record Linkage als Konzept der Datenverknüpfung; Evaluation von Datensatzempfehlungen mit Ground Truth und Counterfactual-Problem.
- **Anforderungsanalyse:** Zweidimensionale Unsicherheit (Verknüpfungsqualität, Variablenbefüllung); harte Kriterien (Hauptvariable, zeitlicher Overlap) vs. weiche (Granularität, Kontrollvariablen, Proxys).
- **Workflow-Konzeption:** Empfehlung mit Abdeckungsinformationen statt Ausschluss; Nutzerentscheidung; Zweistufigkeit (Metadaten-Screening, Datenprüfung); Dashboard-Idee als Zielbild.
- **Prototyp:** Heuristische Trefferabschätzung aus Einheitengrößen und Schwellen (Kreditdaten über 25.000 Euro, ca. 80.000 Firmen pro Jahr) als Beispiel für regelbasierte Schätzungen; Berücksichtigung von Mapping-Tabellen.
- **Evaluation:** Schnittmenge mit verwendeten Datensätzen als Hauptmaß; Anzahl und Plausibilität zusätzlicher Vorschläge; Kombinationsnachweis in anderen Projekten.

---

### 3.6 INT-002 – Experteninterview zum Datensuchprozess mit einem Doktoranden und Datennutzer (Bankdaten)

**Metadaten**

- **Gesprächs-ID:** INT-002
- **Gesprächsdatum:** 08.12.2026 (Angabe der Gruppe; im Transkript nicht genannt)
- **Gesprächspartner:** Cornelius Kruse
- **Funktion / fachlicher Hintergrund:** Doktorand; Bachelor bei der Bundesbank, Master an der Goethe-Universität. Arbeitet im Rahmen der Promotion mit Bundesbank-Daten über das Forschungsdaten- und Servicezentrum. Herkunftsgebiet Bankenaufsicht und Bankenregulierung, mit Verbindungen in den Zentralbankkontext.
- **Institution:** Goethe-Universität Frankfurt
- **Gesprächskategorie:** A (Experteninterview zum Datensuchprozess)
- **Interviewformat:** Leitfadengestütztes Interview mit offenen Fragen in Themenblöcken, online mit Aufzeichnung; die Einwilligungen wurden zu Beginn bestätigt. Vermittelt über die Betreuerin.
- **Interviewende / Teilnehmende aus unserer Gruppe:** mehrere Gruppenmitglieder; Emmanuel übernimmt den zweiten Themenblock, die Evaluationsfrage geht auf Arvand zurück (im Transkript „Arendt“ \[U\]).
- **Quelle:** Cornelius_interview.pdf (TurboScribe, ohne Sprecherlabels, nach 30 Minuten abgebrochen)

#### 3.6.1 Zielsetzung und Gesprächskontext

Die Gruppe will verstehen, wie Forschende für konkrete Forschungsfragen an Daten kommen. Der Gesprächspartner kannte vorab nur wenige Folien. Er weist darauf hin, dass seine Erfahrungen stark durch sein Fachgebiet geprägt sind (Bilanzzahlen und regulatorische Meldedaten von Banken, kaum Haushaltsbefragungen).

#### 3.6.2 Thematische Inhalte und Gesprächsverlauf

**(a) Von der Forschungsfrage zu den Daten**

**\[A\]** Teils steht am Anfang ein Datensatz, in dem etwas auffällt, und daraus entsteht das Forschungsprojekt. Teils steht die Frage am Anfang. Beispiel: Wie wirkt sich die Zinserhöhung 2022 bis 2024 auf die Kreditvergabe von Banken an Unternehmen aus? Eine aggregierte Bilanzposition aus öffentlichen Quellen hilft empirisch wenig. Nötig sind Kreditdaten auf Ebene einzelner Positionen und Kreditnehmer, wie im Kreditregister der Bundesbank. Kritisch ist oft, ob die Daten in der nötigen Granularität vorliegen.

**(b) Was vorab feststehen sollte und was sich ändert**

**\[A\]** Rahmendaten wie Untersuchungsraum (z. B. deutsche oder europäische Unternehmen) und Zeitraum sollten vorher stehen. Beginnt ein Datensatz erst 2015, lässt sich 2010 nicht analysieren. Oft findet man einen passenden Datensatz, dem aber Variablen fehlen (z. B. sieben von zehn vorhanden). Dann prüft man, ob es ohne geht oder ob ein weiterer Datensatz nötig ist. Datenqualität und Verfügbarkeit können die Frage in eine Richtung drängen; zusätzliche Inhalte in den Daten können die Anforderungen verändern.

**(c) Matching und Identifikatoren**

**\[A\]** Das Matching ist ein verbreiteter Knackpunkt: fehlende eindeutige Identifikatoren, unterschiedliche Stichproben, Scope und Zielsetzungen. Gibt es ein Substitut, das die benötigten Daten enthält und sich leichter verknüpfen lässt, würde er dieses bevorzugen. Ist der Datensatz sonst nicht oder nur sehr schwer bzw. teuer zu ersetzen, nutzt man ihn trotzdem. Bei Börsendaten passen Identifikatoren verschiedener Anbieter oft nicht zusammen (Ticker, Bloomberg, LSEG, ISIN, LEI \[U: im Transkript „Lay“\]). Wege sind eine gemeinsame eindeutige ID oder eine Matching-Tabelle; letzter Ausweg ist Fuzzy Matching über Namen, das aufwendig ist und Parameter erfordert.

**(d) Aggregation und Mikrodaten**

**\[A\]** Das hängt ganz von der Forschungsfrage ab. Für Ländervergleiche oder die Kalibrierung eines Makromodells genügt oft ein fertiges Länderpanel; selbst aus Mikrodaten zu aggregieren ist dann unnötig und möglicherweise ungenau. Für eine saubere, kausale Identifikation eines Effekts braucht man dagegen möglichst feine Daten, um andere Einflüsse auszuschließen.

**(e) Unterschiedliche Granularitäten kombinieren**

**\[A\]** Datensätze können sich ergänzen: Die breite Analyse läuft auf Landkreisebene für ganz Deutschland, ein feinerer Datensatz für nur ein oder zwei Bundesländer stützt die Identifikation. Zeigen sich auf beiden Ebenen gleiche Muster, lässt sich vorsichtig verallgemeinern.

**(f) Kriterien für die Auswahl**

**\[A\]** Ideal wäre ein vollständiger, aggregiert und granular verfügbarer, sehr gut dokumentierter Datensatz mit allen Wunschvariablen und fester Ansprechperson. In der Realität zählen Zugang, gegebenenfalls Kosten (er musste bisher kaum selbst Daten beschaffen), ordentliche und zutreffende Dokumentation und gute Abdeckung: Was draufsteht, soll auch drin sein.

**(g) Mindestgröße**

**\[A\]** Eine absolute Untergrenze nennt er nicht. Bei Mikrodaten sind deutlich mehr als 1.000 Einheiten nötig; auch 1.000 Kreditnehmer über alle Banken oder 1.000 Preisbeobachtungen reichen nicht weit. **\[U\]** Die Notiz „4-5-stellige Höhen“ als Mindestanforderung stammt vermutlich vom Interviewer, nicht vom Gesprächspartner.

**(h) Proxy- und Ersatzvariablen**

**\[A\]** Wer auf der exakten Wunschvariable besteht, kommt nicht weit. Wenn sich begründen lässt, dass eine verfügbare Größe das Benötigte abbildet, nutzt er sie gern; eine solche Möglichkeit gibt es aber meist nicht. Beispiel: Die Eigenkapitalquote selbst aus Eigenkapital und Bilanzsumme berechnen, statt dafür einen anderen Datensatz zu suchen.

**\[Z\]** „da kann man kein Ego haben“

**(i) Was ein System liefern sollte**

**\[A\]** Eine ordentliche Dokumentation. Schon vor dem Datenantrag sollte klar sein, welche Daten es gibt und was sie enthalten: Zeitraum, Stichprobe, erfasste Unternehmen (alle oder ein Teil), vollständige Bilanz oder z. B. nur die Aktivseite. Sonst beantragt man mit hohem Zeit- und Ressourcenaufwand den falschen Datensatz.

**(j) Evaluation und zusätzliche Empfehlungen**

**\[G\]** Ground Truth sind die in einer Studie verwendeten Datensätze. Was gilt, wenn das System mehr vorschlägt (etwa acht statt sechs bzw. A, B, C, D statt A, B)? Der Begriff Ground Truth musste dem Gesprächspartner zunächst erklärt werden.

**\[A\]** Er würde sich über zusätzliche Vorschläge freuen, solange sie sinnvoll sind. Sie können eine interessante Zusatzvariable enthalten. Forschung will Neues herausfinden, nicht nur Bestehendes replizieren. Unpassende Vorschläge kann man nach kurzer Prüfung verwerfen. Hilfreich fände er auch Hinweise auf Studien, die mit den Datensätzen gearbeitet haben.

**\[Z\]** „the more the merrier“

#### 3.6.3 Zentrale Aussagen und Einschätzungen

- **\[A\]** Datensuche läuft fragegetrieben oder datengetrieben.
- **\[A\]** Granularität, Untersuchungsraum und Zeitraum sind früh entscheidend.
- **\[A\]** Matching verschiedener Datensätze ist ein verbreitetes Kernproblem.
- **\[A\]** Die nötige Aggregationsebene hängt von der Forschungsfrage ab.
- **\[A\]** Dokumentation und klare Angaben zum Inhalt vor dem Antrag sind zentral.
- **\[A\]** Begründbare Proxys und selbst berechnete Variablen sind willkommen.
- **\[A\]** Sinnvolle Zusatzvorschläge sind ein Mehrwert.

#### 3.6.4 Identifizierte Probleme und Herausforderungen

- Öffentliche Daten sind für manche Fragen zu stark aggregiert.
- Benötigte Variablen fehlen teilweise im passenden Datensatz.
- Identifikatoren sind uneinheitlich; Namensabgleich ist aufwendig.
- Dokumentation fehlt oder stimmt nicht.
- Inhalt eines Datensatzes ist vor dem Antrag unklar.
- Zugang, Kosten und Dauer der Beantragung begrenzen die Auswahl.

#### 3.6.5 Erkenntnisse und Implikationen für unser Projekt

Ableitungen **\[D\]**:

- **Datenanforderungen:** Untersuchungsraum, Zeitraum, Einheit und benötigte Granularität früh abfragen; Anforderungen später änderbar halten.
- **Eignung:** Dokumentationsqualität, Abdeckung (Stichprobe, Bilanzseiten) und Zugang bzw. Kosten als Kriterien prüfen. Ableitbare Variablen sollten als erfüllbar erkannt werden.
- **Kombinierbarkeit:** Abgestuft darstellen: gemeinsame ID, Matching-Tabelle, nur Namensabgleich (Fuzzy Matching).
- **Darstellung:** Pro Datensatz Zeitraum, Stichprobe, Inhalt und Link zur Dokumentation zeigen.
- **Evaluation:** Zusatzvorschläge nicht pauschal als Fehler werten, sondern auf Sinnhaftigkeit prüfen.

#### 3.6.6 Offene Fragen und weiterer Klärungsbedarf

- Welche Suchorte und Werkzeuge (Kataloge, Suchmaschinen, KI, Literatur) nutzt er? Das ist im vorliegenden Transkript nicht beantwortet.
- Ab welcher Anzahl werden Zusatzvorschläge störend?
- Was wurde nach Minute 30 besprochen? Falls möglich, die vollständige Aufnahme nachtranskribieren.

#### 3.6.7 Besonders relevante Aussagen für die weitere Arbeit

- **Anforderungsanalyse:** Rahmendaten vorab, Granularität abhängig von der Frage.
- **Workflow-Konzeption:** Informationen zum Inhalt vor dem Antrag; Alternativen mit besserer Verknüpfbarkeit anzeigen.
- **Evaluation:** Sinnvolle Zusatzvorschläge als Mehrwert.

---

### 3.7 GES-005 – Betreuungsgespräch zum Konzeptstand: Forschungsbeitrag, Bewertung und Zwischenpräsentation

**Metadaten**

- **Gesprächs-ID:** GES-005
- **Gesprächsdatum:** 10.12.2026
- **Gesprächspartner:** Prof. Gabriela Alves Werb, Ph.D. (im Transkript „Speaker 1“; Zuordnung aus Dateiname und Inhalt)
- **Funktion / fachlicher Hintergrund:** Betreuerin und Prüferin
- **Institution:** Frankfurt University of Applied Sciences
- **Gesprächskategorie:** B
- **Interviewformat:** Betreuungsmeeting mit Statusbericht und Fragen der Gruppe
- **Teilnehmende aus unserer Gruppe:** zwei Mitglieder („Speaker 2“ und „Speaker 3“, ohne Namen). Emmanuel und Niraj (im Transkript „Nerey“) fehlten arbeitsbedingt; Julian wurde später erwartet, seine Teilnahme ist nicht erkennbar \[U\].
- **Quelle:** Alves_Werb-Meeting-Feedback_zum_Stand-10-12-2026.pdf (TurboScribe; die Vorgespräche ohne Projektbezug sind nicht ausgewertet)

#### 3.7.1 Zielsetzung und Gesprächskontext

Die Betreuerin wollte vor der Zwischenpräsentation den konzeptionellen Stand und den Plan kennen, damit die Gruppe noch anpassen kann.

#### 3.7.2 Thematische Inhalte und Gesprächsverlauf

**(a) Stand der Gruppe**

**\[G\]** Gespräche mit Boddin (Bundesbank) und Kruse (im Transkript „Bodin“ und „Große“) mit Leitfaden zum Datensuchprozess sind geführt. Das Konzept entsteht gerade. Vorgehen nach DSR: Fragestellung, Konzeption, Entwicklung, Evaluation. Die Evaluation soll neben der Ground Truth auch Feedback von Fachleuten oder Forschenden nutzen; weitere vermittelte Kontakte sollen einbezogen werden (genannt „Basil“ \[U\]).

**(b) Forschungsbeitrag und Abgrenzung zu Datagraphy**

**\[G\]** Datagraphy beschreibt konzeptionell einen Workflow zur Datensuche, aber ohne Bewertungssystem. Vorschlag: Bestandteile übernehmen, ein nachvollziehbares Bewertungssystem für Forschung in Economics und Finance ergänzen und prototypisch anwenden.

**\[A\]** Wer die Eignung bewertet, muss die Merkmale bzw. Dimensionen dafür benennen. Die Eignung ist kein Schwarz-Weiß, sondern ein Kontinuum mit Kompromissen; den perfekten Datensatz gibt es in der Regel nicht. Der eigene Workflow könnte sich durch mehrere Datensätze, zusätzliche Schritte oder Entscheidungsknoten unterscheiden, oder der bestehende ist weitgehend übertragbar. Sie fasste die mögliche Positionierung so zusammen: Andere haben konzipiert, aber nicht erprobt, oder mit nur einem Datensatz bzw. anderen Dimensionen; die Gruppe definiert passende Dimensionen, führt den Workflow durch und zeigt, wie gut die Ergebnisse passen.

**(c) Stand der Ground Truth**

**\[G\]** Aus Forschungsarbeiten der Bundesbank und externen Arbeiten wurden die verwendeten Datensätze zusammengestellt. Offen ist die Bewertung abweichender Empfehlungen (A, B, C statt A, B). Die Gruppe berichtet, beide Interviewpartner hielten das Vorgehen für richtig; zusätzliche Treffer seien nicht per se schlecht, viele unpassende Vorschläge aber zu unterscheiden. Kombinierbarkeit sei fallabhängig: Metadaten können passen, während Rohdaten viele Missings oder Abdeckungslücken haben (z. B. mittelständische Unternehmen). Deshalb sollen einzelne Merkmale zurückgemeldet werden statt Ja/Nein.

**(d) Metriken für Mengen von Datensätzen**

**\[A\]** Die Gruppe muss vorab festlegen, wie sie abweichende Antwortmengen bewertet: exakte Übereinstimmung, zusätzliche passende oder unpassende Datensätze, teilweise oder ganz fehlende Referenzdatensätze. Das ist nicht trivial. Die Literatur zur Datensatzsuche behandelt meist nur einen Datensatz; Metriken zum Vergleich von Mengen sollten in Gebieten mit ähnlichen Problemen gesucht werden. Eine begründete Übertragung kann Teil des Beitrags sein.

**(e) Zwei Bewertungsebenen, Ampelsystem, keine Gewichtung**

**\[A\]** Zu trennen sind (1) die Übereinstimmung der vorgeschlagenen mit den verwendeten Datensätzen und (2) die Passung zu Anforderungen wie Zeitraum oder Stichprobe. Für Letzteres bietet sich eine Art Ampelsystem je Dimension an, bei dem die Person selbst priorisiert. Von Gewichtungen rät sie nach aktuellem Stand ab, weil ohne gute Begründung ein beliebiger Index entsteht. Ein Gruppenmitglied stimmte zu.

**(f) Mindesteingaben und Rückfragen**

**\[G\]** Was passiert, wenn die Forschungsfrage z. B. keinen Zeitraum nennt? Sollen Zeitraum und zeitliche Auflösung Pflicht sein und sonst nachgefragt werden?

**\[A\]** Die Gruppe sollte das Mindestset an Eingaben definieren. Ein Zeitraum ist selten Teil der Forschungsfrage, kann für die Suche aber nötig sein. Möglich sind Rückfragen, eine Vorabfrage (Zeitraum, Stichprobe, Einschränkungen, Unverzichtbares) oder optionale Eingaben. Das lässt sich in Experimenten und mit Expertenfeedback nachschärfen. Eine Festlegung wurde nicht getroffen.

**(g) Umfang**

**\[A\]** Im Zweifel weniger, dafür vertieft. Konzeptionell dürfen mehr Dimensionen beschrieben werden, als empirisch untersucht werden.

**(h) Zwischenpräsentation**

**\[A\]** Erwartet wird eine ausgearbeitete Fassung des Stands: Kontext, Forschungsfrage, Methode und seit dem Anfang Geändertes. Die Zuhörenden vom Anfang abholen (nicht mit dem Prototyp beginnen), aber den Zwischenergebnissen der letzten Wochen mehr Zeit geben, um dazu Feedback zu bekommen. Zum Abschied wurde „nächste Woche“ genannt.

#### 3.7.3 Zentrale Aussagen und Einschätzungen

- **\[A\]** Ein Bewertungsbeitrag braucht explizit definierte Dimensionen.
- **\[A\]** Mengenbasierte Metriken vorab festlegen und aus der Literatur ableiten.
- **\[A\]** Ampelsystem statt gewichtetem Gesamtscore.
- **\[A\]** Mindesteingaben definieren.
- **\[Z\]** „Im Zweifel weniger, dafür vertieft.“

#### 3.7.4 Identifizierte Probleme und Herausforderungen

- Forschungsbeitrag noch nicht abschließend geschärft.
- Bewertung abweichender Datensatzmengen offen.
- Gewichtungen sind schwer zu begründen.
- Forschungsfragen enthalten nicht alle für die Suche nötigen Angaben.
- Risiko eines zu großen Umfangs.

#### 3.7.5 Erkenntnisse und Implikationen für unser Projekt

Ableitungen **\[D\]**:

- **Positionierung:** Aufbauend auf Datagraphy; Beitrag in Bewertungsdimensionen, Anwendung und Evaluation für mehrere Datensätze.
- **Evaluation:** Szenarien auflisten und je Szenario das erwartete Urteil festlegen, bevor der Prototyp getestet wird. Literatur zu mengenbasierten Maßen sichten (Kandidaten z. B. Precision, Recall, F1, Jaccard; im Gespräch nicht genannt).
- **Darstellung:** Status je Dimension (Ampel) mit Begründung, kein Gesamtscore.
- **Eingabe:** Pflicht- und Optionalfelder festlegen.

#### 3.7.6 Offene Fragen und weiterer Klärungsbedarf

- Welche Dimensionen werden empirisch untersucht?
- Welche Mengenmetriken werden verwendet?
- Welche Eingaben sind Pflicht, welche optional?
- Wie sind die Ampelstufen je Dimension definiert?
- Wer ist mit „Basil“ gemeint \[U\], und wann gibt es dort Feedback?

#### 3.7.7 Besonders relevante Aussagen für die weitere Arbeit

- **Literaturrecherche:** Datagraphy; Evaluation mengenwertiger Ergebnisse.
- **Konzeption:** Dimensionen, Ampelsystem, Mindesteingaben.
- **Zwischenpräsentation:** Kontext, Frage, Methode, dann Schwerpunkt auf Zwischenergebnissen.

---

## 4. Aggregierte Erkenntnisse über alle Gespräche

Dieses Kapitel führt die Erkenntnisse thematisch zusammen, ersetzt aber nicht die Einzelgespräche in Kapitel 3. Jede Aussage trägt die IDs der Gespräche, auf denen sie beruht. Unterschiedliche Positionen werden nicht zu einer Einheitsmeinung verschmolzen, sondern nebeneinander dargestellt (siehe 4.11).

**Belastbarkeit des Stands (Version 1.1):**

- Es liegen erst **zwei** Interviews der Kategorie A vor: INT-001 (Datenanbieter und Forscher, große Bundesbank-Mikrodaten) und INT-002 (Doktorand an einer Universität, Bankdaten; Transkript unvollständig). Beide haben Bundesbank-Nähe und einen Finanzbezug. Andere Domänen und Forschende ohne Zentralbankbezug sind noch nicht abgedeckt.
- Die Kategorie-B-Gespräche stammen von der Betreuerin (GES-001, GES-003, GES-004, GES-005) und einem Informatiker der Bundesbank (GES-002). Sie sind überwiegend projekt-, katalog- und evaluationsbezogen, nicht erfahrungsbezogen im Sinne einer Datensuche.
- Gespräche der Kategorie C (Validierung) haben noch nicht stattgefunden. Alle Hinweise zur Evaluation sind Planungshinweise, keine Validierungsergebnisse.
- Verknüpfungen in diesem Kapitel sind Zusammenführungen aus den Einzelgesprächen. Wo die Dokumentation interpretiert, ist das mit **\[D\]** gekennzeichnet.

### 4.1 Vorgehensweisen bei der wissenschaftlichen Datensuche

- **Zwei Einstiegsrichtungen:** datengetrieben (Daten und Verknüpfungsmöglichkeiten inspirieren eine Frage) und fragegetrieben (Frage bestimmt den Datenbedarf). INT-001 hält die fragegetriebene Richtung für projektrelevanter, nutzt selbst aber häufig die datengetriebene. Das Exposé und GES-001 gehen von der fragegetriebenen Richtung aus.
- **Disziplinabhängigkeit:** In der Informatik gibt es oft einen etablierten Benchmark-Datensatz pro Problem, in den Wirtschaftswissenschaften ist die Zusammenstellung der Daten häufig Teil der Forschungsleistung (GES-001). Diese Unterscheidung dient als Begründung der Forschungslücke und erklärt, warum viele Dataset-Recommendation-Ansätze nicht direkt übertragbar sind (GES-001).
- **Datensuche ist selten einmalig:** Nutzende beginnen oft mit einem bis zwei Datensätzen und ergänzen im Projektverlauf oder nach Referee-Kommentaren weitere (INT-001).
- **Anbieter- und entitätsorientierte Suche:** Zuerst Einheit bestimmen (Firma, Bank, Haushalt), dann den datenhaltenden Anbieter wählen (Bundesbank für Banken, IAB für Arbeitsmarkt und Löhne, Destatis für anderes), dort Webseite, Kontakt und Data Reports nutzen (INT-001). Die Betreuerin ergänzt die Vermutung, dass interne Forschende (Bundesbank/ESCB) zuerst intern suchen, externe Forschende dagegen praktisch unbegrenzte Auswahl haben (GES-001); beides ist noch nicht durch Interviews bestätigt.
- **KI-Nutzung in der Praxis:** KI-Chat für den Einstieg („welche Daten gibt es in Deutschland?“) und KI-gestützte Prüfung von Data Reports auf Variablen funktionieren nach Erfahrung eines Interviewten gut (INT-001). Die Bundesbank selbst parst Data Reports per LLM in Markdown-Kataloge (GES-002).
- **Umgehungswege bei fehlender Verknüpfung:** Verknüpfung über Hilfsmerkmale (Beispiel Landkreis plus kreisscharf operierende Sparkassen) (INT-001).
- **Nicht-öffentliche Daten und Eigenerhebung:** Wenn es keine passenden Daten gibt, erheben Forschende selbst oder greifen auf Forschungsdatenzentren zu, oft mit Zugangshürden und Mitbringen eigener Daten (GES-001). Dieser Teil des Problems liegt vermutlich außerhalb des Workflows **\[D\]**.
- **Bestätigung beider Einstiegsrichtungen:** Auch INT-002 kennt den daten- und den fragegetriebenen Weg.

### 4.2 Übersetzung von Forschungsfragen in Datenanforderungen

- **Mindestset an Informationen:** Aus einer kurzen textuellen Forschungsfrage soll ein Mindestset an Informationen bestimmt werden, das für Datenvorschläge nötig ist (GES-001). GES-003 verlangt zusätzlich eine Konzeption der „idealen Anfrage“, d. h. welche Aspekte eine Forschungsfrage-Beschreibung enthalten soll.
- **Entität zuerst:** Praktisch beginnt die Übersetzung mit der Frage, von wem Informationen gebraucht werden (Banken, Haushalte, Firmen, Beschäftigte), auf welcher Ebene die Daten vorliegen und wie verknüpft werden muss (INT-001, GES-001).
- **Population und Stichprobe:** Neben Variablen ist die abgedeckte Population entscheidend (Beispiel: Datensatz mit neun von zehn Variablen, aber nur Kleinbanken, während die Untersuchung auf Großbanken zielt) (GES-004).
- **Zeit und Frequenz:** Zeitraum, Zeitpunkte bei Ereignisstudien und Frequenz (Jahr/Quartal/Monat/Tag) sind Teil der Anforderung (GES-001, INT-001).
- **Ersetzbarkeit:** Die Anforderung sollte unterscheiden, welche Variablen zwingend und welche ersetzbar (Kontrollvariablen, Proxy) sind (INT-001).
- **Mindestzahl an Beobachtungen:** Faustregel nur im Kontext des Publikationsziels; im dreistelligen Bereich schwierig (INT-001).
- **Nicht erhoben:** Wie Forschende diese Übersetzung tatsächlich gedanklich vollziehen, wurde bislang kaum direkt erfragt. INT-002 liefert erste Hinweise (Rahmendaten und Granularität zuerst); die genaue Schrittfolge bleibt für INT-003 ff. offen (siehe 4.13).
- **Rahmendaten vorab:** Untersuchungsraum und Zeitraum sollten feststehen; Anforderungen können sich beim Sichten der Daten ändern (INT-002).
- **Mindesteingaben:** Zu definieren; Rückfrage, Vorabfrage oder optionale Felder sind mögliche Varianten (GES-005).

### 4.3 Identifikation geeigneter Datenquellen

- **Bestehende Werkzeuge:** Keyword-/Metadatensuche (z. B. Google Dataset Search) liefert Listen passender Datensätze, löst aber nicht das Problem; der Dataset Knowledge Graph unterstützt eher die Frage, wer mit ähnlichen Daten publiziert, und unterstellt häufig Einzeldatensatz-Papers (GES-001). Das Exposé-Feedback hält einen Vergleich mit Keyword-Suche wegen fehlender Datenintegration für verzichtbar (GES-003).
- **Strukturierte Kataloge als Suchbasis:** Die Bundesbank hat einen JSON-Katalog mit Datensätzen, Identifikatoren, Zeiträumen und Berechtigungen (GES-002) und baut per LLM Markdown-Katalogs aus Data Reports (GES-002). Data Reports sind die zentrale öffentliche Informationsquelle (GES-002, INT-001).
- **Datenuniversum:** Beispiele der Anbieter: Bundesbank, Destatis, IAB (INT-001); Exposé: Eurostat, Destatis, Bundesbank. Das Feedback fordert eine klare Eingrenzung (GES-003); die Gruppe beschreibt die Bundesbank als Beispiel, nicht als Begrenzung (GES-002).
- **Referenzfälle über Literatur:** Papers, die Bundesbank-Datensätze nutzen, lassen sich über die FDSZ-Datensatzliste und Zitationssuche (Google Scholar) finden (GES-001) und über Discussion Papers sowie externe Papers (GES-004).
- **Inhalt vor Antrag klären:** Zeitraum, Stichprobe und Umfang der Daten müssen vor der Beantragung erkennbar sein (INT-002).

### 4.4 Bewertung der inhaltlichen Dateneignung

- **Hauptvariable als K.-o.-Kriterium:** Fehlt die Hauptvariable oder ist sie nicht gefüllt, ist der Datensatz praktisch unbrauchbar (INT-001). Allgemeiner fordert die Betreuerin eine Trennung in K.-o.- und „nice to have“-Kriterien (GES-004).
- **Kompromisse bei Nebenvariablen:** Kontrollvariablen können ersetzt werden (Umsatz statt Gewinn), Proxys eher bei Kontrollvariablen als bei der untersuchten Variable, Imputation wird vermieden (INT-001).
- **Populationspassung:** Stichprobenzusammensetzung (z. B. Bankgröße) kann ein Ausschlussgrund sein (GES-004).
- **Stichprobengröße und Vertraulichkeit:** Größenordnungen von etwa 1.500 bis über 240 Millionen Beobachtungen kommen vor; wenige hundert sind kritisch; Ausgabekontrolle verlangt mindestens fünf Beobachtungen pro Datenpunkt (INT-001).
- **Befüllung der Variablen:** Der Füllgrad ist zentral, aber selten dokumentiert (GES-002, INT-001). Die Gruppe plant einen Füllgrad-Schwellenwert im Raster (GES-002).
- **Zugang:** Verfügbarkeit hängt von Berechtigungsstufen, Antragsberechtigung (z. B. Bachelor/Master) und Betreuerbestätigung ab (GES-002). GES-002 rät, Zugriffsregeln für die Seminararbeit zunächst auszuklammern (Idealfall voller Zugriff).
- **Unterstützung durch Metadaten:** Metadaten liefern einen ersten Eindruck, ersetzen die Datenprüfung nicht (INT-001).
- **Dokumentation, Zugang, Kosten:** Zutreffende Dokumentation und erreichbarer Zugang sind Auswahlkriterien (INT-002).
- **Aggregationsebene:** Abhängig von der Frage; kausale Identifikation verlangt feine Daten (INT-002).
- **Proxys:** Begründbare Ersatz- und selbst berechnete Variablen sind willkommen (INT-002).
- **Kein Schwarz-Weiß:** Eignung ist ein Kontinuum je Dimension (GES-005).

### 4.5 Bewertung der Kombinierbarkeit von Datenquellen

- **Einheit und Ebene:** Gleiche Beobachtungsebene oder Mapping zwischen Ebenen (INT-001, GES-001, GES-002).
- **Identifikatoren:** Gleiche ID erlaubt nahezu verlustfreien Join; unterschiedliche IDs erfordern Mapping-Tabellen bzw. Record Linkage (INT-001, GES-002). Das Problem liegt in der Praxis weniger im Fehlen von IDs als in ihrer Verschiedenheit (INT-001).
- **Direkt vs. indirekt, Join-Kette:** Direkter Join über gleiche ID ist besser als indirekter über Mapping; längere Ketten erhöhen Verlust und Unsicherheit (GES-002).
- **Faktische Überlappung:** Gleiche ID heißt nicht Überlappung; fehlende ID-Anteile (z. B. 80 % missing) und Zeitüberlappung begrenzen das Matching (GES-002). Den finalen Overlap sieht man erst in den Daten (INT-001).
- **Matching-Qualität:** Bei vorhandenen Treffern über Plausibilitätsabgleich gemeinsamer Merkmale (Wirtschaftszweig, Beschäftigung) prüfbar; Nicht-Treffer sind schwer interpretierbar (INT-001). Mehrfachzuordnungen sind sichtbar und können ausgeschlossen werden (INT-001).
- **Zeit:** Zeitlicher Overlap ist harte Voraussetzung (Beispiele: Kreditregister ab 2018 vs. Datensatz bis 2015; Datensatz 2003–2005 vs. 1999–2024) (INT-001, GES-002).
- **Frequenzunterschiede:** Meist lösbar durch Aggregation oder Disaggregation (zwölfmal), solange im selben Jahr; bei Ereignisstudien Granularität erhalten (INT-001).
- **Heuristische Trefferabschätzung:** Größenvergleich der Einheiten und Schwellen (z. B. 80.000 Firmen und Kredite ab 25.000 Euro) gibt ein Gefühl für erwartbare Treffer (INT-001).
- **Kompatibilitätsmatrix/Graph:** Die Gruppe nutzt Tags des Bundesbank-JSON für eine Kompatibilitätsmatrix; der Katalog bildet einen Datensatzgraphen (GES-002). **\[D\]** Das Verfahren ist ein plausibler Kern der Kombinierbarkeitsbewertung.
- **Hinweis zu Proxy/Imputation:** Betrifft eher Eignung als Kombinierbarkeit (INT-001).
- **Fallback Namensabgleich:** Ohne gemeinsame ID oder Matching-Tabelle bleibt aufwendiges Fuzzy Matching (INT-002).
- **Substitute:** Bei gleichwertigem Inhalt wird der besser verknüpfbare Datensatz bevorzugt (INT-002).
- **Ergänzende Granularitäten:** Breiter, gröberer und regional begrenzter, feinerer Datensatz können sich gegenseitig stützen (INT-002).

### 4.6 Relevante Metadaten und Datenmerkmale

| Merkmal                                                         | Bedeutung für Eignung/Kombinierbarkeit       | Genannt in                | Verfügbarkeit laut Gespräch               |
| --------------------------------------------------------------- | -------------------------------------------- | ------------------------- | ----------------------------------------- |
| Beobachtungseinheit/Ebene (Bank, Firma, Haushalt, Beschäftigte) | Voraussetzung für Verknüpfung                | INT-001, GES-001, GES-002 | im Katalog bzw. Data Reports              |
| Identifikatoren (z. B. RIAD, Bank-ID, Sys-Nummer)               | Direkter Join oder Mapping                   | GES-002, INT-001          | JSON-Katalog, Mapping-Tabellen            |
| Verfügbare Mapping-Tabellen / Record-Linkage-Ergebnisse         | Indirekte Verknüpfung                        | INT-001, GES-002          | Bundesbank (Record-Linkage-Team)          |
| Hinweise auf Mehrfachzuordnungen                                | Qualität des Mappings                        | INT-001                   | in Mapping-Tabellen                       |
| Anteil fehlender Identifikatoren                                | Faktische Verknüpfbarkeit                    | GES-002                   | meist nicht berechnet/veröffentlicht      |
| Variablenliste und -beschreibung, Datentypen                    | Eignung                                      | GES-002, INT-001          | Data Reports (PDF), LLM-Katalog in Arbeit |
| Füllgrad/Missings je Variable                                   | Eignung, Kombinierbarkeit                    | INT-001, GES-002          | nur teilweise vorhanden                   |
| Zeitliche Abdeckung (Start/Ende)                                | Overlap                                      | INT-001, GES-002, GES-001 | im Katalog                                |
| Frequenz/Zeitliche Granularität                                 | Aggregationsbedarf                           | INT-001, GES-001, GES-002 | im Katalog                                |
| Anzahl Einheiten/Beobachtungen pro Jahr                         | Trefferabschätzung, Stichprobengröße         | INT-001                   | in Reports/Erfahrung                      |
| Population/Selektion (z. B. Bankgröße, Kreditschwelle)          | Passung zur Fragestellung                    | GES-004, INT-001          | in Reports/Erfahrung                      |
| Räumliche Abdeckung/Granularität                                | Verknüpfung über Hilfsmerkmale (z. B. Kreis) | INT-001, GES-002 (Gruppe) | teils                                     |
| Zugriffs-/Berechtigungsstufe, Antragsberechtigung               | Verfügbarkeit                                | GES-002                   | JSON-Katalog                              |
| Vertraulichkeitsregeln (z. B. Mindestzahl 5)                    | Ergebnisausgabe                              | INT-001                   | Bundesbank-Regeln                         |
| Erfahrungswerte zur Abdeckung (Prozent)                         | Vorab-Einschätzung                           | INT-001                   | per Nachfrage                             |
| Publikationsstatus/Verwendung in Papers                         | Plausibilität, Qualitätsindikator            | INT-001, GES-001, GES-004 | Literatur                                 |
| Dokumentation (Vorhandensein und Richtigkeit) | Eignung, Prüfaufwand | INT-002 | je Datensatz verschieden |
| Kosten und Dauer der Beschaffung | Verfügbarkeit | INT-002 | nicht angegeben |
| Namensfelder | Fuzzy Matching als Ausweg | INT-002 | oft in den Datensätzen |

### 4.7 Typische Probleme und Herausforderungen

- **Informationslücke vor der Datenansicht:** Trefferzahl, Overlap und Füllgrad sind vorab nicht verfügbar (INT-001, GES-002). Das ist das am deutlichsten wiederkehrende Problem.
- **Schlechte Auffindbarkeit und PDF-Beschreibungen:** Datenlage nicht gut durchsuchbar, Reports als PDF (GES-002, INT-001).
- **Heterogene Identifikatoren und Zuständigkeiten:** Verschiedene IDs, Mapping erforderlich, verschiedene Betreuende je Datensatz (GES-002, INT-001).
- **Zeitliche Inkompatibilität:** Fehlender Jahres-Overlap (INT-001, GES-002).
- **Zugang und Vertraulichkeit:** Zugriffsstufen, Antragsvoraussetzungen, Weitergabegrenzen für Anträge und Forschungsfragen (GES-002, GES-004, INT-001).
- **Aufwand der Datenprüfung:** Die Prüfung an den Daten ist der zeitintensivste Schritt (INT-001).
- **Unvollständige Referenzdaten für die Evaluation:** Interne Antragsdaten schwer zugänglich und veraltet; Forschungsfragen nicht tabellarisch (GES-001, GES-004).
- **Projektseitige Unschärfe:** Fokus, Datenuniversum, Bewertungsschema und Abgrenzung der Lösung wurden als unklar bzw. nachzuschärfen eingeschätzt (GES-002, GES-003).
- **Organisation:** Große Gruppe, Koordinationsaufwand, Kontaktwege (GES-001, GES-004).
- **Unklarer Inhalt vor dem Antrag und mangelhafte Dokumentation** (INT-002).
- **Abweichende Datensatzmengen bewerten:** Methodisch offene Aufgabe der Evaluation (GES-005).

### 4.8 Anforderungen an einen unterstützenden Workflow

**\[D\]** Gesammelt aus den Gesprächen (jeweils mit Quelle):

- Entitäts- und Ebenenextraktion aus der Forschungsfrage als erster Schritt (INT-001, GES-002).
- Definierte „ideale Anfrage“ und Mindestinformationsset als Eingabekonzept (GES-001, GES-003).
- Screening-Stufe „kommt der Datensatz überhaupt infrage?“ vor der Kombinierbarkeitsprüfung (GES-004), mit K.-o.- und Nice-to-have-Kriterien (GES-004).
- Kombinierbarkeitsprüfung über Einheit, Identifikatoren/Mapping, Join-Kette, zeitlichen Overlap, Frequenz (GES-002, INT-001).
- Zweistufiges Vorgehen: metadatenbasierte Vorauslese, danach datenbasierte Prüfung als gekennzeichneter Folgeschritt (INT-001).
- Raster mit Schwellenwerten statt individueller Tiefenbewertung jedes Datensatzes, aus Rechenaufwandsgründen (GES-002); Bewertungslogik (binär vs. bepunktet) offen (GES-003).
- Kenntlichmachung von Unsicherheiten, wenn Metadaten keine Aussage erlauben (Exposé; INT-001).
- Iterierbarkeit: spätere Ergänzung weiterer Datensätze und Variablen muss möglich sein (INT-001).
- Übertragbarkeit: Bundesbank als Beispiel, nicht als Beschränkung (GES-002); Datenuniversum klar benennen (GES-003).
- Definierte Bewertungsdimensionen als Kern des Beitrags; Umfang begrenzen (GES-005).
- Inhaltliche Angaben und Dokumentation je Datensatz bereitstellen (INT-002).

### 4.9 Erwartungen an die Ergebnisdarstellung

- Datensätze mit Einschränkungen nicht ausblenden, sondern mit Informationen zur Abdeckung vorschlagen (INT-001).
- Zwei Kernzahlen: Zahl der gemeinsamen Beobachtungen/Treffer nach Verknüpfung und Füllgrad der benötigten Variablen, auch in Kombination (INT-001).
- Abgestufte Aussage zur Kombinierbarkeit („bis zu dem und dem Grad“) mit Begründung; Entscheidung beim Nutzer (GES-002).
- Anzahl der Empfehlungen überschaubar halten und inhaltlich begründen („nicht mit Kanonen auf Spatzen schießen“) (INT-001).
- Kennzeichnung von K.-o.- und optionalen Kriterien **\[D\]** (GES-004).
- Wunschbild bei der Bundesbank: interaktives Dashboard zur Auswahl von Datensätzen und Variablen mit Abdeckungsanzeige (INT-001).
- Ampelsystem je Dimension ohne unbegründete Gewichtung oder Gesamtscore (GES-005).
- Zeitraum, Stichprobe, erfasste Einheiten und Umfang sichtbar machen (INT-002).
- Hinweise auf Studien, die die Datensätze genutzt haben (INT-002).

### 4.10 Anforderungen an fachliche Validierung und Evaluation

- **Ground Truth über publizierte Papers:** Papers, die Bundesbank-Daten nutzen, mit Forschungsfrage und verwendeten Datensätzen als Test Cases (GES-001, GES-003, GES-004, INT-001, GES-002 für Anträge). Die Betreuerin hält Publikationen für „das beste Ground Truth“ (GES-004).
- **Interne Antragsdaten:** Von der Betreuerin skeptisch (Zugang, veraltet) (GES-004); GES-002 schlägt vor, Forschungsfragen mit beantragten Datensätzen zu nutzen, hat aber Klärungsbedarf zur Weitergabe angemeldet.
- **Hauptmaß:** Wie gut werden die tatsächlich verwendeten Datensätze vorhergesagt (Schnittmenge) (INT-001, GES-002).
- **Zusatzvorschläge:** Anzahl überschaubar und inhaltlich plausibel; Plausibilität auch über das Vorkommen der Kombination in anderen Projekten (INT-001). Experten können bewerten, ob zusätzliche Vorschläge mögliche Quellen gewesen wären (GES-003).
- **Counterfactual-Problem:** Man weiß nicht, ob zusätzliche Datensätze besser gewesen wären (INT-001).
- **Idealfallbetrachtung:** Zunächst unter der Annahme voller Zugriffsrechte evaluieren (GES-002).
- **Experteneinbindung:** In Konzeption (Prozess, Gedankengang, Schwierigkeiten) und Entwicklung (mentales Modell, Edge Cases) (GES-003); realistische Tests mit Forschenden am Ende (GES-001); DSR-Feedback-Loop mit tatsächlichen Nutzern (GES-004).
- **Benchmark gegen Keyword-Suche:** Von der Gruppe erwogen (Exposé, GES-002), von der Betreuerin als verzichtbar eingeschätzt (GES-003).
- **DSR-Rigor:** Evaluationsmethoden aus der Literatur einbeziehen (GES-003).
- **Mengenmetriken:** Szenarien vorab durchdenken und Metriken aus verwandten Forschungsgebieten ableiten (GES-005).
- **Getrennte Bewertung:** Übereinstimmung mit der Ground Truth und Passung zu den Anforderungen separat betrachten (GES-005).
- **Zusatzvorschläge als Mehrwert,** sofern sinnvoll (INT-002).

### 4.11 Übereinstimmungen, Unterschiede und Widersprüche

| Thema                           | Positionen                                                                                                                                                      | Gespräche                                   | Einordnung                                                                              |
| ------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------- | --------------------------------------------------------------------------------------- |
| Publikationen als Referenz      | Übereinstimmend: Papers mit Bundesbank-Daten als Ground Truth                                                                                                   | GES-001, GES-003, GES-004, INT-001, GES-002 | Konsens, Details offen (Quellenauswahl, Weitergabe)                                     |
| Interne Antragsdaten            | GES-004: kaum zugänglich, veraltet, nicht empfohlen. GES-002: Forschungsfragen mit beantragten Datensätzen als Ground Truth denkbar, aber Weitergabe ungeklärt  | GES-002, GES-004                            | Widerspruch in der Bewertung des Nutzens; Klärung ausstehend                            |
| Eingrenzung des Datenuniversums | GES-002: Bundesbank als Beispiel, nicht Limitierung. GES-003: klare Eingrenzung gefordert. Exposé: Eurostat, Destatis, Bundesbank. INT-001 nennt zusätzlich IAB | GES-002, GES-003, INT-001                   | offen, Entscheidung der Gruppe                                                          |
| Vergleich mit Keyword-Suche     | Gruppe plant Benchmark (Exposé, GES-002). GES-003: verzichtbar, da Datenintegration fehlt                                                                       | GES-002, GES-003                            | Differenz zwischen Gruppenplan und Betreuerhinweis                                      |
| Zugriffsrechte                  | GES-002: für Seminararbeit ungeeignet, Idealfall betrachten. GES-001: Zugangsbarrieren Teil des Problems                                                        | GES-001, GES-002                            | Abgrenzungsentscheidung erforderlich                                                    |
| Rolle von IDs                   | INT-001: IDs fehlen selten, Problem sind verschiedene IDs. GES-002: IDs und Mapping zentral, Überlappung trotz gleicher ID unsicher                             | INT-001, GES-002                            | im Kern vereinbar (Mapping-Fokus), unterschiedliche Betonung                            |
| Granularität                    | INT-001: meist sekundär, lösbar. GES-001: Frequenzunterschiede als Verknüpfungshindernis                                                                        | GES-001, INT-001                            | Differenz im Gewicht; INT-001-Perspektive ist die eines Anbieters mit langen Zeitreihen |
| Unvollständige Datensätze       | INT-001: vorschlagen und Abdeckung zeigen. GES-004: K.-o.-Kriterien unterscheiden                                                                               | INT-001, GES-004                            | vereinbar, wenn K.-o. = Hauptvariable fehlt **\[D\]**                                   |
| Domänenwissen                   | GES-002: Informatiker, kein Domänenwissen, verweist weiter. INT-001: liefert Domänensicht, räumt eingeschränkte Repräsentativität ein                           | GES-002, INT-001                            | Perspektiven nicht vermischen                                                           |
| Evaluationsidee                 | Betreuerin: Test Cases plus Experten für Zusatzvorschläge (GES-003). INT-001: Zusatzvorschläge auf Anzahl und Plausibilität prüfen                              | GES-003, INT-001                            | weitgehend übereinstimmend                                                              |
| Anzahl zusätzlicher Vorschläge | INT-001: viele Vorschläge machen die Empfehlung fraglich. INT-002: je mehr sinnvolle, desto besser | INT-001, INT-002, GES-005 | Unterschied in der Betonung; Anzahl und Relevanz getrennt messen **\[D\]** |
| Proxys | INT-001: eher für Kontrollvariablen. INT-002: begründbare Proxys sehr willkommen, ohne diese Einschränkung | INT-001, INT-002 | INT-002 offener; sein Beispiel ist eine berechenbare Variable |
| Bewertungsschema | GES-003: Aggregation oder Ja/Nein offen. GES-005: Ampelsystem, von Gewichtung wird abgeraten | GES-003, GES-005 | Richtung vorgegeben; passt zu abgestufter Aussage (GES-002) |
| Matching | INT-001: bei der Bundesbank übernimmt Record Linkage. INT-002: verbreiteter Knackpunkt, notfalls selbst Fuzzy Matching | INT-001, INT-002 | verschiedene Kontexte (Anbieter und Nutzer, auch externe Daten) |

**Gesprächspartner-Perspektiven (nicht zu einer Expertenmeinung zusammenfassen):** Betreuerin (Forschungs- und Methodensicht, DSR); Bundesbank-Informatiker (Katalog, Identifikatoren, Zugriffsprozesse, wenig Domänenwissen); Bundesbank-Datenexperte und Forscher (Mikrodaten, Record Linkage, große Samples, datengetrieben); Doktorand als Datennutzer (Bankdaten, Matching, Dokumentation).

### 4.12 Einzelfall-Erkenntnisse (bisher nur in einem Gespräch aufgetreten)

- Kreisscharfe Sparkassen als Brücke zwischen Bank- und Haushaltsdaten (INT-001).
- Ukrainekrieg-Beispiel: Aggregation auf Jahresebene verdeckt Schockeffekte (INT-001).
- Mindestgröße von fünf Beobachtungen pro ausgegebenem Datenpunkt (INT-001).
- Referees als Auslöser nachträglicher Datenerweiterung (INT-001).
- Bachelorarbeiten sind für Datenzugang beim Bundesbank-Datenzentrum nicht zulässig, Masterarbeiten mit Betreuerbestätigung (GES-002).
- Antragsdaten veralten, weil Projekte sich ändern, ohne dass Anträge angepasst werden (GES-004).
- Dashboard als Wunschbild für Vorab-Verknüpfungssicht (INT-001).
- Plausibilitätsprüfung über gemeinsame Verwendung der Kombination in anderen Projekten (INT-001).
- Die Bundesbank überarbeitet das Antragsformular und baut LLM-gestützt einen maschinenlesbaren Katalog (GES-002).
- Ergänzung eines breiten Datensatzes durch einen regional feineren zur Identifikation (INT-002).
- Fuzzy Matching über Namen als letzter Ausweg (INT-002).
- Mengenmetriken aus fachfremder Literatur übertragen (GES-005).

### 4.13 Offene Fragen und Prioritäten für künftige Gespräche

**Kategorie A (Interviews zum Datensuchprozess)**, empfohlene Vertiefung in INT-003 bis INT-006:

- Wie übersetzen Forschende Forschungsfragen in Datenanforderungen (Reihenfolge, Hilfsmittel, Dokumentation)? Das wurde in INT-001 nur indirekt behandelt.
- Wie suchen **externe** Forschende ohne Bundesbank-Vorwissen (Suchwerkzeuge, Literatur, Kollegen, KI)? Unterscheiden sich interne und externe Prozesse (Hypothese GES-001)?
- Welche Kriterien sind K.-o., welche nice-to-have (Frage der Betreuerin und der Gruppe, GES-004)?
- Welche Metadaten fehlen am häufigsten, und welche Erfahrungswerte zu Abdeckung existieren?
- Wie wird Kombinierbarkeit in Fächern ohne Record-Linkage-Team geprüft?
- Wie gehen Forschende mit Granularitäts- und Zeitkonflikten bei Ereignisstudien um?
- Wie nutzen sie KI-Werkzeuge bei der Datensuche, und wie verlässlich sind sie?
- Ab welcher Anzahl werden Zusatzvorschläge störend (INT-001, INT-002)?

**Kategorie B (fachlicher Austausch):**

- Klärung der Weitergabe von Forschungsfragen und beantragten Datensätzen (GES-002, GES-004).
- Kontakt zu einem Ökonomen der Bundesbank für Bewertungskriterien (in GES-002 angeboten, noch ohne ID).
- Abgleich der Identifikator- und Datensatzbezeichnungen mit dem JSON und den Mapping-Tabellen.
- Mengenmetriken, Ampelstufen, Pflichteingaben und empirisch untersuchte Dimensionen festlegen (GES-005).

**Kategorie C (spätere Validierung)**, Fragen, die schon jetzt feststehen (GES-003):

- Spiegelt der Workflow das mentale Modell der Forschenden wider?
- Sind abgeleitete Datenanforderungen und Bewertungskriterien fachlich sinnvoll und vollständig?
- Wie verhalten sich Edge Cases (fehlender Overlap, Mehrfachzuordnungen, Proxy-Bedarf, Ereignisstudien)?
- Wäre ein vorgeschlagener Datensatz auch eine mögliche Quelle gewesen, und warum bzw. warum nicht?
- Wie beurteilen Experten die Kombinierbarkeitseinschätzung des Prototyps anhand konkreter Forschungsfragen?

---

## Anhang

### Anhang A: Glossar der in den Gesprächen verwendeten Begriffe

| Begriff             | Bedeutung im Projektkontext                                                                                                                                                                        | Quelle                    |
| ------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------- |
| FDSZ                | Forschungsdaten- und Servicezentrum der Bundesbank; betreut den Datenzugang für Forschende, „Gatekeeper“ der Datensätze (im Transkript „Forschungsdaten Service Zentrum“, teils „RDSC“ bzw. „FDZ“) | GES-001, GES-002          |
| ESCB                | Europäisches System der Zentralbanken; interne Forschende dort haben andere Zugriffsrechte als externe                                                                                             | GES-001                   |
| Data Report         | Auf der Bundesbank-Webseite veröffentlichte PDF-Beschreibung eines Datensatzes (Inhalt, Variablen)                                                                                                 | GES-002, INT-001          |
| Ground Truth        | Referenzmenge für die Evaluation, hier: in publizierten Papers tatsächlich verwendete Datensätze zu einer Forschungsfrage                                                                          | GES-001, GES-004, INT-001 |
| Mapping-Tabelle     | Tabelle, die IDs eines Datensatzes den IDs eines anderen zuordnet, wenn keine gemeinsame ID existiert                                                                                              | GES-002, INT-001          |
| Record Linkage      | Verfahren bzw. Team, das anhand von Stammdaten (Namen, Adressen) bestimmt, welche IDs verschiedener Datensätze dieselbe Einheit bezeichnen                                                         | INT-001                   |
| Identifikator (ID)  | Eindeutige Kennung einer statistischen Einheit (Firma, Bank) auf Datensatzebene                                                                                                                    | INT-001, GES-002          |
| RIAD                | EU-weit verwendeter Standard-Identifikator für Institute und Affiliates (Bezeichnung im Transkript abweichend, zu verifizieren)                                                                    | GES-002                   |
| Join-Kette          | Mehrstufige Verknüpfung über mehrere Datensätze bzw. Mapping-Tabellen; erhöht Informationsverlust                                                                                                  | GES-002                   |
| Füllgrad / Missings | Anteil gefüllter bzw. fehlender Werte einer Variable                                                                                                                                               | GES-002, INT-001          |
| Overlap             | Gemeinsame Einheiten und Zeitpunkte zweier Datensätze nach Verknüpfung                                                                                                                             | INT-001, GES-002          |
| Proxy               | Ersatzvariable; laut INT-001 eher für Kontroll- als für Hauptvariablen geeignet                                                                                                                    | INT-001                   |
| kreisscharf         | Auf Landkreis-/Stadtebene regional abgegrenzt tätig (z. B. Sparkassen), nutzbar als Verknüpfungsbrücke                                                                                             | INT-001                   |
| IAB                 | Institut für Arbeitsmarkt- und Berufsforschung, Datenanbieter für Arbeitsmarkt und Löhne                                                                                                           | INT-001                   |
| DSR                 | Design Science Research, gestaltungsorientierter Forschungsansatz der Arbeit                                                                                                                       | Exposé, GES-004           |
| Datagraphy | Konzeptioneller Rahmen zur Datensuche (Petit und Vuillerme), Ausgangspunkt der Abgrenzung | GES-003, GES-005 |
| Fuzzy Matching | Unscharfer Abgleich, z. B. von Firmennamen, wenn keine gemeinsame ID nutzbar ist | INT-002 |
| Ampelsystem | Abgestufte Anzeige je Bewertungsdimension ohne Gesamtgewichtung | GES-005 |

### Anhang B: Quellenverzeichnis der Gesprächsunterlagen und bekannte Transkriptionsunsicherheiten

| ID      | Datei                                                                | Hinweise zur Qualität                                                                                                                                                                                                     |
| ------- | -------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| GES-001 | Alves_Werb_Auftakt_Transkript_20-10-26.pdf                           | Strukturierte Fassung mit Q1–Q5; vereinzelt Erkennungsfehler (z. B. „Newscase“ vermutlich „Use Case“; „Evaluate“ bezieht sich auf eine Folie); ein Satz zum Fokus Econ/Finance vs. AI abgebrochen                         |
| GES-002 | Pol_Van_Rijn_Bundesbank_09_11_2026.pdf                               | Keine Sprecherlabels; Eigennamen und Identifikatoren fehlerhaft erkannt (z. B. „Byte“, „Sys-Nummer“, „BLS“, „Vista DOM“, „ARIMUS“, „Büro von DIKE ID“, „Map-Intervalle“ für Mapping-Tabellen); einzelne Sätze verstümmelt |
| GES-003 | Gruppe_6_Exposé_DataMatchmaking_Feedback.pdf                         | Kommentare ohne eindeutige Textverankerung; Verfasserschaft angenommen                                                                                                                                                    |
| GES-004 | Alves_Werb-Meeting_nach_expose16-11-26.pdf                           | Sprecher 0/1; Seiten 4–5 ohne Projektinhalt; ein Passus zu internen Antragsdaten sprachlich unklar                                                                                                                        |
| INT-001 | 1_1_Dominik_Boddin_01_12_2026.pdf, 1_2_Dominik_Boddin_01_12_2026.pdf | TurboScribe, keine Sprecherlabels; Teil 2 überlappt mit Teil 1; „Racket Lineage“ steht für Record Linkage; Interviewernamen teils falsch erkannt („Lars“, „Harland“); Titel und Studienorte unvollständig                 |
| INT-002 | Cornelius_interview.pdf | TurboScribe, keine Sprecherlabels, nach 30 Minuten abgebrochen; Namen teils falsch erkannt („Arendt“) |
| GES-005 | Alves_Werb-Meeting-Feedback_zum_Stand-10-12-2026.pdf | TurboScribe, Sprecher 1–3; Eigennamen fehlerhaft („Große“, „Bodin“, „Nerey“); einzelne Sätze verstümmelt |

### Anhang C: Checkliste zur Fortschreibung bei neuen Gesprächen

1. Neue ID vergeben (INT-xxx für Interviews der Kategorie A, GES-xxx für sonstige Gespräche, VAL-xxx für Validierungsgespräche der Kategorie C). Reservierte IDs in Kapitel 2 aktualisieren oder freigeben.
2. Zeile in der Übersichtstabelle (Kapitel 2) ergänzen oder den Status ändern.
3. Neuen Abschnitt 3.n mit den Metadaten und den Unterabschnitten 3.n.1 bis 3.n.7 anhängen. Kategorien nicht vermischen; Gespräche der Kategorie C erhalten eine eigene Zielsetzung (Validierung eines konkreten Projektstands, der im Metadatenblock zu benennen ist).
4. Aussagen mit \[A\], \[Z\], \[G\], \[D\], \[U\] kennzeichnen; wörtliche Zitate nur bei eindeutigem Wortlaut.
5. Kapitel 4 fortschreiben: Gesprächs-ID bei jeder betroffenen Aussage ergänzen, neue Übereinstimmungen und Widersprüche in 4.11 eintragen, Einzelfälle in 4.12, offene Fragen in 4.13 aktualisieren; den Hinweis zur Belastbarkeit am Anfang von Kapitel 4 anpassen.
6. Glossar (Anhang A) und Quellenverzeichnis (Anhang B) ergänzen.
7. Versionsvermerk im Kopf der Datei aktualisieren.
