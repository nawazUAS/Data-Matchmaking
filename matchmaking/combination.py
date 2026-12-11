"""Funktion 3: Kombinierbarkeit mehrerer Datensätze (ausschließlich anhand von Metadaten).

Drei strikt getrennte Ebenen:
1. Dokumentierte Verknüpfungsmöglichkeit  (datasets.json `identifiers` + mapping.json)
2. Strukturelle Kompatibilität            (Zeit, Periodizität, Einheit, Region, Komplementarität)
3. Empirisch nachgewiesene Verknüpfung    (NICHT geprüft: keine Rohdaten, keine Match Rates)

Sprachregel (Vorgabe der Projektleitung): Ein fehlender Identifikator oder eine
fehlende Mapping-Kante bedeutet „keine dokumentierte Verknüpfungsmöglichkeit
anhand der vorhandenen Metadaten erkannt“, NICHT „nicht kombinierbar“. Eine
Verknüpfung kann außerhalb der Metadaten möglich sein (z. B. Record Linkage,
Hilfsmerkmale wie Region/Branche; INT-001).

Eine Mapping-Kante belegt nur, dass eine Mapping-Tabelle existiert. Sie sagt
nichts über Match Rate, Informationsverlust oder Mehrfachzuordnungen. Längere
Ketten gelten laut GES-002 als verlustreicher (Aussage des Gesprächspartners).
"""

from __future__ import annotations

from itertools import combinations

from .catalog import Catalog, Dataset, TimeSpan
from .lexicon import CATEGORY_TO_UNIT
from .models import (
    EINGESCHRAENKT,
    ERFUELLT,
    LINK_DIREKT,
    LINK_INDIREKT,
    LINK_KEINE,
    NICHT_BEWERTET,
    NICHT_ERFUELLT,
    UNBEKANNT,
    DatasetAssessment,
    LinkAssessment,
    PairAssessment,
    Requirements,
    SetAssessment,
    StructuralDimension,
    TimeAssessment,
)

EMPIRISCH = (
    "Nicht geprüft. Der Prototyp führt keine Joins auf Rohdaten durch; Match Rate, Join-Verlust, "
    "Anteil fehlender Identifikatoren und tatsächlicher Beobachtungs-Overlap sind nicht verfügbar "
    "(laut GES-002/INT-001 werden sie bei der Bundesbank meist nicht veröffentlicht)."
)

FREQ_RANK = {"Daily": 0, "Monthly": 1, "Quarterly": 2, "Bi-annual": 3, "Annual": 4}
_OPEN = 9999
_LINK_ORDER = {LINK_DIREKT: 0, LINK_INDIREKT: 1, LINK_KEINE: 2}


