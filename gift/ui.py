"""Gemeinsame UI-Helfer: Texte aus der Config, CSS (Geschenk-Look, große Touch-Targets)."""

from typing import Any

import streamlit as st

from .loaders import fill

_BASE_CSS = """
<style>
#MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"],
[data-testid="stStatusWidget"], [data-testid="stAppDeployButton"] { display: none !important; }
header[data-testid="stHeader"] { background: transparent; }

/* Pinguin-Eis: Verlauf in Hellblau/Weiß mit sanft fallendem Schnee */
.stApp {
    background:
        radial-gradient(ellipse at 15% 0%, rgba(255, 255, 255, 0.95) 0%, rgba(255, 255, 255, 0) 55%),
        radial-gradient(ellipse at 90% 100%, rgba(255, 214, 232, 0.55) 0%, rgba(255, 214, 232, 0) 50%),
        linear-gradient(180deg, #cfe9fb 0%, #eaf6ff 45%, #ffffff 100%);
    background-attachment: fixed;
}
.stApp::before, .stApp::after {
    content: ""; position: fixed; inset: 0; pointer-events: none; z-index: 0;
    background-repeat: repeat;
}
.stApp::before {
    background-image:
        radial-gradient(circle, rgba(255, 255, 255, 0.95) 0 3px, transparent 4px),
        radial-gradient(circle, rgba(255, 255, 255, 0.8) 0 2px, transparent 3px),
        radial-gradient(circle, rgba(255, 255, 255, 0.9) 0 4px, transparent 5px);
    background-size: 220px 260px, 150px 190px, 310px 340px;
    background-position: 0 0, 60px 40px, 110px 90px;
    animation: snowfall 28s linear infinite;
}
.stApp::after {
    background-image:
        radial-gradient(circle, rgba(255, 255, 255, 0.85) 0 2px, transparent 3px),
        radial-gradient(circle, rgba(255, 255, 255, 0.7) 0 5px, transparent 6px);
    background-size: 180px 210px, 400px 430px;
    background-position: 30px 70px, 200px 10px;
    animation: snowfall 45s linear infinite;
}
@keyframes snowfall {
    to { background-position: 40px 260px, 100px 450px, 60px 430px; }
}
@keyframes bob {
    0%, 100% { transform: translateY(0) rotate(-3deg); }
    50% { transform: translateY(-8px) rotate(3deg); }
}
@media (prefers-reduced-motion: reduce) {
    .stApp::before, .stApp::after, .hero { animation: none !important; }
}

.block-container {
    position: relative; z-index: 1;
    padding-top: 2rem; padding-bottom: 3rem;
    margin-top: 1.5rem; margin-bottom: 1.5rem;
    background: rgba(255, 255, 255, 0.72);
    backdrop-filter: blur(6px);
    border: 1px solid rgba(255, 255, 255, 0.9);
    border-radius: 1.75rem;
    box-shadow: 0 12px 40px rgba(42, 127, 191, 0.18);
}
h1, h2, h3 { letter-spacing: -0.01em; color: #12456e; }
[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(255, 255, 255, 0.8);
    border-color: rgba(42, 127, 191, 0.25) !important;
    border-radius: 1.25rem;
}

/* Große Touch-Targets */
.stButton > button, .stFormSubmitButton > button, [data-testid^="stBaseLinkButton"] {
    min-height: 3.25rem; font-size: 1.1rem; font-weight: 600; border-radius: 1rem;
    white-space: normal; height: auto; padding: 0.6rem 1rem;
}
.stRadio label, .stPills button { font-size: 1.05rem; }
.stTextInput input { font-size: 1.15rem; min-height: 3rem; }

.hero {
    font-size: 4.5rem; text-align: center; line-height: 1.1; margin-bottom: 0.5rem;
    animation: bob 3s ease-in-out infinite;
}
.st-key-reveal { text-align: center; }
.st-key-reveal h2 { font-size: 2rem; line-height: 1.25; }
</style>
"""

_WIDE_CSS = """
<style>
.block-container { max-width: 1100px; }
</style>
"""


def inject_css(wide: bool = False) -> None:
    st.markdown(_BASE_CSS + (_WIDE_CSS if wide else ""), unsafe_allow_html=True)


def texts(cfg: dict[str, Any], section: str) -> dict[str, Any]:
    value = cfg.get("texts", {}).get(section, {})
    return value if isinstance(value, dict) else {}


def text(cfg: dict[str, Any], section: str, key: str, default: str = "") -> str:
    return fill(texts(cfg, section).get(key, default), cfg)
