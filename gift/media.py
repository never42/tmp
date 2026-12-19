"""Darstellung von Memes/GIFs aus media.yaml – mit Emoji-Fallback, damit nie ein kaputtes Bild erscheint."""

import html
import urllib.request
from typing import Any

import streamlit as st

from .loaders import is_http_url, load_media

_REQUEST_HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; GiftApp/1.0)"}
DEFAULT_FALLBACK = "🎉🐧🍌"
_FRAME_HEIGHT = 240


def find_media(key: str | None, items: list[dict[str, Any]]) -> dict[str, Any] | None:
    return next((item for item in items if item.get("key") == key), None)


def wrong_media_key(value: str | list[str] | None, attempt: int) -> str | None:
    """Wählt pro Rateversuch das nächste Medium, damit sich kein GIF wiederholt, solange Vorrat da ist."""
    if isinstance(value, list):
        return value[attempt % len(value)] if value else None
    return value


@st.cache_data(ttl=3600, show_spinner=False)
def url_is_image(url: str) -> bool:
    """Server-seitiger Schnelltest, ob die URL erreichbar ist und ein Bild liefert."""
    try:
        request = urllib.request.Request(url, headers=_REQUEST_HEADERS)
        with urllib.request.urlopen(request, timeout=4) as response:
            content_type = response.headers.get("Content-Type", "")
            return response.status == 200 and content_type.startswith("image/")
    except Exception:
        return False


def fallback_html(text: str, alt: str) -> str:
    return (
        f'<div role="img" aria-label="{html.escape(alt)}" '
        'style="font-size:3rem;text-align:center;padding:1rem 0;">'
        f"{html.escape(text)}</div>"
    )


def image_frame_html(url: str, alt: str, fallback: str) -> str:
    """HTML für ein lazy geladenes Bild; bei Ladefehler im Browser erscheint der Emoji-Fallback."""
    return f"""
<div style="text-align:center;font-family:sans-serif;">
  <img src="{html.escape(url, quote=True)}" alt="{html.escape(alt, quote=True)}" loading="lazy"
       style="max-width:100%;max-height:{_FRAME_HEIGHT - 20}px;border-radius:16px;"
       onerror="this.style.display='none';document.getElementById('fb').style.display='block';">
  <div id="fb" role="img" aria-label="{html.escape(alt, quote=True)}"
       style="display:none;font-size:3rem;padding:1rem 0;">{html.escape(fallback)}</div>
</div>"""


def render_media(key: str | None, enabled: bool = True) -> None:
    """Zeigt das Medium mit dem angegebenen Schlüssel oder – wenn nötig – den Fallback."""
    item = find_media(key, load_media())
    if item is None:
        return
    alt = str(item.get("alt", ""))
    fallback = str(item.get("fallback") or DEFAULT_FALLBACK)
    url = item.get("url")
    if enabled and is_http_url(url) and url_is_image(url):
        st.iframe(image_frame_html(url, alt, fallback), height=_FRAME_HEIGHT)
    else:
        st.markdown(fallback_html(fallback, alt), unsafe_allow_html=True)
