import random, sys
from pathlib import Path
random.seed(7)
P = Path(__file__).resolve().parent.parent / "src"
CW = 8.4

def css(h):
    return f"""<style>/*FONT*/
text{{font-family:"JBM",ui-monospace,Menlo,Consolas,monospace;font-size:14px;fill:#d9dde3;white-space:pre}}
.d{{fill:#6b7480}}.a{{fill:#8fd3ff}}
.f{{animation:fall linear infinite}}
@keyframes fall{{from{{transform:translate(0,0)}}to{{transform:translate(-46px,{h+20}px)}}}}
.g{{opacity:0;animation:gust 6s linear infinite}}
@keyframes gust{{0%{{transform:translateX(-140px);opacity:0}}12%{{opacity:.7}}75%{{opacity:.7}}100%{{transform:translateX(980px);opacity:0}}}}
.c{{animation:blink 1.05s steps(1) infinite}}
@keyframes blink{{50%{{opacity:0}}}}
.cov{{visibility:hidden}}
.late{{animation:late .01s linear backwards}}
@keyframes late{{from{{opacity:0}}to{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{.f,.g,.c,.late{{animation:none}}.cov{{animation:none!important}}.g{{opacity:0}}}}
</style>"""

def flakes(n, h):
    out = []
    for i in range(n):
        x = round(20 + i * (820 / n) + random.uniform(-15, 15))
        dur = round(random.uniform(7, 13), 1)
        delay = round(-random.uniform(0, dur), 1)
        ch = random.choice("**..·")
        op = random.choice([.45, .6, .8, .95])
        out.append(f'<text class="f" x="{x}" y="-6" opacity="{op}" style="animation-duration:{dur}s;animation-delay:{delay}s">{ch}</text>')
    return "\n".join(out)

def gusts(ys):
    return "\n".join(f'<text class="g d" x="0" y="{y}" style="animation-delay:{d}s">{t}</text>' for y, d, t in ys)

def top_round(h):
    return f'<path fill="#0b0d10" d="M0 12a12 12 0 0 1 12-12h816a12 12 0 0 1 12 12v{h-12}h-840z"/>'

def bottom_round(h):
    return f'<path fill="#0b0d10" d="M0 0h840v{h-12}a12 12 0 0 1-12 12h-816a12 12 0 0 1-12-12z"/>'

LOGO = [r" ____           _____ _    _ ",
        r"|  _ \   /\    / ____| |  | |",
        r"| |_) | /  \  | (___ | |__| |",
        r"|  _ < / /\ \  \___ \|  __  |",
        r"| |_) / ____ \ ____) | |  | |",
        r"|____/_/    \_\_____/|_|  |_|"]

