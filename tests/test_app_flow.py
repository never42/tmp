"""End-to-End-Test des kompletten Flows mit Streamlit's AppTest (ohne Browser, ohne Netzwerk)."""

import re
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from gift.flow import STEP_COURSES, STEP_GUESS, STEP_HINTS, STEP_INTRO, STEP_QUIZ, STEP_REVEAL

APP = str(Path(__file__).resolve().parent.parent / "app.py")
SPOILER = re.compile(r"tanz|tänz|dance|kurs", re.IGNORECASE)


@pytest.fixture(autouse=True)
def offline_media(monkeypatch):
    monkeypatch.setattr("gift.media.url_is_image", lambda url: False)


def visible_texts(node):
    """Sammelt alle sichtbaren Texte (Werte, Labels, Platzhalter) eines AppTest-Baums."""
    found = []
    for attr in ("value", "label", "placeholder", "help"):
        value = getattr(node, attr, None)
        if isinstance(value, str) and value:
            found.append(value)
    for child in getattr(node, "children", {}).values():
        found.extend(visible_texts(child))
    return found


def page_text(at):
    return "\n".join(visible_texts(at.main))


def click(at, label_part):
    matches = [b for b in at.button if label_part in (b.label or "")]
    assert matches, f"Button mit '{label_part}' nicht gefunden: {[b.label for b in at.button]}"
    matches[0].click().run()
    assert not at.exception, at.exception


def new_app():
    at = AppTest.from_file(APP, default_timeout=30).run()
    assert not at.exception, at.exception
    return at


def test_full_flow_with_guess():
    at = new_app()
    assert at.session_state["step"] == STEP_INTRO
    pre_reveal = [page_text(at)]
    assert "Hallo" in pre_reveal[0]
    click(at, "Los geht")
    assert at.session_state["step"] == STEP_QUIZ
    for _ in range(4):
        pre_reveal.append(page_text(at))
        quiz_buttons = [b for b in at.button if b.key and b.key.startswith("quiz_") and "next" not in b.key]
        quiz_buttons[0].click().run()
        pre_reveal.append(page_text(at))
        next_button = [b for b in at.button if b.key and b.key.startswith("quiz_next")][0]
        next_button.click().run()
    assert at.session_state["step"] == STEP_HINTS

    for _ in range(4):
        pre_reveal.append(page_text(at))
        click(at, "Hinweis aufdecken")
    pre_reveal.append(page_text(at))
    click(at, "Klatschen")
    click(at, "Stampfen")
    click(at, "Klatschen")
    click(at, "Klatschen")
    assert at.session_state["rhythm_solved"] is True
    click(at, "Ich will raten")
    assert at.session_state["step"] == STEP_GUESS

    pre_reveal.append(page_text(at))
    at.text_input[0].set_value("Pizza essen")
    at.button[0].click().run()
    pre_reveal.append(page_text(at))
    assert at.session_state["step"] == STEP_GUESS
    assert at.session_state["attempts"] == 1

    for text in pre_reveal:
        assert not SPOILER.search(text), SPOILER.search(text).group(0)

    at.text_input[0].set_value("Ein Tänzchen?")
    at.button[0].click().run()
    assert at.session_state["step"] == STEP_REVEAL
    assert "Paar-Tanzkurs" in page_text(at)

    click(at, "Zeig mir die Kurse")
    assert at.session_state["step"] == STEP_COURSES
    assert "Angaben ohne Gewähr" in page_text(at)


def test_give_up_leads_to_reveal():
    at = new_app()
    at.session_state["step"] = STEP_GUESS
    at.run()
    click(at, "Ich gebe auf")
    assert at.session_state["step"] == STEP_REVEAL
    assert at.session_state["gave_up"] is True


def test_empty_guess_gives_friendly_hint_and_stays():
    at = new_app()
    at.session_state["step"] = STEP_GUESS
    at.run()
    at.button[0].click().run()
    assert at.session_state["step"] == STEP_GUESS
    assert at.session_state["attempts"] == 0
    assert not at.exception


def test_invalid_step_in_session_restarts_at_intro():
    at = AppTest.from_file(APP, default_timeout=30)
    at.session_state["step"] = 42
    at.run()
    assert not at.exception
    assert at.session_state["step"] == STEP_INTRO


def test_courses_page_renders_all_tiles():
    at = new_app()
    at.session_state["step"] = STEP_COURSES
    at.run()
    assert not at.exception
    assert len(at.get("link_button")) == 6

