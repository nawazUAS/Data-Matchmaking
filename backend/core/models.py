"""Datenstrukturen der regelbasierten Fragenanalyse (Fallback ohne OpenAI).

Statuswerte und Herkunftsbezeichnungen sind bewusst als Konstanten definiert,
damit Regelanalyse und Backend dieselben Begriffe verwenden.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

# --- Herkunft einer Anforderungsangabe -------------------------------------
HERKUNFT_ABGELEITET = "aus Forschungsfrage abgeleitet"
HERKUNFT_ERGAENZT = "vom Nutzer ergänzt"
HERKUNFT_UNBEKANNT = "noch unbekannt"

# --- Beobachtungseinheiten, Frequenzen --------------------------------------
EINHEITEN = ("Bank", "Unternehmen", "Haushalt", "Wertpapier", "Immobilie")
FREQUENZEN = ("Daily", "Monthly", "Quarterly", "Bi-annual", "Annual")


@dataclass
class Field:
    """Eine Anforderungsangabe samt Herkunft.

    `value` ist None bzw. leer, wenn die Angabe unbekannt ist.
    """

    value: Any = None
    origin: str = HERKUNFT_UNBEKANNT
    note: str = ""

    @property
    def known(self) -> bool:
        return self.value not in (None, "", [], (), {})


@dataclass
class Requirements:
    """Strukturierte Datenanforderungen (Funktion 1)."""

    question: str
    topics: Field = field(default_factory=Field)  # Themenbereich / Forschungsgegenstand (Konzeptlabels)
    variables: Field = field(default_factory=Field)  # benötigte Variablen bzw. Informationen (Begriffe)
    units: Field = field(default_factory=Field)  # Beobachtungseinheit(en) (aus EINHEITEN)
    period: Field = field(default_factory=Field)  # (von_jahr, bis_jahr|None)
    frequency: Field = field(default_factory=Field)  # Liste aus FREQUENZEN
    region: Field = field(default_factory=Field)  # Liste von Regionsbezeichnungen
    # Konfiguration (Annahmen), nicht Teil der Forschungsfrage:
    user_access: str = "Idealfall"  # "Idealfall" | "extern" | "intern"
    assume_open_end_ongoing: bool = False
    # Interne Hilfsfelder für die Suche (abgeleitet, nachvollziehbar anzeigbar):
    matched_concepts: list[str] = field(default_factory=list)  # Konzept-IDs
