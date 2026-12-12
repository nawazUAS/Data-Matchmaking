"""Recommendation Service: führt Suche und Kombinationserkennung zu überschaubaren Vorschlägen zusammen.

Kein Gesamtscore, keine „beste Kombination“. Die Reihenfolge der Vorschläge ist eine Anzeigehilfe
(Verknüpfungsart, Mapping-Schritte, zeitlicher Status, Komplementarität, Suchrang) und kein Qualitätsurteil.
Die Entscheidung über die Datengrundlage trifft der Forschende.

Es werden nur Kombinationen mit dokumentierter Verknüpfungsmöglichkeit und ohne dokumentierten zeitlichen
Widerspruch vorgeschlagen. Übrige relevante Datensätze erscheinen unter „Weitere relevante Datensätze“ und
sind damit ausdrücklich nicht ausgeschlossen.
"""

from __future__ import annotations

from itertools import combinations

from backend.core.recommendation import find_indistinguishable

from ..models.options import RecommendOptions, SearchFilters
from ..models.requirements import RequirementProfile
from ..models.results import (
    Check, Combination, DatasetCard, FurtherDataset, Member, RecommendationResponse, Status,
)
from . import metadata_checks as mc
from .compatibility_engine import EMPIRICAL_UNKNOWN, CompatibilityEngine
from .dataset_search import DatasetSearch

HINT_DECISION = ("Diese Ausgabe ist eine Entscheidungsunterstützung auf Basis der Katalog-Metadaten. "
                 "Die finale Auswahl der Datengrundlage trifft der Forschende.")
HINT_LINK = ("Eine dokumentierte Verknüpfungsmöglichkeit ist keine nachgewiesene Verknüpfung: Es wurden keine "
             "Rohdaten verknüpft und keine Match Rates berechnet.")
HINT_NONE = ("Fehlende dokumentierte Verknüpfungen bedeuten nicht, dass eine Kombination grundsätzlich unmöglich "
             "ist (z. B. über Hilfsmerkmale oder Record Linkage); sie ist nur anhand der Metadaten nicht erkennbar.")

_LINK_ORDER = {"direct": 0, "indirect": 1, "none": 2}
_TIME_ORDER = {Status.OK: 0, Status.LIMITED: 1, Status.UNKNOWN: 2, Status.NOT_EVALUATED: 2, Status.CONFLICT: 3}
LETTERS = "ABCDEFGHIJ"


