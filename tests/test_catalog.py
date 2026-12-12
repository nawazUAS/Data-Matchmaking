"""Katalog laden, Pflichtfelder, Mapping-Graph (ungerichtet), fehlendes end_year."""

from __future__ import annotations

import json

import pytest

from backend.core.catalog import (
    END_DOKUMENTIERT,
    END_NICHT_DOKUMENTIERT,
    CatalogError,
    IdentifierGraph,
    load_catalog,
)
from tests.conftest import DATASETS, MAPPING, raw_dataset


def test_real_catalog_has_34_datasets_and_44_edges(catalog):
    assert len(catalog.datasets) == 34
    assert sum(len(v) for v in catalog.graph.adj.values()) == 2 * 44


def test_missing_required_field_raises(make_catalog):
    kaputt = raw_dataset("X")
    del kaputt["category"]
    with pytest.raises(CatalogError, match="Pflichtfelder"):
        make_catalog([kaputt])


def test_duplicate_abbreviation_raises(make_catalog):
    with pytest.raises(CatalogError, match="eindeutig"):
        make_catalog([raw_dataset("A"), raw_dataset("A")])


def test_end_before_start_raises(make_catalog):
    with pytest.raises(CatalogError, match="end_year"):
        make_catalog([raw_dataset("A", start_year=2010, end_year=2005)])


def test_unreadable_or_invalid_files_raise(tmp_path):
    with pytest.raises(CatalogError):
        load_catalog(tmp_path / "gibt_es_nicht.json", MAPPING)
    schlecht = tmp_path / "schlecht.json"
    schlecht.write_text("{kein json", encoding="utf-8")
    with pytest.raises(CatalogError):
        load_catalog(schlecht, MAPPING)
    kein_array = tmp_path / "objekt.json"
    kein_array.write_text(json.dumps({"a": 1}), encoding="utf-8")
    with pytest.raises(CatalogError):
        load_catalog(kein_array, MAPPING)


def test_invalid_mapping_edge_raises():
    with pytest.raises(CatalogError):
        IdentifierGraph([["A", "B", "C"]])


def test_optional_fields_may_be_missing(make_catalog):
    cat = make_catalog([raw_dataset("A")])
    d = cat["A"]
    assert d.time.end_year is None
    assert d.url is None
    assert d.parts == []
    assert d.required_registration is None


def test_missing_end_year_is_not_documented_not_ongoing(catalog):
    ts = catalog["BAKIS-M"].time  # laut Katalog ohne end_year
    assert ts.end_year is None
    assert ts.end_status == END_NICHT_DOKUMENTIERT
    assert "Ende nicht dokumentiert" in ts.describe()
    assert "laufend" not in ts.describe().lower()
    assert catalog["AnaCredit"].time.end_status == END_DOKUMENTIERT


def test_quarter_instead_of_month_is_kept_as_detail(make_catalog):
    cat = make_catalog([raw_dataset("A", start_quartal=2, end_year=2010, end_month=5)])
    assert cat["A"].time.start_detail == "Quartal 2"
    assert cat["A"].time.end_detail == "Monat 5"


def test_required_registration_null_is_none(make_catalog):
    cat = make_catalog([raw_dataset("A", requiredRegistration=None)])
    assert cat["A"].required_registration is None


def test_join_key_is_case_sensitive_with_spaces(catalog):
    assert "SHS-Base plus" in catalog.by_id
    assert "shs-base plus" not in catalog.by_id


def test_mapping_is_undirected(catalog):
    g = catalog.graph
    for a, nachbarn in g.adj.items():
        for b in nachbarn:
            assert g.has_edge(b, a)


def test_baid_only_connected_via_riad(catalog):
    assert catalog.graph.adj["BAID"] == {"RIAD"}
    assert catalog.graph.shortest_paths("BAID", "RIAD") == [["BAID", "RIAD"]]


def test_identifiers_only_in_catalog_or_only_in_mapping(catalog):
    ohne = catalog.identifiers_without_mapping()
    assert {"SYSNR", "ISIN", "PATSTAT_CD"} <= ohne
    nur_mapping = catalog.graph.nodes - catalog.catalog_identifiers
    assert {"BVD_CD", "DE_BAKISN_CD", "EUTL_ID", "SCHUFA_ID"} <= nur_mapping


def test_shortest_paths_edge_cases():
    g = IdentifierGraph([["A", "B"], ["B", "C"], ["A", "D"], ["D", "C"], ["X", "Y"]])
    assert g.shortest_paths("A", "A") == [["A"]]
    assert sorted(g.shortest_paths("A", "C")) == [["A", "B", "C"], ["A", "D", "C"]]
    assert g.shortest_paths("A", "X") == []
    assert g.shortest_paths("A", "gibt_es_nicht") == []


def test_six_datasets_without_identifiers(catalog):
    ohne = {d.abbreviation for d in catalog.datasets if not d.identifiers}
    assert ohne == {"BAKIS-M", "BAKIS-W", "PHF", "FLS", "BOP-HH", "RWI-GEO-RED"}


def test_data_files_are_valid_json():
    assert isinstance(json.loads(DATASETS.read_text(encoding="utf-8")), list)
