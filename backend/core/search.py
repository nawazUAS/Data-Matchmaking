"""Funktion 2a: Datensatzsuche (BM25-Baseline + strukturierte Filter).

BM25 ist hier selbst implementiert (ca. 40 Zeilen), weil das Paket `rank-bm25`
seit 2022 nicht mehr aktualisiert wurde (Pflegeregel in security.md).
Verwendet wird die Okapi-BM25-Formel mit nicht negativem IDF (Lucene-Variante).

Die Suche liefert nur einen Rang und einen Score pro Datensatz. Der Score wird
nirgends mit anderen Dimensionen zu einem Gesamtscore verrechnet.
"""

from __future__ import annotations

import math
from collections import Counter
from dataclasses import dataclass, field

from .catalog import Catalog, Dataset
from .question_analysis import tokenize

K1 = 1.5
B = 0.75


def normalize_token(t: str) -> str:
    """Sehr einfache Normalisierung: Kleinschreibung, Plural-s entfernen."""
    t = t.lower()
    if len(t) > 3 and t.endswith("s") and not t.endswith("ss"):
        t = t[:-1]
    return t


def _terms(text: str) -> list[str]:
    return [normalize_token(t) for t in tokenize(text)]


class BM25:
    def __init__(self, documents: list[list[str]], k1: float = K1, b: float = B):
        self.k1, self.b = k1, b
        self.docs = documents
        self.n = len(documents)
        self.tf = [Counter(d) for d in documents]
        self.dl = [len(d) for d in documents]
        self.avgdl = (sum(self.dl) / self.n) if self.n else 0.0
        df: Counter[str] = Counter()
        for c in self.tf:
            df.update(c.keys())
        self.idf = {t: math.log(1 + (self.n - n + 0.5) / (n + 0.5)) for t, n in df.items()}

    def score(self, query: list[str], index: int) -> float:
        s = 0.0
        tf, dl = self.tf[index], self.dl[index]
        for term, qf in Counter(query).items():
            f = tf.get(term, 0)
            if not f:
                continue
            denom = f + self.k1 * (1 - self.b + self.b * dl / self.avgdl)
            s += qf * self.idf[term] * f * (self.k1 + 1) / denom
        return s


@dataclass
class Filters:
    """Optionale strukturierte Filter. Leere Menge = kein Filter."""

    categories: set[str] = field(default_factory=set)
    periodicities: set[str] = field(default_factory=set)
    access_types: set[str] = field(default_factory=set)
    available_to: set[str] = field(default_factory=set)
    identifiers_any: set[str] = field(default_factory=set)  # mind. einer muss vorhanden sein

    def active(self) -> bool:
        return any((self.categories, self.periodicities, self.access_types,
                    self.available_to, self.identifiers_any))

    def exclusion_reason(self, d: Dataset) -> str | None:
        if self.categories and d.category not in self.categories:
            return f"Kategorie {d.category} nicht im Filter"
        if self.periodicities and d.periodicity not in self.periodicities:
            return f"Periodizität {d.periodicity} nicht im Filter"
        if self.access_types and d.access_type not in self.access_types:
            return f"Zugangsart {d.access_type} nicht im Filter"
        if self.available_to and d.available_to not in self.available_to:
            return f"availableTo={d.available_to} nicht im Filter"
        if self.identifiers_any and not (set(d.identifiers) & self.identifiers_any):
            return "Keiner der gewünschten Identifikatoren im Katalog dokumentiert"
        return None


@dataclass
class Hit:
    abbreviation: str
    score: float
    rank: int
    matched_terms: list[str]


@dataclass
class SearchResult:
    hits: list[Hit]  # nur Datensätze mit Score > 0, absteigend
    excluded: dict[str, str]  # per Filter ausgeschlossen: abbreviation -> Grund
    unmatched: list[str]  # Datensätze ohne Treffer (Score 0)
    query_terms: list[str]


class Searcher:
    def __init__(self, catalog: Catalog):
        self.catalog = catalog
        self.bm25 = BM25([_terms(d.search_text) for d in catalog.datasets])

    def search(self, query_terms: list[str], filters: Filters | None = None) -> SearchResult:
        filters = filters or Filters()
        q = [normalize_token(t) for t in query_terms]
        scored: list[tuple[float, int]] = []
        excluded: dict[str, str] = {}
        unmatched: list[str] = []
        for i, d in enumerate(self.catalog.datasets):
            grund = filters.exclusion_reason(d)
            if grund:
                excluded[d.abbreviation] = grund
                continue
            s = self.bm25.score(q, i)
            if s > 0:
                scored.append((s, i))
            else:
                unmatched.append(d.abbreviation)
        # Stabil: bei Gleichstand alphabetisch nach Kürzel (reproduzierbar)
        scored.sort(key=lambda x: (-x[0], self.catalog.datasets[x[1]].abbreviation))
        hits = []
        for rank, (s, i) in enumerate(scored, start=1):
            doc_terms = set(self.bm25.docs[i])
            hits.append(Hit(self.catalog.datasets[i].abbreviation, s, rank,
                            sorted({t for t in q if t in doc_terms})))
        return SearchResult(hits, excluded, unmatched, q)
