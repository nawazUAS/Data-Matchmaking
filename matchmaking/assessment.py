"""Funktion 2b: Einzelbewertung eines Datensatzes je Dimension.

Grundsätze:
- Kein Gesamtscore. Jede Dimension hat genau einen Status plus Begründung.
- Bewertet wird nur, was der Katalog hergibt. Fehlt die Information im Katalog,
  lautet der Status UNBEKANNT. Fehlt die ANFORDERUNG (Nutzer hat nichts
  angegeben), lautet er NICHT_BEWERTET. Beides ist nicht „nicht erfüllt“.
- Zeit: `end_year` fehlt = Ende NICHT DOKUMENTIERT (nicht „laufend“).
  Eine Laufend-Annahme gibt es nur ausdrücklich über
  `Requirements.assume_open_end_ongoing` und wird als Annahme ausgewiesen.
- K.-o.-Regel (Annahme [D], konfigurierbar über KNOCKOUT_DIMENSIONS): Kein
  dokumentierter zeitlicher Overlap ist harte Voraussetzung (INT-001, GES-002).
  Alles andere ist nicht K.-o. Zugangsregeln bleiben Zusatzinformation (GES-002).
"""

from __future__ import annotations

from .catalog import Catalog, Dataset
from .lexicon import CATEGORY_TO_UNIT
from .models import (
    EINGESCHRAENKT,
    ERFUELLT,
    NICHT_BEWERTET,
    NICHT_ERFUELLT,
    UNBEKANNT,
    DatasetAssessment,
    DimensionResult,
    Requirements,
)
from .search import Hit, SearchResult

D_THEMA = "Thematische Eignung"
D_VARIABLEN = "Verfügbarkeit der benötigten Variablen"
D_EINHEIT = "Beobachtungseinheit"
D_ZEIT = "Zeitliche Abdeckung"
D_RAUM = "Räumliche Abdeckung"
D_PERIODE = "Zeitliche Granularität (Periodizität)"
D_IDS = "Verfügbare Identifikatoren"
D_ZUGANG = "Datenzugang"

DIMENSIONS = (D_THEMA, D_VARIABLEN, D_EINHEIT, D_ZEIT, D_RAUM, D_PERIODE, D_IDS, D_ZUGANG)

KNOCKOUT_DIMENSIONS = (D_ZEIT,)

# Schwellen für die thematische Textübereinstimmung (relativ zum besten Treffer).
# Es ist ein Indikator für Textübereinstimmung, keine semantische Relevanzaussage.
THEMA_SCHWELLE_ERFUELLT = 0.5

FREQ_RANK = {"Daily": 0, "Monthly": 1, "Quarterly": 2, "Bi-annual": 3, "Annual": 4}
_STATUS_ORDER = {ERFUELLT: 0, EINGESCHRAENKT: 1, UNBEKANNT: 2, NICHT_BEWERTET: 3, NICHT_ERFUELLT: 4}

DE_RAUM_HINWEISE = ("german", "germany", "deutsch", "euro area", "eurosystem", "international")


def _thema(hit: Hit | None, top: float, query_terms: list[str]) -> DimensionResult:
    if not query_terms:
        return DimensionResult(D_THEMA, NICHT_BEWERTET, "Keine Suchbegriffe aus der Forschungsfrage ableitbar.")
    hinweis = ("Textübereinstimmung der Suchbegriffe mit Name, Kategorie und Teilbeständen im Katalog "
               "(BM25). Das ist ein Indikator, keine inhaltliche Prüfung.")
    if hit is None:
        return DimensionResult(D_THEMA, NICHT_ERFUELLT,
                               "Kein Suchbegriff kommt in den Katalogtexten vor. " + hinweis)
    rel = hit.score / top if top > 0 else 0.0
    begriffe = ", ".join(hit.matched_terms)
    if rel >= THEMA_SCHWELLE_ERFUELLT:
        return DimensionResult(D_THEMA, ERFUELLT,
                               f"Rang {hit.rank}, Treffer bei: {begriffe}. {hinweis}",
                               f"Schwelle: relativer BM25-Score ≥ {THEMA_SCHWELLE_ERFUELLT:.0%} des besten Treffers.")
    return DimensionResult(D_THEMA, EINGESCHRAENKT,
                           f"Rang {hit.rank}, nur schwache Übereinstimmung bei: {begriffe}. {hinweis}",
                           f"Schwelle: relativer BM25-Score < {THEMA_SCHWELLE_ERFUELLT:.0%} des besten Treffers.")


