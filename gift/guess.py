"""Tolerante Auswertung der Rate-Eingabe.

Die Erkennungs-Stichwörter stehen bewusst nur hier im Code und werden nie in der UI angezeigt.
"""

import re
import unicodedata
from enum import Enum


class GuessResult(Enum):
    CORRECT = "correct"
    WRONG = "wrong"
    EMPTY = "empty"


_KEYWORDS = (
    "tanz",
    "dance",
    "dancing",
    "salsa",
    "bachata",
    "merengue",
    "kizomba",
    "walzer",
    "waltz",
    "tango",
    "rumba",
    "samba",
    "jive",
    "foxtrott",
    "foxtrot",
    "quickstep",
    "discofox",
    "disco fox",
    "cha cha",
    "swing",
    "boogie",
    "rock n roll",
    "paso doble",
    "ballroom",
    "polka",
    "latein",
    "ballett",
)


def normalize(text: str) -> str:
    """Kleinschreibung, Umlaute/Akzente und Satzzeichen vereinheitlichen.

    "Tänzchen" und "Taenzchen" werden beide zu "tanzchen".
    """
    text = text.casefold().replace("ß", "ss")
    text = "".join(
        ch for ch in unicodedata.normalize("NFKD", text) if not unicodedata.combining(ch)
    )
    text = re.sub(r"[^a-z0-9]+", " ", text)
    text = re.sub(r"ae|oe|ue", lambda m: m.group(0)[0], text)
    return re.sub(r"\s+", " ", text).strip()


_NORMALIZED_KEYWORDS = tuple(dict.fromkeys(normalize(k) for k in _KEYWORDS))


def evaluate_guess(text: str | None) -> GuessResult:
    """Prüft, ob die Eingabe auf das Geschenk hindeutet."""
    normalized = normalize(text or "")
    if not normalized:
        return GuessResult.EMPTY
    compact = normalized.replace(" ", "")
    for keyword in _NORMALIZED_KEYWORDS:
        if keyword in normalized or keyword.replace(" ", "") in compact:
            return GuessResult.CORRECT
    return GuessResult.WRONG
