"""Gemeinsame Fixtures. Die Tests lesen den echten Katalog (nur lesend)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from matchmaking.catalog import load_catalog  # noqa: E402
from matchmaking.search import Searcher  # noqa: E402

DATASETS = ROOT / "data" / "datasets.json"
MAPPING = ROOT / "data" / "mapping.json"
GROUND_TRUTH = ROOT / "data" / "Ground_Truth.xlsx"


@pytest.fixture(scope="session")
def catalog():
    return load_catalog(DATASETS, MAPPING)


@pytest.fixture(scope="session")
def searcher(catalog):
    return Searcher(catalog)


@pytest.fixture
def make_catalog(tmp_path):
    """Baut einen Mini-Katalog aus Datensatz-Dicts und Mapping-Kanten."""

    def _make(datasets: list[dict], edges: list[list[str]] | None = None):
        d = tmp_path / "datasets.json"
        m = tmp_path / "mapping.json"
        d.write_text(json.dumps(datasets), encoding="utf-8")
        m.write_text(json.dumps(edges or []), encoding="utf-8")
        return load_catalog(d, m)

    return _make


def raw_dataset(abbr: str, **overrides) -> dict:
    """Minimaler gültiger Datensatz (alle Pflichtfelder)."""
    base = {
        "abbreviation": abbr, "name": f"{abbr} Testdatensatz", "periodicity": "Annual",
        "start_year": 2000, "identifiers": [], "identifier_availabilities": [],
        "accessType": "Onsite", "containsPersonalInformation": False,
        "category": "Bank", "availableTo": "All",
    }
    base.update(overrides)
    return base
