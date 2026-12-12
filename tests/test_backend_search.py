"""Hybride Suche: BM25, Embeddings (Fake), Fusion, Filter und fehlende Metadaten."""

from __future__ import annotations

import json

from backend.models.options import SearchFilters
from backend.models.requirements import (
    FrequencyRequirement, InformationNeed, Item, Periodicity, RequirementProfile, TimePeriod,
)
from backend.models.results import Status
from backend.services import metadata_checks as mc
from backend.services.dataset_search import DatasetSearch
from backend.services.embeddings import EmbeddingIndex, dataset_text
from backend.core.search import Searcher
from tests.conftest import raw_dataset


class FakeEmbedder:
    """Deterministisch: je Konzept eine Achse; Treffer, wenn Schlüsselwörter im Text stehen."""

    AXES = (("flood", "inundation", "hochwasser"), ("credit", "loan", "lending", "kredit"), ("securit", "isin"))

    def __init__(self):
        self.calls = 0

    def embed(self, texts):
        self.calls += 1
        out = []
        for t in texts:
            low = t.lower()
            out.append([1.0 if any(k in low for k in axis) else 0.0 for axis in self.AXES] + [0.01])
        return out


class BrokenEmbedder:
    def embed(self, texts):
        raise RuntimeError("boom sk-secret")


def profile(**kw) -> RequirementProfile:
    base = dict(research_question="Kredite und Hochwasser")
    base.update(kw)
    return RequirementProfile(**base)


def _search(catalog, embedder, tmp_path=None):
    index = EmbeddingIndex(catalog, embedder, "fake", tmp_path)
    return DatasetSearch(catalog, Searcher(catalog), index), index


# --------------------------------------------------------------------------- BM25 / Begriffe
def test_keyword_terms_drop_years_and_fillers(catalog):
    s, _ = _search(catalog, None)
    p = profile(research_question="Welchen Einfluss haben Kredite zwischen 2010 und 2020?")
    terms = s.build_keyword_terms(p)
    assert "2010" not in terms and "einfluss" not in terms and "zwischen" not in terms
    assert "credit" in terms  # Konzeptlexikon: deutsch -> englisch


def test_keywords_only_mode_is_reported(catalog):
    s, _ = _search(catalog, None)
    out = s.search(profile(research_question="Kredite von Banken"))
    assert out.mode == "keywords_only"
    assert any("Stichwortsuche" in n for n in out.notices)
    assert out.cards and all(c.found_by == ["keywords"] for c in out.cards)


def test_exact_abbreviation_is_found_by_keywords(catalog):
    s, _ = _search(catalog, None)
    out = s.search(profile(research_question="Auswertung mit MMSR"))
    assert out.cards[0].abbreviation == "MMSR"


# --------------------------------------------------------------------------- Embeddings
def test_hybrid_adds_semantic_hit_that_bm25_misses(make_catalog):
    cat = make_catalog([
        raw_dataset("FLD", name="Inundation events archive", category="Households"),
        raw_dataset("CRD", name="Loan register", category="Banks"),
    ])
    s, _ = _search(cat, FakeEmbedder())
    p = profile(research_question="Hochwasser", search_terms=["flood"])
    out = s.search(p)
    assert out.mode == "hybrid"
    flood = next(c for c in out.cards if c.abbreviation == "FLD")
    assert flood.found_by == ["semantic"] and flood.keyword_rank is None and flood.semantic_rank == 1
    assert any("semantischer Suche" in w for w in flood.why)


def test_fusion_ranks_items_found_by_both_methods_first(make_catalog):
    cat = make_catalog([
        raw_dataset("BOTH", name="Credit loan data"),
        raw_dataset("SEM", name="Lending panel"),
        raw_dataset("KW", name="Credit statistics"),
    ])
    s, _ = _search(cat, FakeEmbedder())
    out = s.search(profile(research_question="credit loan", search_terms=["credit", "loan"]))
    assert out.cards[0].abbreviation == "BOTH"
    assert set(out.cards[0].found_by) == {"keywords", "semantic"}


def test_embedding_failure_falls_back_to_bm25_with_notice(catalog):
    s, _ = _search(catalog, BrokenEmbedder())
    out = s.search(profile(research_question="Kredite von Banken"))
    assert out.mode == "keywords_only"
    assert any("nicht erreichbar" in n for n in out.notices)
    assert "sk-secret" not in json.dumps(out.notices)


def test_embedding_failure_uses_backoff_without_hammering_api(catalog):
    class Counting(BrokenEmbedder):
        calls = 0

        def embed(self, texts):
            Counting.calls += 1
            return super().embed(texts)

    s, _ = _search(catalog, Counting())
    p = profile(research_question="Kredite")
    s.search(p)
    s.search(p)
    assert Counting.calls == 1