def _variablen(ds: Dataset, req: Requirements) -> DimensionResult:
    teile = ", ".join(p.get("abbreviation", "?") for p in ds.parts)
    zusatz = f" Teilbestände laut Katalog: {teile}." if teile else ""
    return DimensionResult(
        D_VARIABLEN, UNBEKANNT,
        "Der Katalog enthält kein Variablenverzeichnis (nur Kurzbeschreibungen von Teilbeständen). "
        "Die Verfügbarkeit einzelner Variablen ist anhand der Metadaten nicht beurteilbar; "
        "dafür ist der Data Report des Datensatzes zu prüfen." + zusatz)


def _einheit(ds: Dataset, req: Requirements) -> DimensionResult:
    heur = ("Heuristik: Der Katalog hat kein Feld für die Beobachtungseinheit; "
            f"abgeleitet aus category={ds.category}.")
    einheit = CATEGORY_TO_UNIT.get(ds.category)
    if not req.units.known:
        return DimensionResult(D_EINHEIT, NICHT_BEWERTET,
                               f"Keine Beobachtungseinheit angegeben. Katalog-Kategorie: {ds.category}.")
    gesucht = list(req.units.value)
    if einheit is None:
        return DimensionResult(D_EINHEIT, UNBEKANNT, f"Kategorie {ds.category} ist keiner Einheit zugeordnet. {heur}")
    if einheit in gesucht:
        if len(gesucht) == 1:
            return DimensionResult(D_EINHEIT, ERFUELLT, f"Kategorie entspricht der gesuchten Einheit „{einheit}“.", heur)
        return DimensionResult(D_EINHEIT, EINGESCHRAENKT,
                               f"Deckt nur „{einheit}“ von mehreren gesuchten Einheiten ({', '.join(gesucht)}) ab.", heur)
    return DimensionResult(D_EINHEIT, NICHT_ERFUELLT,
                           f"Kategorie deutet auf „{einheit}“, gesucht: {', '.join(gesucht)}. "
                           "Kann als ergänzender Datensatz dennoch relevant sein (Kombinierbarkeit prüfen).", heur)


