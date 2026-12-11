"""Streamlit-Oberfläche des Data-Matchmaking-MVP.

Start (nur lokal, siehe `.streamlit/config.toml`):  streamlit run app.py

Die UI importiert ausschließlich das Paket `matchmaking`. Die Ground Truth und das
Paket `evaluation` werden hier bewusst nicht verwendet (kein Data Leakage).
"""

from __future__ import annotations

from pathlib import Path

import streamlit as st

from matchmaking.assessment import DIMENSIONS
from matchmaking.catalog import CatalogError, load_catalog
from matchmaking.models import (
    EINHEITEN,
    ERFUELLT,
    EINGESCHRAENKT,
    FREQUENZEN,
    HERKUNFT_UNBEKANNT,
    NICHT_BEWERTET,
    NICHT_ERFUELLT,
    UNBEKANNT,
    Requirements,
)
from matchmaking.question_analysis import FIELD_NAMES, analyze_question, apply_user_input, open_questions
from matchmaking.recommendation import recommend
from matchmaking.search import Filters, Searcher

ROOT = Path(__file__).resolve().parent
MAX_QUESTION_LENGTH = 2000

KURZ_STATUS = {
    ERFUELLT: "Erfüllt",
    EINGESCHRAENKT: "Eingeschränkt",
    NICHT_ERFUELLT: "Nicht erfüllt",
    UNBEKANNT: "Unbekannt",
    NICHT_BEWERTET: "Nicht bewertet",
}

BEISPIEL_FRAGE = (
    "Wie wirkt sich die Verschuldung von Unternehmen auf die Kreditvergabe der Banken in Deutschland "
    "zwischen 2010 und 2020 aus?"
)


@st.cache_resource(show_spinner=False)
def _lade_system():
    catalog = load_catalog(ROOT / "data" / "datasets.json", ROOT / "data" / "mapping.json")
    return catalog, Searcher(catalog)


def _liste(text: str) -> list[str]:
    return [t.strip() for t in text.split(",") if t.strip()]


def _jahr(text: str) -> int | None:
    text = text.strip()
    if not text:
        return None
    if not text.isdigit() or not 1800 <= int(text) <= 2100:
        raise ValueError(f"Ungültiges Jahr: {text[:10]!r}")
    return int(text)


def _herkunft(field) -> str:
    return field.origin if field.known else HERKUNFT_UNBEKANNT


def _anzeige(field) -> str:
    if not field.known:
        return ""
    return ", ".join(str(v) for v in field.value)


def _periode_text(field) -> tuple[str, str]:
    if not field.known:
        return "", ""
    von, bis = field.value
    return str(von), "" if bis is None else str(bis)