# --------------------------------------------------------------------------- Ebene 1
def assess_link(a: Dataset, b: Dataset, catalog: Catalog) -> LinkAssessment:
    notes: list[str] = []
    ia, ib = set(a.identifiers), set(b.identifiers)

    gemeinsam = sorted(ia & ib)
    if gemeinsam:
        gemeinsame_formen = set(a.identifier_availabilities) & set(b.identifier_availabilities)
        if not gemeinsame_formen:
            notes.append(
                f"Gemeinsamer Identifikator, aber keine gemeinsame Form dokumentiert "
                f"({a.abbreviation}: {'/'.join(a.identifier_availabilities)}; "
                f"{b.abbreviation}: {'/'.join(b.identifier_availabilities)}). "
                "Ob anonymisierte und Original-IDs verknüpfbar sind, ist anhand der Metadaten nicht beurteilbar.")
        notes.append("Ein gemeinsamer Identifikator ist eine dokumentierte Möglichkeit; "
                     "Überdeckung und fehlende ID-Anteile sind unbekannt.")
        return LinkAssessment(LINK_DIREKT, 0, gemeinsam, [], notes)

    if not ia or not ib:
        leer = [d.abbreviation for d in (a, b) if not d.identifiers]
        notes.append(
            f"Für {' und '.join(leer)} sind im Katalog keine Identifikatoren dokumentiert. "
            "Das bedeutet nicht, dass keine Kombination möglich ist (z. B. über Hilfsmerkmale oder "
            "Record Linkage außerhalb der Metadaten); sie ist anhand der Metadaten nur nicht erkennbar.")
        return LinkAssessment(LINK_KEINE, None, [], [], notes)

    beste: list[list[str]] = []
    beste_len: int | None = None
    for x in sorted(ia):
        for y in sorted(ib):
            for p in catalog.graph.shortest_paths(x, y):
                laenge = len(p) - 1
                if beste_len is None or laenge < beste_len:
                    beste, beste_len = [p], laenge
                elif laenge == beste_len and p not in beste:
                    beste.append(p)
    if beste_len is not None:
        if beste_len == 1:
            notes.append("Eine Mapping-Tabelle dokumentiert; Qualität und Match Rate sind unbekannt.")
        else:
            notes.append(f"Nur über {beste_len} aufeinanderfolgende Mapping-Tabellen dokumentiert; "
                         "laut GES-002 steigt mit der Kettenlänge der erwartete Informationsverlust "
                         "(Aussage des Gesprächspartners, hier nicht quantifizierbar).")
        return LinkAssessment(LINK_INDIREKT, beste_len, [], beste[:5], notes)

    ohne = sorted((ia | ib) - catalog.graph.nodes)
    if ohne:
        notes.append(
            f"Identifikator(en) ohne Eintrag in mapping.json: {', '.join(ohne)}. "
            "Eine Mapping-Tabelle ist nicht dokumentiert (nicht: nicht vorhanden).")
    notes.append(
        f"Die Identifikatoren {', '.join(sorted(ia))} ({a.abbreviation}) und {', '.join(sorted(ib))} "
        f"({b.abbreviation}) haben keinen dokumentierten Pfad in mapping.json.")
    return LinkAssessment(LINK_KEINE, None, [], [], notes)


# --------------------------------------------------------------------------- Zeit
def _interval(spans: list[TimeSpan], ongoing: bool, optimistic: bool) -> tuple[int, int] | None:
    """Schnittintervall. optimistic=True: unbekannte Enden sind offen; sonst nur das Startjahr dokumentiert."""
    start = max(s.start_year for s in spans)
    enden = []
    for s in spans:
        if s.end_year is not None:
            enden.append(s.end_year)
        elif ongoing or optimistic:
            enden.append(_OPEN)
        else:
            enden.append(s.start_year)
    ende = min(enden)
    return (start, ende) if start <= ende else None


def assess_time(spans: list[TimeSpan], req: Requirements) -> TimeAssessment:
    """Zeitliche Kompatibilität für eine Menge von Zeiträumen.

    Fehlendes end_year ist „Ende nicht dokumentiert“. Das dokumentierte Minimum
    zählt dann nur das Startjahr. Mit `assume_open_end_ongoing` wird ausdrücklich
    angenommen, dass die Reihe läuft.
    """
    ongoing = req.assume_open_end_ongoing
    unbekannte_enden = [s for s in spans if s.end_year is None] if not ongoing else []
    mindest = _interval(spans, ongoing, optimistic=False)
    moeglich = _interval(spans, ongoing, optimistic=True)

    def fmt(iv: tuple[int, int] | None) -> str:
        if iv is None:
            return "keine"
        return f"{iv[0]}–{'offen' if iv[1] == _OPEN else iv[1]}"

    ann = ("ANNAHME (vom Nutzer aktiviert): fehlendes end_year = laufende Reihe. " if ongoing else "")
    if moeglich is None:
        return TimeAssessment(NICHT_ERFUELLT, None,
                              "Die dokumentierten Zeiträume überschneiden sich nicht (Jahresebene).")
    if unbekannte_enden:
        namen = "mindestens ein Datensatz"
        zusatz = (f"Ende nicht dokumentiert bei {namen}; dokumentierte Mindestüberschneidung: {fmt(mindest)}, "
                  f"mögliche Überschneidung: {fmt(moeglich)}.")
    else:
        zusatz = f"Überschneidung: {fmt(moeglich)}."

    if req.period.known:
        von, bis = req.period.value
        bis_eff = bis if bis is not None else _OPEN

        def deckt(iv: tuple[int, int] | None) -> bool:
            return iv is not None and iv[0] <= von and iv[1] >= (bis_eff if bis is not None else von)

        gesucht = f"{von}–{bis}" if bis is not None else f"ab {von}"
        if mindest is not None and deckt(mindest) and bis is not None:
            return TimeAssessment(ERFUELLT, mindest, f"{ann}Gesuchter Zeitraum {gesucht} ist durch die dokumentierte "
                                                      f"Überschneidung abgedeckt. {zusatz}")
        schnitt = (max(moeglich[0], von), min(moeglich[1], bis_eff))
        if schnitt[0] > schnitt[1]:
            return TimeAssessment(NICHT_ERFUELLT, None,
                                  f"{ann}Keine Überschneidung mit dem gesuchten Zeitraum {gesucht}. {zusatz}")
        if unbekannte_enden:
            return TimeAssessment(UNBEKANNT, mindest,
                                  f"{ann}Ob der gesuchte Zeitraum {gesucht} gemeinsam abgedeckt ist, hängt von nicht "
                                  f"dokumentierten Enden ab. {zusatz}")
        return TimeAssessment(EINGESCHRAENKT, moeglich,
                              f"{ann}Gesuchter Zeitraum {gesucht} nur teilweise gemeinsam abgedeckt. {zusatz}")

    if unbekannte_enden:
        return TimeAssessment(UNBEKANNT, mindest, f"{ann}Kein Zeitraum vorgegeben. {zusatz}")
    return TimeAssessment(ERFUELLT, moeglich, f"{ann}Kein Zeitraum vorgegeben. {zusatz}")


