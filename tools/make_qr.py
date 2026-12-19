"""Erzeugt einen druckfertigen QR-Code (SVG oder PNG) für die Geschenk-App.

Beispiele:
    python tools/make_qr.py https://meine-app.streamlit.app
    python tools/make_qr.py https://meine-app.streamlit.app --format png --out karte.png

SVG ist für den Druck zu bevorzugen (verlustfrei skalierbar). Fehlerkorrektur: Level H,
Quiet Zone: 4 Module (Mindestmaß laut QR-Standard). PNG hat mindestens 300 × 300 px.
"""

import argparse
import sys
from pathlib import Path

import qrcode
import qrcode.constants
from qrcode.image.svg import SvgPathImage

MIN_PNG_PIXELS = 300
QUIET_ZONE_MODULES = 4


def build_qr(url: str) -> qrcode.QRCode:
    qr = qrcode.QRCode(
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        border=QUIET_ZONE_MODULES,
        box_size=10,
    )
    qr.add_data(url)
    qr.make(fit=True)
    return qr


def save_svg(qr: qrcode.QRCode, path: Path) -> None:
    qr.make_image(image_factory=SvgPathImage).save(str(path))


def save_png(qr: qrcode.QRCode, path: Path) -> None:
    modules = qr.modules_count + 2 * QUIET_ZONE_MODULES
    qr.box_size = max(10, -(-MIN_PNG_PIXELS // modules))
    qr.make_image(fill_color="black", back_color="white").save(str(path))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("url", help="Adresse der gehosteten App (https://…)")
    parser.add_argument("--format", choices=("svg", "png"), default="svg")
    parser.add_argument("--out", type=Path, help="Zieldatei (Standard: qr.svg bzw. qr.png)")
    args = parser.parse_args(argv)

    if not args.url.startswith(("https://", "http://")):
        parser.error("Die URL muss mit https:// beginnen.")
    out = args.out or Path(f"qr.{args.format}")
    qr = build_qr(args.url)
    (save_svg if args.format == "svg" else save_png)(qr, out)
    print(f"QR-Code gespeichert: {out.resolve()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