def _anforderungen_formular(basis: Requirements, catalog_filters_options: dict) -> tuple[Requirements, Filters] | None:
    """Zeigt die Anforderungen mit Herkunft und liefert die vom Nutzer bestätigte Fassung."""
    zaehler = st.session_state["analyse_id"]
    st.caption(
        "Jede Angabe zeigt ihre Herkunft. Angaben können überschrieben oder geleert werden. "
        "Leere Felder gelten als unbekannt und werden in der Bewertung nicht als erfüllt gewertet."
    )
    with st.form(f"anforderungen_{zaehler}"):
        c1, c2 = st.columns(2)
        with c1:
            topics = st.text_input(
                f"{FIELD_NAMES['topics']}  ·  _{_herkunft(basis.topics)}_",
                _anzeige(basis.topics), key=f"topics_{zaehler}")
            variables = st.text_area(
                f"{FIELD_NAMES['variables']}  ·  _{_herkunft(basis.variables)}_",
                _anzeige(basis.variables), key=f"variables_{zaehler}", height=100)
            units = st.multiselect(
                f"{FIELD_NAMES['units']}  ·  _{_herkunft(basis.units)}_", EINHEITEN,
                default=list(basis.units.value) if basis.units.known else [], key=f"units_{zaehler}")
        with c2:
            von0, bis0 = _periode_text(basis.period)
            st.markdown(f"**{FIELD_NAMES['period']}**  ·  _{_herkunft(basis.period)}_")
            p1, p2 = st.columns(2)
            von = p1.text_input("von (Jahr)", von0, key=f"von_{zaehler}")
            bis = p2.text_input("bis (Jahr, leer = offen)", bis0, key=f"bis_{zaehler}")
            frequency = st.multiselect(
                f"{FIELD_NAMES['frequency']}  ·  _{_herkunft(basis.frequency)}_", FREQUENZEN,
                default=list(basis.frequency.value) if basis.frequency.known else [], key=f"freq_{zaehler}")
            region = st.text_input(
                f"{FIELD_NAMES['region']}  ·  _{_herkunft(basis.region)}_",
                _anzeige(basis.region), key=f"region_{zaehler}")

        st.markdown("**Annahmen und Filter**")
        a1, a2 = st.columns(2)
        with a1:
            zugriff = st.selectbox(
                "Datenzugang des Forschenden", ["Idealfall", "extern", "intern"],
                help="Idealfall: Zugangsregeln werden zunächst nicht als Ausschluss gewertet "
                     "(Hinweis aus den Expertengesprächen).")
            laufend = st.checkbox(
                "Annahme: Datensätze ohne dokumentiertes Ende gelten als laufend",
                help="Der Katalog enthält keine Laufend-Markierung. Ohne diese Annahme gilt: "
                     "Ende nicht dokumentiert.")
        with a2:
            f_cat = st.multiselect("Filter Kategorie", catalog_filters_options["categories"])
            f_per = st.multiselect("Filter Periodizität", catalog_filters_options["periodicities"])
            f_acc = st.multiselect("Filter Zugangsart", catalog_filters_options["access_types"])
            f_avail = st.multiselect("Filter availableTo", catalog_filters_options["available_to"])
        abgeschickt = st.form_submit_button("Empfehlung berechnen", type="primary")

    if not abgeschickt:
        return None
    try:
        y_von, y_bis = _jahr(von), _jahr(bis)
    except ValueError as exc:
        st.error(str(exc))
        return None
    if y_von is None and y_bis is not None:
        st.error("Ein Enddatum ohne Startjahr ist nicht auswertbar.")
        return None
    if y_von is not None and y_bis is not None and y_bis < y_von:
        st.error("Das Endjahr liegt vor dem Startjahr.")
        return None

    req = analyze_question(basis.question)
    neu = {
        "topics": _liste(topics),
        "variables": _liste(variables.replace("\n", ",")),
        "units": list(units),
        "period": (y_von, y_bis) if y_von is not None else (),
        "frequency": list(frequency),
        "region": _liste(region),
    }
    # Nur geänderte Felder übergeben, unveränderte behalten die Herkunft „abgeleitet“.
    overrides = {}
    for name, wert in neu.items():
        aktuell = getattr(req, name)
        vorher = aktuell.value if aktuell.known else None
        if wert in ([], ()) and vorher is None:
            continue
        if isinstance(vorher, list) and isinstance(wert, list) and vorher == wert:
            continue
        if vorher == wert:
            continue
        overrides[name] = wert
    apply_user_input(req, **overrides)
    req.user_access = zugriff
    req.assume_open_end_ongoing = laufend
    filters = Filters(categories=set(f_cat), periodicities=set(f_per),
                      access_types=set(f_acc), available_to=set(f_avail))
    return req, filters


def _anforderungstabelle(req: Requirements) -> None:
    zeilen = []
    for name, label in FIELD_NAMES.items():
        feld = getattr(req, name)
        if name == "period" and feld.known:
            von, bis = feld.value
            wert = f"{von} bis {bis}" if bis else f"ab {von}"
        else:
            wert = _anzeige(feld) if feld.known else "–"
        zeilen.append({"Anforderung": label, "Wert": wert, "Herkunft": _herkunft(feld)})
    st.dataframe(zeilen, hide_index=True, width="stretch")
    fragen = open_questions(req)
    if fragen:
        st.markdown("**Offene Rückfragen**")
        for q in fragen:
            st.markdown(f"- {q}")


def _zeige_treffer(rec) -> None:
    st.subheader("3. Passende Datensätze")
    if not rec.assessments:
        st.warning("Kein Datensatz mit Suchtreffer. Bitte Themen oder Variablen ergänzen oder Filter lockern.")
        return
    matrix = []
    for a in rec.assessments:
        zeile = {"Rang": a.bm25_rank, "Datensatz": a.abbreviation}
        for d in DIMENSIONS:
            zeile[d] = KURZ_STATUS.get(a.get(d).status, a.get(d).status)
        zeile["K.-o."] = "ja" if a.is_knockout else ""
        matrix.append(zeile)
    st.caption("Status je Dimension. Es gibt keinen Gesamtscore; der Rang ist nur die BM25-Suchreihenfolge.")
    st.dataframe(matrix, hide_index=True, width="stretch")
    for a in rec.assessments:
        titel = f"{a.bm25_rank}. {a.abbreviation} – {a.name}" + ("  (K.-o.)" if a.is_knockout else "")
        with st.expander(titel):
            st.markdown("Treffer-Begriffe: " + (", ".join(a.matched_terms) or "–"))
            for k in a.knockout_reasons:
                st.error(f"K.-o.: {k}")
            for d in a.dimensions:
                zusatz = f"  \n_Annahme: {d.assumption}_" if d.assumption else ""
                st.markdown(f"**{d.dimension}** – {KURZ_STATUS.get(d.status, d.status)}  \n{d.reason}{zusatz}")


