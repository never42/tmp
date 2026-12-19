import streamlit as st

from gift.flow import next_step
from gift.media import render_media
from gift.ui import text, texts


def render(cfg, state):
    conf = texts(cfg, "reveal")
    if not state.get("reveal_fx_done"):
        state["reveal_fx_done"] = True
        if cfg["features"].get("balloons", True):
            st.balloons()
        if cfg["features"].get("snow", True):
            st.snow()

    opener = "guessed" if state.get("guessed") else "gave_up"
    st.markdown('<div class="hero" role="img" aria-label="Überraschung">🎉💙🎉</div>', unsafe_allow_html=True)
    st.caption(text(cfg, "reveal", opener))
    with st.container(key="reveal"):
        st.markdown(f"## {text(cfg, 'reveal', 'headline')}")

    show_media = cfg["features"].get("show_media", True)
    media_keys = conf.get("media", [])
    for start in range(0, len(media_keys), 2):
        for column, key in zip(st.columns(2), media_keys[start : start + 2]):
            with column:
                render_media(key, show_media)

    st.button(
        text(cfg, "reveal", "continue_button", "Weiter →"),
        type="primary",
        width="stretch",
        on_click=next_step,
        args=(state,),
    )
