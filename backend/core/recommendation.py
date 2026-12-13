"""Hilfsfunktion: im Katalog praktisch nicht unterscheidbare Datensätze (aus den Metadaten abgeleitet)."""

from __future__ import annotations

from .catalog import Catalog


def find_indistinguishable(catalog: Catalog) -> list[tuple[str, str]]:
    """Paare mit identischer Periodizität, Kategorie, Identifikatoren und Zeitraum.

    Die Teilbestände (`parts`) müssen identisch sein oder bei einem Datensatz eine Teilmenge
    des anderen bilden (z. B. BISTA-MOF ⊂ BISTA-DOM).
    """
    paare = []
    ds = catalog.datasets
    for i, a in enumerate(ds):
        for b in ds[i + 1:]:
            pa = {p.get("abbreviation") for p in a.parts}
            pb = {p.get("abbreviation") for p in b.parts}
            if (a.periodicity == b.periodicity and a.category == b.category
                    and sorted(a.identifiers) == sorted(b.identifiers)
                    and a.time == b.time and (pa <= pb or pb <= pa)):
                paare.append((a.abbreviation, b.abbreviation))
    return paare
