"""Laden und Normalisieren von `datasets.json` und `mapping.json`.

Grundsätze:
- Keine erfundenen Metadaten: Fehlende Felder bleiben None bzw. "unbekannt".
- `end_year` fehlt = Endzeitpunkt NICHT DOKUMENTIERT. Das ist nicht gleichbedeutend
  mit „laufende Reihe“. Der Katalog enthält keine explizite Laufend-Markierung.
  Eine Laufend-Annahme ist nur als ausdrückliche, abschaltbare Annahme möglich
  (siehe `backend/services/metadata_checks.py`).
- `mapping.json` ist eine ungerichtete Kantenliste zwischen Identifikatoren.
  Eine Kante bedeutet „es existiert eine Mapping-Tabelle“, nicht „Verknüpfung
  erfolgreich“ und nicht „hohe Match Rate“.
"""

from __future__ import annotations

import json
from collections import deque
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

PFLICHTFELDER = (
    "abbreviation",
    "name",
    "periodicity",
    "start_year",
    "identifiers",
    "identifier_availabilities",
    "accessType",
    "containsPersonalInformation",
    "category",
    "availableTo",
)

END_DOKUMENTIERT = "Ende im Katalog dokumentiert"
END_NICHT_DOKUMENTIERT = "Ende im Katalog nicht dokumentiert"


class CatalogError(ValueError):
    """Fehler beim Laden oder Validieren der Katalogdateien."""


@dataclass(frozen=True)
class TimeSpan:
    """Dokumentierter Zeitraum auf Jahresebene.

    `end_year` ist None, wenn der Katalog kein Ende angibt. Ob die Reihe dann
    läuft oder abgebrochen wurde, ist unbekannt.
    """

    start_year: int
    end_year: int | None
    start_detail: str  # z. B. "Monat 9" / "Quartal 1" / ""
    end_detail: str

    @property
    def end_status(self) -> str:
        return END_DOKUMENTIERT if self.end_year is not None else END_NICHT_DOKUMENTIERT

    def describe(self) -> str:
        start = f"{self.start_year}" + (f" ({self.start_detail})" if self.start_detail else "")
        if self.end_year is None:
            return f"ab {start}, Ende nicht dokumentiert"
        end = f"{self.end_year}" + (f" ({self.end_detail})" if self.end_detail else "")
        return f"{start} bis {end}"


@dataclass
class Dataset:
    abbreviation: str
    name: str
    periodicity: str
    time: TimeSpan
    identifiers: list[str]
    identifier_availabilities: list[str]
    access_type: str
    available_to: str
    contains_personal_information: bool
    category: str
    required_registration: list[str] | None  # None = Angabe fehlt/null
    url: str | None
    parts: list[dict[str, str]]
    raw: dict[str, Any] = field(repr=False, default_factory=dict)

    @property
    def search_text(self) -> str:
        """Textgrundlage der Suche: nur Felder aus dem Katalog."""
        teile = [self.abbreviation, self.name, self.category]
        for p in self.parts:
            teile.append(p.get("abbreviation", ""))
            teile.append(p.get("description", ""))
        return " ".join(t for t in teile if t)


def _detail(raw: dict[str, Any], prefix: str) -> str:
    teile = []
    if raw.get(f"{prefix}_quartal") is not None:
        teile.append(f"Quartal {raw[f'{prefix}_quartal']}")
    if raw.get(f"{prefix}_month") is not None:
        teile.append(f"Monat {raw[f'{prefix}_month']}")
    return ", ".join(teile)