def test_query_embedding_failure_also_triggers_backoff(catalog):
    """Katalogvektoren vorhanden, aber die Anfrage-Einbettung scheitert: kein erneuter Aufruf während des Backoffs."""
    class QueryFails(FakeEmbedder):
        query_calls = 0

        def embed(self, texts):
            if len(texts) < len(catalog.datasets):  # Anfrage statt Katalog-Batch
                QueryFails.query_calls += 1
                raise TimeoutError("sk-secret")
            return super().embed(texts)

    s, _ = _search(catalog, QueryFails())
    p = profile(research_question="Kredite")
    assert s.search(p).mode == "keywords_only"
    assert s.search(p).mode == "keywords_only"
    assert QueryFails.query_calls == 1


def test_dataset_vectors_are_cached_on_disk(make_catalog, tmp_path):
    cat = make_catalog([raw_dataset("A", name="Credit data"), raw_dataset("B", name="Flood data")])
    emb1 = FakeEmbedder()
    _, idx1 = _search(cat, emb1, tmp_path)
    assert idx1.ensure_ready() and emb1.calls == 1
    emb2 = FakeEmbedder()
    _, idx2 = _search(cat, emb2, tmp_path)
    assert idx2.ensure_ready() and emb2.calls == 0  # aus dem Cache


def test_dataset_text_uses_only_catalog_fields(catalog):
    text = dataset_text(catalog["AnaCredit"])
    assert "Analytical Credit Datasets" in text and "anacredit_instruments" in text


def test_semantic_text_does_not_send_api_key_or_dataset_names(catalog):
    s, _ = _search(catalog, FakeEmbedder())
    t = s._semantic_text(profile(research_question="Kredite"))
    assert "sk-" not in t and "AnaCredit" not in t


# --------------------------------------------------------------------------- Filter
def test_time_filter_excludes_only_documented_non_overlap(make_catalog):
    cat = make_catalog([
        raw_dataset("OLD", name="Credit old", start_year=1990, end_year=1999),
        raw_dataset("NEW", name="Credit new", start_year=2015, end_year=2024),
        raw_dataset("OPEN", name="Credit open", start_year=2000),  # Ende nicht dokumentiert
    ])
    s, _ = _search(cat, None)
    p = profile(research_question="credit", search_terms=["credit"], time_period=TimePeriod(start=2005, end=2010))
    out = s.search(p)
    ex = {e.abbreviation: e.reason for e in out.excluded}
    assert set(ex) == {"OLD", "NEW"}
    assert {c.abbreviation for c in out.cards} == {"OPEN"}  # unbekanntes Ende schließt nie aus


def test_time_filter_can_be_switched_off(make_catalog):
    cat = make_catalog([raw_dataset("OLD", name="Credit old", start_year=1990, end_year=1999)])
    s, _ = _search(cat, None)
    p = profile(research_question="credit", search_terms=["credit"], time_period=TimePeriod(start=2005, end=2010))
    out = s.search(p, SearchFilters(apply_time_filter=False))
    assert out.cards and not out.excluded
    assert out.cards[0].checks[0].status == Status.CONFLICT


def test_structural_filters(catalog):
    s, _ = _search(catalog, None)
    p = profile(research_question="Kredite von Banken")
    out = s.search(p, SearchFilters(periodicities=["Annual"], apply_time_filter=False), limit=15)
    assert out.cards and all(c.periodicity == "Annual" for c in out.cards)
    out2 = s.search(p, SearchFilters(identifiers_any=["LEI"], apply_time_filter=False), limit=15)
    assert all("LEI" in c.identifiers for c in out2.cards)


# --------------------------------------------------------------------------- Fehlende Metadaten
def test_missing_end_year_is_unknown_not_ongoing(make_catalog):
    cat = make_catalog([raw_dataset("OPEN", name="Credit open", start_year=2000)])
    ds = cat["OPEN"]
    chk, _ = mc.time_check([ds.time], TimePeriod(start=2005, end=2010), assume_open=False)
    assert chk.status == Status.UNKNOWN and "nicht dokumentiert" in chk.detail
    chk2, _ = mc.time_check([ds.time], TimePeriod(start=2005, end=2010), assume_open=True)
    assert chk2.status == Status.OK and "ANNAHME" in chk2.detail