# --------------------------------------------------------------------------- Ebene 2
def _periodizitaet(a: Dataset, b: Dataset) -> StructuralDimension:
    pa, pb = a.periodicity, b.periodicity
    name = "Periodizität"
    if pa not in FREQ_RANK or pb not in FREQ_RANK:
        return StructuralDimension(name, UNBEKANNT,
                                   f"{a.abbreviation}: {pa}, {b.abbreviation}: {pb}. Unregelmäßig; Abgleich nicht beurteilbar.")
    if pa == pb:
        return StructuralDimension(name, ERFUELLT, f"Beide {pa}.")
    return StructuralDimension(
        name, EINGESCHRAENKT,
        f"{a.abbreviation}: {pa}, {b.abbreviation}: {pb}. Aggregation auf die gröbere Periodizität nötig "
        "(laut INT-001 meist lösbar, bei Ereignisstudien kann Information verloren gehen).")


def _einheit(a: Dataset, b: Dataset) -> StructuralDimension:
    name = "Beobachtungseinheit"
    ea, eb = CATEGORY_TO_UNIT.get(a.category), CATEGORY_TO_UNIT.get(b.category)
    heur = " Heuristik: abgeleitet aus category, der Katalog hat kein Einheiten-Feld."
    if ea is None or eb is None:
        return StructuralDimension(name, UNBEKANNT, "Kategorie nicht zuordenbar." + heur)
    if a.category == b.category:
        return StructuralDimension(name, ERFUELLT, f"Beide Kategorie {a.category} ({ea}).{heur}")
    return StructuralDimension(
        name, EINGESCHRAENKT,
        f"{a.abbreviation}: {a.category} ({ea}), {b.abbreviation}: {b.category} ({eb}). "
        "Unterschiedliche Ebenen; Verknüpfung braucht eine gemeinsame Schlüsselebene oder Aggregation." + heur)


def _komplementaer(a: DatasetAssessment | None, b: DatasetAssessment | None) -> StructuralDimension:
    name = "Komplementarität (Textindiz)"
    if a is None or b is None or not a.matched_terms or not b.matched_terms:
        return StructuralDimension(name, UNBEKANNT,
                                   "Keine Suchtreffer-Begriffe für beide Datensätze; Komplementarität nicht beurteilbar.")
    ta, tb = set(a.matched_terms), set(b.matched_terms)
    nur_a, nur_b = ta - tb, tb - ta
    if nur_a and nur_b:
        return StructuralDimension(
            name, ERFUELLT,
            f"Beide decken unterschiedliche Teile der Frage ab (nur {a.abbreviation}: {', '.join(sorted(nur_a))}; "
            f"nur {b.abbreviation}: {', '.join(sorted(nur_b))}). Textindiz, keine inhaltliche Prüfung.")
    return StructuralDimension(
        name, EINGESCHRAENKT,
        "Die Suchbegriffe überlappen stark bzw. einer deckt die Treffer des anderen ab; mögliche Redundanz. "
        "Textindiz, keine inhaltliche Prüfung.")


