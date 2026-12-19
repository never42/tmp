"""Ein Modul pro Schritt; jedes stellt render(cfg, state) bereit."""

from gift.flow import (
    STEP_COURSES,
    STEP_GUESS,
    STEP_HINTS,
    STEP_INTRO,
    STEP_QUIZ,
    STEP_REVEAL,
)

from . import (
    step_0_intro,
    step_1_quiz,
    step_2_hints,
    step_3_guess,
    step_4_reveal,
    step_5_courses,
)

STEPS = {
    STEP_INTRO: step_0_intro,
    STEP_QUIZ: step_1_quiz,
    STEP_HINTS: step_2_hints,
    STEP_GUESS: step_3_guess,
    STEP_REVEAL: step_4_reveal,
    STEP_COURSES: step_5_courses,
}
