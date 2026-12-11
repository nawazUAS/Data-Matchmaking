"""Gemeinsame Datenstrukturen des Prototyps.

Statuswerte und Herkunftsbezeichnungen sind bewusst als Konstanten definiert,
damit UI, Bewertung und Evaluation dieselben Begriffe verwenden.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

# --- Statuswerte der Einzelbewertung ---------------------------------------
ERFUELLT = "Erfüllt"
EINGESCHRAENKT = "Eingeschränkt erfüllt"
NICHT_ERFUELLT = "Nicht erfüllt"
UNBEKANNT = "Unbekannt / nicht anhand der Metadaten beurteilbar"
# Nur wenn die Anforderung selbst fehlt (Nutzer hat nichts angegeben) bzw. der
# Idealfall angenommen wird. Unterscheidet sich bewusst von UNBEKANNT:
# UNBEKANNT = Katalog gibt keine Auskunft, NICHT_BEWERTET = Anforderung fehlt.
NICHT_BEWERTET = "Nicht bewertet (keine Anforderung bzw. Annahme)"

ALLE_STATUS = (ERFUELLT, EINGESCHRAENKT, NICHT_ERFUELLT, UNBEKANNT, NICHT_BEWERTET)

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


@dataclass
class DimensionResult:
    dimension: str
    status: str
    reason: str
    assumption: str = ""  # explizite Annahme, falls eine getroffen wurde


@dataclass
class DatasetAssessment:
    abbreviation: str
    name: str
    bm25_score: float
    bm25_rank: int
    matched_terms: list[str]
    dimensions: list[DimensionResult]
    knockout_reasons: list[str]  # K.-o. nach (annahmebasierter) Regel

    def get(self, dimension: str) -> DimensionResult:
        for d in self.dimensions:
            if d.dimension == dimension:
                return d
        raise KeyError(dimension)

    @property
    def is_knockout(self) -> bool:
        return bool(self.knockout_reasons)


# --- Kombinationsprüfung ------------------------------------------------------
LINK_DIREKT = "Dokumentiert direkt verknüpfbar (gemeinsamer Identifikator)"
LINK_INDIREKT = "Dokumentiert indirekt verknüpfbar (über Mapping-Tabelle[n])"
LINK_KEINE = (
    "Keine dokumentierte Verknüpfungsmöglichkeit anhand der vorhandenen Metadaten erkannt"
)


@dataclass
class LinkAssessment:
    """Ebene 1: dokumentierte Verknüpfungsmöglichkeit (nicht: nachgewiesene Verknüpfung)."""

    kind: str  # LINK_DIREKT | LINK_INDIREKT | LINK_KEINE
    mapping_steps: int | None  # 0 = direkt, n = Anzahl Mapping-Tabellen, None = keine erkannt
    shared_identifiers: list[str]
    paths: list[list[str]]  # Identifikator-Pfade (nur indirekt)
    notes: list[str]  # Gründe und Vorbehalte (z. B. fehlende IDs, Formunterschied)


@dataclass
class TimeAssessment:
    status: str  # ERFUELLT | EINGESCHRAENKT | NICHT_ERFUELLT | UNBEKANNT
    documented_overlap: tuple[int, int] | None  # (von, bis) mindestens dokumentiert
    reason: str


@dataclass
class StructuralDimension:
    dimension: str
    status: str
    reason: str


@dataclass
class PairAssessment:
    a: str
    b: str
    link: LinkAssessment
    time: TimeAssessment
    structure: list[StructuralDimension]  # Periodizität, Einheit, Region, Komplementarität
    empirical: str  # Ebene 3, immer „nicht geprüft“


@dataclass
class SetAssessment:
    members: list[str]
    pairs: list[PairAssessment]
    connectivity: str  # Text zur Zusammenhangs-Aussage
    link_group: str  # LINK_*-Gruppe für die Anzeige-Sortierung
    max_mapping_steps: int | None
    time: TimeAssessment
    missing_pairs: list[tuple[str, str]]  # Paare ohne erkannte Verknüpfungsmöglichkeit
    unknowns: list[str]  # fehlende Informationen
    empirical: str
    join_plan: list[tuple[str, str, int]] = field(default_factory=list)  # (a, b, Mapping-Schritte), dokumentiert
    complementarity: str = ""
    rank_sum: int = 0  # Summe der Suchränge der Mitglieder (nur Anzeigereihenfolge, kein Score)


@dataclass
class Recommendation:
    requirements: Requirements
    assessments: list[DatasetAssessment]
    combinations: list[SetAssessment]
    unknowns: list[str]  # globale fehlende Informationen / Unsicherheiten
    caveats: list[str]
