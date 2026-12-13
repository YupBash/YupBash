"""Checks for the built profile. Run: .venv/bin/python -I tests/check_profile.py"""
import base64
import io
import re
import os
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
README = ROOT / "README.md"
SVG = "{http://www.w3.org/2000/svg}"

PALETTE = {"#0b0d10", "#d9dde3", "#6b7480", "#8fd3ff"}
LIGHT_PALETTE = {"#f4f7fa", "#16243a", "#75839a", "#2a74b8", "#a8bfd6"}
PRIVATE_FILE = ROOT / ".private-names"  # local only, never committed
PRIVATE = PRIVATE_FILE.read_text().split() if PRIVATE_FILE.exists() else []
RPG = ["quest", "inventory", "player", "xp", "level up"]
LINKS = {
    "https://discordapp.com/users/852685497108267019",
    "https://www.instagram.com/yupbash",
    "https://www.tiktok.com/@yupbash",
    "https://yupbash.vip",
    "https://github.com/YupBash",
    "https://github.com/YupBash/geng-fi",
    "https://github.com/YupBash/geng-fi/releases/latest",
    "https://github.com/YupBash/BashSite",
}

failures = []


def check(name, ok, detail=""):
    if not ok:
        failures.append(f"{name}: {detail}")


def svgs():
    if not ASSETS.is_dir():
        return []
    return sorted(ASSETS.glob("*.svg")) + sorted(ASSETS.glob("light/*.svg"))


def text_chars(root):
    chars = set()
    for el in root.iter():
        if el.tag in (SVG + "text", SVG + "tspan"):
            chars |= set(el.text or "")
            for child in el:
                chars |= set(child.tail or "")
    return chars - {"\n", "\t"}


def font_cmap(src):
    m = re.search(r"data:font/woff2;base64,([A-Za-z0-9+/=]+)", src)
    if not m:
        return None
    from fontTools.ttLib import TTFont
    return set(TTFont(io.BytesIO(base64.b64decode(m.group(1)))).getBestCmap())


def source_stamps():
    """head.modified of the shipped TTFs: a reproducible build keeps these instead of the build time."""
    from fontTools.ttLib import TTFont
    return {TTFont(str(p), lazy=True)["head"].modified for p in (ROOT / "fonts").glob("*.ttf")}


def font_stamps(src):
    from fontTools.ttLib import TTFont
    return [TTFont(io.BytesIO(base64.b64decode(b)))["head"].modified
            for b in re.findall(r"data:font/woff2;base64,([A-Za-z0-9+/=]+)", src)]


def words(text):
    return re.findall(r"[a-z]+(?: up)?", text.lower())


def run():
    files = svgs()
    check("test_assets_exist", files, "no assets/*.svg built")
    stamps = source_stamps()
    for f in files:
        src = f.read_text()
        n = f.name
        try:
            root = ET.fromstring(src)
        except ET.ParseError as e:
            check("test_parses", False, f"{n}: {e}")
            continue
        vb = root.get("viewBox", "").split()
        check("test_viewbox_840", len(vb) == 4 and vb[2] in ("840", "420", "210") and root.get("width") == vb[2], n)
        if len(vb) == 4 and README.exists() and not os.environ.get("SKIP_README"):
            pct = round(100 * float(vb[2]) / 840)
            check("test_slice_width", re.search(rf'{re.escape(n)}\?v=\d+" width="{pct}%"', README.read_text()), f"{n} should be {pct}%")
        check("test_no_external_refs", not re.search(r"(href|url\()\s*=?\s*[\"']?\s*https?:", src), n)
        check("test_no_script", "<script" not in src and "foreignObject" not in src, n)
        cmap = font_cmap(src)
        check("test_font_inlined", cmap is not None and "/*FONT*/" not in src, n)
        check("test_font_reproducible", set(font_stamps(src)) <= stamps, f"{n}: font stamped with the build time")
        if cmap is not None:
            missing = {c for c in text_chars(root) if ord(c) not in cmap}
            check("test_glyph_coverage", not missing, f"{n}: {sorted(missing)}")
        colors = {c.lower() for c in re.findall(r"#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b", src)}
        pal = LIGHT_PALETTE if f.parent.name == "light" else PALETTE
        check("test_palette_only", colors <= pal, f"{f.parent.name}/{n}: {sorted(colors - pal)}")
        if "@keyframes" in src:
            check("test_reduced_motion", "prefers-reduced-motion" in src, n)

    shipped = [f for f in ROOT.glob("src/*.svg")] + files + ([README] if README.exists() else [])
    for f in shipped:
        low = re.sub(r"data:font/woff2;base64,[A-Za-z0-9+/=]+", "", f.read_text()).lower()
        hits = [p for p in PRIVATE if p in low]
        check("test_no_private_names", not hits, f"{f.name}: {hits}")
        w = " ".join(words(low))
        rpg = [p for p in RPG if re.search(rf"\b{p}\b", w)]
        check("test_no_rpg_words", not rpg, f"{f.name}: {rpg}")

    if os.environ.get("SKIP_README"):
        pass
    elif not README.exists():
        check("test_readme_links", False, "README.md missing")
    else:
        md = README.read_text()
        hrefs = set(re.findall(r'href="([^"]+)"', md))
        check("test_readme_links", hrefs == LINKS, f"extra={sorted(hrefs - LINKS)} missing={sorted(LINKS - hrefs)}")
        for f in files:
            rel = f.relative_to(ROOT).as_posix()
            check("test_readme_links", f"./{rel}?" in md, f"{rel} not referenced")
        dark = {f.name for f in files if f.parent == ASSETS}
        light = {f.name for f in files if f.parent.name == "light"}
        check("test_light_variants", dark == light, f"missing light: {sorted(dark - light)}")
        check("test_light_variants", md.count('media="(prefers-color-scheme: light)"') == len(dark), "one <source> per block")
        check("test_readme_links", not re.search(r"(/>|</a>|</picture>)\s+<(a|img|picture)", md), "whitespace between stacked images")

    if failures:
        print("\n".join("FAIL " + x for x in failures))
        print(f"FAILED {len(failures)}")
        return 1
    print(f"OK {len(files)} files")
    return 0


if __name__ == "__main__":
    sys.exit(run())
