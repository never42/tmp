import streamlit as st

from gift.flow import next_step
from gift.media import render_media
from gift.ui import text, texts


def render(cfg, state):
    st.markdown('<div class="hero" role="img" aria-label="Geschenk">🎁💙</div>', unsafe_allow_html=True)
    st.title(text(cfg, "intro", "title"))
    st.subheader(text(cfg, "intro", "teaser"))
    render_media(texts(cfg, "intro").get("media"), cfg["features"].get("show_media", True))
    body = text(cfg, "intro", "body")
    if body:
        st.write(body)
    st.button(
        text(cfg, "intro", "start_button", "Los geht's! 🚀"),
        type="primary",
        width="stretch",
        on_click=next_step,
        args=(state,),
    )
    note = text(cfg, "intro", "note")
    if note:
        st.caption(note)
