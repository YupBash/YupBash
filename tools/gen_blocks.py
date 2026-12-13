"""Generate the middle blocks (square corners) into src/. Run: python3 tools/gen_blocks.py [names...]"""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gen_frame import CW, css, flakes  # noqa: E402
from anim import end, late, typed  # noqa: E402

P = Path(__file__).resolve().parent.parent / "src"
X = 34

EXTRA_CSS = """<style>
.cell{opacity:0;animation:pop .25s ease-out forwards}
@keyframes pop{to{opacity:1}}
.nudge{animation:nudge 2s ease-in-out infinite}
@keyframes nudge{50%{transform:translateX(4px)}}
@media (prefers-reduced-motion:reduce){.cell{animation:none;opacity:1}.nudge{animation:none}}
</style>"""


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def block(h, body, snow=5, extra=False):
    random.seed(h * 31 + len(body))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="840" height="{h}" viewBox="0 0 840 {h}">
{css(h)}{EXTRA_CSS if extra else ""}
<rect width="840" height="{h}" fill="#0b0d10"/>
{body}
{flakes(snow, h) if snow else ""}
</svg>
"""


def line(y, text, cls="", x=X):
    c = f' class="{cls}"' if cls else ""
    return f'<text{c} x="{x:.1f}" y="{y}" xml:space="preserve">{esc(text)}</text>'


def whoami():
    return block(96, "\n".join([
        typed(32, "whoami"),
        late(line(60, "just a random guy who likes building what he likes."), end("whoami") + 0.15),
    ]), snow=4)


LANGS = [("rust", 85), ("html", 7), ("javascript", 3), ("python", 2), ("css", 2)]


A, BG = "#8fd3ff", "#0b0d10"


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
        out.append(bar(X + col * 420, 90 + r * 26, lab, pct, t + 0.5 + i * 0.15))
    fun = [bar(X, 176, "cold resistance", 100, t + 1.3, width=16),
           bar(X + 420, 176, "sleep schedule", 8, t + 1.45, width=16, shown="404")]
    tools = line(223, "tools", x=X + 24) + tools_row(202)
    rows = [typed(32, "stack"),
            late(line(58, "loading profile ...... ok", "d"), t + 0.15),
            late("\n".join(out), t + 0.45),
            late("\n".join(fun), t + 1.2),
            late(tools, t + 1.8)]
    return block(256, "\n".join(rows), snow=6, extra=True)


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


def run_header():
    return block(52, typed(32, "run"), snow=2)


STAR = '<path fill="#8fd3ff" d="M6 0l1.8 3.9 4.2.5-3.1 2.9.8 4.2L6 9.4 2.3 11.5l.8-4.2L0 4.4l4.2-.5z"/>'


def run_card(name, desc, lang, i, stars, status, tags):
    right = 806 - len(lang) * CW
    meta_x = X + (len(name) + 6) * CW
    return block(104, late("\n".join([
        line(30, f"* {name}", "a"),
        f'<text class="a nudge" x="{X + (len(name) + 3) * CW:.1f}" y="30">→</text>',
        f'<g transform="translate({meta_x:.1f} 19)">{STAR}</g>',
        line(30, f"{stars}", x=meta_x + 17),
        line(30, f"[{status}]", "d", x=meta_x + 17 + (len(str(stars)) + 2) * CW),
        line(56, desc, "d", x=X + 2 * CW),
        line(80, "  ".join("#" + t for t in tags), "d", x=X + 2 * CW),
        line(30, lang, "d", x=right),
    ]), end("run") + 0.2 + 0.3 * i), snow=3, extra=True)


def contact_header():
    return block(52, typed(32, "contact"), snow=2)


def contact_row(label, handle, i):
    return block(40, late("\n".join([
        line(26, f"{label:<10}→ ", "d"),
        line(26, handle, "a", x=X + 12 * CW),
    ]), end("contact") + 0.2 + 0.18 * i), snow=1)


INFO = [("os", "snow os (winter edition)"), ("host", "yupbash.vip"), ("shell", "bash"),
        ("uptime", "since aug 2025"), ("study", "hr management, 2nd year"), ("editor", "claude code"), ("langs", "rust, python, js"),
        ("hobbies", "snowboard, video games"), ("status", "building stuff")]


def flake_svg(x0, top, delay):
    """Frames of the spinning snowflake, shown one at a time (6 s per turn)."""
    from gen_flake import FRAMES, frames
    period, lh = 6.0, 14.8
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


def neofetch():
    ix = X
    info = [f'<text x="{X}" y="70" xml:space="preserve"><tspan class="a">bash</tspan>@<tspan class="a">yupbash</tspan></text>',
                     line(92, "-" * 12, "d", x=ix)]
    for k, (key, val) in enumerate(INFO):
        info.append(f'<text x="{ix}" y="{116 + k * 22}" xml:space="preserve"><tspan class="a">{key:<8}</tspan>  {esc(val)}</text>')
    swatch = "".join(f'<rect x="{ix + j * 30}" y="{116 + len(INFO) * 22 - 8}" width="26" height="14" fill="{c}" {"stroke=" + chr(34) + "#6b7480" + chr(34) if c == "#0b0d10" else ""}/>'
                     for j, c in enumerate(["#0b0d10", "#6b7480", "#d9dde3", "#8fd3ff"]))
    t = end("neofetch")
    flake = flake_svg(806 - 37 * 7.8, 60, t + 0.3)
    return block(116 + len(INFO) * 22 + 28, "\n".join([typed(32, "neofetch"), late("".join(info) + swatch, t + 0.2), late(flake, t + 0.3)]), snow=5)


TRACKS = [("come n go", "yeat"), ("kassav", "sim01"), ("babydoll", "dominic fike"), ("dnb", "gemroz")]
SONG = 6.0  # seconds per track


def now_playing():
    t0 = end("music") + 0.3
    period = SONG * len(TRACKS)
    n_cells, bx, by = 48, X + 2 * CW, 108
    w = n_cells * CW
    groups = []
    for i, (title, artist) in enumerate(TRACKS):
        nt, na = TRACKS[(i + 1) % len(TRACKS)]
        groups.append(
            f'<g class="trk" style="animation-delay:{t0 + i * SONG:.2f}s">'
            f'<text x="{bx:.1f}" y="80" xml:space="preserve">{esc(title)} <tspan class="d">—</tspan> <tspan class="a">{esc(artist)}</tspan></text>'
            f'<text class="d" x="{bx:.1f}" y="164" xml:space="preserve">next: {esc(nt)} — {esc(na)}</text></g>')
    pct = 100 / len(TRACKS)
    return block(186, "\n".join([
        typed(32, "music"),
        f"""<style>
