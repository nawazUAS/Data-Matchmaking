"""Deterministische Prüfungen anhand der Katalog-Metadaten (Zeit, Frequenz, Einheit, Raum).

Grundsätze (aus den Expertengesprächen, siehe docs/KONZEPT.md):
- Fehlendes `end_year` heißt „Ende nicht dokumentiert“, nicht „laufend“. Die Laufend-Annahme gilt nur,
  wenn der Nutzer sie ausdrücklich aktiviert (`assume_open_end_ongoing`) und wird als Annahme ausgewiesen.
- `UNKNOWN` (Katalog gibt keine Auskunft) ist nicht `CONFLICT` und nicht `NOT_EVALUATED`.
- Die Beobachtungseinheit wird nur heuristisch aus der Katalog-`category` abgeleitet (der Katalog hat kein
  Einheitenfeld). Eine abweichende Einheit ist `LIMITED`, nicht `CONFLICT`: Ein Datensatz auf anderer Ebene
  kann als ergänzender Datensatz relevant sein (INT-001).
"""

from __future__ import annotations

from backend.core.catalog import Dataset, TimeSpan
from backend.core.lexicon import CATEGORY_TO_UNIT, UNIT_TRIGGERS

from ..models.requirements import FrequencyRequirement, RequirementProfile, TimePeriod
from ..models.results import Check, Status

OPEN = 9999
FREQ_RANK = {"Daily": 0, "Monthly": 1, "Quarterly": 2, "Bi-annual": 3, "Annual": 4}
STATUS_SEVERITY = {
    Status.CONFLICT: 4, Status.LIMITED: 3, Status.UNKNOWN: 2, Status.OK: 1, Status.NOT_EVALUATED: 0,
}
GEO_HINTS = ("german", "germany", "deutsch", "euro area", "eurosystem", "international")


def worst(statuses: list[Status]) -> Status:
    return max(statuses, key=lambda s: STATUS_SEVERITY[s]) if statuses else Status.NOT_EVALUATED


# --------------------------------------------------------------------------- Zeit
def _fmt(iv: tuple[int, int] | None) -> str:
    if iv is None:
        return "keine"
    return f"{iv[0]}–{'offen' if iv[1] == OPEN else iv[1]}"