def assess_pair(a: Dataset, b: Dataset, catalog: Catalog, req: Requirements,
                by_assessment: dict[str, DatasetAssessment] | None = None) -> PairAssessment:
    by_assessment = by_assessment or {}
    link = assess_link(a, b, catalog)
    time = assess_time([a.time, b.time], req)
    structure = [
        _periodizitaet(a, b),
        _einheit(a, b),
        StructuralDimension("Geografische Abdeckung", UNBEKANNT,
                            "Der Katalog enthält kein Feld zur räumlichen Abdeckung; Kompatibilität nicht beurteilbar."),
        _komplementaer(by_assessment.get(a.abbreviation), by_assessment.get(b.abbreviation)),
        StructuralDimension("Datenzugang (Zusatzinformation)", NICHT_BEWERTET,
                            f"{a.abbreviation}: {a.access_type}/{a.available_to}; {b.abbreviation}: "
                            f"{b.access_type}/{b.available_to}. Idealfall voller Zugriff angenommen (GES-002)."),
    ]
    return PairAssessment(a.abbreviation, b.abbreviation, link, time, structure, EMPIRISCH)


# --------------------------------------------------------------------------- Mengen
def _spanning_plan(members: list[str], pairs: dict[tuple[str, str], PairAssessment]):
    """Kruskal über dokumentierte Verknüpfungen (Gewicht = Mapping-Schritte).

    Rückgabe: (Plan [(a, b, schritte)], Zusammenhangskomponenten)
    """
    kanten = []
    for (x, y), p in pairs.items():
        if p.link.mapping_steps is not None:
            kanten.append((p.link.mapping_steps, x, y))
    kanten.sort()
    parent = {m: m for m in members}

    def find(m: str) -> str:
        while parent[m] != m:
            parent[m] = parent[parent[m]]
            m = parent[m]
        return m

    plan = []
    for w, x, y in kanten:
        rx, ry = find(x), find(y)
        if rx != ry:
            parent[rx] = ry
            plan.append((x, y, w))
    komponenten: dict[str, list[str]] = {}
    for m in members:
        komponenten.setdefault(find(m), []).append(m)
    return plan, list(komponenten.values())


