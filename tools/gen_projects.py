"""Featured projects: two compact cards side by side (one half-width image each),
then a row of four quarter-width buttons that also closes both cards.

Each slice draws its part of the row's frame shifted by its own offset, so the SVG
viewport crops it and the pieces line up when GitHub puts the images next to each other.

python3 tools/gen_projects.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gen_frame import CW  # noqa: E402
from ui import A, DIM, LINE, badges, block, bullets, button, figlet_svg, line, rich  # noqa: E402

P = Path(__file__).resolve().parent.parent / "src"
CARD_H, STRIP_H, R = 334, 54, 10
# card edges in page coordinates (the page is 840 wide)
CARDS = {"geng-fi": (16.5, 410.0), "bashsite": (430.0, 823.5)}

TRACKS = [("come n go", "yeat"), ("kassav", "sim01"), ("babydoll", "dominic fike"), ("dnb", "gemroz")]
SONG = 6.0
NOTE = f'<path fill="{A}" d="M4 1.2 11 0v8.6a2.1 2.1 0 1 1-1.3-1.9V2.6L5.3 3.3v6.6a2.1 2.1 0 1 1-1.3-1.9z"/>'


def top_frame(h, L, Rr, title, right):
    """Rounded top with the title and a right label set into the line; sides run to the bottom."""
    tx = L + 17.5
    tw = sum(len(t) for t, _ in title) * CW
    rw = sum(len(t) for t, _ in right) * CW
    rx = Rr - 18 - rw
    d = (f"M{L} {h} V{16 + R} A{R} {R} 0 0 1 {L + R} 16 H{tx - 8} "
         f"M{tx + tw + 8:.1f} 16 H{rx - 8:.1f} M{rx + rw + 8:.1f} 16 H{Rr - R} A{R} {R} 0 0 1 {Rr} {16 + R} V{h}")
    return f'<path {LINE} d="{d}"/>' + rich(tx, 21, title) + rich(rx, 21, right)


def bottom_frame(y, L, Rr):
    return f'<path {LINE} d="M{L} 0 V{y - R} A{R} {R} 0 0 0 {L + R} {y} H{Rr - R} A{R} {R} 0 0 0 {Rr} {y - R} V0"/>'


def now_playing(x, y, w):
    """One-line player: the track changes every few seconds and the bar fills up."""
    out = [f'<rect x="{x + .5}" y="{y + .5}" width="{w - 1}" height="31" rx="6" fill="none" stroke="{DIM}" stroke-opacity=".6"/>',
           f'<g transform="translate({x + 12} {y + 9})">{NOTE}</g>']
    for i, (title, artist) in enumerate(TRACKS):
        first = " first" if i == 0 else ""
        out.append(f'<g class="trk{first}" style="animation-delay:{i * SONG:.2f}s">'
                   + rich(x + 32, y + 20.5, [(title, "b"), (" — ", "d"), (artist, "a")], 12.5) + "</g>")
    bx, bw = x + w - 104, 90
    out.append(f'<rect x="{bx}" y="{y + 14.5}" width="{bw}" height="3" rx="1.5" fill="{DIM}" fill-opacity=".6"/>'
               f'<rect class="prog" x="{bx}" y="{y + 14.5}" width="{bw}" height="3" rx="1.5" fill="{A}"/>')
    period = SONG * len(TRACKS)
    pct = 100 / len(TRACKS)
    css = (f"<style>.trk{{visibility:hidden;animation:trk {period}s steps(1,end) infinite}}"
           f"@keyframes trk{{0%{{visibility:visible}}{pct:.3f}%{{visibility:hidden}}100%{{visibility:hidden}}}}"
           f".prog{{transform-box:fill-box;transform-origin:left;animation:prog {SONG}s linear infinite}}"
           f"@keyframes prog{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}"
           f"@media (prefers-reduced-motion:reduce){{.trk,.prog{{animation:none}}.trk.first{{visibility:visible}}"
           f".prog{{transform:scaleX(.45)}}}}</style>")
    return css + "".join(out)


def card(key, word, label, right, tags, tagline, desc, points, extra=None):
    ox = 0 if key == "geng-fi" else 420
    L, Rr = (v - ox for v in CARDS[key])
    x, h = L + 17.5, CARD_H
    logo, _, _ = figlet_svg(word, x, 42, 9, shadow=False)
    body = [top_frame(h, L, Rr, [("~/projects/", "d"), (label, "b")], right), logo, badges(x, 136, tags)]
    for k, parts in enumerate(tagline):
        body.append(rich(x, 166 + 19 * k, parts, 14))
    y = 211
    for k, text in enumerate(desc):
        body.append(line(y + 17 * k, text, "d", x=x, size=12.5))
    y += 17 * len(desc) + 10
    body.append(bullets(x, y, points, size=12.5, lh=19))
    if extra:
        body.append(extra(x, y + 19 * len(points) - 4, Rr - L - 35))
    return block(h, "\n".join(body), snow=3, w=420)


def strip(slot, text, filled):
    """One quarter of the button row: closes its card and holds one button, nudged toward its twin."""
    ox = 210 * slot
    key = "geng-fi" if slot < 2 else "bashsite"
    L, Rr = (v - ox for v in CARDS[key])
    _, w = button(0, 25, text, filled, size=13)
    svg, _ = button((210 - w) / 2 + (6 if slot % 2 == 0 else -6), 25, text, filled, size=13)
    return block(STRIP_H, bottom_frame(STRIP_H - 10, L, Rr) + svg, snow=1, w=210)


BLOCKS = {
    "proj-geng-fi": lambda: card(
        "geng-fi", "GENG-FI", "geng-fi", [("rust", "a")],
        [("rust", True), ("windows", False), ("android", False), ("open source", False)],
        [[("youtube music for windows,", "b")], [("made for gaming.", "b")]],
        ["about 25 MB of ram, and your music", "goes down when a game starts."],
        ["follows the match in cs2, dota 2, lol", "synced lyrics, in-game overlay"],
        extra=now_playing),
    "proj-bashsite": lambda: card(
        "bashsite", "BASHSITE", "BashSite", [("html, js", "a")],
        [("live", True), ("html", False), ("javascript", False), ("webgl", False)],
        [[("my corner of the internet:", "b")], [("yupbash.vip", "a b")]],
        ["a hand-made y2k site with liquid", "chrome, my latest videos and a case", "simulator that only takes fake money."],
        ["no framework, no build step", "webgl chrome that follows your mouse", "tested with playwright"]),
    "cta-geng-fi-repo": lambda: strip(0, "open repo", True),
    "cta-geng-fi-get": lambda: strip(1, "↓ download", False),
    "cta-bashsite-repo": lambda: strip(2, "open repo", True),
    "cta-bashsite-site": lambda: strip(3, "↗ visit site", False),
}

if __name__ == "__main__":
    for name in sys.argv[1:] or BLOCKS:
        (P / f"{name}.svg").write_text(BLOCKS[name]())
        print("wrote", name)
