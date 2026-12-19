"""Kompatibilitätsengine: dokumentierte Verknüpfungsmöglichkeiten mit NetworkX.

Graphmodell (ungerichtet, aus `datasets.json` + `mapping.json`):
- Knoten `ds:<Kürzel>`  (Datensatz)       – Attribut kind="dataset"
- Knoten `id:<Name>`    (Identifikator)   – Attribut kind="identifier"
- Kante  ds–id          (Datensatz nutzt Identifikator)     – kind="uses"
- Kante  id–id          (dokumentierte Mapping-Tabelle)     – kind="mapping"

Pfade werden nur über Identifikator-Knoten geführt. Datensatz-Knoten sind nie Zwischenstationen
eines Paarpfades: Eine Kette über einen dritten Datensatz entsteht erst auf Mengenebene (Join-Plan).

Aussagegrenzen (Sprachregeln des Projekts):
- Eine Kante belegt nur „es existiert eine dokumentierte Mapping-Tabelle“, nicht Match Rate oder Qualität.
- „Keine dokumentierte Verknüpfung erkannt“ heißt nicht „nicht kombinierbar“.
- Längere Ketten sind nicht unmöglich, werden aber als zusätzliche Komplexität/mögliche Verluste ausgewiesen
  (GES-002, Aussage des Gesprächspartners; hier nicht quantifizierbar).
- Tatsächliche Beobachtungsüberschneidung, Match Rate und Join-Verlust sind „nicht geprüft“ (keine Rohdaten).
"""

from __future__ import annotations

from itertools import combinations

import networkx as nx

from backend.core.catalog import Catalog, Dataset

from ..models.requirements import RequirementProfile
from ..models.results import (
    Check, GraphEdge, GraphNode, GraphView, JoinStep, LinkInfo, LinkPath, PairInfo, PathNode, Status,
)
from . import metadata_checks as mc

MAX_PATHS = 3
MAX_CHAIN_FOR_NOTE = 2

LABEL_DIRECT = "Direkt verknüpfbar (gemeinsamer Identifikator, dokumentiert)"
LABEL_INDIRECT = "Indirekt verknüpfbar (dokumentierte Mapping-Tabelle[n])"
LABEL_NONE = "Keine dokumentierte Verknüpfung erkannt"

EMPIRICAL_UNKNOWN = (
    "Nicht geprüft: Match Rate, Join-Verlust, Anteil fehlender Identifikatoren und tatsächliche "
    "Beobachtungsüberschneidung (keine Rohdaten; laut GES-002/INT-001 meist nicht veröffentlicht)."
)


def ds_node(abbr: str) -> str:
    return f"ds:{abbr}"


def id_node(name: str) -> str:
    return f"id:{name}"