def header():
    h = 250
    logo = "\n".join(f'<text x="34" y="{58 + i*27}" xml:space="preserve" style="font-size:24px">{l.replace("&","&amp;").replace("<","&lt;")}</text>' for i, l in enumerate(LOGO))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="840" height="{h}" viewBox="0 0 840 {h}">
{css(h)}
{top_round(h)}
{logo}
<text class="d" x="{806-3*CW:.1f}" y="54">dev</text>
<text class="a" x="{806-11*CW:.1f}" y="76">yupbash.vip</text>
<text class="d" x="34" y="230">last login: first snow on tty/powder</text>
{gusts([(24, 0, "~  ~~~   ~")])}
{flakes(16, h)}
</svg>
"""

MOVES = "uu d uuuuu dd u ddd uu dddd ff uuu d uuuuuu d u dddd uu ddddd f uu d uuu dd uuuu d u ddd dd u d uu ddd uuuuu dd u dddddd uu d uuu ddd fffff"
RIDE, PERIOD = 0.78, 16.0       # rider crosses during the first 78% of a 16 s loop


def ridge_cells(moves):
    hgt = 0; cells = {}
    for i, m in enumerate(moves.replace(" ", "")):
        if m == "u": cells[(i, hgt)] = "/"; hgt += 1
        elif m == "d": hgt -= 1; cells[(i, hgt)] = "\\"
        else: cells[(i, hgt)] = "_"
    return cells


def rider_path(base):
    """(x, y, angle) per column along the top of the ridge, with jumps off the two big peaks."""
    import math
    cells = ridge_cells(MOVES)
    top = {}
    for (c, r), ch in cells.items():
        if r >= top.get(c, (-1, ""))[0]:
            top[c] = (r, ch)
    ys = []
    for c in range(100):
        r, ch = top[c]
        ys.append(base - r * 16 + (4 if ch == "_" else -4))
    ys = [sum(ys[max(0, c - 1):c + 2]) / len(ys[max(0, c - 1):c + 2]) for c in range(100)]
    peak = max(r for r, _ in top.values())
    jumps = [c for c in range(99) if top[c][0] == peak and top[c + 1][0] < peak and top[c][1] == "\\"]
    for p in jumps:
        for k in range(1, 9):
            if p + k < 100:
                ys[p + k] -= 26 * math.sin(math.pi * k / 9)
    pts = []
    for c in range(100):
        a = math.degrees(math.atan2(ys[min(99, c + 1)] - ys[max(0, c - 1)], 2 * CW))
        pts.append((c * CW + CW / 2, ys[c], max(-22, min(22, a))))
    return pts


RIDER = [("  o ", ""), (" /|\\", ""), (" / \\", ""), ("=====", "a")]


def rider(base):
    pts = rider_path(base)
    start = (-30, pts[0][1], 0)
    endp = (870, pts[-1][1], 0)
    seq = [start] + pts + [endp]
    frames = []
    for i, (x, y, a) in enumerate(seq):
        pct = RIDE * 100 * i / (len(seq) - 1)
        frames.append(f"{pct:.2f}%{{transform:translate({x:.1f}px,{y:.1f}px) rotate({a:.1f}deg)}}")
    frames.append(f"100%{{transform:translate({endp[0]}px,{endp[1]:.1f}px)}}")
    body = "".join(
        f'<text{" class=" + chr(34) + cls + chr(34) if cls else ""} x="-16.5" y="{-31 + i * 10}" xml:space="preserve" style="font-size:11px">{t}</text>'
        for i, (t, cls) in enumerate(RIDER))
    rest_x, rest_y, _ = pts[46]
    trail = []
    for c in range(0, 100, 2):
        x, y, _ = pts[c]
        t = PERIOD * RIDE * (c + 1) / (len(seq) - 1)
        trail.append(f'<text class="tr d" x="{x - 3:.1f}" y="{y + 3:.1f}" style="animation-delay:{t:.2f}s">.</text>')
    return f"""<style>
@keyframes ride{{{"".join(frames)}}}
.rider{{animation:ride {PERIOD}s linear infinite}}
.tr{{opacity:0;animation:trail {PERIOD}s linear infinite}}
@keyframes trail{{0%{{opacity:.9}}14%{{opacity:0}}100%{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{.rider,.tr{{animation:none}}}}
</style>
{"".join(trail)}
<g class="rider" transform="translate({rest_x:.1f} {rest_y:.1f})">{body}</g>"""


def ridge(moves):
    hgt = 0; cells = {}
    for i, m in enumerate(moves.replace(" ", "")):
        if m == "u": cells[(i, hgt)] = "/"; hgt += 1
        elif m == "d": hgt -= 1; cells[(i, hgt)] = "\\"
        else: cells[(i, hgt)] = "_"
    top = max(r for _, r in cells)
    rows = []
    for r in range(top, -1, -1):
        line = "".join(cells.get((i, r), " ") for i in range(100))
        rows.append((r, line))
    return rows

def footer():
    h = 200
    from anim import TL, late
    rows = ridge(MOVES)
    base = 186
    lines = []
    for idx, (r, line) in enumerate(rows):
        y = base - r * 16
        cls = "" if r >= 5 else ' class="d"'
        lines.append(f'<text{cls} x="0" y="{y}" xml:space="preserve">{line}</text>')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="840" height="{h}" viewBox="0 0 840 {h}">
{css(h)}
{bottom_round(h)}
{late(f'<text x="34" y="30" xml:space="preserve"><tspan class="a">bash@peak:~$</tspan> </text><rect class="c" x="{34 + 13*CW:.1f}" y="18" width="{CW}" height="16" fill="#8fd3ff"/>', TL["footer"][0])}
{chr(10).join(lines)}
{rider(base)}
{gusts([(64, 1.5, "~   ~~  ~")])}
{flakes(14, h)}
</svg>
"""

if __name__ == "__main__":
    (P / "header.svg").write_text(header())
    (P / "footer.svg").write_text(footer())
    print("ok")
