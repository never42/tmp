"""Schritt-Logik: reine Funktionen über ein dict-ähnliches State-Objekt (z. B. st.session_state)."""

from collections.abc import MutableMapping
from typing import Any

from .guess import GuessResult, evaluate_guess

STEP_INTRO = 0
STEP_QUIZ = 1
STEP_HINTS = 2
STEP_GUESS = 3
STEP_REVEAL = 4
STEP_COURSES = 5
LAST_STEP = STEP_COURSES

State = MutableMapping[str, Any]


def current_step(state: State) -> int:
    """Gibt einen gültigen Schritt zurück; ungültige Werte starten bei Schritt 0."""
    step = state.get("step")
    if isinstance(step, int) and not isinstance(step, bool) and 0 <= step <= LAST_STEP:
        return step
    return STEP_INTRO


def init_state(state: State) -> None:
    state["step"] = current_step(state)
    state.setdefault("quiz_index", 0)
    state.setdefault("quiz_answer", None)
    state.setdefault("hint_level", 0)
    state.setdefault("attempts", 0)
    state.setdefault("last_result", None)
    state.setdefault("gave_up", False)
    state.setdefault("guessed", False)


def go_to(state: State, step: int) -> None:
    state["step"] = max(STEP_INTRO, min(step, LAST_STEP))


def next_step(state: State) -> None:
    go_to(state, current_step(state) + 1)


def submit_guess(state: State, text: str | None) -> GuessResult:
    """Wertet einen Rateversuch aus; bei Treffer geht es direkt zum Reveal."""
    result = evaluate_guess(text)
    state["last_result"] = result.value
    if result is GuessResult.EMPTY:
        return result
    state["attempts"] = state.get("attempts", 0) + 1
    if result is GuessResult.CORRECT:
        state["guessed"] = True
        go_to(state, STEP_REVEAL)
    return result


def give_up(state: State) -> None:
    state["gave_up"] = True
    go_to(state, STEP_REVEAL)
