"""Funktion 1: Forschungsfrage aufnehmen und Datenbedarf konkretisieren.

Bewusst einfach und regelbasiert (kein LLM). Jede Angabe trägt eine Herkunft:
abgeleitet / vom Nutzer ergänzt / noch unbekannt. Die Extraktion ist unscharf
und kann Fehler machen. Der Nutzer kann alle Felder überschreiben.
"""

from __future__ import annotations

import re

from .lexicon import (
    CATEGORY_TO_UNIT,
    CONCEPTS,
    FREQUENCY_TRIGGERS,
    IGNORIERE_VOR_TRIGGER,
    REGION_TRIGGERS,
    STOPWORDS_DE_EN,
    UNIT_TRIGGERS,
)
from .models import (
    HERKUNFT_ABGELEITET,
    HERKUNFT_ERGAENZT,
    HERKUNFT_UNBEKANNT,
    Field,
    Requirements,
)

_YEAR = re.compile(r"(?<!\d)(1[89]\d{2}|20\d{2})(?!\d)")
_TOKEN = re.compile(r"[a-zäöüß0-9][a-zäöüß0-9\-]+", re.IGNORECASE)
_FROM_WORDS = ("ab", "seit", "from", "since")


def _clean(text: str) -> str:
    low = text.lower()
    for w in IGNORIERE_VOR_TRIGGER:
        low = low.replace(w, " ")
    return low


def tokenize(text: str) -> list[str]:
    return [t.lower() for t in _TOKEN.findall(text)]


def extract_period(text: str) -> Field:
    low = text.lower()
    jahre = [int(m.group(1)) for m in _YEAR.finditer(text)]
    # Jahreszahlen in historischem Kontext („1920er“) nicht als Datenzeitraum lesen.
    if re.search(r"\b1[89]\d0er\b", low):
        jahre = [j for j in jahre if j >= 1950]
    if not jahre:
        return Field()
    if len(jahre) >= 2:
        return Field((min(jahre), max(jahre)), HERKUNFT_ABGELEITET,
                     "Aus den genannten Jahreszahlen (kleinstes bis größtes Jahr) abgeleitet.")
    j = jahre[0]
    vor = low[:low.find(str(j))].split()
    if vor and vor[-1] in _FROM_WORDS:
        return Field((j, None), HERKUNFT_ABGELEITET, "Nur Startjahr genannt (offenes Ende).")
    return Field((j, j), HERKUNFT_ABGELEITET, "Nur ein Jahr genannt; als Einzeljahr gelesen. Bitte prüfen.")


def _extract_by_triggers(text: str, table: dict[str, tuple[str, ...]]) -> list[str]:
    low = _clean(text)
    return [key for key, trig in table.items() if any(t in low for t in trig)]


def analyze_question(question: str) -> Requirements:
    """Leitet Anforderungen aus dem Fragetext ab. Nicht Erkanntes bleibt unbekannt."""
    req = Requirements(question=question.strip())
    low = _clean(question)

    treffer = [c for c in CONCEPTS if any(t in low for t in c.triggers)]
    req.matched_concepts = [c.id for c in treffer]
    if treffer:
        req.topics = Field([c.label for c in treffer], HERKUNFT_ABGELEITET,
                           "Treffer im regelbasierten Konzeptlexikon (backend/core/lexicon.py).")

    inhalt: list[str] = []
    for t in tokenize(question):
        if len(t) >= 4 and t not in STOPWORDS_DE_EN and not t.isdigit() and t not in inhalt:
            inhalt.append(t)
    if inhalt:
        req.variables = Field(inhalt[:15], HERKUNFT_ABGELEITET,
                              "Inhaltswörter der Frage (keine geprüfte Variablenliste).")

    units = _extract_by_triggers(question, UNIT_TRIGGERS)
    if units:
        req.units = Field(units, HERKUNFT_ABGELEITET, "Schlüsselwörter der Frage.")
    req.period = extract_period(question)
    freq = _extract_by_triggers(question, FREQUENCY_TRIGGERS)
    if freq:
        req.frequency = Field(freq, HERKUNFT_ABGELEITET, "Schlüsselwörter der Frage.")
    reg = _extract_by_triggers(question, REGION_TRIGGERS)
    if reg:
        req.region = Field(reg, HERKUNFT_ABGELEITET, "Schlüsselwörter der Frage.")
    return req


FIELD_NAMES = {
    "topics": "Themenbereich",
    "variables": "Benötigte Variablen / Informationen",
    "units": "Beobachtungseinheit",
    "period": "Gewünschter Zeitraum",
    "frequency": "Gewünschte zeitliche Auflösung",
    "region": "Geografischer Untersuchungsraum",
}


def apply_user_input(req: Requirements, **overrides) -> Requirements:
    """Überschreibt Felder mit Nutzerangaben (Herkunft = vom Nutzer ergänzt).

    `None` lässt ein Feld unverändert. Ein leerer Wert setzt das Feld auf
    „unbekannt“ zurück. Wird ein abgeleiteter Wert unverändert bestätigt,
    bleibt die Herkunft „abgeleitet“.
    """
    for name, value in overrides.items():
        if name not in FIELD_NAMES:
            raise ValueError(f"Unbekanntes Feld: {name}")
        if value is None:
            continue
        current: Field = getattr(req, name)
        if value in ([], (), "", {}):
            setattr(req, name, Field(None, HERKUNFT_UNBEKANNT, "Vom Nutzer als unbekannt belassen."))
        elif current.known and current.value == value and current.origin == HERKUNFT_ABGELEITET:
            continue
        else:
            setattr(req, name, Field(value, HERKUNFT_ERGAENZT, "Vom Nutzer eingegeben."))
    return req


def build_query_terms(req: Requirements) -> list[str]:
    """Suchbegriffe für BM25: Inhaltswörter + englische Erweiterung der Konzepte."""
    terms: list[str] = []
    if req.variables.known:
        for v in req.variables.value:
            terms.extend(tokenize(str(v)))
    if req.topics.known and req.topics.origin == HERKUNFT_ERGAENZT:
        for t in req.topics.value:
            terms.extend(tokenize(str(t)))
    by_id = {c.id: c for c in CONCEPTS}
    for cid in req.matched_concepts:
        terms.extend(by_id[cid].expansion)
    if req.units.known:
        umgekehrt = {u: c for c, u in CATEGORY_TO_UNIT.items()}
        for u in req.units.value:
            if u in umgekehrt:
                terms.append(umgekehrt[u].lower())
    return [t for t in terms if t not in STOPWORDS_DE_EN]


def open_questions(req: Requirements) -> list[str]:
    """Gezielte Rückfragen für unbekannte Felder."""
    fragen = {
        "units": "Welche Beobachtungseinheit wird untersucht (Bank, Unternehmen, Haushalt, Wertpapier, Immobilie)?",
        "period": "Für welchen Zeitraum werden Daten benötigt (von/bis Jahr)?",
        "frequency": "Welche zeitliche Auflösung wird benötigt (täglich, monatlich, quartalsweise, jährlich)?",
        "region": "Welcher geografische Untersuchungsraum ist gemeint (z. B. Deutschland, Euroraum)?",
        "topics": "Welchem Themenbereich lässt sich die Frage zuordnen?",
    }
    return [q for name, q in fragen.items() if not getattr(req, name).known]
