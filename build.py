"""Build assets/*.svg from src/*.svg, inlining a JetBrains Mono subset.

Run: .venv/bin/python -I build.py
"""
import base64
import io
import re
import xml.etree.ElementTree as ET
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent
SRC, OUT = ROOT / "src", ROOT / "assets"
FONT = ROOT / "fonts" / "JetBrainsMono-Regular.ttf"
FONT_BOLD = ROOT / "fonts" / "JetBrainsMono-Bold.ttf"
BOLD_USE = re.compile(r'class="(?:[^"]*\s)?b(?:\s[^"]*)?"')
MARKER = "/*FONT*/"
LIGHT = {"#0b0d10": "#f4f7fa", "#d9dde3": "#16243a", "#6b7480": "#75839a", "#8fd3ff": "#2a74b8"}
LIGHT_SNOW = "<style>.f{fill:#a8bfd6}.s{fill:#a8bfd6}</style></svg>"
EXTRA = "".join(chr(c) for c in range(0x20, 0x7F)) + "█░→·✕"


def used_chars(sources):
    chars = set(EXTRA)
    for s in sources:
        for el in ET.fromstring(s).iter():
            chars |= set(el.text or "") | set(el.tail or "")
    return {c for c in chars if not c.isspace() or c == " "}


def font_face(chars, path=FONT, weight=400):
    font = TTFont(path, recalcTimestamp=False)  # keep the source date so rebuilds are byte-identical
    opts = subset.Options()
    opts.flavor = "woff2"
    opts.layout_features = []
    opts.name_IDs = []
    opts.notdef_outline = True
    sub = subset.Subsetter(opts)
    sub.populate(unicodes=[ord(c) for c in chars])
    sub.subset(font)
    buf = io.BytesIO()
    font.flavor = "woff2"
    font.save(buf)
    b64 = base64.b64encode(buf.getvalue()).decode()
    return f'@font-face{{font-family:"JBM";font-weight:{weight};src:url(data:font/woff2;base64,{b64}) format("woff2")}}'


def main():
    files = sorted(SRC.glob("*.svg"))
    sources = {f.name: f.read_text() for f in files}
    chars = used_chars(sources.values())
    face = font_face(chars)
    bold = font_face(chars, FONT_BOLD, 700)
    (OUT / "light").mkdir(parents=True, exist_ok=True)
    for old in list(OUT.glob("*.svg")) + list(OUT.glob("light/*.svg")):
        old.unlink()
    for name, s in sources.items():
        if MARKER not in s:
            raise SystemExit(f"{name}: missing {MARKER} marker")
        out = s.replace(MARKER, face + (bold if BOLD_USE.search(s) else ""))
        (OUT / name).write_text(out)
        light = out
        for dark, day in LIGHT.items():
            light = light.replace(dark, day)
        (OUT / "light" / name).write_text(light.replace("</svg>", LIGHT_SNOW))
        print(f"built assets/{name} ({len(out) // 1024} KB)")


if __name__ == "__main__":
    main()
