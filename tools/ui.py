"""Shared drawing helpers: block shell, text lines, TUI panels, badges, buttons, bullets, block-letter titles."""
import random

from gen_frame import CW, css, flakes

X = 34
A, BG, TXT, DIM = "#8fd3ff", "#0b0d10", "#d9dde3", "#6b7480"
PL, PR, R = 16.5, 823.5, 10          # panel border x positions (full-width image) and corner radius
LINE = f'fill="none" stroke="{DIM}" stroke-opacity=".65" stroke-width="1"'


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def block(h, body, snow=5, extra_css="", w=840):
    random.seed(h * 31 + len(body))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
{css(h)}{extra_css}
<rect width="{w}" height="{h}" fill="{BG}"/>
{body}
{flakes(snow, h, w) if snow else ""}
</svg>
"""


def line(y, text, cls="", x=X, size=None):
    c = f' class="{cls}"' if cls else ""
    st = f' style="font-size:{size}px"' if size else ""
    return f'<text{c} x="{x:.1f}" y="{y:.1f}" xml:space="preserve"{st}>{esc(text)}</text>'


def spans(parts):
    """[(text, cls), ...] -> tspans."""
    return "".join(f'<tspan class="{c}">{esc(t)}</tspan>' if c else esc(t) for t, c in parts)


def rich(x, y, parts, size=None):
    st = f' style="font-size:{size}px"' if size else ""
    return f'<text x="{x:.1f}" y="{y:.1f}" xml:space="preserve"{st}>{spans(parts)}</text>'


# ---------- TUI panels: one panel can run over several stacked images ----------

def plen(parts):
    return sum(len(t) for t, _ in parts)


def panel_top(h, y, title, right=None):
    """Rounded top border with a title (and optional right label) set into the line; sides run to the bottom."""
    tx = X
    tw = plen(title) * CW
    segs = [f"M{PL} {h} V{y + R} A{R} {R} 0 0 1 {PL + R} {y} H{tx - 8}"]
    end = PR - R
    lab = ""
    if right:
        rw = plen(right) * CW
        rx = PR - 18 - rw
        segs.append(f"M{rx + rw + 8:.1f} {y} H{end} A{R} {R} 0 0 1 {PR} {y + R} V{h}")
        segs.append(f"M{tx + tw + 8:.1f} {y} H{rx - 8:.1f}")
        lab = rich(rx, y + 5, right)
    else:
        segs.append(f"M{tx + tw + 8:.1f} {y} H{end} A{R} {R} 0 0 1 {PR} {y + R} V{h}")
    return f'<path {LINE} d="{" ".join(segs)}"/>' + rich(tx, y + 5, title) + lab


def panel_sides(h, left=True, right=True, w=840):
    d = []
    if left:
        d.append(f"M{PL} 0 V{h}")
    if right:
        d.append(f"M{w - (840 - PR)} 0 V{h}")
    return f'<path {LINE} d="{" ".join(d)}"/>'


def panel_bottom(y, side="both", w=840):
    """Bottom border. side: both (full width), left (left half image), right (right half image)."""
    rx = w - (840 - PR)
    if side == "left":
        d = f"M{PL} 0 V{y - R} A{R} {R} 0 0 0 {PL + R} {y} H{w}"
    elif side == "right":
        d = f"M0 {y} H{rx - R} A{R} {R} 0 0 0 {rx} {y - R} V0"
    else:
        d = f"M{PL} 0 V{y - R} A{R} {R} 0 0 0 {PL + R} {y} H{rx - R} A{R} {R} 0 0 0 {rx} {y - R} V0"
    return f'<path {LINE} d="{d}"/>'


# ---------- small widgets ----------

def badge(x, y, text, size=11, filled=True):
    """Reverse-video label (accent box, dark bold text), or an outlined one. Returns (svg, width)."""
    cw = 0.6 * size
    w = len(text) * cw + 14
    if filled:
        box = f'<rect x="{x:.1f}" y="{y - size - 2:.1f}" width="{w:.1f}" height="{size + 7:.1f}" rx="3" fill="{A}"/>'
        cls = "k b"
    else:
        box = (f'<rect x="{x + .5:.1f}" y="{y - size - 1.5:.1f}" width="{w - 1:.1f}" height="{size + 6:.1f}" rx="3"'
               f' fill="none" stroke="{A}" stroke-opacity=".8"/>')
        cls = "a"
    return box + f'<text class="{cls}" x="{x + 7:.1f}" y="{y:.1f}" xml:space="preserve" style="font-size:{size}px">{esc(text)}</text>', w


def badges(x, y, items, size=11, gap=8):
    out = []
    for text, filled in items:
        svg, w = badge(x, y, text, size, filled)
        out.append(svg)
        x += w + gap
    return "".join(out)


def button(x, y, text, filled=True, size=14, icon=""):
    """y is the text baseline. Returns (svg, width). icon: svg drawn in a 16x16 box before the text."""
    cw = 0.6 * size
    pad = 18
    iw = 24 if icon else 0
    w = len(text) * cw + 2 * pad + iw
    h = size * 2.45
    top = y - size * 1.47
    if filled:
        box = f'<rect x="{x:.1f}" y="{top:.1f}" width="{w:.1f}" height="{h:.1f}" rx="6" fill="{A}"/>'
        cls = "k b"
    else:
        box = (f'<rect x="{x + .5:.1f}" y="{top + .5:.1f}" width="{w - 1:.1f}" height="{h - 1:.1f}" rx="6"'
               f' fill="none" stroke="{A}" stroke-width="1"/>')
        cls = "a b"
    ic = f'<g transform="translate({x + pad:.1f} {y - 12.5:.1f})">{icon}</g>' if icon else ""
    return box + ic + f'<text class="{cls}" x="{x + pad + iw:.1f}" y="{y:.1f}" xml:space="preserve" style="font-size:{size}px">{esc(text)}</text>', w


def bullets(x, y, items, size=13, lh=21):
    return "".join(rich(x, y + k * lh, [("▸ ", "a")] + (it if isinstance(it, list) else [(it, "")]), size)
                   for k, it in enumerate(items))


# ---------- block-letter titles ("ANSI shadow"), with snow on every exposed top ----------

FONT = {
    "A": [" █████╗ ", "██╔══██╗", "███████║", "██╔══██║", "██║  ██║", "╚═╝  ╚═╝"],
    "B": ["██████╗ ", "██╔══██╗", "██████╔╝", "██╔══██╗", "██████╔╝", "╚═════╝ "],
    "E": ["███████╗", "██╔════╝", "█████╗  ", "██╔══╝  ", "███████╗", "╚══════╝"],
    "F": ["███████╗", "██╔════╝", "█████╗  ", "██╔══╝  ", "██║     ", "╚═╝     "],
    "G": [" ██████╗ ", "██╔════╝ ", "██║  ███╗", "██║   ██║", "╚██████╔╝", " ╚═════╝ "],
    "H": ["██╗  ██╗", "██║  ██║", "███████║", "██╔══██║", "██║  ██║", "╚═╝  ╚═╝"],
    "I": ["██╗", "██║", "██║", "██║", "██║", "╚═╝"],
    "N": ["███╗   ██╗", "████╗  ██║", "██╔██╗ ██║", "██║╚██╗██║", "██║ ╚████║", "╚═╝  ╚═══╝"],
    "S": ["███████╗", "██╔════╝", "███████╗", "╚════██║", "███████║", "╚══════╝"],
    "T": ["████████╗", "╚══██╔══╝", "   ██║   ", "   ██║   ", "   ██║   ", "   ╚═╝   "],
    "-": ["      ", "      ", "█████╗", "╚════╝", "      ", "      "],
}


def figlet(text):
    return ["".join(FONT[ch][r] for ch in text.upper()) for r in range(6)]


def figlet_svg(text, x, top, size, snow=True, shadow=True):
    """Block letters: ice-blue blocks (drawn as rects, so no seams between glyphs), dim shadow strokes,
    and a cap of snow on the first block each column meets from the sky. `top` is the y of the top
    edge; rows are 1.32 em tall so the blocks touch. Returns (svg, width, height)."""
    rows = figlet(text)
    cw, lh, base = 0.6 * size, 1.32 * size, top + 1.02 * size
    capped = set()
    for c in range(len(rows[0])):
        for r in range(6):
            if rows[r][c] == "█":
                capped.add((r, c))
                break
    rects, caps, shades = [], [], []
    for r, row in enumerate(rows):
        y = top + r * lh
        c = 0
        while c < len(row):
            if row[c] == "█":
                c0 = c
                while c < len(row) and row[c] == "█":
                    c += 1
                rects.append(f'<rect class="a" x="{x + c0 * cw:.2f}" y="{y:.2f}" width="{(c - c0) * cw:.2f}" height="{lh + .3:.2f}"/>')
            else:
                c += 1
        if snow:
            c = 0
            while c < len(row):
                if (r, c) in capped:
                    c0 = c
                    while c < len(row) and (r, c) in capped:
                        c += 1
                    caps.append(f'<rect class="s" x="{x + c0 * cw:.2f}" y="{y:.2f}" width="{(c - c0) * cw:.2f}" height="{lh * .36:.2f}"/>')
                else:
                    c += 1
        if shadow:
            sh = "".join(ch if ch not in "█" else " " for ch in row).rstrip()
            if sh.strip():
                shades.append(f'<text class="d" x="{x:.1f}" y="{base + r * lh:.1f}" xml:space="preserve" style="font-size:{size}px">{esc(sh)}</text>')
    return "".join(shades + rects + caps), len(rows[0]) * cw, 6 * lh
