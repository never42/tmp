"""Inhalts-Tests: keine Spoiler vor dem Reveal, gültige Medien/Kurse, keine Meme-Dateien im Repo."""

import re
from pathlib import Path

import pytest

from gift.loaders import (
    COURSES_PATH,
    FALLBACK_CONFIG,
    MEDIA_PATH,
    build_config,
    clean_courses,
    clean_media,
    is_http_url,
    read_yaml,
)
from gift.media import wrong_media_key

ROOT = Path(__file__).resolve().parent.parent
PRE_REVEAL_SECTIONS = ("intro", "quiz", "hints", "guess")
PRE_REVEAL_STEPS = {0, 1, 2, 3}
SPOILER = re.compile(r"tanz|tänz|taenz|dance|danc|kurs", re.IGNORECASE)


def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from strings(item)


@pytest.fixture(scope="module")
def config():
    return build_config(read_yaml(ROOT / "config.yaml"))


@pytest.fixture(scope="module")
def media():
    return clean_media(read_yaml(MEDIA_PATH))


def steps_of(item):
    value = item["used_in_step"]
    return set(value) if isinstance(value, list) else {value}


def test_no_spoilers_in_pre_reveal_texts(config):
    texts = config["texts"]
    candidates = [s for section in PRE_REVEAL_SECTIONS for s in strings(texts[section])]
    candidates += [config["app"]["page_title"], config["app"]["page_icon"]]
    offenders = [s for s in candidates if SPOILER.search(s)]
    assert not offenders


def test_no_spoilers_in_pre_reveal_media(media):
    offenders = [
        m["key"]
        for m in media
        if steps_of(m) & PRE_REVEAL_STEPS and SPOILER.search(f"{m['alt']} {m.get('fallback', '')} {m['key']}")
    ]
    assert not offenders


def test_fallback_config_has_no_spoilers():
    assert not [s for s in strings(FALLBACK_CONFIG["texts"]["intro"]) if SPOILER.search(s)]
    assert not SPOILER.search(FALLBACK_CONFIG["app"]["page_title"])


def test_config_has_placeholder_keys(config):
    for key in ("RECIPIENT_NAME", "SENDER_NAME"):
        assert config[key]


def test_quiz_has_three_to_four_questions_with_feedback(config):
    questions = config["texts"]["quiz"]["questions"]
    assert 3 <= len(questions) <= 4
    for question in questions:
        assert question["options"]
        assert all(o["feedback"] for o in question["options"])


def media_refs(value):
    """Alle Medien-Schlüssel, auf die die Config verweist."""
    if isinstance(value, dict):
        for key, item in value.items():
            if key in ("media", "wrong_media"):
                yield from ([item] if isinstance(item, str) else item)
            else:
                yield from media_refs(item)
    elif isinstance(value, list):
        for item in value:
            yield from media_refs(item)


def test_media_entries_are_complete_and_referenced_keys_exist(config, media):
    keys = {m["key"] for m in media}
    assert len(keys) == len(media)
    for item in media:
        assert is_http_url(item["url"])
        assert item["alt"].strip()
        assert item.get("fallback")
        assert "used_in_step" in item
    referenced = set(media_refs(config["texts"]))
    assert referenced
    assert referenced <= keys


def test_every_gif_is_used_exactly_once(config, media):
    refs = list(media_refs(config["texts"]))
    assert len(refs) == len(set(refs)), "ein GIF wird mehrfach verwendet"
    assert {m["key"] for m in media} == set(refs), "ungenutzte oder fehlende GIFs"
    urls = [m["url"] for m in media]
    assert len(urls) == len(set(urls))


def test_wrong_guess_gifs_do_not_repeat(config):
    conf = config["texts"]["guess"]
    assert len(conf["wrong_media"]) == len(conf["wrong_replies"])
    assert [wrong_media_key(conf["wrong_media"], i) for i in range(len(conf["wrong_media"]))] == conf["wrong_media"]
    assert wrong_media_key("single", 5) == "single"
    assert wrong_media_key(None, 0) is None


def test_at_most_four_media_on_reveal(config):
    assert len(config["texts"]["reveal"]["media"]) <= 4


def test_no_media_files_in_repo():
    media_suffixes = {".gif", ".png", ".jpg", ".jpeg", ".webp", ".mp4", ".webm", ".mp3", ".wav"}
    found = [
        p.relative_to(ROOT)
        for p in ROOT.rglob("*")
        if p.suffix.lower() in media_suffixes
        and not {".venv", ".git", "node_modules"} & set(p.relative_to(ROOT).parts)
    ]
    assert not found


def test_courses_are_valid():
    courses = clean_courses(read_yaml(COURSES_PATH))
    assert len(courses) >= 4
    for course in courses:
        assert course["name"] and course["style"] and course["description"]
        assert is_http_url(course["url"])
        assert course["source_checked_on"]


def test_broken_files_fall_back_gracefully(tmp_path):
    broken = tmp_path / "broken.yaml"
    broken.write_text("a: [unclosed", encoding="utf-8")
    assert read_yaml(broken) is None
    assert read_yaml(tmp_path / "missing.yaml") is None
    assert build_config(None)["RECIPIENT_NAME"] == FALLBACK_CONFIG["RECIPIENT_NAME"]
    assert clean_courses(None) == []
    assert clean_media("nonsense") == []
    assert clean_courses({"courses": [{"url": "x"}, "oops", {"name": "ok", "url": "https://x"}]}) == [
        {"name": "ok", "url": "https://x"}
    ]
