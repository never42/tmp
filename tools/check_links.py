"""Prüft alle Kurs- und Medien-Links auf HTTP 200.

Aufruf: python tools/check_links.py
Exit-Code 1, wenn mindestens ein Link nicht erreichbar ist.
"""

import sys
import urllib.error
import urllib.request
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; GiftAppLinkCheck/1.0)"}


def check(url: str) -> tuple[bool, str]:
    request = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            return response.status == 200, str(response.status)
    except urllib.error.HTTPError as exc:
        return False, str(exc.code)
    except Exception as exc:
        return False, type(exc).__name__


def load(path: Path, key: str) -> list[dict]:
    with path.open(encoding="utf-8") as handle:
        return (yaml.safe_load(handle) or {}).get(key, [])


def main() -> int:
    targets = [(c["name"], c["url"]) for c in load(ROOT / "data" / "courses.yaml", "courses")]
    for item in load(ROOT / "media.yaml", "media"):
        targets.append((f"media:{item['key']}", item["url"]))
    failed = 0
    for name, url in targets:
        ok, status = check(url)
        failed += not ok
        print(f"{'OK  ' if ok else 'FAIL'} {status:>5}  {name}  {url}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
