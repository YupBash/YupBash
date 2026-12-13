"""ASCII showroom: a snowboard spinning on a turntable, rendered frame by frame.

Run: python3 tools/gen_showroom.py            -> writes src/showroom.svg
     python3 tools/gen_showroom.py --print N  -> prints frame N to the terminal
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gen_frame import CW, css, flakes  # noqa: E402
from anim import CPS, TL, end, late, typed  # noqa: E402

# Archived: no longer on the profile (hard to read as a snowboard without context).
# Kept so it can come back: move archive/showroom.svg into src/ and re-add it to anim.SEQ and gen_readme.BLOCKS.
TL.setdefault("showroom", (0.4, 0.4 + len("./showroom --spin board") * CPS, "./showroom --spin board"))

P = Path(__file__).resolve().parent.parent / "archive"

COLS, ROWS = 72, 18
FRAMES, PERIOD = 48, 9.6          # 5 fps, one full turn every 9.6 s
STILL = 6                          # frame shown when motion is off
ELEV = math.radians(20)            # camera elevation
SX = 25.0                          # world units -> columns
ASPECT = 15 / CW                   # line height / char width
RAMP = " .,:;-=+*#%@"
LIGHT = (lambda v: tuple(c / math.sqrt(sum(x * x for x in v)) for c in v))((-0.55, 0.5, 0.65))

L, W = 2.1, 0.52                   # board length / width
X0 = L / 2 - 0.27                  # where the tips start turning up


def half_width(x):
    ax = abs(x)
    if ax <= X0:                                   # sidecut: narrower waist
        return W / 2 * (0.86 + 0.14 * (ax / X0) ** 2)
    t = (ax - X0) / (L / 2 - X0)                   # rounded nose / tail
    return W / 2 * math.sqrt(max(0.0, 1 - t * t))


def lift(x):
    ax = abs(x)
    return 0.0 if ax <= X0 else 0.2 * ((ax - X0) / (L / 2 - X0)) ** 2


def dlift(x):
    ax = abs(x)
    if ax <= X0:
        return 0.0
    return math.copysign(0.4 * (ax - X0) / (L / 2 - X0) ** 2, x)


def norm(v):
    n = math.sqrt(sum(c * c for c in v)) or 1.0
    return tuple(c / n for c in v)


def samples():
    """(point, normal, kind) on the board, bindings and turntable, in board space."""
    pts = []
    for i in range(520):
        x = -L / 2 + L * i / 519
        hw, y = half_width(x), lift(x)
        n = norm((-dlift(x), 1.0, 0.0))
        for j in range(41):
            z = -hw + 2 * hw * j / 40
            pts.append(((x, y + 0.02, z), n, "deck%d" % (int((x * 2.2 + z * 1.6) * 2 + 10) % 2)))
            pts.append(((x, y - 0.02, z), (-n[0], -n[1], 0.0), "base"))
        for z in (-hw, hw):                          # edges
            pts.append(((x, y, z), (0.0, 0.0, math.copysign(1, z)), "edge"))
    for bx in (-0.36, 0.36):                         # bindings: low boxes, slightly angled
        ang = math.radians(15 if bx > 0 else -9)
        for i in range(24):
            for j in range(40):
                u, v = -0.09 + 0.18 * i / 23, -0.23 + 0.46 * j / 39
                x, z = bx + u * math.cos(ang) - v * math.sin(ang), u * math.sin(ang) + v * math.cos(ang)
                pts.append(((x, 0.14, z), (0.0, 1.0, 0.0), "bind"))
                if i in (0, 23):
                    for k in range(6):
                        pts.append(((x, 0.02 + 0.12 * k / 5, z), (math.copysign(1, u) * math.cos(ang), 0.0, math.copysign(1, u) * math.sin(ang)), "bind"))
    return pts


def disk(theta):
    """Turntable top + front rim, in world space (it turns with the board)."""
    pts, R, Y = [], 1.22, -0.06
    for i in range(160):
        a = 2 * math.pi * i / 160
        for j in range(20, 26):
            r = R * j / 25
            stripe = int((a + theta) / (2 * math.pi) * 24) % 2
            pts.append(((r * math.cos(a), Y, r * math.sin(a)), (0.0, 1.0, 0.0), "disk%d" % stripe))
        for k in range(5):
            pts.append(((R * math.cos(a), Y - 0.035 * k, R * math.sin(a)), (math.cos(a), 0.0, math.sin(a)), "rim"))
    return pts


BOARD = samples()


def render(theta):
    ct, st = math.cos(theta), math.sin(theta)
    ce, se = math.cos(ELEV), math.sin(ELEV)
    zbuf = [[-1e9] * COLS for _ in range(ROWS)]
    out = [[(" ", "")] * COLS for _ in range(ROWS)]

    def put(p, n, kind, spin):
        x, y, z = p
        nx, ny, nz = n
        if spin:
            x, z = x * ct - z * st, x * st + z * ct
            nx, nz = nx * ct - nz * st, nx * st + nz * ct
        # tilt the camera down by ELEV (rotate world about the x axis)
        y, z = y * ce - z * se, y * se + z * ce
        ny, nz = ny * ce - nz * se, ny * se + nz * ce
        c = int(round(COLS / 2 + x * SX))
        r = int(round(ROWS / 2 + 1.6 - y * SX / ASPECT))
        if not (0 <= c < COLS and 0 <= r < ROWS) or z <= zbuf[r][c]:
            return
        if nz < -0.05 and kind not in ("disk0", "disk1", "rim"):
            return                                   # back-facing
        zbuf[r][c] = z
        lum = max(0.0, nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2])
        if kind.startswith("disk"):
            out[r][c] = ("." if kind == "disk0" else ":", "d")
        elif kind == "rim":
            out[r][c] = ("=", "d")
        elif kind == "bind":
            out[r][c] = ("#" if lum > 0.55 else "%", "a")
        elif kind == "base":
            out[r][c] = (RAMP[1 + int(lum * 4)], "d")
        else:
            band = int(kind[-1]) if kind[-1].isdigit() else 0
            out[r][c] = ("-=+*#%"[min(5, int(lum * 4) + band)], "")

    for p, n, kind in BOARD:
        put(p, n, kind, True)
    return out


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def row_svg(cells, x, y):
    """One <text> per row, colour runs as <tspan>."""
    parts, cur, buf = [], None, ""
    for ch, cls in cells:
        if cls != cur and buf:
            parts.append(f'<tspan class="{cur}">{esc(buf)}</tspan>' if cur else esc(buf))
            buf = ""
        cur = cls
        buf += ch
    if buf.strip():
        parts.append(f'<tspan class="{cur}">{esc(buf)}</tspan>' if cur else esc(buf))
    body = "".join(parts).rstrip()
    return f'<text x="{x:.1f}" y="{y}" xml:space="preserve">{body}</text>' if body.strip() else ""


def showroom():
    top, lh = 52, 15
    h = top + ROWS * lh + 14
    x0 = (840 - COLS * CW) / 2
    step = PERIOD / FRAMES
    frames = []
    for f in range(FRAMES):
        img = render(2 * math.pi * f / FRAMES)
        rows = "".join(row_svg(img[r], x0, top + r * lh) for r in range(ROWS))
        still = " still" if f == STILL else ""
        frames.append(f'<g class="fr{still}" style="animation-delay:{f * step:.2f}s">{rows}</g>')
    pct = 100 / FRAMES
    anim = f"""<style>
.fr{{visibility:hidden;animation:fr {PERIOD}s steps(1,end) infinite}}
@keyframes fr{{0%{{visibility:visible}}{pct:.4f}%{{visibility:hidden}}100%{{visibility:hidden}}}}
@media (prefers-reduced-motion:reduce){{.fr{{animation:none}}.fr.still{{visibility:visible}}}}
</style>"""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="840" height="{h}" viewBox="0 0 840 {h}">
{css(h)}{anim}
<rect width="840" height="{h}" fill="#0b0d10"/>
{typed(32, "showroom")}
{late("".join(frames), end("showroom") + 0.2)}
{flakes(6, h)}
</svg>
"""


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--print":
        for row in render(2 * math.pi * int(sys.argv[2]) / FRAMES):
            print("".join(ch for ch, _ in row))
    else:
        (P / "showroom.svg").write_text(showroom())
        print("wrote showroom")
