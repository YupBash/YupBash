"""3D ASCII snowboard (twin, camber, two strap bindings with highbacks), rendered with r3d.

python3 tools/gen_board.py            print one frame per pose to the terminal
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from r3d import Material, mm, render, rot  # noqa: E402

HALF, CP = 0.79, 0.60          # half length, contact point (m)
TOP, GRAPHIC, SIDE, BASE, PLATE, HIGHBACK, STRAP, SHADOW, BASE_ART = range(9)
MATS = [Material(0.85, 0.45, 40), Material(0.85, 0.45, 40), Material(0.5), Material(0.5, 0.3, 30),
        Material(0.95, 0.25, 16), Material(0.95, 0.3, 16), Material(0.8, 0.15, 10), Material(-0.12),
        Material(0.75, 0.4, 30)]


def half_width(x):
    ax = abs(x)
    if ax <= CP:
        return 0.125 + 0.023 * (ax / CP) ** 2
    t = min(1.0, (ax - CP) / (HALF - CP))
    return 0.148 * max(0.0, 1 - t ** 2.4) ** (1 / 2.4)


def base_z(x):
    ax = abs(x)
    if ax <= CP:
        return 0.007 * (1 - (ax / CP) ** 2)
    t = (ax - CP) / (HALF - CP)
    return 0.085 * t ** 1.8


def thick(x):
    return 0.018 - 0.008 * (abs(x) / HALF) ** 2


def top_z(x):
    return base_z(x) + thick(x)


def slope(f, x, h=1e-4):
    return (f(x + h) - f(x - h)) / (2 * h)


def top_art(x, y, w):
    """Topsheet graphic: white tips and three bold diagonal stripes between the bindings."""
    if abs(x) > CP + 0.02:
        return True
    if abs(x) < 0.2:
        return (x * 4.2 + y * 3.4) % 1.0 < 0.3
    return False


def base_art(x, y):
    """Chevrons pointing to the nose on the base."""
    return (x * 5.0 - abs(y) * 7.0) % 1.0 < 0.38


def frange(a, b, step):
    n = max(1, int((b - a) / step))
    return [a + (b - a) * (k + 0.5) / n for k in range(n)]


def board(step):
    out = []
    for x in frange(-HALF, HALF, step):
        w = half_width(x)
        if w < 1e-3:
            continue
        zt, zb = top_z(x), base_z(x)
        dzt, dzb, dw = slope(top_z, x), slope(base_z, x), slope(half_width, x)
        nt = (-dzt, 0.0, 1.0)
        nb = (dzb, 0.0, -1.0)
        for y in frange(-w, w, step):
            m = GRAPHIC if top_art(x, y, w) else TOP
            out.append(((x, y, zt), nt, m, 0))
            out.append(((x, y, zb), nb, BASE_ART if base_art(x, y) else BASE, 2))
        for z in frange(zb, zt, step * 0.5):
            out.append(((x, w, z), (-dw, 1.0, 0.0), SIDE, 1))
            out.append(((x, -w, z), (-dw, -1.0, 0.0), SIDE, 1))
    return out


def binding(bx, angle, step, pid):
    a = math.radians(angle)
    ud = (-math.sin(a), math.cos(a))
    vd = (math.cos(a), math.sin(a))
    base = top_z(bx)
    pts = []

    def put(u, v, w, nu, nv, nw, m, sub):
        X = bx + u * ud[0] + v * vd[0]
        Y = u * ud[1] + v * vd[1]
        pts.append(((X, Y, base + w), (nu * ud[0] + nv * vd[0], nu * ud[1] + nv * vd[1], nw), m, pid + sub))

    hw, uh = 0.058, -0.11
    # baseplate with a rounded toe
    for u in frange(-0.11, 0.16, step):
        lim = hw if u < 0.12 else hw * math.sqrt(max(0.0, 1 - ((u - 0.12) / 0.04) ** 2))
        for v in frange(-lim, lim, step):
            put(u, v, 0.016, 0, 0, 1, PLATE, 0)
    # side rails, tall at the heel
    for u in frange(-0.11, 0.10, step):
        top = 0.016 + 0.05 * min(1.0, max(0.0, (0.10 - u) / 0.21))
        for w in frange(0.0, top, step * 0.7):
            put(u, hw, w, 0, 1, 0, PLATE, 1)
            put(u, -hw, w, 0, -1, 0, PLATE, 1)
    # heel cup
    for k in frange(math.pi / 2, 3 * math.pi / 2, step / hw):
        for w in frange(0.0, 0.07, step * 0.7):
            put(uh + hw * math.cos(k), hw * math.sin(k), w, math.cos(k), math.sin(k), 0, PLATE, 1)
    # highback: follows the heel cup, leans toward the toes, rounded top
    t = math.tan(math.radians(16))
    for k in frange(math.pi / 2 + 0.12, 3 * math.pi / 2 - 0.12, step / 0.07):
        side = abs(k - math.pi) / (math.pi / 2)
        top = 0.27 - 0.07 * side ** 2
        for w in frange(0.05, top, step * 0.7):
            r = hw + 0.012 * (w - 0.05) / 0.2
            n = (math.cos(k), math.sin(k), -t * math.cos(k))
            put(uh + r * math.cos(k) + (w - 0.05) * t, r * math.sin(k), w, *n, HIGHBACK, 2)
    # ankle strap and toe strap: padded arches over the foot
    for u0, u1, rv, rw, w0, sub in [(-0.065, 0.005, 0.066, 0.09, 0.03, 3), (0.085, 0.125, 0.062, 0.05, 0.02, 4)]:
        for u in frange(u0, u1, step):
            for k in frange(0.0, math.pi, step / rw):
                c, s = math.cos(k), math.sin(k)
                put(u, rv * c, w0 + rw * s, 0, c / rv, s / rw, STRAP, sub)
    return pts


def model(step=0.004):
    return board(step) + binding(0.27, 15, step, 10) + binding(-0.27, -9, step, 20)


B = ((1, 0, 0), (0, 0, 1), (0, 1, 0))   # board (x nose, y toe, z up) -> world (X right, Y up, Z to camera)


def stage(yaw):
    """Board -> turntable space (the floor is horizontal here)."""
    return mm(rot("y", yaw), B)


def camera(elev, roll):
    return mm(rot("z", roll), rot("x", elev))


def floor_shadow(pts, yaw, floor=-0.2, shift=(0.06, -0.05), every=3):
    """Board footprint dropped onto the floor, as model-space points (so the same matrix applies)."""
    S = stage(yaw)
    out = []
    for k, (p, _, m, _) in enumerate(pts):
        if m not in (TOP, GRAPHIC) or k % every:
            continue
        X = S[0][0] * p[0] + S[0][1] * p[1] + S[0][2] * p[2] + shift[0]
        Z = S[2][0] * p[0] + S[2][1] * p[1] + S[2][2] * p[2] + shift[1]
        q = (X, floor, Z)
        out.append(((S[0][0] * q[0] + S[1][0] * q[1] + S[2][0] * q[2],
                     S[0][1] * q[0] + S[1][1] * q[1] + S[2][1] * q[2],
                     S[0][2] * q[0] + S[1][2] * q[1] + S[2][2] * q[2]), (0, 0, 1), SHADOW, 99))
    return out


RAMP = " .:-=+*#%@"


SCHEMES = {
    # (top, graphic, binding lit, binding dark, highlight threshold)
    "ice": ("a", None, None, "d", 1.05),
    "spin": ("a", None, None, "d", 1.1),
    "dark": ("d", "a", None, "d", 1.0),
    "black-bindings": ("a", None, "d", "d", 1.05),
}
SCHEME = "ice"


def classify(m, lum, edge):
    top, graphic, b_lit, b_dark, hi = SCHEMES[SCHEME]
    if m == SHADOW:
        return "d"
    if m in (PLATE, HIGHBACK, STRAP):
        return b_lit if lum > 0.45 else b_dark
    if m == BASE_ART:
        return "a" if lum > 0.3 else "d"
    if m in (SIDE, BASE):
        return "d"
    if lum > hi:
        return None
    if m == GRAPHIC:
        return graphic
    return top if lum > 0.28 else "d"


def spin_pose(roll, elev=14, yaw=-16):
    """Board lying along X, rolled about its long axis: 0 = topsheet faces you, -90 = profile, -180 = base."""
    return mm(rot("x", elev), rot("y", yaw), rot("x", roll))


TOON = {
    # material: [(max lum, glyph, class), ...]; first band whose max is above lum wins
    TOP: [(0.32, ":", "d"), (0.62, "-", "a"), (0.95, "=", "a"), (9, "#", None)],
    GRAPHIC: [(0.32, ":", "d"), (0.62, "-", None), (0.95, "=", None), (9, "#", None)],
    SIDE: [(9, "-", "d")],
    BASE: [(0.4, ".", "d"), (9, ":", "d")],
    BASE_ART: [(0.4, "-", "d"), (9, "=", "a")],
    PLATE: [(0.35, ":", "d"), (0.7, "+", None), (9, "#", None)],
    HIGHBACK: [(0.35, ":", "d"), (0.7, "+", None), (9, "#", None)],
    STRAP: [(0.35, ":", "d"), (0.7, "+", None), (9, "#", None)],
    SHADOW: [(9, ".", "d")],
}


def toon(m, lum):
    for top, ch, cls in TOON[m]:
        if lum <= top:
            return ch, cls
    return TOON[m][-1][1:]


def frames(yaws, cols=150, rows=26, sx=3, sy=5, span=1.9, cy=0.55, elev=48, roll=0, dist=4.0, spin=0,
           ramp=RAMP, shadow=True, step=0.0028, scheme="ice", gain=1.0,
           key=(-0.45, 0.75, 0.55), spot=0.0, inner_all=1.0, fill=(0.8, 0.1, 0.4), use_toon=False):
    global SCHEME
    SCHEME = scheme
    pts = model(step)
    W, H = cols * sx, rows * sy
    out = []
    for yaw in yaws:
        if spin:
            allp, M = pts, spin_pose(yaw, elev)
        else:
            allp = pts + (floor_shadow(pts, yaw) if shadow else [])
            M = mm(camera(elev, roll), stage(yaw))
        fall = (lambda X, Y, Z: max(0.35, 1.0 - spot * ((X + 0.5) ** 2 + (Z - 0.3) ** 2))) if spot else None
        fr = render(allp, M, MATS, cols, rows, W / span, W / 2, H * cy, dist=dist, sx=sx, sy=sy,
                    key=key, fill=fill, falloff=fall)
        fr.lum = [v * gain for v in fr.lum]
        inner = None if inner_all else {p for p in range(10, 30)}
        out.append(fr.grid(ramp, classify, flat={SHADOW}, inner=inner, pick=toon if use_toon else None))
    return out


if __name__ == "__main__":
    for g in frames([float(a) for a in (sys.argv[1:] or ["0"])]):
        print("\n".join("".join(ch for ch, _ in row) for row in g))
        print("-" * 150)


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def grid_svg(grid, x0, y0, size, lh):
    """One <text> per non-empty row, one <tspan> per run of the same class."""
    cw = 0.6 * size
    out = []
    for r, row in enumerate(grid):
        first = next((i for i, (ch, _) in enumerate(row) if ch != " "), None)
        if first is None:
            continue
        last = max(i for i, (ch, _) in enumerate(row) if ch != " ")
        parts, cur, buf = [], "?", ""
        for ch, cls in row[first:last + 1] + [("\0", "!")]:
            if ch == " ":
                cls = cur
            if cls != cur and buf:
                parts.append(f'<tspan class="{cur}">{esc(buf)}</tspan>' if cur else esc(buf))
                buf = ""
            cur = cls
            buf += ch
        out.append(f'<text x="{x0 + first * cw:.1f}" y="{y0 + r * lh:.1f}" xml:space="preserve">{"".join(parts)}</text>')
    return "".join(out)


ROLL_STEPS = 32          # steps per back-and-forth; frames k and STEPS-k share one picture
ROLL_STEP_S = 0.19
ROLL_SPEC = dict(spin=1, elev=18, dist=4.0, span=1.72, rows=30, cols=176, cy=0.5, key=(-0.35, 0.55, 0.75),
                 fill=(0.3, -0.6, 0.75), inner_all=0, ramp=" .:-=+*#%", scheme="spin", gain=0.82, use_toon=True)


def roll_angle(k):
    """Rocks around the profile: topsheet seen at a low angle (-62) to a glimpse of the base (-116)."""
    return -89 - 27 * math.cos(2 * math.pi * k / ROLL_STEPS)


def spinner_svg(x0, y0, size=7.0, lh=7.7, delay=0.0):
    """The board rocking from topsheet to base through the profile, one <g> per distinct frame.
    Empty rows shared by every frame are cut. Returns (svg, rows used)."""
    half = ROLL_STEPS // 2
    grids = frames([roll_angle(k) for k in range(half + 1)], **ROLL_SPEC)
    used = [r for r in range(len(grids[0])) if any(any(ch != " " for ch, _ in g[r]) for g in grids)]
    grids = [g[used[0]:used[-1] + 1] for g in grids]
    period = ROLL_STEPS * ROLL_STEP_S
    css, groups = [], []
    for k, g in enumerate(grids):
        steps = sorted({k, (ROLL_STEPS - k) % ROLL_STEPS})
        keys = []
        for st in steps:
            a, b = 100 * st / ROLL_STEPS, 100 * (st + 1) / ROLL_STEPS
            keys.append(f"{a:.3f}%{{visibility:visible}}{b:.3f}%{{visibility:hidden}}")
        if steps[0] != 0:
            keys.insert(0, "0%{visibility:hidden}")
        css.append(f"@keyframes rb{k}{{{''.join(keys)}}}.rb{k}{{animation:rb{k} {period:.2f}s steps(1,end) {delay:.2f}s infinite}}")
        groups.append(f'<g class="rb rb{k}">{grid_svg(g, x0, y0, size, lh)}</g>')
    rest = half // 2          # the profile, shown when motion is off
    style = (f"<style>.rb{{visibility:hidden}}.rb text{{font-size:{size}px}}{''.join(css)}"
             f"@media (prefers-reduced-motion:reduce){{.rb{{animation:none!important}}.rb{rest}{{visibility:visible}}}}</style>")
    return style + "".join(groups), len(grids[0])