def test_dataset_without_identifiers_or_parts_does_not_crash(make_catalog):
    cat = make_catalog([raw_dataset("BARE", name="Credit bare")])
    s, _ = _search(cat, None)
    card = s.search(profile(research_question="credit", search_terms=["credit"])).cards[0]
    ids = next(c for c in card.checks if c.key == "identifiers")
    assert ids.status == Status.UNKNOWN and "nicht kombinierbar" in ids.detail  # Verneinung ("nicht, dass ...")
    assert card.parts == [] and card.access.registration is None


def test_unit_and_frequency_checks_distinguish_unknown_limited_conflict(make_catalog):
    cat = make_catalog([raw_dataset("X", category="Enterprises", periodicity="Annual"),
                        raw_dataset("Y", category="Odd", periodicity="Irregular")])
    p = profile(observation_units=[Item(text="Banken")],
                frequency=FrequencyRequirement(values=[Periodicity.MONTHLY]))
    assert mc.unit_check(cat["X"], p).status == Status.LIMITED  # andere Ebene, nicht ausgeschlossen
    assert mc.unit_check(cat["Y"], p).status == Status.UNKNOWN
    assert mc.frequency_check(cat["X"], p.frequency).status == Status.CONFLICT  # gröber als gewünscht
    assert mc.frequency_check(cat["Y"], p.frequency).status == Status.UNKNOWN
    assert mc.unit_check(cat["X"], profile()).status == Status.NOT_EVALUATED


def test_roles_only_assigned_when_derivable(make_catalog):
    cat = make_catalog([raw_dataset("CRD", name="Credit loans register")])
    s, _ = _search(cat, None)
    need = InformationNeed(text="credit", search_terms=["credit"])  # role unbekannt
    out = s.search(profile(research_question="credit", required_information=[need]))
    assert out.cards[0].covers == ["credit"] and out.cards[0].roles == []
    need2 = InformationNeed(text="credit", search_terms=["credit"], role="dependent")
    out2 = s.search(profile(research_question="credit", required_information=[need2]))
    assert out2.cards[0].roles[0].role == "dependent"


def test_empty_profile_terms_give_notice(catalog):
    s, _ = _search(catalog, None)
    out = s.search(profile(research_question="ein zwei drei"))
    assert out.cards == [] and any("Suchbegriffe" in n for n in out.notices)


# --------------------------------------------------------------------------- Wählbare Suchverfahren
def _method_catalog(make_catalog):
    return make_catalog([
        raw_dataset("FLD", name="Inundation events archive", category="Households"),
        raw_dataset("CRD", name="Loan register", category="Banks"),
        raw_dataset("KW", name="Credit statistics", category="Banks"),
    ])


def test_bm25_method_ignores_embeddings(make_catalog):
    emb = FakeEmbedder()
    s, _ = _search(_method_catalog(make_catalog), emb)
    out = s.search(profile(research_question="credit", search_terms=["credit"]), method="bm25")
    assert out.mode == "keywords_only" and emb.calls == 0 and not out.notices
    assert out.cards and all(c.found_by == ["keywords"] for c in out.cards)


def test_embedding_method_uses_only_semantic_ranking(make_catalog):
    s, _ = _search(_method_catalog(make_catalog), FakeEmbedder())
    p = profile(research_question="Hochwasser", search_terms=["flood"])
    out = s.search(p, method="embedding")
    assert out.mode == "semantic_only"
    assert out.cards and all(c.found_by == ["semantic"] and c.keyword_rank is None for c in out.cards)
    assert out.cards[0].abbreviation == "FLD" and not any(c.matched_terms for c in out.cards)


def test_methods_produce_different_results(make_catalog):
    s, _ = _search(_method_catalog(make_catalog), FakeEmbedder())
    p = profile(research_question="credit flood", search_terms=["credit"])
    found = {m: {c.abbreviation for c in s.search(p, method=m).cards} for m in ("bm25", "embedding", "hybrid")}
    assert "FLD" not in found["bm25"] and "KW" in found["bm25"]  # nur Wortübereinstimmung
    assert "FLD" in found["embedding"]
    assert found["hybrid"] == found["bm25"] | found["embedding"]
    assert found["bm25"] != found["embedding"]


def test_embedding_method_without_embedder_does_not_silently_use_bm25(catalog):
    s, _ = _search(catalog, None)
    out = s.search(profile(research_question="Kredite von Banken"), method="embedding")
    assert out.cards == [] and any("anderes Suchverfahren" in n for n in out.notices)


def test_embedding_method_failure_reports_unavailable(catalog):
    s, _ = _search(catalog, BrokenEmbedder())
    out = s.search(profile(research_question="Kredite von Banken"), method="embedding")
    assert out.cards == [] and any("nicht erreichbar" in n for n in out.notices)