def _zeige_kombinationen(rec) -> None:
    st.subheader("4. Mögliche Kombinationen")
    st.caption(
        "Geprüft werden nur Metadaten und dokumentierte Mapping-Tabellen. Es wurden keine Rohdaten verknüpft "
        "und keine Match Rates berechnet. Die Reihenfolge ist eine Anzeigehilfe, keine Bewertung."
    )
    if not rec.combinations:
        st.info("Keine Kombination gebildet (weniger als zwei Kandidaten ohne K.-o.).")
        return
    for s in rec.combinations:
        with st.expander(" + ".join(s.members) + "  ·  " + s.link_group):
            st.markdown(f"**Verknüpfung (Ebene 1):** {s.connectivity}")
            for a, b, n in s.join_plan:
                st.markdown(f"- {a} ↔ {b}: " + ("direkt" if n == 0 else f"über {n} Mapping-Tabelle(n)"))
            if s.missing_pairs:
                st.warning("Ohne dokumentierte Verknüpfungsmöglichkeit anhand der Metadaten: "
                           + ", ".join(f"{a}–{b}" for a, b in s.missing_pairs)
                           + ". Das heißt nicht, dass eine Kombination unmöglich ist.")
            st.markdown(f"**Zeit (Ebene 2):** {s.time.status} – {s.time.reason}")
            if s.complementarity:
                st.markdown(f"**Komplementarität:** {s.complementarity}")
            for p in s.pairs:
                st.markdown(f"_{p.a} ↔ {p.b}_: {p.link.kind}")
                for n in p.link.notes:
                    st.markdown(f"  - {n}")
                for sd in p.structure:
                    st.markdown(f"  - {sd.dimension}: {sd.status} – {sd.reason}")
            if s.unknowns:
                st.markdown("**Fehlende Informationen**")
                for u in s.unknowns:
                    st.markdown(f"- {u}")
            st.markdown(f"**Empirische Qualität (Ebene 3):** {s.empirical}")


def main() -> None:
    st.set_page_config(page_title="Data-Matchmaking", layout="wide")
    st.title("Data-Matchmaking für Forschungsfragen")
    st.caption(
        "Entscheidungsunterstützung auf Basis von Katalog-Metadaten. Das System gibt keine „beste Kombination“ "
        "vor; die Auswahl trifft der Forschende."
    )
    try:
        catalog, searcher = _lade_system()
    except CatalogError:
        st.error("Die Katalogdateien konnten nicht geladen werden. Bitte `data/datasets.json` und "
                 "`data/mapping.json` prüfen.")
        return

    st.session_state.setdefault("analyse_id", 0)
    st.subheader("1. Forschungsfrage")
    frage = st.text_area("Forschungsfrage", value=st.session_state.get("frage", BEISPIEL_FRAGE),
                         height=100, max_chars=MAX_QUESTION_LENGTH)
    if st.button("Frage analysieren"):
        if not frage.strip():
            st.error("Bitte eine Forschungsfrage eingeben.")
        else:
            st.session_state["frage"] = frage
            st.session_state["basis"] = analyze_question(frage)
            st.session_state["analyse_id"] += 1
            st.session_state.pop("ergebnis", None)

    basis = st.session_state.get("basis")
    if basis is None:
        return

    st.subheader("2. Datenanforderungen")
    _anforderungstabelle(basis)
    optionen = {
        "categories": catalog.categories(),
        "periodicities": catalog.periodicities(),
        "access_types": sorted({d.access_type for d in catalog.datasets}),
        "available_to": sorted({d.available_to for d in catalog.datasets}),
    }
    eingabe = _anforderungen_formular(basis, optionen)
    if eingabe is not None:
        req, filters = eingabe
        st.session_state["ergebnis"] = recommend(catalog, searcher, req, filters)

    rec = st.session_state.get("ergebnis")
    if rec is None:
        return
    st.markdown("**Verwendete Anforderungen**")
    _anforderungstabelle(rec.requirements)
    _zeige_treffer(rec)
    _zeige_kombinationen(rec)

    st.subheader("5. Einschränkungen und fehlende Informationen")
    for c in rec.caveats:
        st.markdown(f"- {c}")
    for u in rec.unknowns:
        st.markdown(f"- Fehlend: {u}")


main()