def assess_set(members: list[str], catalog: Catalog, req: Requirements,
               by_assessment: dict[str, DatasetAssessment] | None = None,
               pair_cache: dict[tuple[str, str], PairAssessment] | None = None) -> SetAssessment:
    members = list(members)
    pair_cache = pair_cache if pair_cache is not None else {}
    pairs: dict[tuple[str, str], PairAssessment] = {}
    for x, y in combinations(members, 2):
        key = (x, y)
        if key not in pair_cache:
            pair_cache[key] = assess_pair(catalog[x], catalog[y], catalog, req, by_assessment)
        pairs[key] = pair_cache[key]

    plan, komponenten = _spanning_plan(members, pairs)
    fehlend = [k for k, p in pairs.items() if p.link.kind == LINK_KEINE]
    zusammenhaengend = len(komponenten) == 1
    max_steps = max((w for _, _, w in plan), default=0) if zusammenhaengend else None

    if zusammenhaengend:
        gruppe = LINK_DIREKT if max_steps == 0 else LINK_INDIREKT
        if len(members) == 2:
            conn = "Dokumentierte Verknüpfungsmöglichkeit zwischen beiden Datensätzen erkannt."
        else:
            direkt = sum(1 for _, _, w in plan if w == 0)
            conn = (f"Alle {len(members)} Datensätze sind über dokumentierte Verknüpfungen verbunden "
                    f"({direkt} von {len(plan)} Schritten direkt, ggf. über Zwischendatensätze).")
    else:
        gruppe = LINK_KEINE
        teile = " | ".join(", ".join(k) for k in komponenten)
        conn = ("Für mindestens ein Teilset wurde anhand der vorhandenen Metadaten keine dokumentierte "
                f"Verknüpfungsmöglichkeit erkannt. Getrennte Gruppen: {teile}. "
                "Das ist keine Aussage, dass eine Kombination grundsätzlich unmöglich wäre.")

    zeit = assess_time([catalog[m].time for m in members], req)

    unknowns = [
        "Match Rate, Join-Verluste und Anteil fehlender Identifikatoren: nicht verfügbar (keine Rohdaten).",
        "Tatsächlicher Beobachtungs-Overlap der Datensätze: nicht verfügbar.",
        "Geografische Kompatibilität: im Katalog nicht dokumentiert.",
    ]
    for m in members:
        d = catalog[m]
        if d.time.end_year is None and not req.assume_open_end_ongoing:
            unknowns.append(f"{m}: Ende des Zeitraums im Katalog nicht dokumentiert.")
        if not d.identifiers:
            unknowns.append(f"{m}: keine Identifikatoren im Katalog dokumentiert.")
    ohne_map = sorted({i for m in members for i in catalog[m].identifiers} - catalog.graph.nodes)
    if ohne_map:
        unknowns.append(f"Identifikatoren ohne Eintrag in mapping.json (Mapping nicht dokumentiert): {', '.join(ohne_map)}.")

    # Komplementarität auf Mengenebene (Textindiz)
    komp = ""
    if by_assessment and all(m in by_assessment and by_assessment[m].matched_terms for m in members):
        eindeutig = {m: set(by_assessment[m].matched_terms) - set().union(
            *(set(by_assessment[o].matched_terms) for o in members if o != m)) for m in members}
        komp = "; ".join(f"{m}: {', '.join(sorted(t)) or '–'}" for m, t in eindeutig.items())
        komp = "Eigene Suchbegriff-Treffer je Datensatz (Textindiz): " + komp

    rank_sum = sum((by_assessment[m].bm25_rank if by_assessment and m in by_assessment else 0) for m in members)
    return SetAssessment(
        members=members, pairs=list(pairs.values()), connectivity=conn, link_group=gruppe,
        max_mapping_steps=max_steps, time=zeit, missing_pairs=fehlend, unknowns=unknowns,
        empirical=EMPIRISCH, join_plan=plan if zusammenhaengend else plan,
        complementarity=komp, rank_sum=rank_sum)


def sort_key(s: SetAssessment) -> tuple:
    """Anzeigereihenfolge (kein Qualitätsurteil): Verknüpfungsgruppe, Mapping-Schritte, Zeitstatus, Suchrang."""
    zeit_order = {ERFUELLT: 0, EINGESCHRAENKT: 1, UNBEKANNT: 2, NICHT_ERFUELLT: 3}
    return (_LINK_ORDER[s.link_group], s.max_mapping_steps if s.max_mapping_steps is not None else 99,
            zeit_order.get(s.time.status, 4), s.rank_sum, len(s.members))


def build_combinations(catalog: Catalog, assessments: list[DatasetAssessment], req: Requirements,
                       max_candidates: int = 8, max_set_size: int = 3) -> list[SetAssessment]:
    """Bildet Kombinationen (Größe 2..max_set_size) aus den bestplatzierten Datensätzen.

    Datensätze mit K.-o. (kein zeitlicher Overlap mit dem gesuchten Zeitraum) werden nicht kombiniert,
    bleiben aber in der Einzelliste sichtbar.
    """
    kandidaten = [a for a in assessments if not a.is_knockout][:max_candidates]
    by = {a.abbreviation: a for a in kandidaten}
    ids = [a.abbreviation for a in kandidaten]
    cache: dict[tuple[str, str], PairAssessment] = {}
    result: list[SetAssessment] = []
    for size in range(2, max_set_size + 1):
        for combo in combinations(ids, size):
            result.append(assess_set(list(combo), catalog, req, by, cache))
    result.sort(key=sort_key)
    return result
