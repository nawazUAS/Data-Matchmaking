"""UI-Rauchtest mit Streamlits AppTest (ohne Browser)."""

from __future__ import annotations

from streamlit.testing.v1 import AppTest

from tests.conftest import ROOT


def _app() -> AppTest:
    return AppTest.from_file(str(ROOT / "app.py"), default_timeout=60).run()


def test_app_starts_without_exception():
    at = _app()
    assert not at.exception
    assert at.text_area[0].value  # Beispielfrage vorbelegt


def test_app_full_flow_shows_all_sections_and_caveats():
    at = _app()
    at.button[0].click().run()
    assert not at.exception
    at.get("form_submit_button")[0].click().run()
    assert not at.exception
    titel = [s.value for s in at.subheader]
    assert "3. Passende Datensätze" in titel and "4. Mögliche Kombinationen" in titel
    text = " ".join(m.value for m in at.markdown)
    assert "Gesamtscore" not in text.replace("keinen Gesamtscore", "")
    # „nicht kombinierbar“ darf nur in ausdrücklicher Verneinung stehen („bedeutet nicht, dass … nicht kombinierbar ist“).
    for absatz in text.lower().split("**"):
        if "nicht kombinierbar" in absatz:
            assert "bedeutet nicht" in absatz or "nicht, dass" in absatz, absatz[:200]
    assert "Empirische Qualität (Ebene 3)" in " ".join(m.value for m in at.markdown)


def test_app_rejects_invalid_year():
    at = _app()
    at.button[0].click().run()
    at.text_input(key=f"von_{at.session_state['analyse_id']}").set_value("abcd")
    at.get("form_submit_button")[0].click().run()
    assert [e.value for e in at.error] == ["Ungültiges Jahr: 'abcd'"]


def test_app_empty_question_gives_error():
    at = _app()
    at.text_area[0].set_value("   ")
    at.button[0].click().run()
    assert any("Forschungsfrage" in e.value for e in at.error)
