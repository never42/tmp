"""Einstieg der Geschenk-App. Start: streamlit run app.py"""

import streamlit as st

from content.steps import STEPS
from gift.flow import STEP_COURSES, current_step, init_state
from gift.loaders import load_config
from gift.ui import inject_css

cfg = load_config()
app_conf = cfg.get("app", {})

st.set_page_config(
    page_title=app_conf.get("page_title", "Eine Überraschung für dich 🎁"),
    page_icon=app_conf.get("page_icon", "🎁"),
    layout="centered",
    initial_sidebar_state="collapsed",
)

init_state(st.session_state)
step = current_step(st.session_state)
inject_css(wide=step == STEP_COURSES)
STEPS[step].render(cfg, st.session_state)
