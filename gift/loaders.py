"""Laden und Validieren von config.yaml, media.yaml und data/courses.yaml.

Fehlende oder kaputte Dateien führen nie zu einem Absturz, sondern zu Fallback-Inhalten.
"""

import logging
from pathlib import Path
from typing import Any

import streamlit as st
import yaml

ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT / "config.yaml"
MEDIA_PATH = ROOT / "media.yaml"
COURSES_PATH = ROOT / "data" / "courses.yaml"

log = logging.getLogger(__name__)

# Bewusst neutral: auch im Fehlerfall darf vor dem Reveal nichts verraten werden.
FALLBACK_CONFIG: dict[str, Any] = {
    "RECIPIENT_NAME": "Du",
    "SENDER_NAME": "jemand, der dich mag",
    "app": {"page_title": "Eine Überraschung für dich 🎁", "page_icon": "🎁"},
    "features": {"show_media": True, "balloons": True},
    "texts": {
        "intro": {
            "title": "Hallo {RECIPIENT_NAME}! 👋",
            "teaser": "Jemand hat sich etwas für dich ausgedacht …",
            "start_button": "Los geht's! 🚀",
        },
        "reveal": {
            "headline": "Überraschung!",
            "continue_button": "Weiter →",
        },
        "courses": {
            "title": "Such dir etwas aus",
            "empty": "Gerade kann ich dir keine Vorschläge anzeigen – frag einfach {SENDER_NAME}. 😉",
            "disclaimer": "Angaben ohne Gewähr – bitte direkt beim Anbieter prüfen.",
        },
    },
}


def deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    merged = dict(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = deep_merge(merged[key], value)
        else:
            merged[key] = value
    return merged


def read_yaml(path: Path) -> Any:
    """Liest eine YAML-Datei; gibt bei Fehlern None zurück."""
    try:
        with path.open(encoding="utf-8") as handle:
            return yaml.safe_load(handle)
    except (OSError, yaml.YAMLError) as exc:
        log.warning("Konnte %s nicht laden: %s", path.name, exc)
        return None


def build_config(raw: Any) -> dict[str, Any]:
    return deep_merge(FALLBACK_CONFIG, raw) if isinstance(raw, dict) else dict(FALLBACK_CONFIG)


def clean_media(raw: Any) -> list[dict[str, Any]]:
    items = raw.get("media") if isinstance(raw, dict) else raw
    if not isinstance(items, list):
        return []
    return [i for i in items if isinstance(i, dict) and i.get("key") and i.get("alt")]


def is_http_url(url: Any) -> bool:
    return isinstance(url, str) and url.startswith(("https://", "http://"))


def clean_courses(raw: Any) -> list[dict[str, Any]]:
    items = raw.get("courses") if isinstance(raw, dict) else raw
    if not isinstance(items, list):
        return []
    return [i for i in items if isinstance(i, dict) and i.get("name")]


def _mtime(path: Path) -> float:
    try:
        return path.stat().st_mtime
    except OSError:
        return 0.0


# Der mtime-Parameter lässt den Cache ungültig werden, sobald eine Datei geändert wird.
@st.cache_data(show_spinner=False)
def _cached_config(mtime: float) -> dict[str, Any]:
    return build_config(read_yaml(CONFIG_PATH))


@st.cache_data(show_spinner=False)
def _cached_media(mtime: float) -> list[dict[str, Any]]:
    return clean_media(read_yaml(MEDIA_PATH))


@st.cache_data(show_spinner=False)
def _cached_courses(mtime: float) -> list[dict[str, Any]]:
    return clean_courses(read_yaml(COURSES_PATH))


def load_config() -> dict[str, Any]:
    return _cached_config(_mtime(CONFIG_PATH))


def load_media() -> list[dict[str, Any]]:
    return _cached_media(_mtime(MEDIA_PATH))


def load_courses() -> list[dict[str, Any]]:
    return _cached_courses(_mtime(COURSES_PATH))


def fill(text: Any, cfg: dict[str, Any]) -> str:
    """Ersetzt die Platzhalter {RECIPIENT_NAME} und {SENDER_NAME} in Texten."""
    if not isinstance(text, str):
        return ""
    return (
        text.replace("{RECIPIENT_NAME}", str(cfg.get("RECIPIENT_NAME", "")))
        .replace("{SENDER_NAME}", str(cfg.get("SENDER_NAME", "")))
    )