class CompatibilityEngine:
    def __init__(self, catalog: Catalog):
        self.catalog = catalog
        self.graph = nx.Graph()
        for d in catalog.datasets:
            self.graph.add_node(ds_node(d.abbreviation), kind="dataset", label=d.abbreviation)
            for ident in d.identifiers:
                self.graph.add_node(id_node(ident), kind="identifier", label=ident)
                self.graph.add_edge(ds_node(d.abbreviation), id_node(ident), kind="uses")
        for a, targets in catalog.graph.adj.items():
            self.graph.add_node(id_node(a), kind="identifier", label=a)
            for b in targets:
                self.graph.add_node(id_node(b), kind="identifier", label=b)
                self.graph.add_edge(id_node(a), id_node(b), kind="mapping")
        mapping_edges = [(u, v) for u, v, k in self.graph.edges(data="kind") if k == "mapping"]
        self.mapping_graph = self.graph.edge_subgraph(mapping_edges).copy() if mapping_edges else nx.Graph()

    # ------------------------------------------------------------------ Ebene 1: Verknüpfung
    def link(self, a: Dataset, b: Dataset) -> LinkInfo:
        notes: list[str] = []
        ia, ib = set(a.identifiers), set(b.identifiers)
        shared = sorted(ia & ib)
        if shared:
            if not set(a.identifier_availabilities) & set(b.identifier_availabilities):
                notes.append(
                    f"Gemeinsamer Identifikator, aber keine gemeinsame Form dokumentiert "
                    f"({a.abbreviation}: {'/'.join(a.identifier_availabilities) or 'unbekannt'}; "
                    f"{b.abbreviation}: {'/'.join(b.identifier_availabilities) or 'unbekannt'}). "
                    "Ob anonymisierte und Original-IDs verknüpfbar sind, ist anhand der Metadaten nicht beurteilbar.")
            notes.append("Ein gemeinsamer Identifikator ist eine dokumentierte Möglichkeit; Überdeckung und "
                         "fehlende ID-Anteile sind unbekannt.")
            paths = [self._path([ds_node(a.abbreviation), id_node(i), ds_node(b.abbreviation)], 0) for i in shared]
            return LinkInfo(kind="direct", label=LABEL_DIRECT, mapping_steps=0, shared_identifiers=shared,
                            paths=paths[:MAX_PATHS], notes=notes)

        if not ia or not ib:
            leer = [d.abbreviation for d in (a, b) if not d.identifiers]
            notes.append(f"Für {' und '.join(leer)} sind im Katalog keine Identifikatoren dokumentiert. Das bedeutet "
                         "nicht, dass keine Kombination möglich ist (z. B. über Hilfsmerkmale wie Region/Branche oder "
                         "Record Linkage); sie ist anhand der Metadaten nur nicht erkennbar.")
            return LinkInfo(kind="none", label=LABEL_NONE, mapping_steps=None, shared_identifiers=[],
                            paths=[], notes=notes)

        best: list[list[str]] = []
        best_len: int | None = None
        for x in sorted(ia):
            for y in sorted(ib):
                nx_, ny_ = id_node(x), id_node(y)
                if nx_ not in self.mapping_graph or ny_ not in self.mapping_graph:
                    continue
                if not nx.has_path(self.mapping_graph, nx_, ny_):
                    continue
                for p in nx.all_shortest_paths(self.mapping_graph, nx_, ny_):
                    length = len(p) - 1
                    if best_len is None or length < best_len:
                        best, best_len = [p], length
                    elif length == best_len and p not in best:
                        best.append(p)
                    if len(best) > 20:
                        break
        if best_len is not None:
            if best_len == 1:
                notes.append("Eine Mapping-Tabelle ist dokumentiert; ihre Qualität und Match Rate sind unbekannt.")
            else:
                notes.append(
                    f"Nur über {best_len} aufeinanderfolgende Mapping-Tabellen dokumentiert. Laut GES-002 steigt mit "
                    "der Kettenlänge der erwartete Informationsverlust (Aussage des Gesprächspartners; hier nicht "
                    "quantifizierbar).")
            paths = [self._path([ds_node(a.abbreviation), *p, ds_node(b.abbreviation)], best_len)
                     for p in sorted(best)[:MAX_PATHS]]
            return LinkInfo(kind="indirect", label=LABEL_INDIRECT, mapping_steps=best_len, shared_identifiers=[],
                            paths=paths, notes=notes)

        no_map = sorted((ia | ib) - self.catalog.graph.nodes)
        if no_map:
            notes.append(f"Identifikator(en) ohne Eintrag in mapping.json: {', '.join(no_map)}. Eine Mapping-Tabelle "
                         "ist nicht dokumentiert (nicht: nicht vorhanden).")
        notes.append(f"Zwischen {', '.join(sorted(ia))} ({a.abbreviation}) und {', '.join(sorted(ib))} "
                     f"({b.abbreviation}) ist in mapping.json kein Pfad dokumentiert.")
        return LinkInfo(kind="none", label=LABEL_NONE, mapping_steps=None, shared_identifiers=[],
                        paths=[], notes=notes)

    def _path(self, node_ids: list[str], steps: int) -> LinkPath:
        nodes = [PathNode(kind=self.graph.nodes[n]["kind"], id=n, label=self.graph.nodes[n]["label"])
                 for n in node_ids]
        idents = [n.label for n in nodes if n.kind == "identifier"]
        if steps == 0:
            desc = f"{nodes[0].label} und {nodes[-1].label} nutzen denselben Identifikator {idents[0]}."
        else:
            desc = (f"{nodes[0].label} ({idents[0]}) → " + " → ".join(f"Mapping {x}–{y}" for x, y in zip(idents, idents[1:]))
                    + f" → {nodes[-1].label} ({idents[-1]}).")
        return LinkPath(nodes=nodes, mapping_steps=steps, description=desc)

    # ------------------------------------------------------------------ Ebene 2: Paar
    def pair(self, a: str, b: str, profile: RequirementProfile, assume_open: bool = False) -> PairInfo:
        da, db = self.catalog[a], self.catalog[b]
        time_chk, _ = mc.time_check([da.time, db.time], profile.time_period, assume_open, "Gemeinsamer Zeitraum")
        checks = [time_chk, mc.pair_frequency_check(da, db), mc.pair_unit_check(da, db),
                  Check(key="geography", label="Räumliche Abdeckung", status=Status.UNKNOWN,
                        detail="Der Katalog enthält kein Feld zur räumlichen Abdeckung; Kompatibilität nicht "
                               "beurteilbar."),
                  Check(key="empirical", label="Tatsächliche Verknüpfung / Überschneidung",
                        status=Status.UNKNOWN, detail=EMPIRICAL_UNKNOWN)]
        return PairInfo(a=a, b=b, link=self.link(da, db), checks=checks)

    # ------------------------------------------------------------------ Mengen
    def join_plan(self, members: list[str], pairs: list[PairInfo]) -> tuple[list[JoinStep], list[list[str]]]:
        """Minimaler Verknüpfungsplan (Spannbaum über dokumentierte Paarverknüpfungen, Gewicht = Mapping-Schritte).

        Rückgabe: (Schritte, Zusammenhangskomponenten der Mitglieder).
        """
        g = nx.Graph()
        g.add_nodes_from(members)
        for p in pairs:
            if p.link.mapping_steps is not None:
                g.add_edge(p.a, p.b, weight=p.link.mapping_steps)
        tree = nx.minimum_spanning_tree(g, weight="weight")
        steps = [JoinStep(a=u, b=v, mapping_steps=d["weight"]) for u, v, d in
                 sorted(tree.edges(data=True), key=lambda e: (e[2]["weight"], e[0], e[1]))]
        comps = [sorted(c) for c in nx.connected_components(g)]
        return steps, comps

    def set_checks(self, members: list[str], profile: RequirementProfile, assume_open: bool, linked: bool = True) -> list[Check]:
        spans = [self.catalog[m].time for m in members]
        label = "Gemeinsamer Zeitraum" if (len(members) > 1 and linked) else "Zeitliche Abdeckung"
        time_chk, _ = mc.time_check(spans, profile.time_period, assume_open, label=label, linked=linked)
        return [time_chk]

    def graph_view(self, members: list[str], pairs: list[PairInfo], plan: list[JoinStep]) -> GraphView:
        """Teilgraph für die Anzeige: Mitglieder, genutzte Identifikatoren und Mapping-Kanten der Pfade."""
        nodes: dict[str, GraphNode] = {}
        edges: dict[tuple[str, str, str], GraphEdge] = {}

        def add_node(n: str) -> None:
            if n not in nodes:
                nodes[n] = GraphNode(id=n, label=self.graph.nodes[n]["label"], kind=self.graph.nodes[n]["kind"])

        for m in members:
            add_node(ds_node(m))
        used = {(s.a, s.b) for s in plan} | {(s.b, s.a) for s in plan}
        for p in pairs:
            if (p.a, p.b) not in used or not p.link.paths:
                continue
            path = p.link.paths[0].nodes
            for n in path:
                add_node(n.id)
            for u, v in zip(path, path[1:]):
                key = tuple(sorted((u.id, v.id)))
                kind = self.graph.edges[u.id, v.id]["kind"]
                edges[(key[0], key[1], kind)] = GraphEdge(source=u.id, target=v.id, kind=kind)
        return GraphView(nodes=list(nodes.values()), edges=list(edges.values()))

    @staticmethod
    def candidate_pairs(members: list[str]) -> list[tuple[str, str]]:
        return list(combinations(members, 2))
