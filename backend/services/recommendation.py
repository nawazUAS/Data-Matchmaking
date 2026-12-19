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
    Check,
    Combination,
    CompatibilitySummary,
    DatasetCard,
    EmpiricalEvidence,
    FurtherDataset,
    GraphNode,
    GraphView,
    Member,
    RecommendationResponse,
    Status,
    SuitabilitySummary,
)
from . import metadata_checks as mc
from .compatibility_engine import EMPIRICAL_UNKNOWN, CompatibilityEngine, ds_node
from .dataset_search import DatasetSearch
from .metadata_checks import FREQ_RANK, STATUS_SEVERITY

HINT_DECISION = (
    "Diese Ausgabe ist eine Entscheidungsunterstützung auf Basis der Katalog-Metadaten. "
    "Die finale Auswahl der Datengrundlage trifft der Forschende."
)
HINT_LINK = (
    "Eine dokumentierte Verknüpfungsmöglichkeit ist keine nachgewiesene Verknüpfung: Es wurden keine "
    "Rohdaten verknüpft und keine Match Rates berechnet."
)
HINT_NONE = (
    "Fehlende dokumentierte Verknüpfungen bedeuten nicht, dass eine Kombination grundsätzlich unmöglich "
    "ist (z. B. über Hilfsmerkmale oder Record Linkage); sie ist nur anhand der Metadaten nicht erkennbar."
)

_LINK_ORDER = {"direct": 0, "indirect": 1, "none": 2}
_TIME_ORDER = {
    Status.OK: 0,
    Status.LIMITED: 1,
    Status.UNKNOWN: 2,
    Status.NOT_EVALUATED: 2,
    Status.CONFLICT: 3,
}
LETTERS = "ABCDEFGHIJ"