def time_check(spans: list[TimeSpan], period: TimePeriod, assume_open: bool,
               label: str = "Zeitliche Abdeckung", linked: bool = True) -> tuple[Check, tuple[int, int] | None]:
    """Zeitliche Kompatibilität einer Menge von Zeiträumen (Jahresebene).

    Rückgabe: (Prüfergebnis, dokumentierte Mindestüberschneidung oder None).
    `linked=True`: Erfordert gemeinsame Schnittmenge für relationale Verknüpfung.
    `linked=False`: Für unverbundene Datensätze (separate/vergleichende Nutzung) ist fehlende Schnittmenge kein K.-o.
    """
    def end_of(s: TimeSpan, optimistic: bool) -> int:
        if s.end_year is not None:
            return s.end_year
        if assume_open or optimistic:
            return OPEN
        return s.start_year

    start = max(s.start_year for s in spans)
    min_end = min(end_of(s, False) for s in spans)
    max_end = min(end_of(s, True) for s in spans)
    minimal = (start, min_end) if start <= min_end else None
    possible = (start, max_end) if start <= max_end else None
    unknown_end = (not assume_open) and any(s.end_year is None for s in spans)
    prefix = "ANNAHME (vom Nutzer aktiviert): fehlendes end_year = laufende Reihe. " if assume_open else ""
    mehrere = len(spans) > 1

    if possible is None:
        if not linked and mehrere:
            # Bei unverbundener Nutzung prüfen, ob die Datensätze für die Fragestellung einzeln passen
            von = period.start if period.known else None
            bis = (period.end if period.end is not None else von) if period.known else None
            desc = ", ".join(s.describe() for s in spans)
            if not period.known:
                status = Status.UNKNOWN if unknown_end else Status.LIMITED
                return Check(key="time", label=label, status=status,
                             detail=f"{prefix}Datensätze decken getrennte Zeiträume ab ({desc}) für separate/vergleichende Nutzung."), None
            gesucht = f"{von}–{period.end}" if period.end is not None else f"ab {von}"
            any_overlap = any(s.start_year <= bis and (end_of(s, True) >= von) for s in spans)  # type: ignore[operator]
            if any_overlap:
                return Check(key="time", label=label, status=Status.LIMITED,
                             detail=f"{prefix}Datensätze decken getrennte Zeiträume ({desc}) für den gesuchten Zeitraum {gesucht} ab (separate/vergleichende Nutzung)."), None
            return Check(key="time", label=label, status=Status.CONFLICT,
                         detail=f"{prefix}Keine Überschneidung mit dem gesuchten Zeitraum {gesucht}."), None

        text = "Die dokumentierten Zeiträume überschneiden sich nicht (Jahresebene)." if mehrere else \
            "Der dokumentierte Zeitraum ist nicht auswertbar."
        return Check(key="time", label=label, status=Status.CONFLICT, detail=prefix + text), None

    info = f"Ende nicht dokumentiert bei mindestens einem Datensatz; dokumentiert gesichert: {_fmt(minimal)}, " \
           f"möglich: {_fmt(possible)}." if unknown_end else \
        f"{'Gemeinsamer Zeitraum' if mehrere else 'Dokumentierter Zeitraum'}: {_fmt(possible)}."

    if not period.known:
        status = Status.UNKNOWN if unknown_end else Status.OK
        return Check(key="time", label=label, status=status,
                     detail=f"{prefix}Kein Zeitraum vorgegeben. {info}"), minimal

    von = period.start
    bis = period.end if period.end is not None else von
    gesucht = f"{von}–{period.end}" if period.end is not None else f"ab {von}"
    ohne_ende = " (Endjahr nicht angegeben; betrachtet wird nur die Abdeckung ab dem Startjahr)" \
        if period.end is None else ""
    if minimal and minimal[0] <= von and minimal[1] >= bis:
        return Check(key="time", label=label, status=Status.OK,
                     detail=f"{prefix}Gesuchter Zeitraum {gesucht}{ohne_ende} ist durch den dokumentierten "
                            f"Zeitraum abgedeckt. {info}"), minimal
    if max(possible[0], von) <= min(possible[1], bis):
        if unknown_end:
            return Check(key="time", label=label, status=Status.UNKNOWN,
                         detail=f"{prefix}Ob {gesucht}{ohne_ende} abgedeckt ist, hängt von nicht dokumentierten "
                                f"Enden ab. {info}"), minimal
        return Check(key="time", label=label, status=Status.LIMITED,
                     detail=f"{prefix}Gesuchter Zeitraum {gesucht}{ohne_ende} nur teilweise abgedeckt. {info}"), minimal
    return Check(key="time", label=label, status=Status.CONFLICT,
                 detail=f"{prefix}Keine Überschneidung mit dem gesuchten Zeitraum {gesucht}. {info}"), None


def time_exclusion(ds: Dataset, period: TimePeriod) -> str | None:
    """Grund für den Ausschluss bei dokumentiert fehlender Überschneidung mit dem gesuchten Zeitraum.

    Ein unbekanntes Ende schließt nie aus.
    """
    if not period.known:
        return None
    von = period.start
    bis = period.end if period.end is not None else OPEN
    if ds.time.start_year > bis:
        return f"Beginnt erst {ds.time.start_year}; gesucht wird {von}–{period.end}."
    if ds.time.end_year is not None and ds.time.end_year < von:
        return f"Endet dokumentiert {ds.time.end_year}; gesucht wird ab {von}."
    return None


