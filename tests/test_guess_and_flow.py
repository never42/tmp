import pytest

from gift.flow import (
    STEP_GUESS,
    STEP_INTRO,
    STEP_REVEAL,
    current_step,
    give_up,
    init_state,
    next_step,
    submit_guess,
)
from gift.guess import GuessResult, evaluate_guess, normalize


@pytest.mark.parametrize(
    "text",
    [
        "Tanzkurs",
        "tanzen",
        "Ein Paar-Tanzkurs!",
        "TANZKURS",
        "tAnZkUrS",
        "Salsa",
        "ein walzer vielleicht",
        "Tänzchen",
        "Taenzchen",
        "tanz-kurs",
        "Cha-Cha-Cha",
        "rock'n'roll",
        "Tango Argentino",
    ],
)
def test_correct_guesses(text):
    assert evaluate_guess(text) is GuessResult.CORRECT


@pytest.mark.parametrize("text", ["Konzert", "ein Wellness-Wochenende", "Reise nach Rom", "Fahrrad", "123"])
def test_wrong_guesses(text):
    assert evaluate_guess(text) is GuessResult.WRONG


@pytest.mark.parametrize("text", ["", "   ", "\n\t", None, "!!!", "...?"])
def test_empty_guesses(text):
    assert evaluate_guess(text) is GuessResult.EMPTY


def test_normalize_unifies_umlauts_and_case():
    assert normalize("TÄNZCHEN") == normalize("taenzchen") == "tanzchen"
    assert normalize("Straße") == "strasse"


def test_correct_guess_goes_to_reveal():
    state = {}
    init_state(state)
    assert submit_guess(state, "Tanzkurs") is GuessResult.CORRECT
    assert state["step"] == STEP_REVEAL
    assert state["guessed"] is True


def test_wrong_guess_allows_unlimited_attempts():
    state = {"step": STEP_GUESS}
    init_state(state)
    for attempt in range(1, 11):
        assert submit_guess(state, "Pizza") is GuessResult.WRONG
        assert state["step"] == STEP_GUESS
        assert state["attempts"] == attempt


def test_empty_guess_is_not_counted():
    state = {"step": STEP_GUESS}
    init_state(state)
    assert submit_guess(state, "  ") is GuessResult.EMPTY
    assert state["attempts"] == 0
    assert state["step"] == STEP_GUESS


def test_give_up_goes_to_reveal():
    state = {"step": STEP_GUESS}
    init_state(state)
    give_up(state)
    assert state["step"] == STEP_REVEAL
    assert state["gave_up"] is True
    assert state["guessed"] is False


@pytest.mark.parametrize("broken", [None, -1, 99, "3", 2.5, True])
def test_invalid_step_restarts_at_intro(broken):
    state = {"step": broken}
    init_state(state)
    assert state["step"] == STEP_INTRO == current_step(state)


def test_next_step_is_capped_at_last_step():
    state = {"step": 5}
    init_state(state)
    next_step(state)
    assert state["step"] == 5