.trk{{visibility:hidden;animation:trk {period}s steps(1,end) infinite}}
@keyframes trk{{0%{{visibility:visible}}{pct:.3f}%{{visibility:hidden}}100%{{visibility:hidden}}}}
.prog{{animation:prog {SONG}s linear infinite}}
@keyframes prog{{from{{transform:translateX(0)}}to{{transform:translateX({w:.1f}px)}}}}
@media (prefers-reduced-motion:reduce){{.trk{{animation:none}}.trk.first{{visibility:visible}}.prog{{animation:none;transform:translateX({w * 0.4:.1f}px)}}}}
</style>""",
        late("".join(
            [line(56, "▶ now playing", "d", x=bx)]
            + [g.replace('class="trk"', 'class="trk first"', 1) if k == 0 else g for k, g in enumerate(groups)]
            + [line(by, "━" * n_cells, "a", x=bx),
               f'<clipPath id="pb"><rect x="{bx:.1f}" y="{by - 14}" width="{w:.1f}" height="20"/></clipPath>'
               f'<g clip-path="url(#pb)"><g class="prog" style="animation-delay:{t0:.2f}s">'
               f'<rect x="{bx:.1f}" y="{by - 14}" width="{w:.1f}" height="20" fill="#0b0d10"/>'
               f'<text class="d" x="{bx:.1f}" y="{by}" xml:space="preserve">{"─" * n_cells}</text></g></g>',
               line(136, "|◀    ▶    ▶|", x=bx)]), t0 - 0.2),
    ]), snow=3)


def follow():
    t = end("contact") + 1.3
    return block(48, late(f'<text x="{X}" y="30" xml:space="preserve">follow yupbash? <tspan class="a">[Y/n]</tspan></text>', t), snow=1)


def exit_():
    return block(84, typed(32, "exit") + late(line(60, "Stay here."), end("exit") + 0.2), snow=2)


BLOCKS = {
    "neofetch": neofetch,
    "follow": follow,
    "now-playing": now_playing,
    "exit": exit_,
    "whoami": whoami,
    "stack": stack,
    "run-header": run_header,
    "run-geng-fi": lambda: run_card("geng-fi", "youtube music for windows, no browser, ~25 MB of ram", "rust", 0,
                                     3, "v0.2.23", ["windows", "discord-rpc", "in-game-overlay", "offline-playlists"]),
    "run-bashsite": lambda: run_card("BashSite", "my corner of the internet: yupbash.vip", "html · js", 1,
                                      2, "live", ["website", "html", "javascript"]),
    "contact-header": contact_header,
    "btn-discord": lambda: contact_row("discord", "Bash", 0),
    "btn-instagram": lambda: contact_row("instagram", "@yupbash", 1),
    "btn-tiktok": lambda: contact_row("tiktok", "@yupbash", 2),
    "btn-site": lambda: contact_row("site", "yupbash.vip", 3),
}

if __name__ == "__main__":
    for name in sys.argv[1:] or BLOCKS:
        (P / f"{name}.svg").write_text(BLOCKS[name]())
        print("wrote", name)
