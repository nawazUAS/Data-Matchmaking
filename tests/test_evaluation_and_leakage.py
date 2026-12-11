"""Evaluation (Metriken, Neutralität, Wertbarkeit) und Leakage-Schutz."""

from __future__ import annotations

import ast
import hashlib
from dataclasses import fields
from pathlib import Path

import pytest

from evaluation.ground_truth import (
    BISTA_VARIANTEN,
    CaseInput,
    load_case_inputs,
    load_references,
)
from evaluation.metrics import (
    effective_ranking,
    first_hit_rank,
    mean,
    metrics_at_k,
    reciprocal_rank,
)
from evaluation.run_evaluation import mentions_dataset
from tests.conftest import GROUND_TRUTH, ROOT

MATCHMAKING_DIR = ROOT / "matchmaking"


# --------------------------------------------------------------------------- Metriken
def test_metrics_on_mini_example():
    ranking = ["A", "X", "B", "Y", "Z"]
    soll = frozenset({"A", "B", "C"})
    m3 = metrics_at_k(ranking, soll, 3)
    assert (m3.tp, m3.hit, m3.full) == (2, True, False)
    assert m3.recall == pytest.approx(2 / 3)
    assert m3.precision == pytest.approx(2 / 3)
    assert m3.f1 == pytest.approx(2 / 3)
    m1 = metrics_at_k(ranking, soll, 1)
    assert m1.recall == pytest.approx(1 / 3) and m1.precision == 1.0
    assert reciprocal_rank(ranking, soll) == 1.0
    assert reciprocal_rank(["X", "B"], soll) == 0.5
    assert reciprocal_rank(["X"], soll) == 0.0
    assert first_hit_rank(["X", "B"], soll) == 2 and first_hit_rank(["X"], soll) is None


def test_metrics_all_found_and_none_found():
    assert metrics_at_k(["A", "B"], frozenset({"A", "B"}), 2).full
    leer = metrics_at_k(["X", "Y"], frozenset({"A"}), 2)
    assert (leer.tp, leer.recall, leer.precision, leer.f1, leer.hit) == (0, 0.0, 0.0, 0.0, False)
    assert metrics_at_k([], frozenset({"A"}), 5).precision == 0.0


def test_case_without_reference_is_not_scorable():
    with pytest.raises(ValueError):
        metrics_at_k(["A"], frozenset(), 3)


def test_neutral_datasets_are_removed_from_ranking_but_never_hits():
    soll = frozenset({"A"})
    neutral = frozenset({"BISTA-DOM", "BISTA-MOF"})
    eff = effective_ranking(["BISTA-DOM", "X", "BISTA-MOF", "A"], soll, neutral)
    assert eff == ["X", "A"]
    assert metrics_at_k(eff, soll, 2).precision == 0.5  # nicht als Fehlvorschlag gezählt


def test_soll_hit_is_kept_even_if_also_neutral():
    assert effective_ranking(["A", "B"], frozenset({"A"}), frozenset({"A", "B"})) == ["A"] + []


def test_mean_empty_is_nan():
    assert mean([]) != mean([])  # NaN


# --------------------------------------------------------------------------- Ground-Truth-Regeln
@pytest.fixture(scope="module")
def refs(catalog):
    return load_references(GROUND_TRUTH, set(catalog.by_id))


def test_only_confirmed_catalog_rows_are_hits(refs):
    for r in refs.values():
        assert not any(s.startswith(("EXT-", "PAPER-")) for s in r.soll)


def test_counts_21_scorable_and_15_multi_dataset_cases(refs):
    assert len(refs) == 22
    assert sum(1 for r in refs.values() if r.soll) == 21
    mehrere = sorted(k for k, r in refs.items() if len(r.soll) >= 2)
    assert len(mehrere) == 15
    assert mehrere == ["GT_001", "GT_004", "GT_008", "GT_009", "GT_010", "GT_011", "GT_012", "GT_013",
                       "GT_014", "GT_015", "GT_016", "GT_017", "GT_019", "GT_020", "GT_022"]


def test_gt007_is_not_scorable(refs):
    assert refs["GT_007"].soll == frozenset()
    assert "AnaCredit" in refs["GT_007"].neutral


def test_paper_bista_is_neutral_and_not_hit(refs):
    r = refs["GT_005"]
    assert BISTA_VARIANTEN <= r.neutral
    assert not (BISTA_VARIANTEN & r.soll)
    assert all(e.startswith(("EXT-", "PAPER-")) for e in r.extern)


def test_ground_truth_file_is_unchanged_by_reading():
    vorher = hashlib.sha256(GROUND_TRUTH.read_bytes()).hexdigest()
    load_case_inputs(GROUND_TRUTH)
    assert hashlib.sha256(GROUND_TRUTH.read_bytes()).hexdigest() == vorher


# --------------------------------------------------------------------------- Leakage
def test_case_inputs_contain_only_input_fields():
    erlaubt = {"gt_id", "vorhaben", "frage", "zeitraum", "gegenstand"}
    assert {f.name for f in fields(CaseInput)} == erlaubt
    faelle = load_case_inputs(GROUND_TRUTH)
    assert len(faelle) == 22
    for f in faelle:
        assert set(vars(f)) == erlaubt


def test_case_inputs_do_not_expose_reference_or_link_columns():
    gesperrt = {"verwendung", "prüfhinweis", "pruefhinweis", "paper", "wer prüft", "dataset_id",
                "zuordnungsstatus", "soll", "evidence", "beleg"}
    namen = {f.name.lower() for f in fields(CaseInput)}
    assert not (namen & gesperrt)


def _imports(path: Path) -> set[str]:
    baum = ast.parse(path.read_text(encoding="utf-8"))
    namen: set[str] = set()
    for n in ast.walk(baum):
        if isinstance(n, ast.Import):
            namen |= {a.name for a in n.names}
        elif isinstance(n, ast.ImportFrom):
            namen.add(("." * n.level) + (n.module or ""))
    return namen


def test_matchmaking_package_does_not_import_evaluation():
    for py in MATCHMAKING_DIR.glob("*.py"):
        for name in _imports(py):
            assert not name.lstrip(".").startswith("evaluation"), f"{py.name} importiert {name}"


def test_app_does_not_import_evaluation():
    for name in _imports(ROOT / "app.py"):
        assert not name.startswith("evaluation")


def _code_without_docstrings(path: Path) -> str:
    """Quelltext ohne Docstrings und Kommentare (dort steht der ehrliche Vorbehalt zur Ground Truth)."""
    baum = ast.parse(path.read_text(encoding="utf-8"))
    for n in ast.walk(baum):
        if isinstance(n, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            erster = n.body[0] if n.body else None
            if isinstance(erster, ast.Expr) and isinstance(erster.value, ast.Constant) \
                    and isinstance(erster.value.value, str):
                n.body = n.body[1:] or [ast.Pass()]
    return ast.unparse(baum).lower()


def test_matchmaking_code_does_not_reference_ground_truth_files():
    for py in MATCHMAKING_DIR.glob("*.py"):
        code = _code_without_docstrings(py)
        assert "ground_truth" not in code, py.name
        assert ".xlsx" not in code, py.name
        assert "gt_datsets" not in code, py.name
        assert "openpyxl" not in code, py.name


def test_mentions_dataset_indicator(catalog):
    assert mentions_dataset("Wir nutzen AUSTA und SHS-Base plus.", catalog) == ["AUSTA", "SHS-Base plus"]
    assert mentions_dataset("Ein Idaho-Fall ohne Datensatz", catalog) == []
    assert mentions_dataset("Das ist die Frage ohne Kürzel", catalog) == []