# --------------------------------------------------------------------------- Frequenz
def frequency_check(ds: Dataset, freq: FrequencyRequirement) -> Check:
    label = "Zeitliche Frequenz"
    p = ds.periodicity
    if not freq.known:
        return Check(key="frequency", label=label, status=Status.NOT_EVALUATED,
                     detail=f"Keine Frequenz angegeben. Katalog: {p}.")
    if p not in FREQ_RANK:
        return Check(key="frequency", label=label, status=Status.UNKNOWN,
                     detail=f"Katalog: {p} (unregelmäßig). Passung zur gewünschten Frequenz nicht beurteilbar.")
    best: Check | None = None
    for wanted in freq.values:
        w = wanted.value
        if FREQ_RANK[p] == FREQ_RANK[w]:
            c = Check(key="frequency", label=label, status=Status.OK, detail=f"{p} entspricht der gewünschten Frequenz.")
        elif FREQ_RANK[p] < FREQ_RANK[w]:
            c = Check(key="frequency", label=label, status=Status.OK,
                      detail=f"Katalog: {p}, gewünscht: {w}. Feinere Frequenz vorhanden; Aggregation nötig "
                             "(laut INT-001 meist lösbar, bei Ereignisstudien kann Information verloren gehen).")
        else:
            c = Check(key="frequency", label=label, status=Status.CONFLICT,
                      detail=f"Katalog: {p}, gewünscht: {w}. Die gewünschte Frequenz ist feiner als dokumentiert; "
                             "Disaggregation fügt keine Information hinzu.")
        if best is None or STATUS_SEVERITY[c.status] < STATUS_SEVERITY[best.status]:
            best = c
    assert best is not None
    return best


def pair_frequency_check(a: Dataset, b: Dataset) -> Check:
    label = "Periodizität"
    pa, pb = a.periodicity, b.periodicity
    if pa not in FREQ_RANK or pb not in FREQ_RANK:
        return Check(key="periodicity", label=label, status=Status.UNKNOWN,
                     detail=f"{a.abbreviation}: {pa}, {b.abbreviation}: {pb}. Unregelmäßig; Abgleich nicht beurteilbar.")
    if pa == pb:
        return Check(key="periodicity", label=label, status=Status.OK, detail=f"Beide {pa}.")
    return Check(key="periodicity", label=label, status=Status.LIMITED,
                 detail=f"{a.abbreviation}: {pa}, {b.abbreviation}: {pb}. Aggregation auf die gröbere Periodizität "
                        "nötig (laut INT-001 meist lösbar, bei Ereignisstudien kann Information verloren gehen).")


# --------------------------------------------------------------------------- Einheit
def requested_units(profile: RequirementProfile) -> tuple[set[str], list[str]]:
    """(zuordenbare Einheiten, nicht zuordenbare Angaben) aus den Beobachtungseinheiten."""
    units: set[str] = set()
    unmapped: list[str] = []
    for item in profile.observation_units:
        low = item.text.lower()
        found = {u for u, triggers in UNIT_TRIGGERS.items() if any(t in low for t in triggers)}
        if found:
            units |= found
        else:
            unmapped.append(item.text)
    return units, unmapped


def unit_check(ds: Dataset, profile: RequirementProfile) -> Check:
    label = "Beobachtungseinheit"
    heur = " (Heuristik aus der Katalog-Kategorie; der Katalog hat kein Einheitenfeld.)"
    if not profile.observation_units:
        return Check(key="unit", label=label, status=Status.NOT_EVALUATED,
                     detail=f"Keine Beobachtungseinheit angegeben. Katalog-Kategorie: {ds.category}.")
    unit = CATEGORY_TO_UNIT.get(ds.category)
    wanted, unmapped = requested_units(profile)
    if unit is None:
        return Check(key="unit", label=label, status=Status.UNKNOWN,
                     detail=f"Kategorie {ds.category} ist keiner Einheit zuordenbar.{heur}")
    if unit in wanted:
        return Check(key="unit", label=label, status=Status.OK,
                     detail=f"Kategorie {ds.category} entspricht der gesuchten Einheit „{unit}“.{heur}")
    if not wanted:
        return Check(key="unit", label=label, status=Status.UNKNOWN,
                     detail=f"Gesuchte Einheit(en) ({', '.join(unmapped)}) lassen sich keiner Katalog-Kategorie "
                            f"zuordnen. Katalog-Kategorie: {ds.category} ({unit}).{heur}")
    return Check(key="unit", label=label, status=Status.LIMITED,
                 detail=f"Kategorie {ds.category} deutet auf „{unit}“, gesucht: {', '.join(sorted(wanted))}. "
                        f"Als ergänzender Datensatz auf anderer Ebene kann er dennoch relevant sein; "
                        f"eine Verknüpfung braucht dann eine gemeinsame Schlüsselebene.{heur}")


