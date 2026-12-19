import streamlit as st

from gift.flow import give_up, submit_guess
from gift.guess import GuessResult
from gift.loaders import fill
from gift.media import render_media, wrong_media_key
from gift.ui import text, texts


def render(cfg, state):
    conf = texts(cfg, "guess")
    st.title(text(cfg, "guess", "title"))
    st.write(text(cfg, "guess", "intro"))

    with st.form("guess_form", clear_on_submit=True):
        guess = st.text_input(
            text(cfg, "guess", "label", "Was glaubst du, bekommst du?"),
            placeholder=text(cfg, "guess", "placeholder"),
            max_chars=80,
        )
        submitted = st.form_submit_button(text(cfg, "guess", "submit_button", "Raten! 🎯"), type="primary", width="stretch")

    if submitted:
        if submit_guess(state, guess) is GuessResult.CORRECT:
            st.rerun()

    show_media = cfg["features"].get("show_media", True)
    if state["last_result"] == GuessResult.EMPTY.value:
        st.info(text(cfg, "guess", "empty"))
    elif state["last_result"] == GuessResult.WRONG.value:
        replies = [r for r in conf.get("wrong_replies", []) if isinstance(r, str)]
        attempt = state["attempts"] - 1
        if replies:
            st.warning(fill(replies[attempt % len(replies)], cfg))
        render_media(wrong_media_key(conf.get("wrong_media"), attempt), show_media)

    st.divider()
    st.button(
        text(cfg, "guess", "give_up_button", "Ich gebe auf 🏳️"),
        width="stretch",
        on_click=give_up,
        args=(state,),
    )
