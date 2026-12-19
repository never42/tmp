import streamlit as st

from gift.flow import next_step
from gift.loaders import fill
from gift.media import render_media
from gift.ui import text, texts


def _choose(state, option_index):
    state["quiz_answer"] = option_index


def _advance(state):
    state["quiz_answer"] = None
    state["quiz_index"] += 1


def render(cfg, state):
    questions = [q for q in texts(cfg, "quiz").get("questions", []) if isinstance(q, dict)]
    index = state["quiz_index"]
    if index >= len(questions):
        next_step(state)
        st.rerun()

    question = questions[index]
    options = [o for o in question.get("options", []) if isinstance(o, dict)]

    st.title(text(cfg, "quiz", "title"))
    progress_label = text(cfg, "quiz", "progress", "Frage {n} von {total}")
    st.progress(
        index / len(questions),
        text=progress_label.replace("{n}", str(index + 1)).replace("{total}", str(len(questions))),
    )
    hint = question.get("hint")
    if hint:
        st.info(f"💡 {hint}")
    st.subheader(question.get("question", ""))

    answer = state["quiz_answer"]
    if answer is None or not 0 <= answer < len(options):
        for i, option in enumerate(options):
            st.button(
                str(option.get("label", "")),
                key=f"quiz_{index}_{i}",
                width="stretch",
                on_click=_choose,
                args=(state, i),
            )
        return

    chosen = options[answer]
    st.markdown(f"**{text(cfg, 'quiz', 'your_answer', 'Deine Antwort:')}** {chosen.get('label', '')}")
    with st.container(border=True):
        st.markdown(f"### {fill(chosen.get('feedback', ''), cfg)}")
        render_media(chosen.get("media"), cfg["features"].get("show_media", True))

    is_last = index == len(questions) - 1
    st.button(
        text(cfg, "quiz", "finish_button" if is_last else "next_button", "Weiter →"),
        type="primary",
        width="stretch",
        on_click=_advance,
        args=(state,),
        key=f"quiz_next_{index}",
    )
