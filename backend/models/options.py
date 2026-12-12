"""Nutzerseitige Such- und Ausgabeoptionen (strukturierte Filter)."""

from __future__ import annotations

from typing import Annotated

from pydantic import BaseModel, Field, StringConstraints

Code = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=60)]


class SearchFilters(BaseModel):
    """Strukturierte Metadatenfilter. Leere Listen bedeuten: kein Filter."""

    # Datensätze mit dokumentiert fehlender zeitlicher Überschneidung werden ausgeblendet (aber aufgelistet).
    apply_time_filter: bool = True
    periodicities: list[Code] = Field(default_factory=list, max_length=8)
    identifiers_any: list[Code] = Field(default_factory=list, max_length=15)
    categories: list[Code] = Field(default_factory=list, max_length=8)
    # Ausdrückliche, abschaltbare Annahme: fehlendes end_year = laufende Reihe.
    assume_open_end_ongoing: bool = False


class RecommendOptions(BaseModel):
    top_datasets: int = Field(default=8, ge=3, le=15)
    max_combinations: int = Field(default=6, ge=1, le=10)
    max_set_size: int = Field(default=2, ge=2, le=3)