def _zeit(ds: Dataset, req: Requirements) -> DimensionResult:
    t = ds.time
    doc = f"Katalog: {t.describe()}."
    if not req.period.known:
        return DimensionResult(D_ZEIT, NICHT_BEWERTET, f"Kein Zeitraum angegeben. {doc}")
    von, bis = req.period.value
    gesucht = f"{von}–{bis}" if bis is not None else f"ab {von}"
    annahme = "Prüfung auf Jahresebene; Monats- und Quartalsangaben werden nicht für den Status verwendet."

    ende = t.end_year
    ann_ende = ""
    if ende is None and req.assume_open_end_ongoing:
        ende = 9999
        ann_ende = "ANNAHME: fehlendes end_year wird als laufende Reihe gelesen (vom Nutzer aktiviert, nicht im Katalog belegt)."

    if t.start_year > (bis if bis is not None else 9999):
        return DimensionResult(D_ZEIT, NICHT_ERFUELLT,
                               f"Gesucht {gesucht}; der Datensatz beginnt erst {t.start_year}. {doc}", annahme)
    if ende is None:
        if t.start_year <= von:
            return DimensionResult(
                D_ZEIT, UNBEKANNT,
                f"Gesucht {gesucht}. Beginn {t.start_year} deckt den Anfang ab, aber das Ende ist im Katalog nicht "
                "dokumentiert. Ob der Datensatz bis zum gesuchten Zeitraumende reicht (laufende oder beendete Reihe), "
                f"ist anhand der Metadaten nicht beurteilbar. {doc}", annahme)
        return DimensionResult(
            D_ZEIT, EINGESCHRAENKT,
            f"Gesucht {gesucht}. Beginn erst {t.start_year}; Ende nicht dokumentiert, daher bestenfalls teilweise "
            f"abgedeckt. {doc}", annahme)
    if ende < von:
        return DimensionResult(D_ZEIT, NICHT_ERFUELLT,
                               f"Gesucht {gesucht}; der Datensatz endet bereits {ende}. {doc}", annahme)
    vollstaendig = t.start_year <= von and bis is not None and ende >= bis
    ass = " ".join(x for x in (annahme, ann_ende) if x)
    if vollstaendig:
        return DimensionResult(D_ZEIT, ERFUELLT, f"Gesucht {gesucht} ist vollständig im dokumentierten Zeitraum. {doc}", ass)
    if bis is None:
        return DimensionResult(D_ZEIT, EINGESCHRAENKT,
                               f"Gesucht {gesucht} (kein Endjahr angegeben): Überschneidung vorhanden, "
                               f"vollständige Abdeckung nicht prüfbar. {doc}", ass)
    return DimensionResult(D_ZEIT, EINGESCHRAENKT,
                           f"Gesucht {gesucht}: nur teilweise Überschneidung "
                           f"({max(t.start_year, von)}–{min(ende, bis) if ende != 9999 else bis}). {doc}", ass)


def _raum(ds: Dataset, req: Requirements) -> DimensionResult:
    text = (ds.name + " " + " ".join(p.get("description", "") for p in ds.parts)).lower()
    hinweise = sorted({h for h in DE_RAUM_HINWEISE if h in text})
    zusatz = f" Textindiz im Katalog (kein Strukturfeld): {', '.join(hinweise)}." if hinweise else ""
    if not req.region.known:
        return DimensionResult(D_RAUM, NICHT_BEWERTET, "Kein Untersuchungsraum angegeben." + zusatz)
    return DimensionResult(
        D_RAUM, UNBEKANNT,
        "Der Katalog enthält kein Feld zur räumlichen Abdeckung; anhand der Metadaten nicht beurteilbar." + zusatz)


def _periode(ds: Dataset, req: Requirements) -> DimensionResult:
    p = ds.periodicity
    if not req.frequency.known:
        return DimensionResult(D_PERIODE, NICHT_BEWERTET, f"Keine Auflösung angegeben. Katalog: {p}.")
    if p not in FREQ_RANK:
        return DimensionResult(D_PERIODE, UNBEKANNT,
                               f"Katalog: {p}. Unregelmäßige Erhebung; Passung zur gewünschten Auflösung nicht beurteilbar.")
    beste: DimensionResult | None = None
    for f in req.frequency.value:
        if f not in FREQ_RANK:
            continue
        if FREQ_RANK[p] == FREQ_RANK[f]:
            r = DimensionResult(D_PERIODE, ERFUELLT, f"Periodizität {p} entspricht der gewünschten Auflösung {f}.")
        elif FREQ_RANK[p] < FREQ_RANK[f]:
            r = DimensionResult(D_PERIODE, ERFUELLT,
                                f"Katalog: {p}, gewünscht: {f}. Feinere Auflösung vorhanden; Aggregation nötig.",
                                "Annahme: Aggregation auf die gröbere Auflösung ist möglich (INT-001: meist lösbar).")
        else:
            r = DimensionResult(D_PERIODE, NICHT_ERFUELLT,
                                f"Katalog: {p}, gewünscht: {f}. Gewünschte Auflösung ist feiner als dokumentiert; "
                                "eine Disaggregation fügt keine Information hinzu.")
        if beste is None or _STATUS_ORDER[r.status] < _STATUS_ORDER[beste.status]:
            beste = r
    return beste or DimensionResult(D_PERIODE, UNBEKANNT, f"Katalog: {p}. Gewünschte Auflösung nicht zuordenbar.")


