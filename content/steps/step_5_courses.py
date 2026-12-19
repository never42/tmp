from datetime import date

import streamlit as st

from gift.loaders import fill, is_http_url, load_courses
from gift.ui import text, texts

COLUMNS = 3
DEFAULT_EMOJI = "💃"


def _format_date(value):
    return value.strftime("%d.%m.%Y") if isinstance(value, date) else str(value or "")


def _tile(cfg, course):
    conf = texts(cfg, "courses")
    with st.container(border=True):
        st.markdown(f"### {course.get('emoji') or DEFAULT_EMOJI} {course['name']}")
        if course.get("style"):
            st.markdown(f":violet-badge[{course['style']}]")
        if course.get("description"):
            st.write(course["description"])
        details = [
            ("🎓", course.get("format")),
            ("💶", course.get("price")),
            ("📅", course.get("date")),
            ("📍", course.get("address")),
        ]
        for icon, value in details:
            if value:
                st.markdown(f"{icon} {value}")
        if is_http_url(course.get("url")):
            st.link_button(conf.get("link_button", "Zum Kurs →"), course["url"], width="stretch")
        else:
            st.caption(conf.get("no_link", "Link folgt"))
        checked = _format_date(course.get("source_checked_on"))
        if checked:
            st.caption(fill(conf.get("checked_label", "Stand: {date}"), cfg).replace("{date}", checked))


def render(cfg, state):
    courses = load_courses()
    st.title(text(cfg, "courses", "title"))
    intro = text(cfg, "courses", "intro")
    if intro:
        st.write(intro)

    if not courses:
        st.info(text(cfg, "courses", "empty"))
        return

    styles = list(dict.fromkeys(c["style"] for c in courses if c.get("style")))
    selected = []
    if len(styles) > 1:
        selected = st.pills(
            text(cfg, "courses", "filter_label", "Tanzstil"),
            styles,
            selection_mode="multi",
            key="style_filter",
        )
    visible = [c for c in courses if not selected or c.get("style") in selected]

    for start in range(0, len(visible), COLUMNS):
        row = visible[start : start + COLUMNS]
        columns = st.columns(COLUMNS)
        for column, course in zip(columns, row):
            with column:
                _tile(cfg, course)

    st.caption(text(cfg, "courses", "disclaimer", "Angaben ohne Gewähr – bitte direkt beim Anbieter prüfen."))
