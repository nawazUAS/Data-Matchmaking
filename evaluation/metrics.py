"""Evaluationsmetriken (reine Funktionen, ohne Abhängigkeit zum System).

Wertungsregeln (aus der Ground-Truth-Struktur abgeleitet):
- Soll-Treffer: nur Datensätze mit Status „Bestätigt (Katalog)“.
- Neutral: Katalogvarianten, die laut Ground Truth offen sind (z. B. BISTA-DOM/-MOF bei
  „PAPER-BISTA“). Sie zählen weder als Treffer noch als Fehlvorschlag und werden aus
  dem Ranking entfernt, bevor Precision/Recall berechnet werden.
- Externe Quellen (EXT-/PAPER-) liegen außerhalb des Katalogs und sind für das System
  nicht auffindbar. Sie gehen nicht in die Metriken ein.
- Fälle ohne Soll-Treffer (z. B. GT_007) sind nicht wertbar.

Precision und F1 sind nur eingeschränkt aussagekräftig: Die Ground Truth enthält nur
die im Paper genannten Datensätze. Zusätzliche Vorschläge können fachlich sinnvoll sein
(Counterfactual-Problem, INT-001). Precision/F1 sind daher als konservative untere
Schranke zu lesen, nicht als Fehlerrate.
"""

from __future__ import annotations

from dataclasses import dataclass


def effective_ranking(ranking: list[str], soll: frozenset[str], neutral: frozenset[str]) -> list[str]:
    """Entfernt neutrale (offene Varianten) aus dem Ranking, Soll-Treffer bleiben immer erhalten."""
    return [d for d in ranking if d in soll or d not in neutral]


@dataclass(frozen=True)
class CaseMetrics:
    k: int
    tp: int
    recall: float
    precision: float
    f1: float
    hit: bool  # mindestens ein Soll-Treffer
    full: bool  # alle Soll-Treffer in den ersten k


def metrics_at_k(ranking: list[str], soll: frozenset[str], k: int) -> CaseMetrics:
    if not soll:
        raise ValueError("Fall ohne Soll-Treffer ist nicht wertbar")
    top = ranking[:k]
    tp = sum(1 for d in top if d in soll)
    recall = tp / len(soll)
    precision = tp / len(top) if top else 0.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) else 0.0
    return CaseMetrics(k, tp, recall, precision, f1, tp > 0, tp == len(soll))


def reciprocal_rank(ranking: list[str], soll: frozenset[str]) -> float:
    for i, d in enumerate(ranking, start=1):
        if d in soll:
            return 1.0 / i
    return 0.0


def first_hit_rank(ranking: list[str], soll: frozenset[str]) -> int | None:
    for i, d in enumerate(ranking, start=1):
        if d in soll:
            return i
    return None


def mean(values: list[float]) -> float:
    return sum(values) / len(values) if values else float("nan")