class RecommendationService:
    def __init__(self, search: DatasetSearch, engine: CompatibilityEngine):
        self.search = search
        self.engine = engine
        self.catalog = search.catalog
        self._twins = {tuple(sorted(p)) for p in find_indistinguishable(self.catalog)}

    def recommend(self, profile: RequirementProfile, filters: SearchFilters | None = None,
                  options: RecommendOptions | None = None) -> RecommendationResponse:
        filters = filters or SearchFilters()
        options = options or RecommendOptions()
        outcome = self.search.search(profile, filters, limit=options.top_datasets, method=options.search_method)
        cards = {c.abbreviation: c for c in outcome.cards}
        ids = [c.abbreviation for c in outcome.cards]

        combos, linked = self._combinations(ids, cards, profile, filters, options)
        in_combo = {m.abbreviation for c in combos for m in c.members}
        further = [self._further(cards[a], a in linked) for a in ids if a not in in_combo]

        caveats = [HINT_DECISION, HINT_LINK, HINT_NONE]
        if filters.assume_open_end_ongoing:
            caveats.append("Annahme aktiv: Datensätze ohne end_year gelten als laufend (im Katalog nicht belegt).")
        for a, b in sorted(self._twins):
            if a in cards or b in cards:
                caveats.append(f"{a} und {b} sind anhand der Katalog-Metadaten nicht unterscheidbar; die Wahl der "
                               "Variante ist aus den Metadaten nicht entscheidbar. Sie werden nicht miteinander kombiniert.")
        if outcome.excluded:
            caveats.append(f"{len(outcome.excluded)} Datensatz/Datensätze wurden durch Filter ausgeschlossen "
                           "(Gründe siehe Liste).")
        if len(combos) == 0 and outcome.cards:
            caveats.append("Unter den gefundenen Datensätzen wurde keine Kombination mit dokumentierter "
                           "Verknüpfungsmöglichkeit erkannt. Die Datensätze können einzeln relevant bleiben.")

        unknowns = [
            "Variablenverfügbarkeit, Füllgrad und Population je Datensatz sind im Katalog nicht dokumentiert.",
            "Räumliche Abdeckung ist im Katalog nicht als Feld dokumentiert.",
            EMPIRICAL_UNKNOWN,
        ] + [q.question for q in profile.open_questions if not profile.is_known(q.field)]
        return RecommendationResponse(
            search_mode=outcome.mode, query_terms=outcome.query_terms, datasets=outcome.cards,
            excluded=outcome.excluded, combinations=combos, further_datasets=further,
            caveats=caveats, unknowns=unknowns, notices=outcome.notices)

    # ------------------------------------------------------------------ Kombinationen
    def _combinations(self, ids: list[str], cards: dict[str, DatasetCard], profile: RequirementProfile,
                      filters: SearchFilters, options: RecommendOptions) -> tuple[list[Combination], set[str]]:
        pair_cache: dict[tuple[str, str], object] = {}

        def pair(a: str, b: str):
            if (a, b) not in pair_cache:
                pair_cache[(a, b)] = self.engine.pair(a, b, profile, filters.assume_open_end_ongoing)
            return pair_cache[(a, b)]

        candidates: list[tuple[tuple, Combination]] = []
        linked: set[str] = set()
        for size in range(2, options.max_set_size + 1):
            for members in combinations(ids, size):
                if any(tuple(sorted(p)) in self._twins for p in combinations(members, 2)):
                    continue
                pairs = [pair(a, b) for a, b in combinations(members, 2)]
                plan, comps = self.engine.join_plan(list(members), pairs)
                if len(comps) != 1:
                    continue
                linked.update(members)
                checks = self.engine.set_checks(list(members), profile, filters.assume_open_end_ongoing)
                time_status = checks[0].status
                if time_status == Status.CONFLICT:
                    continue
                max_steps = max((s.mapping_steps for s in plan), default=0)
                combo = self._build(members, pairs, plan, max_steps, checks, cards, profile)
                if combo is None:
                    continue
                complementary = self._complementary(members, cards)
                key = (_LINK_ORDER[combo.kind], max_steps, not complementary, _TIME_ORDER[time_status],
                       len(members), sum(cards[m].rank for m in members), members)
                candidates.append((key, combo))
        candidates.sort(key=lambda kc: kc[0])
        chosen: list[Combination] = []
        seen: set[frozenset[str]] = set()
        for _, combo in candidates:
            ms = frozenset(m.abbreviation for m in combo.members)
            if ms in seen:
                continue
            # Eine größere Menge, die eine bereits gewählte kleinere nur um einen Datensatz ergänzt, wird nicht
            # zusätzlich gezeigt, damit die Auswahl überschaubar und nicht redundant bleibt.
            if any(s < ms for s in seen) and len(ms) > 2:
                continue
            seen.add(ms)
            chosen.append(combo)
            if len(chosen) >= options.max_combinations:
                break
        for i, c in enumerate(chosen):
            c.id = f"combo-{i + 1}"
            c.title = f"Kombination {LETTERS[i]} – {c.kind_label}"
        return chosen, linked

    @staticmethod
    def _complementary(members: tuple[str, ...], cards: dict[str, DatasetCard]) -> bool:
        covers = [set(cards[m].covers) for m in members]
        if all(covers) and set().union(*covers) - max(covers, key=len):
            return True
        return len({cards[m].category for m in members}) > 1

    def _build(self, members: tuple[str, ...], pairs, plan, max_steps: int, checks: list[Check],
               cards: dict[str, DatasetCard], profile: RequirementProfile) -> Combination | None:
        kind = "direct" if max_steps == 0 else "indirect"
        kind_label = "direkte Verknüpfung" if kind == "direct" else "indirekte Verknüpfung"
        if len(members) > 2:
            kind_label += f" ({len(members)} Datensätze)"
        mem = [Member(abbreviation=m, name=cards[m].name, covers=cards[m].covers, roles=cards[m].roles)
               for m in members]
        reasons: list[str] = []
        for p in pairs:
            if p.link.kind == "direct":
                reasons.append(f"{p.a} und {p.b} teilen den Identifikator {', '.join(p.link.shared_identifiers)}.")
            elif p.link.kind == "indirect":
                reasons.append(f"{p.a} und {p.b} sind über {p.link.mapping_steps} dokumentierte "
                               f"Mapping-Tabelle(n) verbunden: {p.link.paths[0].description}")
        if len(members) > 2:
            reasons.append("Alle Datensätze sind über dokumentierte Verknüpfungen verbunden "
                           "(ggf. über Zwischendatensätze).")
        covered = [f"{m}: {', '.join(cards[m].covers)}" for m in members if cards[m].covers]
        if covered:
            reasons.append("Beitrag zum Datenbedarf (Textindiz): " + "; ".join(covered) + ".")
        cats = sorted({cards[m].category for m in members})
        if len(cats) > 1:
            reasons.append(f"Ergänzende Perspektiven: {', '.join(cats)}.")
        reasons.append(checks[0].detail)

        limitations: list[str] = []
        for p in pairs:
            if p.link.kind != "none":
                limitations += [n for n in p.link.notes if "Qualität" in n or "Kettenlänge" in n or "Form" in n
                                or "Informationsverlust" in n]
            for c in p.checks:
                if c.key in ("periodicity", "unit") and c.status in (Status.LIMITED, Status.CONFLICT, Status.UNKNOWN):
                    limitations.append(f"{c.label}: {c.detail}")
        if checks[0].status in (Status.LIMITED, Status.UNKNOWN, Status.CONFLICT):
            limitations.append(f"{checks[0].label}: {checks[0].detail}")
        if max_steps >= 2:
            limitations.append(f"Der Pfad benötigt {max_steps} Mapping-Schritte; jeder Zwischenschritt kann "
                               "Beobachtungen und Genauigkeit kosten (nicht quantifizierbar).")
        limitations = list(dict.fromkeys(limitations))

        unknowns = [EMPIRICAL_UNKNOWN, "Geografische Kompatibilität: im Katalog nicht dokumentiert."]
        for m in members:
            d = self.catalog[m]
            if d.time.end_year is None:
                unknowns.append(f"{m}: Ende des Zeitraums im Katalog nicht dokumentiert.")
            if not d.identifiers:
                unknowns.append(f"{m}: keine Identifikatoren im Katalog dokumentiert.")
        all_checks = checks + [c for p in pairs for c in p.checks if c.key == "empirical"][:1]
        return Combination(
            id="", title="", kind=kind, kind_label=kind_label, members=mem,
            connectivity=("Dokumentierte Verknüpfungsmöglichkeit zwischen beiden Datensätzen erkannt."
                          if len(members) == 2 else
                          f"Alle {len(members)} Datensätze sind über dokumentierte Verknüpfungen verbunden."),
            join_plan=plan, max_mapping_steps=max_steps, pairs=pairs, checks=all_checks, reasons=reasons,
            limitations=limitations, unknowns=unknowns,
            graph=self.engine.graph_view(list(members), pairs, plan))

    # ------------------------------------------------------------------ Weitere Datensätze
    def _further(self, card: DatasetCard, has_link: bool) -> FurtherDataset:
        if has_link:
            reason = ("Thematisch passend; dokumentierte Verknüpfungen bestehen, der Datensatz erscheint aber in "
                      "keiner der angezeigten Kombinationen (z. B. wegen Auswahlgrenze oder zeitlicher Einschränkung).")
        else:
            reason = ("Thematisch passend, aber unter den gefundenen Datensätzen wurde keine dokumentierte "
                      "Verknüpfung erkannt. Er ist deshalb nicht ausgeschlossen: eine Verknüpfung kann außerhalb "
                      "der Metadaten möglich sein.")
        if card.keyword_rank is None and card.semantic_rank is not None:
            reason = "Inhaltlich nah an der Fragestellung (semantische Suche). " + reason
        return FurtherDataset(abbreviation=card.abbreviation, name=card.name, reason=reason)