def pair_unit_check(a: Dataset, b: Dataset) -> Check:
    label = "Beobachtungseinheit"
    ua, ub = CATEGORY_TO_UNIT.get(a.category), CATEGORY_TO_UNIT.get(b.category)
    heur = " (Heuristik aus der Katalog-Kategorie.)"
    if ua is None or ub is None:
        return Check(key="unit", label=label, status=Status.UNKNOWN, detail="Kategorie nicht zuordenbar." + heur)
    if a.category == b.category:
        return Check(key="unit", label=label, status=Status.OK, detail=f"Beide Kategorie {a.category} ({ua}).{heur}")
    return Check(key="unit", label=label, status=Status.LIMITED,
                 detail=f"{a.abbreviation}: {a.category} ({ua}), {b.abbreviation}: {b.category} ({ub}). "
                        f"Unterschiedliche Ebenen; Verknüpfung braucht eine gemeinsame Schlüsselebene oder "
                        f"Aggregation.{heur}")


# --------------------------------------------------------------------------- Raum, Variablen, Identifikatoren
def geography_check(ds: Dataset, profile: RequirementProfile) -> Check:
    text = (ds.name + " " + " ".join(p.get("description", "") for p in ds.parts)).lower()
    hints = sorted({h for h in GEO_HINTS if h in text})
    extra = f" Textindiz im Katalog (kein Strukturfeld): {', '.join(hints)}." if hints else ""
    if not profile.geographic_scope:
        return Check(key="geography", label="Räumliche Abdeckung", status=Status.NOT_EVALUATED,
                     detail="Keine geografische Abdeckung angegeben." + extra)
    return Check(key="geography", label="Räumliche Abdeckung", status=Status.UNKNOWN,
                 detail="Der Katalog enthält kein Feld zur räumlichen Abdeckung; anhand der Metadaten nicht "
                        "beurteilbar." + extra)


def variables_check(ds: Dataset) -> Check:
    teile = ", ".join(p.get("abbreviation", "?") for p in ds.parts)
    extra = f" Teilbestände laut Katalog: {teile}." if teile else ""
    return Check(key="variables", label="Verfügbarkeit der Variablen", status=Status.UNKNOWN,
                 detail="Der Katalog enthält kein Variablenverzeichnis; ob die benötigten Variablen enthalten sind, "
                        "ist anhand der Metadaten nicht beurteilbar (Data Report des Datensatzes prüfen)." + extra)


def identifier_check(ds: Dataset, mapping_nodes: set[str]) -> Check:
    label = "Identifikatoren"
    if not ds.identifiers:
        return Check(key="identifiers", label=label, status=Status.UNKNOWN,
                     detail="Im Katalog sind keine Identifikatoren dokumentiert. Das bedeutet nicht, dass der "
                            "Datensatz nicht kombinierbar ist; eine Verknüpfung ist nur nicht erkennbar.")
    in_map = [i for i in ds.identifiers if i in mapping_nodes]
    form = "/".join(ds.identifier_availabilities) or "unbekannt"
    base = f"Identifikatoren: {', '.join(ds.identifiers)} (Form laut Katalog: {form})."
    if in_map:
        ohne = [i for i in ds.identifiers if i not in mapping_nodes]
        extra = f" Ohne Eintrag in mapping.json: {', '.join(ohne)}." if ohne else ""
        return Check(key="identifiers", label=label, status=Status.OK,
                     detail=f"{base} In mapping.json dokumentiert: {', '.join(in_map)}.{extra}")
    return Check(key="identifiers", label=label, status=Status.LIMITED,
                 detail=f"{base} Kein Identifikator ist in mapping.json dokumentiert; nur eine direkte Verknüpfung "
                        "über denselben Identifikator ist dokumentierbar.")
