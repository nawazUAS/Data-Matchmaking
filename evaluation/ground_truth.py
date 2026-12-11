"""Ground-Truth-Zugriff für die Evaluation (rein lesend).

Strikte Trennung (Schutz vor Data Leakage):
- `load_case_inputs()` liefert NUR die Eingabefelder, die auch ein Nutzer hätte:
  GT_ID, Vorhabeninput, Forschungsfrageinput, Zeitraum, Forschungsgegenstand.
  Die Spalten „Paper“ und „Wer prüft“ werden verworfen.
- `load_references()` liefert NUR die Zielgrößen (Soll-/Neutral-/Externe Datensätze).
  Die Spalten „Verwendung“, „Prüfhinweis“ und alle anderen Blätter
  (gt_evidence, gt_used_dataset, gt_all_for_prompt) werden nicht gelesen.
- Das Paket `matchmaking` importiert nichts aus `evaluation` (per Test abgesichert).
- Die Ground-Truth-Datei wird nie geschrieben.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from .xlsx_reader import read_sheets

SHEET_CASES = "gt_cases"
SHEET_DATASETS = "gt_datsets"  # (sic) Tippfehler im Original, nicht korrigieren

STATUS_BESTAETIGT = "Bestätigt (Katalog)"
STATUS_OFFEN = "Katalogzuordnung offen"
STATUS_VARIANTE_OFFEN = "Nutzung bestätigt – Katalogvariante offen"
STATUS_EXTERN = "Externe Quelle"

# Eine Katalogvariante ist offen, wenn das Paper „BISTA“ nennt: DOM oder MOF.
BISTA_VARIANTEN = frozenset({"BISTA-DOM", "BISTA-MOF"})

INPUT_COLUMNS = {
    "GT_ID": "gt_id",
    "Vorhabeninput": "vorhaben",
    "Forschungsfrageinput": "frage",
    "Zeitraum": "zeitraum",
    "Forschungsgegenstand": "gegenstand",
}


@dataclass(frozen=True)
class CaseInput:
    """Alles, was das System für einen Testfall sehen darf."""

    gt_id: str
    vorhaben: str
    frage: str
    zeitraum: str
    gegenstand: str


@dataclass(frozen=True)
class Reference:
    """Referenz für einen Testfall. Wird nie an das System übergeben."""

    gt_id: str
    soll: frozenset[str]  # Status „Bestätigt (Katalog)“
    neutral: frozenset[str]  # Katalogvarianten offen: weder Treffer noch Fehlvorschlag
    extern: tuple[str, ...]  # EXT-/PAPER-Zeilen ohne Katalogbezug (nicht auffindbar)
    rows: tuple[tuple[str, str], ...] = field(default=())  # (Dataset_ID, Status) zur Nachvollziehbarkeit


def _rows_to_dicts(rows: list[list[str]], columns: dict[str, str]) -> list[dict[str, str]]:
    kopf = rows[0]
    idx = {name: kopf.index(name) for name in columns}
    out = []
    for r in rows[1:]:
        werte = {key: (r[idx[name]] if idx[name] < len(r) else "") for name, key in columns.items()}
        if werte["gt_id"].startswith("GT_"):
            out.append(werte)
    return out


def load_case_inputs(path: str | Path) -> list[CaseInput]:
    rows = read_sheets(path, {SHEET_CASES})[SHEET_CASES]
    return [CaseInput(**d) for d in _rows_to_dicts(rows, INPUT_COLUMNS)]


def load_references(path: str | Path, catalog_ids: set[str]) -> dict[str, Reference]:
    rows = read_sheets(path, {SHEET_DATASETS})[SHEET_DATASETS]
    spalten = {"GT_ID": "gt_id", "Dataset_ID": "dataset", "Zuordnungsstatus": "status"}
    per_case: dict[str, list[tuple[str, str]]] = {}
    for d in _rows_to_dicts(rows, spalten):
        per_case.setdefault(d["gt_id"], []).append((d["dataset"], d["status"]))
    refs: dict[str, Reference] = {}
    for gt_id, eintraege in per_case.items():
        soll: set[str] = set()
        neutral: set[str] = set()
        extern: list[str] = []
        for dataset, status in eintraege:
            if status == STATUS_BESTAETIGT:
                if dataset not in catalog_ids:
                    raise ValueError(f"{gt_id}: bestätigter Datensatz {dataset!r} nicht im Katalog")
                soll.add(dataset)
            elif status in (STATUS_OFFEN, STATUS_VARIANTE_OFFEN):
                if dataset in catalog_ids:
                    neutral.add(dataset)
                elif dataset == "PAPER-BISTA":
                    neutral |= BISTA_VARIANTEN
                else:
                    extern.append(dataset)
            elif status == STATUS_EXTERN:
                extern.append(dataset)
            else:
                raise ValueError(f"{gt_id}: unbekannter Zuordnungsstatus {status!r}")
        refs[gt_id] = Reference(gt_id, frozenset(soll), frozenset(neutral - soll), tuple(extern),
                                tuple(eintraege))
    return refs
