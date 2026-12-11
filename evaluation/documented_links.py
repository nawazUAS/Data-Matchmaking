"""Manuell erfasste Verknüpfungshinweise aus der Ground Truth (NUR für die Evaluation).

Quelle: Spalten „Verwendung“/„Prüfhinweis“ in `gt_datsets` bzw. „Prüfhinweis“ in `gt_evidence`.
Die Liste wurde von Hand aus diesen Texten übernommen. Sie wird vom System nie gelesen
(Data-Leakage-Schutz) und dient nur dazu, die Frage zu beantworten:
„Erkennt das System Verknüpfungsmöglichkeiten, die in den Referenzarbeiten tatsächlich
genutzt wurden?“

Wichtig:
- Die Ground Truth enthält KEIN Label „kombinierbar / nicht kombinierbar“. Die Liste ist
  deshalb nur eine Teilmenge der Paare, bei der die Texte eine Verknüpfung ausdrücklich
  nennen („verknüpft“) bzw. ausdrücklich ausschließen („keine … Verknüpfung“).
- Alle anderen Paare der Referenzsets bleiben ohne Wertung (deskriptiv).
- „verknüpft“ heißt: im Paper wurde die Verknüpfung durchgeführt. Das belegt NICHT,
  dass sie über die im Katalog dokumentierten Identifikatoren erfolgte.
"""

from __future__ import annotations

from dataclasses import dataclass

VERKNUEPFT = "im Paper verknüpft"
NICHT_VERKNUEPFT = "im Paper ausdrücklich nicht verknüpft"


@dataclass(frozen=True)
class DocumentedLink:
    gt_id: str
    a: str
    b: str
    label: str
    source: str  # Blatt/Spalte und kurzer Beleg


DOCUMENTED_LINKS: tuple[DocumentedLink, ...] = (
    DocumentedLink("GT_001", "JANIS-Ustan", "MiDi", VERKNUEPFT,
                   "gt_evidence Prüfhinweis: „JANIS … und Matching mit MiDi explizit“"),
    DocumentedLink("GT_008", "SITS", "MiDi", VERKNUEPFT,
                   "gt_datsets Verwendung: „über gemeinsame Unternehmenskennungen mit MiDi verknüpft“"),
    DocumentedLink("GT_009", "CSDB", "SHS-Base plus", VERKNUEPFT,
                   "gt_datsets Verwendung: „Verknüpfung … über die ISIN“"),
    DocumentedLink("GT_010", "IFS-Base", "CSDB", VERKNUEPFT,
                   "gt_datsets Verwendung: „Zusammenführung der Fondsbestände mit CSDB-Anleihepreisen“"),
    DocumentedLink("GT_013", "SITS", "MiDi", VERKNUEPFT,
                   "gt_datsets Verwendung: „direkte Verknüpfung mit MiDi über Unternehmens-IDs“"),
    DocumentedLink("GT_013", "MiDi", "JANIS-Ustan", VERKNUEPFT,
                   "gt_datsets Verwendung: „Anbindung von USTAN über eine Bundesbank-Zuordnungstabelle“"),
    DocumentedLink("GT_013", "SITS", "JANIS-Ustan", VERKNUEPFT,
                   "gt_datsets Verwendung: „über eine Mapping-Tabelle mit SITS/MiDi verbunden“"),
    DocumentedLink("GT_015", "BAKIS-M", "JANIS-Ustan", VERKNUEPFT,
                   "gt_datsets Verwendung: „mit den Kreditregisterdaten aus MIO verknüpft“"),
    DocumentedLink("GT_011", "BOP-HH", "BOP-F", NICHT_VERKNUEPFT,
                   "gt_datsets Verwendung: „keine personenbezogene Verknüpfung beider Panels“"),
    DocumentedLink("GT_017", "PHF", "BOP-HH", NICHT_VERKNUEPFT,
                   "gt_datsets Prüfhinweis: „Kein personenbezogener Join mit BOP-HH“"),
)
