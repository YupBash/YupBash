"""Middle blocks (panels): board, about, stack, contact, follow, exit. Run: python3 tools/gen_blocks.py [names...]"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gen_frame import CW  # noqa: E402
from anim import end, late, typed  # noqa: E402
from ui import (A, BG, DIM, LINE, X, block, esc, line, panel_bottom, panel_sides, panel_top, rich)  # noqa: E402

P = Path(__file__).resolve().parent.parent / "src"

EXTRA_CSS = """<style>
.cell{opacity:0;animation:pop .25s ease-out forwards}
@keyframes pop{to{opacity:1}}
@media (prefers-reduced-motion:reduce){.cell{animation:none;opacity:1}}
</style>"""


def panel(h, title, body, right=None, snow=5, extra_css=""):
    """A whole panel in one image: top border with its title, sides, bottom border."""
    return block(h, panel_top(h - 12, 16, title, right) + panel_bottom(h - 12) + body, snow=snow, extra_css=extra_css)


def board():
    from gen_board import ROLL_SPEC, spinner_svg
    size, lh = 7.0, 7.7
    cols = ROLL_SPEC["cols"]
    x0 = (840 - cols * size * 0.6) / 2
    top = 84
    t = end("board")
    art, rows = spinner_svg(x0, top, size, lh, delay=t + 0.2)
    h = int(top + rows * lh + 30)
    body = typed(50, "board") + late(art, t + 0.15)
    return panel(h, [("~/", "d"), ("board", "b")], body, right=[("158 cm, twin, camber", "d")], snow=4)


LANGS = [("rust", 85), ("html", 7), ("javascript", 3), ("python", 2), ("css", 2)]




def glyph(x, y, ch, size, fill=BG):
    return f'<text x="{x}" y="{y}" style="font-size:{size}px" fill="{fill}" text-anchor="middle">{ch}</text>'


LANG_ICONS = {
    "rust": f'<circle cx="9" cy="9" r="6.2" fill="none" stroke="{A}" stroke-width="1.6"/>'
            + "".join(f'<rect x="8" y="0.6" width="2" height="2.6" fill="{A}" transform="rotate({i * 45} 9 9)"/>' for i in range(8))
            + glyph(9, 12.2, "R", 9, A),
    "html": f'<path fill="{A}" d="M2 1h14l-1.3 14.3L9 17l-5.7-1.7z"/>' + glyph(9, 12.6, "5", 10),
    "javascript": f'<rect x="1" y="1" width="16" height="16" rx="2.5" fill="{A}"/>' + glyph(11.3, 15, "JS", 7.5),
    "python": f'<rect x="1.5" y="1.5" width="9.5" height="9.5" rx="3" fill="{A}"/>'
              f'<rect x="7" y="7" width="9.5" height="9.5" rx="3" fill="none" stroke="{A}" stroke-width="1.6"/>'
              f'<circle cx="4.6" cy="4.6" r="1.2" fill="{BG}"/><circle cx="13.4" cy="13.4" r="1.2" fill="{A}"/>',
    "css": f'<path fill="none" stroke="{A}" stroke-width="1.5" d="M2.4 1.4h13.2l-1.2 13.7L9 16.6l-5.4-1.5z"/>' + glyph(9, 12.4, "3", 10, A),
}


def bar(x, y, label, pct, start, width=11, shown=None):
    icon = f'<g transform="translate({x:.1f} {y - 13}) scale(.85)">{LANG_ICONS[label]}</g>' if label in LANG_ICONS else ""
    x += 24
    cells = max(1, int(pct / 10 + 0.5))
    lab = f"{label:<{width}}["
    parts = [icon, line(y, lab + " " * 10 + "]", x=x), line(y, shown or f"{pct}%", "d", x=x + (len(lab) + 12) * CW)]
    for i in range(10):
        cx = x + (len(lab) + i) * CW
        if i < cells:
            parts.append(f'<text class="a cell" x="{cx:.1f}" y="{y}" style="animation-delay:{start + i * 0.07:.2f}s">█</text>')
        else:
            parts.append(f'<text class="d" x="{cx:.1f}" y="{y}">░</text>')
    return "\n".join(parts)


def stack():
    t = end("stack")
    out = []
    for i, (lab, pct) in enumerate(LANGS):
        col, r = divmod(i, 3)
        out.append(bar(X + col * 420, 108 + r * 26, lab, pct, t + 0.5 + i * 0.15))
    fun = [bar(X, 194, "cold resistance", 100, t + 1.3, width=16),
           bar(X + 420, 194, "sleep schedule", 8, t + 1.45, width=16, shown="404")]
    tools = line(241, "tools", x=X + 24) + tools_row(220)
    rows = [typed(50, "stack"),
            late(line(78, "loading profile ...... ok", "d"), t + 0.15),
            late("\n".join(out), t + 0.45),
            late("\n".join(fun), t + 1.2),
            late(tools, t + 1.8)]
    return panel(286, [("~/", "d"), ("stack", "b")], "\n".join(rows), snow=6, extra_css=EXTRA_CSS)


ICONS = {
    # monochrome, drawn in the accent colour on an 18x18 grid
    "claude code": "".join(
        f'<line x1="9" y1="9" x2="{9 + r * __import__("math").cos(a):.2f}" y2="{9 + r * __import__("math").sin(a):.2f}"/>'
        for a, r in [(i * 0.5236 + 0.2, 8.2 if i % 2 else 6.4) for i in range(12)]
    ).join(['<g stroke="#8fd3ff" stroke-width="1.7" stroke-linecap="round">', '</g>']),
    "git": '<path fill="#8fd3ff" d="M9 .8L17.2 9 9 17.2.8 9z"/>'
           '<g stroke="#0b0d10" stroke-width="1.5" fill="none"><path d="M6.4 5.2l5.6 5.6M8 6.8v6"/></g>'
           '<g fill="#0b0d10"><circle cx="8" cy="12.9" r="1.6"/><circle cx="12" cy="10.8" r="1.6"/><circle cx="8" cy="6.8" r="1.4"/></g>',
}


def tools_row(top):
    x, out = X + 24 + 12 * CW, []
    for name, icon in ICONS.items():
        w = 52 + len(name) * CW
        out.append(f'<rect x="{x:.1f}" y="{top}" width="{w:.1f}" height="32" rx="5" fill="none" stroke="#6b7480" stroke-opacity=".55"/>')
        out.append(f'<g transform="translate({x + 11:.1f} {top + 7})">{icon}</g>')
        out.append(line(top + 21, name, x=x + 38))
        x += w + 12
    return "\n".join(out)


INFO = [("os", "snow os (winter edition)"), ("host", "yupbash.vip"), ("shell", "bash"),
        ("uptime", "since aug 2025"), ("study", "hr management, 2nd year"), ("editor", "claude code"), ("langs", "rust, python, js"),
        ("hobbies", "snowboard, video games"), ("status", "building stuff")]


FLAKE_LH = 14.8
# the flake's top and bottom tips are '*', whose ink runs from 1.34 to 8.06 px above the baseline at 13 px
STAR_LOW, STAR_HIGH = 1.34, 8.06


def flake_top(y_top, y_bottom):
    """Baseline of the flake's first row that puts its ink halfway between two borders."""
    from gen_flake import frames
    grid = frames()[0]
    rows = [r for r, row in enumerate(grid) if "".join(ch for ch, _ in row).strip()]
    return (y_top + y_bottom) / 2 - (rows[0] + rows[-1]) * FLAKE_LH / 2 + (STAR_LOW + STAR_HIGH) / 2


