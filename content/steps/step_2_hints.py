import streamlit as st

from gift.flow import next_step
from gift.loaders import fill
from gift.media import render_media
from gift.ui import text, texts

_SYMBOLS = {"clap": "👏", "stomp": "🦶"}


def _reveal_next(state):
    state["hint_level"] += 1


def _press(state, symbol, pattern):
    state["rhythm_status"] = ""
    state["rhythm_input"].append(symbol)
    if len(state["rhythm_input"]) == len(pattern):
        solved = state["rhythm_input"] == pattern
        state["rhythm_status"] = "ok" if solved else "fail"
        state["rhythm_solved"] = state.get("rhythm_solved", False) or solved
        state["rhythm_input"] = []


def _show(symbols):
    return " ".join(_SYMBOLS.get(s, "") for s in symbols) or "—"


def _rhythm_game(cfg, state):
    conf = texts(cfg, "hints").get("rhythm")
    if not isinstance(conf, dict):
        return
    pattern = [s for s in conf.get("pattern", []) if s in _SYMBOLS]
    if not pattern:
        return
    state.setdefault("rhythm_input", [])
    state.setdefault("rhythm_status", "")

    with st.container(border=True):
        st.subheader(conf.get("title", ""))
        st.write(conf.get("instructions", ""))
        names = {"clap": conf.get("clap_label", "Klatschen"), "stomp": conf.get("stomp_label", "Stampfen")}
        legend = ", ".join(f"{_SYMBOLS[s]} {names[s]}" for s in _SYMBOLS)
        st.markdown(f"**{conf.get('pattern_label', 'Zum Nachmachen')}:** {_show(pattern)}  \n<small>{legend}</small>", unsafe_allow_html=True)
        left, right = st.columns(2)
        for column, symbol in zip((left, right), _SYMBOLS):
            column.button(
                f"{_SYMBOLS[symbol]} {names[symbol]}",
                key=f"rhythm_{symbol}",
                width="stretch",
                on_click=_press,
                args=(state, symbol, pattern),
            )
        st.markdown(f"**{conf.get('your_rhythm', 'Dein Rhythmus')}:** {_show(state['rhythm_input'])}")
        if state["rhythm_status"] == "ok":
            st.success(conf.get("success", ""))
        elif state["rhythm_status"] == "fail":
            st.warning(conf.get("fail", ""))


def render(cfg, state):
    items = [i for i in texts(cfg, "hints").get("items", []) if isinstance(i, dict)]
    level = min(state["hint_level"], len(items))
    total = len(items)

    st.title(text(cfg, "hints", "title"))
    intro = text(cfg, "hints", "intro")
    if intro:
        st.write(intro)

    if total:
        label = text(cfg, "hints", "progress", "{n} von {total} Hinweisen")
        st.progress(level / total, text=label.replace("{n}", str(level)).replace("{total}", str(total)))

    for i in range(level):
        item = items[i]
        with st.expander(f"{item.get('emoji', '')} {item.get('title', '')}", expanded=(i == level - 1)):
            st.write(fill(item.get("text", ""), cfg))
            if i == level - 1:
                render_media(item.get("media"), cfg["features"].get("show_media", True))

    if level < total:
        st.button(
            text(cfg, "hints", "reveal_button", "Nächsten Hinweis aufdecken 🔍"),
            type="primary",
            width="stretch",
            on_click=_reveal_next,
            args=(state,),
        )
        return

    _rhythm_game(cfg, state)
    st.button(
        text(cfg, "hints", "continue_button", "Ich will raten! 🎯"),
        type="primary",
        width="stretch",
        on_click=next_step,
        args=(state,),
    )