def _ids(ds: Dataset, catalog: Catalog) -> DimensionResult:
    if not ds.identifiers:
        return DimensionResult(
            D_IDS, UNBEKANNT,
            "Im Katalog sind keine Identifikatoren dokumentiert. Eine Verknüpfung ist anhand der Metadaten nicht "
            "beurteilbar; das bedeutet nicht, dass der Datensatz grundsätzlich nicht kombinierbar ist.")
    im_mapping = [i for i in ds.identifiers if i in catalog.graph.nodes]
    ohne = [i for i in ds.identifiers if i not in catalog.graph.nodes]
    form = "/".join(ds.identifier_availabilities) or "unbekannt"
    basis = f"Identifikatoren: {', '.join(ds.identifiers)} (Form laut Katalog: {form})."
    if im_mapping:
        extra = f" Ohne Mapping-Eintrag in mapping.json: {', '.join(ohne)}." if ohne else ""
        return DimensionResult(D_IDS, ERFUELLT, f"{basis} In mapping.json vorhanden: {', '.join(im_mapping)}.{extra}")
    return DimensionResult(
        D_IDS, EINGESCHRAENKT,
        f"{basis} Keiner der Identifikatoren steht in mapping.json; nur direkte Verknüpfung über denselben "
        "Identifikator ist dokumentierbar.")


def _zugang(ds: Dataset, req: Requirements) -> DimensionResult:
    reg = ("Angabe fehlt" if ds.required_registration is None
           else (", ".join(ds.required_registration) or "keine"))
    info = f"Zugangsart: {ds.access_type}; availableTo: {ds.available_to}; Registrierung: {reg}."
    if req.user_access == "Idealfall":
        return DimensionResult(D_ZUGANG, NICHT_BEWERTET, f"{info} Idealfall (voller Zugriff) angenommen; nur Zusatzinformation.",
                               "Annahme: voller Zugriff (GES-002: Zugriffsregeln sind kasuistisch).")
    if req.user_access == "extern":
        if ds.available_to == "Internal":
            return DimensionResult(D_ZUGANG, NICHT_ERFUELLT, f"{info} Für externe Forschende laut Katalog nicht verfügbar.")
        return DimensionResult(D_ZUGANG, ERFUELLT, f"{info} Für externe Forschende laut Katalog verfügbar (Antragsprozess nicht geprüft).")
    return DimensionResult(D_ZUGANG, ERFUELLT, f"{info} Für interne Forschende laut Katalog verfügbar.")


def assess_dataset(ds: Dataset, hit: Hit | None, top_score: float, req: Requirements,
                   catalog: Catalog, query_terms: list[str]) -> DatasetAssessment:
    dims = [
        _thema(hit, top_score, query_terms),
        _variablen(ds, req),
        _einheit(ds, req),
        _zeit(ds, req),
        _raum(ds, req),
        _periode(ds, req),
        _ids(ds, catalog),
        _zugang(ds, req),
    ]
    ko = [f"{d.dimension}: {d.reason}" for d in dims
          if d.dimension in KNOCKOUT_DIMENSIONS and d.status == NICHT_ERFUELLT]
    return DatasetAssessment(
        abbreviation=ds.abbreviation, name=ds.name,
        bm25_score=hit.score if hit else 0.0, bm25_rank=hit.rank if hit else 0,
        matched_terms=hit.matched_terms if hit else [], dimensions=dims, knockout_reasons=ko)


def assess_hits(catalog: Catalog, result: SearchResult, req: Requirements, top_n: int | None = None) -> list[DatasetAssessment]:
    """Bewertet die Suchtreffer in Rangfolge (optional nur die ersten `top_n`)."""
    hits = result.hits[:top_n] if top_n else result.hits
    top = result.hits[0].score if result.hits else 0.0
    return [assess_dataset(catalog[h.abbreviation], h, top, req, catalog, result.query_terms) for h in hits]