def flake_svg(x0, top, delay):
    """Frames of the spinning snowflake, shown one at a time (6 s per turn)."""
    from gen_flake import FRAMES, frames
    period, lh = 6.0, FLAKE_LH
    out = []
    for f, grid in enumerate(frames()):
        rows = []
        for r, row in enumerate(grid):
            parts, cur, buf = [], None, ""
            for ch, cls in row + [(None, None)]:
                if ch is None or (cls != cur and buf):
                    if buf.strip():
                        parts.append(f'<tspan class="{cur}">{esc(buf)}</tspan>' if cur else esc(buf))
                    elif buf:
                        parts.append(buf)
                    buf = ""
                if ch is None:
                    break
                cur = cls
                buf += ch
            body = "".join(parts).rstrip()
            if body.strip():
                rows.append(f'<text x="{x0:.1f}" y="{top + r * lh:.1f}" xml:space="preserve" style="font-size:13px">{body}</text>')
        first = " first" if f == 0 else ""
        out.append(f'<g class="fl{first}" style="animation-delay:{delay + f * period / FRAMES:.2f}s">{"".join(rows)}</g>')
    pct = 100 / FRAMES
    css = (f"<style>.fl{{visibility:hidden;animation:fl {period}s steps(1,end) infinite}}"
           f"@keyframes fl{{0%{{visibility:visible}}{pct:.4f}%{{visibility:hidden}}100%{{visibility:hidden}}}}"
           f"@media (prefers-reduced-motion:reduce){{.fl{{animation:none}}.fl.first{{visibility:visible}}}}</style>")
    return css + "".join(out)


def about():
    ix, y0 = X, 82
    info = [f'<text x="{X}" y="{y0}" xml:space="preserve"><tspan class="a">bash</tspan>@<tspan class="a">yupbash</tspan></text>',
            line(y0 + 20, "-" * 12, "d", x=ix)]
    for k, (key, val) in enumerate(INFO):
        info.append(f'<text x="{ix}" y="{y0 + 44 + k * 22}" xml:space="preserve"><tspan class="a">{key:<8}</tspan>  {esc(val)}</text>')
    sy = y0 + 44 + len(INFO) * 22 - 8
    swatch = "".join(f'<rect x="{ix + j * 30}" y="{sy}" width="26" height="14" fill="{c}" {"stroke=" + chr(34) + DIM + chr(34) if c == BG else ""}/>'
                     for j, c in enumerate([BG, DIM, "#d9dde3", A]))
    t = end("neofetch")
    h = sy + 14 + 34
    # centred between the panel's top border (y=16) and bottom border (h-12), right edge 38 px from the frame
    flake = flake_svg(786 - 37 * 7.8, flake_top(16, h - 12), t + 0.3)
    return panel(h, [("~/", "d"), ("about", "b")],
                 "\n".join([typed(50, "neofetch"), late("".join(info) + swatch, t + 0.2), late(flake, t + 0.3)]), snow=5)