class RecommendationService:
    def __init__(self, search: DatasetSearch, engine: CompatibilityEngine):
        self.search = search
        self.engine = engine
        self.catalog = search.catalog
        self._twins = {tuple(sorted(p)) for p in find_indistinguishable(self.catalog)}

    def recommend(
        self,
        profile: RequirementProfile,
        filters: SearchFilters | None = None,
        options: RecommendOptions | None = None,
    ) -> RecommendationResponse:
        filters = filters or SearchFilters()
        options = options or RecommendOptions()
        outcome = self.search.search(
            profile, filters, limit=options.top_datasets, method=options.search_method
        )
        cards = {c.abbreviation: c for c in outcome.cards}
        ids = [c.abbreviation for c in outcome.cards]

        primary, alts, linked = self._combinations(
            ids, cards, profile, filters, options
        )
        combos = ([primary] if primary else []) + alts
        in_combo = {m.abbreviation for c in combos for m in c.members}
        further = [
            self._further(cards[a], a in linked) for a in ids if a not in in_combo
        ]

        caveats = [HINT_DECISION, HINT_LINK, HINT_NONE]
        if filters.assume_open_end_ongoing:
            caveats.append(
                "Annahme aktiv: Datensätze ohne end_year gelten als laufend (im Katalog nicht belegt)."
            )
        for a, b in sorted(self._twins):
            if a in cards or b in cards:
                caveats.append(
                    f"{a} und {b} sind anhand der Katalog-Metadaten nicht unterscheidbar; die Wahl der "
                    "Variante ist aus den Metadaten nicht entscheidbar. Sie werden nicht miteinander kombiniert."
                )
        if outcome.excluded:
            caveats.append(
                f"{len(outcome.excluded)} Datensatz/Datensätze wurden durch Filter ausgeschlossen "
                "(Gründe siehe Liste)."
            )
        if primary is None and outcome.cards:
            caveats.append(
                "Unter den gefundenen Datensätzen wurde keine Kombination mit dokumentierter "
                "Verknüpfungsmöglichkeit erkannt. Die Datensätze können einzeln relevant bleiben."
            )

        unknowns = [
            "Variablenverfügbarkeit, Füllgrad und Population je Datensatz sind im Katalog nicht dokumentiert.",
            "Räumliche Abdeckung ist im Katalog nicht als Feld dokumentiert.",
            EMPIRICAL_UNKNOWN,
        ] + [
            q.question for q in profile.open_questions if not profile.is_known(q.field)
        ]
        return RecommendationResponse(
            search_mode=outcome.mode,
            query_terms=outcome.query_terms,
            datasets=outcome.cards,
            excluded=outcome.excluded,
            primary_recommendation=primary,
            alternatives=alts,
            combinations=combos,
            further_datasets=further,
            caveats=caveats,
            unknowns=unknowns,
            notices=outcome.notices,
        )

    # ------------------------------------------------------------------ Kombinationen
    def _combinations(
        self,
        ids: list[str],
        cards: dict[str, DatasetCard],
        profile: RequirementProfile,
        filters: SearchFilters,
        options: RecommendOptions,
    ) -> tuple[Combination | None, list[Combination], set[str]]:
        pair_cache: dict[tuple[str, str], object] = {}

        def pair(a: str, b: str):
            if (a, b) not in pair_cache:
                pair_cache[(a, b)] = self.engine.pair(
                    a, b, profile, filters.assume_open_end_ongoing
                )
            return pair_cache[(a, b)]

        candidates: list[tuple[tuple, Combination]] = []
        linked: set[str] = set()

        def compat_order(combo: Combination) -> tuple[int, int]:
            if combo.recommendation_type == "single":
                return (0, 0)
            if combo.kind == "direct":
                return (1, 0)
            if combo.kind == "indirect":
                steps = (
                    combo.max_mapping_steps
                    if combo.max_mapping_steps is not None
                    else 1
                )
                return (2, steps)
            return (3, 0)

        for size in range(options.min_set_size, options.max_set_size + 1):
            if size == 1:
                for m in ids:
                    checks = self.engine.set_checks(
                        [m], profile, filters.assume_open_end_ongoing, linked=True
                    )
                    time_status = checks[0].status
                    if time_status == Status.CONFLICT:
                        continue
                    single = self._build_single(m, checks, cards[m], profile)
                    if single is None:
                        continue

                    covered_count = len(cards[m].covers)
                    # Priorisierung Einzeldatensatz:
                    # 1. Informationsabdeckung (-covered_count)
                    # 2. Komplementarität (0 = in sich konsistent)
                    # 3. Zeitliche Eignung (OK < LIMITED < UNKNOWN)
                    # 4. Saubere Kompatibilitätsordnung (0, 0: eigenständig, kein Join)
                    # 5. Mengengröße (1: Parzimonie / Occam's Razor)
                    # 6. Suchrang
                    key = (
                        -covered_count,
                        0,
                        _TIME_ORDER[time_status],
                        compat_order(single),
                        1,
                        cards[m].rank,
                        (m,),
                    )
                    candidates.append((key, single))
            else:
                for members in combinations(ids, size):
                    if any(
                        tuple(sorted(p)) in self._twins
                        for p in combinations(members, 2)
                    ):
                        continue
                    pairs = [pair(a, b) for a, b in combinations(members, 2)]
                    plan, comps = self.engine.join_plan(list(members), pairs)
                    is_connected = len(comps) == 1

                    checks = self.engine.set_checks(
                        list(members),
                        profile,
                        filters.assume_open_end_ongoing,
                        linked=is_connected,
                    )
                    time_status = checks[0].status
                    if time_status == Status.CONFLICT:
                        continue

                    all_covers = set().union(*(cards[m].covers for m in members))
                    covered_count = len(all_covers)
                    complementary = self._complementary(members, cards)

                    roles_present = {r.role for m in members for r in cards[m].roles}
                    has_comp_roles = (
                        "dependent" in roles_present and "explanatory" in roles_present
                    )

                    if is_connected:
                        linked.update(members)
                        max_steps = max((s.mapping_steps for s in plan), default=0)
                    else:
                        # Fall E: Unverbundene Kombination (kind="none").
                        # Nur bilden, wenn inhaltlich komplementär (komplementäre Rollen oder
                        # Abdeckung unterschiedlicher Informationsbedarfe).
                        member_covers = [set(cards[m].covers) for m in members]
                        distinct_covers = len(all_covers) > 0 and any(
                            all_covers - c for c in member_covers
                        )
                        if not (has_comp_roles or (complementary and distinct_covers)):
                            continue
                        max_steps = None

                    combo = self._build(
                        members,
                        pairs,
                        plan,
                        max_steps,
                        checks,
                        cards,
                        profile,
                        is_connected=is_connected,
                    )
                    if combo is None:
                        continue

                    key = (
                        -covered_count,
                        0 if has_comp_roles else (0 if complementary else 1),
                        _TIME_ORDER[time_status],
                        compat_order(combo),
                        len(members),
                        sum(cards[m].rank for m in members),
                        members,
                    )
                    candidates.append((key, combo))

        candidates.sort(key=lambda kc: kc[0])
        chosen: list[Combination] = []
        seen: set[frozenset[str]] = set()

        max_allowed = min(options.max_combinations, 1 + options.max_alternatives)
        for _, combo in candidates:
            ms = frozenset(m.abbreviation for m in combo.members)
            if ms in seen:
                continue

            # Multidimensionale Dominanz- und Redundanzprüfung:
            # Ein Kandidat wird nur dann übersprungen, wenn ein bereits gewählter Kandidat s
            # ihn in allen Dimensionen (Abdeckung, Zeit, Frequenz) dominiert oder eine echte Teilmenge
            # ohne jeden zusätzlichen Nutzen ist.
            is_dominated = False
            for prev in chosen:
                if self._strictly_dominates(prev, combo, cards):
                    is_dominated = True
                    break

            if is_dominated:
                continue

            seen.add(ms)
            chosen.append(combo)
            if len(chosen) >= max_allowed:
                break

        if chosen:
            primary = chosen[0]
            primary.id = "combo-primary"
            primary.is_primary = True

            if primary.recommendation_type == "single":
                primary.title = f"Hauptempfehlung – {primary.members[0].abbreviation}"
            else:
                primary.title = f"Hauptempfehlung – {primary.kind_label}"

            total_n = len(profile.required_information)
            cov_n = len(primary.covered_needs)
            if primary.recommendation_type == "single":
                if total_n > 0 and cov_n == total_n:
                    lead_reason = (
                        f"Als Hauptempfehlung priorisiert: Deckt alle {total_n} dokumentierten Informationsbedarfe "
                        "der Forschungsfrage eigenständig ab (keine Verknüpfung mit weiteren Datensätzen erforderlich)."
                    )
                elif total_n > 0 and cov_n > 0:
                    lead_reason = (
                        f"Als Hauptempfehlung priorisiert: Deckt {cov_n} von {total_n} dokumentierten Informationsbedarfen "
                        f"eigenständig ab ({len(primary.uncovered_needs)} Bedarf/Bedarfe offen)."
                    )
                elif total_n > 0:
                    lead_reason = (
                        "Als Hauptempfehlung priorisiert: Bietet die höchste Relevanz als Einzeldatensatz "
                        "(spezifische Bedarfsabdeckung anhand der Metadaten nicht gesichert belegbar)."
                    )
                else:
                    lead_reason = "Als Hauptempfehlung priorisiert: Zentraler Einzeldatensatz für die Forschungsfrage."
            elif primary.kind == "none":
                if total_n > 0 and cov_n == total_n:
                    lead_reason = (
                        f"Als Hauptempfehlung priorisiert: Deckt alle {total_n} dokumentierten Informationsbedarfe "
                        "der Forschungsfrage ab (separate Nutzung/keine dokumentierte Identifier-Verknüpfung)."
                    )
                elif total_n > 0 and cov_n > 0:
                    lead_reason = (
                        f"Als Hauptempfehlung priorisiert: Führt {cov_n} von {total_n} dokumentierten Informationsbedarfen "
                        f"zusammen ({len(primary.uncovered_needs)} Bedarf/Bedarfe offen; separate Nutzung/keine dokumentierte Identifier-Verknüpfung)."
                    )
                else:
                    lead_reason = "Als Hauptempfehlung priorisiert: Führt die zentralen Datensätze der Forschungsfrage zusammen (separate Nutzung/keine dokumentierte Identifier-Verknüpfung)."
            else:
                if total_n > 0 and cov_n == total_n:
                    lead_reason = (
                        f"Als Hauptempfehlung priorisiert: Deckt alle {total_n} dokumentierten Informationsbedarfe "
                        "der Forschungsfrage bei dokumentierter Verknüpfbarkeit ab."
                    )
                elif total_n > 0 and cov_n > 0:
                    lead_reason = (
                        f"Als Hauptempfehlung priorisiert: Führt {cov_n} von {total_n} dokumentierten Informationsbedarfen "
                        f"bei dokumentierter Verknüpfbarkeit zusammen ({len(primary.uncovered_needs)} Bedarf/Bedarfe offen)."
                    )
                elif total_n > 0:
                    lead_reason = (
                        "Als Hauptempfehlung priorisiert: Bietet die höchste Relevanz bei dokumentierter Verknüpfbarkeit "
                        "(spezifische Bedarfsabdeckung anhand der Metadaten nicht gesichert belegbar)."
                    )
                else:
                    lead_reason = "Als Hauptempfehlung priorisiert: Führt die zentralen Datensätze der Forschungsfrage bei dokumentierter Verknüpfbarkeit zusammen."
            primary.reasons.insert(0, lead_reason)

            alternatives = chosen[1:]
            for i, alt in enumerate(alternatives):
                alt.id = f"combo-alt-{i + 1}"
                alt.is_primary = False
                if alt.recommendation_type == "single":
                    alt.title = (
                        f"Alternative {LETTERS[i]} – {alt.members[0].abbreviation}"
                    )
                else:
                    alt.title = f"Alternative {LETTERS[i]} – {alt.kind_label}"
        else:
            primary = None
            alternatives = []

        return primary, alternatives, linked

    def _strictly_dominates(
        self, a: Combination, b: Combination, cards: dict[str, DatasetCard]
    ) -> bool:
        """Prüft multidimensionale Dominanz (P0.2).

        Kandidat a dominiert b, wenn:
        - a alle Bedarfe von b abdeckt (b_covers <= a_covers),
        - a eine echte Teilmenge von b ist und b keine signifikant besseren Zeit-/Frequenzeigenschaften bietet,
        - oder a in allen Metadaten mindestens gleich gut und in der Parzimonie strikt besser ist.
        """
        a_mem = frozenset(m.abbreviation for m in a.members)
        b_mem = frozenset(m.abbreviation for m in b.members)

        if a_mem == b_mem:
            return True

        a_covers = set(a.covered_needs)
        b_covers = set(b.covered_needs)

        # Wenn b Bedarfe abdeckt, die a nicht abdeckt, dominiert a b keinesfalls!
        if not (b_covers <= a_covers):
            return False

        # Prüfe Zeit- und Frequenzeigenschaften
        a_time_status = a.checks[0].status if a.checks else Status.OK
        b_time_status = b.checks[0].status if b.checks else Status.OK
        a_better_or_equal_time = (
            STATUS_SEVERITY[a_time_status] <= STATUS_SEVERITY[b_time_status]
        )

        a_freq_rank = max(
            (FREQ_RANK.get(self.catalog[m].periodicity, 99) for m in a_mem), default=99
        )
        b_freq_rank = max(
            (FREQ_RANK.get(self.catalog[m].periodicity, 99) for m in b_mem), default=99
        )
        a_better_or_equal_freq = a_freq_rank <= b_freq_rank

        # Wenn a eine echte Teilmenge von b ist und b keinen Zeit- oder Frequenzvorteil hat:
        if a_mem < b_mem and a_better_or_equal_time and a_better_or_equal_freq:
            return True

        # Wenn a und b gleiche Abdeckung haben, a kleiner ist und a bei Zeit/Frequenz nicht schlechter ist:
        if (
            a_covers == b_covers
            and len(a_mem) < len(b_mem)
            and a_better_or_equal_time
            and a_better_or_equal_freq
        ):
            # Ausnahme: b ist verbunden, a ist unverbunden -> b bietet Verknüpfungsvorteil, daher keine Dominanz durch a
            return not (a.kind == "none" and b.kind in ("direct", "indirect"))

        return False

    @staticmethod
    def _complementary(members: tuple[str, ...], cards: dict[str, DatasetCard]) -> bool:
        if len(members) == 2:
            a, b = members
            if (
                cards[a].covers == cards[b].covers
                and cards[a].category == cards[b].category
            ):
                return False
        roles_present = {r.role for m in members for r in cards[m].roles}
        if "dependent" in roles_present and "explanatory" in roles_present:
            roles_per_member = [{r.role for r in cards[m].roles} for m in members]
            if any(
                roles_per_member[i] != roles_per_member[j]
                for i in range(len(roles_per_member))
                for j in range(i + 1, len(roles_per_member))
            ):
                return True
        covers = [set(cards[m].covers) for m in members]
        if (
            len(covers) >= 2
            and all(covers)
            and any(
                covers[i] != covers[j]
                for i in range(len(covers))
                for j in range(i + 1, len(covers))
            )
        ):
            return True
        return len({cards[m].category for m in members}) > 1

    def _build_single(
        self,
        abbr: str,
        checks: list[Check],
        card: DatasetCard,
        profile: RequirementProfile,
    ) -> Combination | None:
        mem = [
            Member(
                abbreviation=abbr, name=card.name, covers=card.covers, roles=card.roles
            )
        ]
        all_required_needs = [need.text for need in profile.required_information]
        covered = sorted(set(card.covers))
        uncovered = [need for need in all_required_needs if need not in covered]

        if not all_required_needs:
            coverage_status = "Bedarfsabdeckung nicht beurteilbar (keine spezifischen Bedarfe im Profil)"
        elif len(covered) == len(all_required_needs):
            coverage_status = f"Vollständige Abdeckung ({len(covered)} von {len(all_required_needs)} Informationsbedarfen)"
        elif len(covered) > 0:
            coverage_status = f"Teilweise Abdeckung ({len(covered)} von {len(all_required_needs)} Informationsbedarfen)"
        else:
            coverage_status = f"Geringe / nicht belegte Abdeckung (0 von {len(all_required_needs)} Informationsbedarfen)"

        reasons: list[str] = [
            f"{abbr} ist als eigenständiger Datensatz für diese Fragestellung geeignet; es ist keine Verknüpfung mit weiteren Datenquellen erforderlich (keine Join-Verluste)."
        ]
        if all_required_needs:
            reasons.append(f"Informationsabdeckung: {coverage_status}.")
        if covered:
            reasons.append(
                f"Beitrag zum Datenbedarf: Deckt voraussichtlich {', '.join(covered)} ab."
            )
        reasons.append(
            f"Kategorie: {card.category} · Periodizität: {card.periodicity}."
        )
        reasons.append(checks[0].detail)

        limitations: list[str] = []
        if uncovered:
            limitations.append(
                f"Offene Informationsbedarfe (nicht durch diesen Datensatz belegt): {', '.join(uncovered)}."
            )
        if checks[0].status in (Status.LIMITED, Status.UNKNOWN, Status.CONFLICT):
            limitations.append(f"{checks[0].label}: {checks[0].detail}")
        limitations = list(dict.fromkeys(limitations))

        unknowns = [
            EMPIRICAL_UNKNOWN,
            "Geografische Kompatibilität: im Katalog nicht dokumentiert.",
        ]
        d = self.catalog[abbr]
        if d.time.end_year is None:
            unknowns.append(
                f"{abbr}: Ende des Zeitraums im Katalog nicht dokumentiert."
            )
        if not d.identifiers:
            unknowns.append(f"{abbr}: keine Identifikatoren im Katalog dokumentiert.")

        graph = GraphView(
            nodes=[GraphNode(id=ds_node(abbr), label=abbr, kind="dataset")], edges=[]
        )

        time_chk = checks[0]
        freq_chk = mc.frequency_check(d, profile.frequency)
        unit_chk = mc.unit_check(d, profile)

        suitability = SuitabilitySummary(
            covered_needs=covered,
            uncovered_needs=uncovered,
            coverage_status=coverage_status,
            time_status=time_chk.status,
            time_label=time_chk.label,
            time_detail=time_chk.detail,
            periodicity_status=freq_chk.status,
            periodicity_detail=freq_chk.detail,
            unit_status=unit_chk.status,
            unit_detail=unit_chk.detail,
            unit_is_heuristic=True,
        )
        compatibility = CompatibilitySummary(
            link_kind="single",
            link_label="Einzeldatensatz",
            mapping_steps=None,
            shared_identifiers=[],
            join_plan=[],
            empirical_evidence=EmpiricalEvidence.NOT_TESTED,
            empirical_detail="Einzelner Datensatz; keine technische Verknüpfung mit weiteren Datenquellen erforderlich.",
        )

        return Combination(
            id="",
            title="",
            recommendation_type="single",
            kind="none",
            kind_label="Einzeldatensatz",
            members=mem,
            connectivity="Einzelner Datensatz; keine technische Verknüpfung mit weiteren Datenquellen erforderlich.",
            join_plan=[],
            max_mapping_steps=None,
            pairs=[],
            checks=checks,
            reasons=reasons,
            limitations=limitations,
            unknowns=unknowns,
            graph=graph,
            covered_needs=covered,
            uncovered_needs=uncovered,
            coverage_status=coverage_status,
            suitability=suitability,
            compatibility=compatibility,
        )

    def _build(
        self,
        members: tuple[str, ...],
        pairs,
        plan,
        max_steps: int | None,
        checks: list[Check],
        cards: dict[str, DatasetCard],
        profile: RequirementProfile,
        is_connected: bool = True,
    ) -> Combination | None:
        if is_connected:
            kind = "direct" if (max_steps == 0) else "indirect"
            kind_label = (
                "direkte Verknüpfung" if kind == "direct" else "indirekte Verknüpfung"
            )
            if len(members) > 2:
                kind_label += f" ({len(members)} Datensätze)"
            connectivity = (
                "Dokumentierte Verknüpfungsmöglichkeit zwischen beiden Datensätzen erkannt."
                if len(members) == 2
                else f"Alle {len(members)} Datensätze sind über dokumentierte Verknüpfungen verbunden."
            )
        else:
            kind = "none"
            kind_label = f"Keine dokumentierte Verknüpfung ({len(members)} Datensätze)"
            connectivity = (
                "Keine dokumentierte Verknüpfungsmöglichkeit anhand der Metadaten erkannt; "
                "gemeinsame Nutzung z. B. als getrennte Stichproben oder über externe Merkmale denkbar."
                if len(members) == 2
                else f"Für die {len(members)} Datensätze ist keine gemeinsame Verknüpfung dokumentiert."
            )

        mem = [
            Member(
                abbreviation=m,
                name=cards[m].name,
                covers=cards[m].covers,
                roles=cards[m].roles,
            )
            for m in members
        ]

        # Bedarfe des Anforderungsprofils
        all_required_needs = [need.text for need in profile.required_information]
        covered_by_combo = sorted({cov for m in members for cov in cards[m].covers})
        uncovered = [
            need for need in all_required_needs if need not in covered_by_combo
        ]

        if not all_required_needs:
            coverage_status = "Bedarfsabdeckung nicht beurteilbar (keine spezifischen Bedarfe im Profil)"
        elif len(covered_by_combo) == len(all_required_needs):
            coverage_status = f"Vollständige Abdeckung ({len(covered_by_combo)} von {len(all_required_needs)} Informationsbedarfen)"
        elif len(covered_by_combo) > 0:
            coverage_status = f"Teilweise Abdeckung ({len(covered_by_combo)} von {len(all_required_needs)} Informationsbedarfen)"
        else:
            coverage_status = f"Geringe / nicht belegte Abdeckung (0 von {len(all_required_needs)} Informationsbedarfen)"

        reasons: list[str] = []
        if is_connected:
            for p in pairs:
                if p.link.kind == "direct":
                    reasons.append(
                        f"{p.a} und {p.b} teilen den Identifikator {', '.join(p.link.shared_identifiers)}."
                    )
                elif p.link.kind == "indirect":
                    reasons.append(
                        f"{p.a} und {p.b} sind über {p.link.mapping_steps} dokumentierte "
                        f"Mapping-Tabelle(n) verbunden: {p.link.paths[0].description}"
                    )
            if len(members) > 2:
                reasons.append(
                    "Alle Datensätze sind über dokumentierte Verknüpfungen verbunden "
                    "(ggf. über Zwischendatensätze)."
                )
        else:
            reasons.append(
                f"Inhaltlich komplementäre Datensätze ({', '.join(members)}), die unterschiedliche Aspekte der Forschungsfrage abdecken."
            )

        if all_required_needs:
            reasons.append(f"Informationsabdeckung: {coverage_status}.")
        covered = [
            f"{m}: {', '.join(cards[m].covers)}" for m in members if cards[m].covers
        ]
        if covered:
            reasons.append(
                "Beitrag zum Datenbedarf (Textindiz): " + "; ".join(covered) + "."
            )
        cats = sorted({cards[m].category for m in members})
        if len(cats) > 1:
            reasons.append(f"Ergänzende Perspektiven: {', '.join(cats)}.")
        reasons.append(checks[0].detail)

        limitations: list[str] = []
        if not is_connected:
            limitations.append(
                "Keine dokumentierte Verknüpfungsmöglichkeit anhand der Metadaten erkannt: Eine Zusammenführung auf Beobachtungsebene ist im Katalog nicht belegt."
            )
        if uncovered:
            limitations.append(
                f"Offene Informationsbedarfe (nicht durch diese Kombination belegt): {', '.join(uncovered)}."
            )
        for p in pairs:
            if p.link.kind != "none":
                limitations += [
                    n
                    for n in p.link.notes
                    if "Qualität" in n
                    or "Kettenlänge" in n
                    or "Form" in n
                    or "Informationsverlust" in n
                ]
            for c in p.checks:
                if c.key in ("periodicity", "unit") and c.status in (
                    Status.LIMITED,
                    Status.CONFLICT,
                    Status.UNKNOWN,
                ):
                    limitations.append(f"{c.label}: {c.detail}")
        if checks[0].status in (Status.LIMITED, Status.UNKNOWN, Status.CONFLICT):
            limitations.append(f"{checks[0].label}: {checks[0].detail}")
        if max_steps and max_steps >= 2:
            limitations.append(
                f"Der Pfad benötigt {max_steps} Mapping-Schritte; jeder Zwischenschritt kann "
                "Beobachtungen und Genauigkeit kosten (nicht quantifizierbar)."
            )
        limitations = list(dict.fromkeys(limitations))

        unknowns = [
            EMPIRICAL_UNKNOWN,
            "Geografische Kompatibilität: im Katalog nicht dokumentiert.",
        ]
        for m in members:
            d = self.catalog[m]
            if d.time.end_year is None:
                unknowns.append(
                    f"{m}: Ende des Zeitraums im Katalog nicht dokumentiert."
                )
            if not d.identifiers:
                unknowns.append(f"{m}: keine Identifikatoren im Katalog dokumentiert.")
        all_checks = (
            checks + [c for p in pairs for c in p.checks if c.key == "empirical"][:1]
        )

        time_chk = checks[0]
        p_checks = [c for p in pairs for c in p.checks if c.key == "periodicity"]
        p_status = p_checks[0].status if p_checks else Status.OK
        p_detail = (
            p_checks[0].detail
            if p_checks
            else "Periodizität beider Datensätze kompatibel."
        )
        u_checks = [c for p in pairs for c in p.checks if c.key == "unit"]
        u_status = u_checks[0].status if u_checks else Status.OK
        u_detail = (
            u_checks[0].detail if u_checks else "Beobachtungseinheiten kompatibel."
        )

        suitability = SuitabilitySummary(
            covered_needs=covered_by_combo,
            uncovered_needs=uncovered,
            coverage_status=coverage_status,
            time_status=time_chk.status,
            time_label=time_chk.label,
            time_detail=time_chk.detail,
            periodicity_status=p_status,
            periodicity_detail=p_detail,
            unit_status=u_status,
            unit_detail=u_detail,
            unit_is_heuristic=True,
        )
        shared_ids = sorted(
            {ident for p in pairs for ident in p.link.shared_identifiers}
        )
        compatibility = CompatibilitySummary(
            link_kind=kind,
            link_label=kind_label,
            mapping_steps=max_steps if is_connected else None,
            shared_identifiers=shared_ids,
            join_plan=plan if is_connected else [],
            empirical_evidence=EmpiricalEvidence.NOT_TESTED,
            empirical_detail=EMPIRICAL_UNKNOWN,
        )

        return Combination(
            id="",
            title="",
            recommendation_type="combination",
            kind=kind,
            kind_label=kind_label,
            members=mem,
            connectivity=connectivity,
            join_plan=plan,
            max_mapping_steps=max_steps,
            pairs=pairs,
            checks=all_checks,
            reasons=reasons,
            limitations=limitations,
            unknowns=unknowns,
            graph=self.engine.graph_view(list(members), pairs, plan)
            if is_connected
            else self.engine.graph_view(list(members), [], []),
            covered_needs=covered_by_combo,
            uncovered_needs=uncovered,
            coverage_status=coverage_status,
            suitability=suitability,
            compatibility=compatibility,
        )

    # ------------------------------------------------------------------ Weitere Datensätze
    def _further(self, card: DatasetCard, has_link: bool) -> FurtherDataset:
        if has_link:
            reason = (
                "Thematisch passend; dokumentierte Verknüpfungen bestehen, der Datensatz erscheint aber in "
                "keiner der angezeigten Kombinationen (z. B. wegen Auswahlgrenze oder zeitlicher Einschränkung)."
            )
        else:
            reason = (
                "Thematisch passend, aber unter den gefundenen Datensätzen wurde keine dokumentierte "
                "Verknüpfung erkannt. Er ist deshalb nicht ausgeschlossen: eine Verknüpfung kann außerhalb "
                "der Metadaten möglich sein."
            )
        if card.keyword_rank is None and card.semantic_rank is not None:
            reason = (
                "Inhaltlich nah an der Fragestellung (semantische Suche). " + reason
            )
        return FurtherDataset(
            abbreviation=card.abbreviation, name=card.name, reason=reason
        )
