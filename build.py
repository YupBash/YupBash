"""Build assets/*.svg from src/*.svg, inlining a JetBrains Mono subset.

Run: .venv/bin/python -I build.py
"""
import base64
import io
import xml.etree.ElementTree as ET
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent
SRC, OUT = ROOT / "src", ROOT / "assets"
FONT = ROOT / "fonts" / "JetBrainsMono-Regular.ttf"
MARKER = "/*FONT*/"
EXTRA = "".join(chr(c) for c in range(0x20, 0x7F)) + "█░→·✕"


def used_chars(sources):
    chars = set(EXTRA)
    for s in sources:
        for el in ET.fromstring(s).iter():
            chars |= set(el.text or "") | set(el.tail or "")
    return {c for c in chars if not c.isspace() or c == " "}


def font_face(chars):
    font = TTFont(FONT)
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
    return f'@font-face{{font-family:"JBM";src:url(data:font/woff2;base64,{b64}) format("woff2")}}'


def main():
    files = sorted(SRC.glob("*.svg"))
    sources = {f.name: f.read_text() for f in files}
    face = font_face(used_chars(sources.values()))
    OUT.mkdir(exist_ok=True)
    for old in OUT.glob("*.svg"):
        old.unlink()
    for name, s in sources.items():
        if MARKER not in s:
            raise SystemExit(f"{name}: missing {MARKER} marker")
        out = s.replace(MARKER, face)
        (OUT / name).write_text(out)
        print(f"built assets/{name} ({len(out) // 1024} KB)")


if __name__ == "__main__":
    main()