# ---------------------------------------------------------------- contact: a 2x2 grid of half-width buttons

ICON = {
    "discord": f'<path fill="{A}" d="M4.2 3.6C6 2.8 7.4 2.5 8.2 2.5l.5 1a11 11 0 0 1 4.6 0l.5-1c.8 0 2.2.3 4 1.1 1.7 2.6 2.6 5.6 2.4 9-1.5 1.2-3.1 1.9-4.6 2.3l-1-1.6c.6-.2 1.1-.5 1.6-.8l-.4-.3c-2.9 1.4-6.1 1.4-9 0l-.4.3c.5.3 1 .6 1.6.8l-1 1.6c-1.5-.4-3.1-1.1-4.6-2.3-.2-3.4.7-6.4 2.4-9z"/>'
               f'<ellipse cx="8.1" cy="9.6" rx="1.5" ry="1.7" fill="{BG}"/><ellipse cx="13.9" cy="9.6" rx="1.5" ry="1.7" fill="{BG}"/>',
    "instagram": f'<rect x="2" y="2" width="18" height="18" rx="5.2" fill="none" stroke="{A}" stroke-width="1.9"/>'
                 f'<circle cx="11" cy="11" r="4.3" fill="none" stroke="{A}" stroke-width="1.9"/><circle cx="16.1" cy="5.9" r="1.3" fill="{A}"/>',
    "tiktok": f'<path fill="{A}" d="M12.3 2h3c.3 2.3 1.7 3.8 4 4v3.1c-1.5 0-2.8-.4-4-1.2v6.3a5.6 5.6 0 1 1-5.6-5.6l.6.04v3.2l-.6-.1a2.5 2.5 0 1 0 2.6 2.5z"/>',
    "site": f'<circle cx="11" cy="11" r="8.6" fill="none" stroke="{A}" stroke-width="1.7"/>'
            f'<path fill="none" stroke="{A}" stroke-width="1.4" d="M2.6 11h16.8M11 2.4c-2.9 2.6-2.9 14.6 0 17.2M11 2.4c2.9 2.6 2.9 14.6 0 17.2"/>',
}
ARROW = f'<path fill="none" stroke="{A}" stroke-width="1.6" stroke-linecap="round" d="M1 9 9 1M3 1h6v6"/>'
HALF_H = 74


def contact_head():
    h = 76
    t = end("contact")
    return block(h, panel_top(h, 16, [("~/", "d"), ("contact", "b")]) + typed(52, "contact"), snow=2)


def contact_half(side, kind, label, handle, i, last):
    h = HALF_H + (12 if last else 0)
    x0 = 34 if side == "left" else 10
    w = 376
    t = end("contact") + 0.2 + 0.15 * i
    card = (f'<rect x="{x0 + .5}" y="6.5" width="{w - 1}" height="{HALF_H - 13}" rx="8" fill="{BG}" stroke="{DIM}" stroke-opacity=".75"/>'
            f'<g transform="translate({x0 + 18} {HALF_H / 2 - 11.5})">{ICON[kind]}</g>'
            + line(HALF_H / 2 - 4, label, "d", x=x0 + 56, size=11)
            + line(HALF_H / 2 + 14, handle, "b", x=x0 + 56, size=15)
            + f'<g transform="translate({x0 + w - 28} {HALF_H / 2 - 5})">{ARROW}</g>')
    frame = panel_bottom(h - 12, side, w=420) if last else panel_sides(h, side == "left", side == "right", w=420)
    return block(h, frame + late(card, t), snow=1, w=420)


def follow():
    t = end("contact") + 1.1
    return block(52, late(f'<text x="{X}" y="32" xml:space="preserve">follow yupbash? <tspan class="a b">[Y/n]</tspan></text>', t), snow=1)


def exit_():
    return block(84, typed(32, "exit") + late(line(60, "Stay here."), end("exit") + 0.2), snow=2)


BLOCKS = {
    "board": board,
    "about": about,
    "stack": stack,
    "contact-head": contact_head,
    "contact-discord": lambda: contact_half("left", "discord", "discord", "Bash", 0, False),
    "contact-instagram": lambda: contact_half("right", "instagram", "instagram", "@yupbash", 1, False),
    "contact-tiktok": lambda: contact_half("left", "tiktok", "tiktok", "@yupbash", 2, True),
    "contact-site": lambda: contact_half("right", "site", "website", "yupbash.vip", 3, True),
    "follow": follow,
    "exit": exit_,
}

if __name__ == "__main__":
    for name in sys.argv[1:] or BLOCKS:
        (P / f"{name}.svg").write_text(BLOCKS[name]())
        print("wrote", name)