def _parse_dataset(raw: dict[str, Any]) -> Dataset:
    fehlend = [k for k in PFLICHTFELDER if k not in raw]
    if fehlend:
        raise CatalogError(f"Datensatz {raw.get('abbreviation', '?')}: Pflichtfelder fehlen: {fehlend}")
    start = raw["start_year"]
    ende = raw.get("end_year")
    if not isinstance(start, int) or (ende is not None and not isinstance(ende, int)):
        raise CatalogError(f"Datensatz {raw['abbreviation']}: start_year/end_year müssen Ganzzahlen sein")
    if ende is not None and ende < start:
        raise CatalogError(f"Datensatz {raw['abbreviation']}: end_year < start_year")
    reg = raw.get("requiredRegistration")
    return Dataset(
        abbreviation=raw["abbreviation"],
        name=raw["name"],
        periodicity=raw["periodicity"],
        time=TimeSpan(start, ende, _detail(raw, "start"), _detail(raw, "end")),
        identifiers=list(raw["identifiers"]),
        identifier_availabilities=list(raw["identifier_availabilities"]),
        access_type=raw["accessType"],
        available_to=raw["availableTo"],
        contains_personal_information=bool(raw["containsPersonalInformation"]),
        category=raw["category"],
        required_registration=list(reg) if isinstance(reg, list) else None,
        url=raw.get("url"),
        parts=[dict(p) for p in raw.get("parts", [])],
        raw=raw,
    )


class IdentifierGraph:
    """Ungerichteter Graph der dokumentierten Mapping-Tabellen zwischen Identifikatoren."""

    def __init__(self, edges: list[list[str]]):
        self.adj: dict[str, set[str]] = {}
        for edge in edges:
            if not isinstance(edge, list) or len(edge) != 2:
                raise CatalogError(f"Ungültige Mapping-Kante: {edge!r}")
            a, b = edge
            self.adj.setdefault(a, set()).add(b)
            self.adj.setdefault(b, set()).add(a)  # beide Richtungen

    @property
    def nodes(self) -> set[str]:
        return set(self.adj)

    def has_edge(self, a: str, b: str) -> bool:
        return b in self.adj.get(a, set())

    def shortest_paths(self, start: str, ziel: str, limit: int = 5) -> list[list[str]]:
        """Alle kürzesten Pfade (max. `limit`) zwischen zwei Identifikatoren."""
        if start not in self.adj or ziel not in self.adj:
            return []
        if start == ziel:
            return [[start]]
        dist = {start: 0}
        eltern: dict[str, list[str]] = {start: []}
        queue = deque([start])
        while queue:
            n = queue.popleft()
            for m in sorted(self.adj[n]):
                if m not in dist:
                    dist[m] = dist[n] + 1
                    eltern[m] = [n]
                    queue.append(m)
                elif dist[m] == dist[n] + 1:
                    eltern[m].append(n)
        if ziel not in dist:
            return []
        pfade: list[list[str]] = []

        def rekonstruiere(knoten: str, suffix: list[str]) -> None:
            if len(pfade) >= limit:
                return
            if knoten == start:
                pfade.append([start] + suffix)
                return
            for p in eltern[knoten]:
                rekonstruiere(p, [knoten] + suffix)

        rekonstruiere(ziel, [])
        return pfade


class Catalog:
    def __init__(self, datasets: list[Dataset], graph: IdentifierGraph):
        keys = [d.abbreviation for d in datasets]
        if len(set(keys)) != len(keys):
            raise CatalogError("abbreviation ist nicht eindeutig")
        self.datasets = datasets
        self.by_id = {d.abbreviation: d for d in datasets}
        self.graph = graph

    def __getitem__(self, abbreviation: str) -> Dataset:
        return self.by_id[abbreviation]

    @property
    def catalog_identifiers(self) -> set[str]:
        return {i for d in self.datasets for i in d.identifiers}

    def identifiers_without_mapping(self) -> set[str]:
        """Katalog-Identifikatoren ohne jede Mapping-Kante (z. B. ISIN, SYSNR)."""
        return self.catalog_identifiers - self.graph.nodes

    def categories(self) -> list[str]:
        return sorted({d.category for d in self.datasets})

    def periodicities(self) -> list[str]:
        return sorted({d.periodicity for d in self.datasets})


def load_catalog(datasets_path: str | Path, mapping_path: str | Path) -> Catalog:
    try:
        raw_ds = json.loads(Path(datasets_path).read_text(encoding="utf-8"))
        raw_map = json.loads(Path(mapping_path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise CatalogError(f"Katalogdatei nicht lesbar: {exc}") from exc
    if not isinstance(raw_ds, list) or not isinstance(raw_map, list):
        raise CatalogError("datasets.json und mapping.json müssen Listen sein")
    return Catalog([_parse_dataset(r) for r in raw_ds], IdentifierGraph(raw_map))
