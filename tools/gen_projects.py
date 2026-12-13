"""Featured projects: one big panel per project (text + live demo), then a strip of two half-width buttons.

python3 tools/gen_projects.py
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gen_board import grid_svg  # noqa: E402
from r3d import Material, mm, norm, render, rot  # noqa: E402
from ui import (A, BG, DIM, LINE, X, badges, block, bullets, button, esc, figlet_svg, line,  # noqa: E402
                panel_bottom, panel_sides, panel_top, rich)

P = Path(__file__).resolve().parent.parent / "src"
CARD_H = 340

TRACKS = [("come n go", "yeat"), ("kassav", "sim01"), ("babydoll", "dominic fike"), ("dnb", "gemroz")]
SONG = 6.0


# ---------------------------------------------------------------- geng-fi demo: overlay over a game

def window(x0, y0, w, h):
    return (f'<rect x="{x0 + .5}" y="{y0 + .5}" width="{w - 1}" height="{h - 1}" rx="8" fill="{BG}"'
            f' stroke="{DIM}" stroke-opacity=".75"/>'
            f'<path {LINE} d="M{x0} {y0 + 30.5} H{x0 + w}"/>')


NOTE = (f'<path fill="{A}" d="M4 1.2 11 0v8.6a2.1 2.1 0 1 1-1.3-1.9V2.6L5.3 3.3v6.6a2.1 2.1 0 1 1-1.3-1.9z"/>')


def game_scene(x0, y0, w, h):
    """A corridor in perspective, a crate, a crosshair: all dim so the overlay reads first."""
    top, bot = y0 + 31, y0 + h
    cx, cy = x0 + w / 2 + 20, y0 + 150
    fx0, fx1, fy0, fy1 = cx - 34, cx + 34, cy - 30, cy + 26
    lines = [f"M{x0} {top} L{fx0} {fy0}", f"M{x0 + w} {top} L{fx1} {fy0}",
             f"M{x0} {bot} L{fx0} {fy1}", f"M{x0 + w} {bot} L{fx1} {fy1}",
             f"M{fx0} {fy0} H{fx1} V{fy1} H{fx0} Z"]
    for k in range(1, 5):                      # floor joints
        t = k / 5
        yy = fy1 + (bot - fy1) * t ** 1.6
        xl = fx0 + (x0 - fx0) * t ** 1.6
        xr = fx1 + (x0 + w - fx1) * t ** 1.6
        lines.append(f"M{xl:.1f} {yy:.1f} H{xr:.1f}")
    # crate on the right
    bx, by, s = x0 + w - 96, y0 + 168, 46
    lines += [f"M{bx} {by} h{s} v{s} h-{s} Z", f"M{bx} {by} l{s} {s} M{bx + s} {by} l-{s} {s}",
              f"M{bx} {by} l12 -9 h{s} v{s} l-12 9 M{bx + s} {by} l12 -9"]
    out = f'<path fill="none" stroke="{DIM}" stroke-opacity=".38" d="{" ".join(lines)}"/>'
    out += (f'<path stroke="{A}" stroke-width="1.6" d="M{cx - 11} {cy} h6 M{cx + 5} {cy} h6 '
            f'M{cx} {cy - 11} v6 M{cx} {cy + 5} v6"/>')
    return out


def geng_fi_demo(x0=446, y0=46, w=360, h=276):
    out = [window(x0, y0, w, h),
           line(y0 + 20, "cs2.exe", "d", x=x0 + 14, size=11),
           line(y0 + 20, "─  □  ✕", "d", x=x0 + w - 14 - 7 * 6.6, size=11),
           game_scene(x0, y0, w, h)]
    # the geng-fi overlay, top left, as in the app
    ox, oy, ow, oh = x0 + 14, y0 + 44, 248, 76
    out.append(f'<rect x="{ox}" y="{oy}" width="{ow}" height="{oh}" rx="9" fill="{BG}" fill-opacity=".94"'
               f' stroke="{A}" stroke-opacity=".6"/>')
    out.append(f'<rect x="{ox + ow - 62}" y="{oy - 6}" width="50" height="12" rx="3" fill="{BG}"/>'
               + line(oy + 3.5, "geng-fi", "a", x=ox + ow - 58, size=9))
    cv = 54
    out.append(f'<rect x="{ox + 11}" y="{oy + 11}" width="{cv}" height="{cv}" rx="5" fill="{A}"/>'
               f'<circle cx="{ox + 11 + cv / 2}" cy="{oy + 11 + cv / 2}" r="20" fill="{BG}"/>'
               f'<circle cx="{ox + 11 + cv / 2}" cy="{oy + 11 + cv / 2}" r="14" fill="none" stroke="{DIM}" stroke-opacity=".7"/>'
               f'<circle cx="{ox + 11 + cv / 2}" cy="{oy + 11 + cv / 2}" r="6.5" fill="{A}"/>'
               f'<circle cx="{ox + 11 + cv / 2}" cy="{oy + 11 + cv / 2}" r="1.8" fill="{BG}"/>')
    tx = ox + cv + 24
    period = SONG * len(TRACKS)
    for i, (title, artist) in enumerate(TRACKS):
        first = " first" if i == 0 else ""
        out.append(f'<g class="trk{first}" style="animation-delay:{i * SONG:.2f}s">'
                   f'<text class="b" x="{tx}" y="{oy + 29}" style="font-size:13px">{esc(title)}</text>'
                   f'<text class="a" x="{tx}" y="{oy + 47}" style="font-size:12px">{esc(artist)}</text></g>')
    bw = ow - (tx - ox) - 14
    out.append(f'<rect x="{tx}" y="{oy + 58}" width="{bw}" height="3" rx="1.5" fill="{DIM}" fill-opacity=".6"/>'
               f'<rect class="prog" x="{tx}" y="{oy + 58}" width="{bw}" height="3" rx="1.5" fill="{A}"/>')
    # match-aware volume: buy time -> round live -> buy time
    hy = y0 + h - 16
    out.append(rich(x0 + 14, hy, [("+ ", "a"), ("100", "b")], 13))
    out.append(line(hy, "30 / 90", "b", x=x0 + w - 14 - 7 * 7.8, size=13))
    vx = x0 + w / 2 - 92
    for state, (label, lit, pct) in enumerate([("buy time", 10, "100%"), ("round live", 3, "30%")]):
        segs = "".join(f'<tspan class="{"a" if k < lit else "d"}">■</tspan>' for k in range(10))
        out.append(f'<g class="duck{state}">'
                   f'<text class="d" x="{x0 + w / 2:.1f}" y="{hy - 22}" text-anchor="middle" style="font-size:11px">'
                   f'{label}: music {pct}</text>'
                   f'<g transform="translate({vx:.1f} {hy - 11})">{NOTE}</g>'
                   f'<text x="{vx + 18:.1f}" y="{hy}" style="font-size:11px">{segs}</text>'
                   f'<text class="b" x="{vx + 18 + 10 * 6.6 + 8:.1f}" y="{hy}" style="font-size:11px">{pct}</text></g>')
    pct = 100 / len(TRACKS)
    css = (f"<style>.trk{{visibility:hidden;animation:trk {period}s steps(1,end) infinite}}"
           f"@keyframes trk{{0%{{visibility:visible}}{pct:.3f}%{{visibility:hidden}}100%{{visibility:hidden}}}}"
           f".prog{{transform-box:fill-box;transform-origin:left;animation:prog {SONG}s linear infinite}}"
           f"@keyframes prog{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}"
           f".duck0,.duck1{{animation:duck 9s steps(1,end) infinite}}.duck1{{animation-delay:-4.5s}}"
           f"@keyframes duck{{0%{{visibility:visible}}50%{{visibility:hidden}}100%{{visibility:hidden}}}}"
           f"@media (prefers-reduced-motion:reduce){{.trk,.prog,.duck0,.duck1{{animation:none}}"
           f".trk.first{{visibility:visible}}.prog{{transform:scaleX(.45)}}.duck1{{visibility:hidden}}}}</style>")
    return css + "".join(out)


# ---------------------------------------------------------------- BashSite demo: the site in a browser

def chrome_blob(frames=12, cols=44, rows=25, size=6.5):
    """A wobbling drop of liquid chrome as ASCII: sky above the horizon line, snow below, one highlight."""
    mats = [Material(1.0)]
    Lr = norm((-0.45, 0.65, 0.6))

    def shade(nx, ny, nz, X, Y, Z):
        rx, ry, rz = 2 * nz * nx, 2 * nz * ny, 2 * nz * nz - 1
        if ry > 0.1:
            env = 0.5 + 0.55 * min(1.0, ry * 1.3)
        elif ry > -0.06:
            env = 0.03
        else:
            env = 0.2 + 0.45 * min(1.0, -ry * 1.4)
        env += 0.45 * (1 - nz) ** 2
        return env + max(0.0, rx * Lr[0] + ry * Lr[1] + rz * Lr[2]) ** 28

    def surf(th, ph, t):
        r = (1 + 0.16 * math.sin(3 * th + t) * math.sin(2 * ph)
             + 0.09 * math.cos(5 * ph - 2 * t) + 0.07 * math.sin(2 * th - t))
        return (r * math.sin(ph) * math.cos(th), r * math.cos(ph), r * math.sin(ph) * math.sin(th))

    out = []
    for f in range(frames):
        t = 2 * math.pi * f / frames
        pts = []
        nth, nph = 260, 130
        for i in range(nth):
            th = 2 * math.pi * i / nth
            for j in range(1, nph):
                ph = math.pi * j / nph
                p = surf(th, ph, t)
                a = surf(th + 1e-3, ph, t)
                b = surf(th, ph + 1e-3, t)
                du = (a[0] - p[0], a[1] - p[1], a[2] - p[2])
                dv = (b[0] - p[0], b[1] - p[1], b[2] - p[2])
                n = (du[1] * dv[2] - du[2] * dv[1], du[2] * dv[0] - du[0] * dv[2], du[0] * dv[1] - du[1] * dv[0])
                pts.append((p, n, 0, 0))
        M = mm(rot("x", 12), rot("y", 30 * f / frames))
        W, H = cols * 3, rows * 6
        fr = render(pts, M, mats, cols, rows, W / 2.75, W / 2, H / 2, dist=9, shade=shade)
        out.append(fr.grid(" .:-=+*#%@", lambda m, lum, e: None if lum > 0.78 else ("a" if lum > 0.3 else "d")))
    return out


def blob_svg(x0, y0, size=6.5, lh=7.15, period=3.6):
    grids = chrome_blob()
    n = len(grids)
    pct = 100 / n
    css = (f"<style>.cb{{visibility:hidden;animation:cb {period}s steps(1,end) infinite}}.cb text{{font-size:{size}px}}"
           f"@keyframes cb{{0%{{visibility:visible}}{pct:.3f}%{{visibility:hidden}}100%{{visibility:hidden}}}}"
           f"@media (prefers-reduced-motion:reduce){{.cb{{animation:none}}.cb.first{{visibility:visible}}}}</style>")
    groups = "".join(f'<g class="cb{" first" if k == 0 else ""}" style="animation-delay:{k * period / n:.3f}s">'
                     f'{grid_svg(g, x0, y0, size, lh)}</g>' for k, g in enumerate(grids))
    return css + groups


LOCK = f'<path fill="none" stroke="{DIM}" stroke-width="1.2" d="M2.5 5V3.6a2.5 2.5 0 0 1 5 0V5"/><rect x="1" y="5" width="8" height="6" rx="1.2" fill="{DIM}"/>'


def site_demo(x0=34, y0=46, w=360, h=276):
    out = [window(x0, y0, w, h)]
    out += [f'<circle cx="{x0 + 16 + 13 * k}" cy="{y0 + 15.5}" r="4" fill="{DIM}" fill-opacity="{.9 - .2 * k:.1f}"/>' for k in range(3)]
    ux, uw = x0 + 64, w - 78
    out.append(f'<rect x="{ux}" y="{y0 + 6.5}" width="{uw}" height="18" rx="9" fill="none" stroke="{DIM}" stroke-opacity=".7"/>')
    mid = ux + uw / 2
    out.append(f'<g transform="translate({mid - 46:.1f} {y0 + 9.5})">{LOCK}</g>')
    out.append(line(y0 + 19.5, "yupbash.vip", "", x=mid - 30, size=11))
    # the site's HUD
    hy = y0 + 50
    out.append(line(hy, "≡ menu", "d", x=x0 + 14, size=9))
    out.append(rich(x0 + 104, hy, [("::yupbash.vip  ", "d"), ("● ", "a"), ("online", "d")], 9))
    out.append(line(hy, "20:18:3", "d", x=x0 + w - 14 - 8 * 5.4, size=9))
    for k in range(10):
        out.append(f'<text class="d tick" x="{x0 + w - 14 - 5.4:.1f}" y="{hy}" style="font-size:9px;animation-delay:{k}s">{(4 + k) % 10}</text>')
    out.append(f'<path {LINE} d="M{x0 + 14} {hy + 9.5} H{x0 + w - 14}"/>')
    # ::BASH in chrome letters, with a shine passing over them
    ty = y0 + 166
    out.append(f'<defs><linearGradient id="chr" x1="0" y1="0" x2="0" y2="1">'
               f'<stop offset="0" stop-color="#d9dde3"/><stop offset=".5" stop-color="#d9dde3"/>'
               f'<stop offset=".53" stop-color="{DIM}"/><stop offset=".72" stop-color="{A}"/><stop offset="1" stop-color="#d9dde3"/>'
               f'</linearGradient><clipPath id="chc"><text x="{x0 + 18}" y="{ty}" class="b" style="font-size:44px">::BASH</text></clipPath></defs>')
    out.append(f'<text x="{x0 + 18}" y="{ty}" class="b" fill="url(#chr)" style="font-size:44px;fill:url(#chr)">::BASH</text>')
    out.append(f'<g clip-path="url(#chc)"><rect class="shine" x="{x0 - 60}" y="{ty - 50}" width="26" height="70"'
               f' fill="#d9dde3" fill-opacity=".85" transform="skewX(-20)"/></g>')
    out.append(line(ty + 24, "content creator", "d", x=x0 + 20, size=10))
    out.append(blob_svg(x0 + 178, y0 + 64))
    by = y0 + h - 13
    out.append(f'<path {LINE} d="M{x0 + 14} {by - 13.5} H{x0 + w - 14}"/>')
    out.append(line(by, "x 1000  y 0420", "d", x=x0 + 14, size=9))
    out.append(line(by, "scroll >>>", "d", x=x0 + w / 2 - 27, size=9))
    out.append(rich(x0 + w - 14 - 12 * 5.4, by, [("01 / 05 ", "d"), ("home", "a")], 9))
    css = ("<style>.tick{visibility:hidden;animation:tick 10s steps(1,end) infinite}"
           "@keyframes tick{0%{visibility:visible}10%{visibility:hidden}100%{visibility:hidden}}"
           ".shine{animation:shine 4.5s ease-in-out infinite}"
           "@keyframes shine{0%{transform:skewX(-20deg) translateX(0)}45%{transform:skewX(-20deg) translateX(300px)}"
           "100%{transform:skewX(-20deg) translateX(300px)}}"
           "@media (prefers-reduced-motion:reduce){.tick,.shine{animation:none}.tick{visibility:hidden}}</style>")
    return css + "".join(out)


# ---------------------------------------------------------------- cards and button strips

def card_geng_fi():
    h = CARD_H
    title, _, th = figlet_svg("GENG-FI", X, 50, 10.5, shadow=False)
    body = [panel_top(h, 16, [("~/projects/", "d"), ("geng-fi", "b")], [("rust", "a")]),
            title,
            badges(X, 152, [("rust", True), ("windows", False), ("android", False), ("open source", False)]),
            line(186, "youtube music for windows,", "b", size=15),
            line(207, "made for gaming.", "b", size=15),
            line(236, "about 25 MB of ram, and your music goes", "d", size=13),
            line(254, "down when a game starts.", "d", size=13),
            bullets(X, 284, ["follows the match in cs2, dota 2, lol", "synced lyrics, in-game overlay",
                             "discord status, offline playlists"]),
            geng_fi_demo()]
    return block(h, "\n".join(body), snow=4)


def card_bashsite():
    h = CARD_H
    rx = 432
    title, _, th = figlet_svg("BASHSITE", rx, 50, 9.8, shadow=False)
    body = [panel_top(h, 16, [("~/projects/", "d"), ("BashSite", "b")], [("html, js", "a")]),
            site_demo(),
            title,
            badges(rx, 146, [("live", True), ("html", False), ("javascript", False), ("webgl", False)]),
            rich(rx, 180, [("my corner of the internet:", "b")], 15),
            rich(rx, 201, [("yupbash.vip", "a b")], 15),
            line(230, "a hand-made y2k site with liquid chrome,", "d", x=rx, size=13),
            line(248, "my latest videos, and a case simulator", "d", x=rx, size=13),
            line(266, "that only takes fake money.", "d", x=rx, size=13),
            bullets(rx, 296, ["no framework, no build step", "tested with playwright"])]
    return block(h, "\n".join(body), snow=4)


STRIP_H = 62


def strip_half(side, text, filled):
    """One half of a button row that also closes the panel above."""
    h, y = STRIP_H, 30
    svg, w = button(0, y, text, filled)
    x = 410 - w if side == "left" else 10
    svg, _ = button(x, y, text, filled)
    return block(h, panel_bottom(h - 10, side, w=420) + svg, snow=1, w=420)


BLOCKS = {
    "proj-geng-fi": card_geng_fi,
    "cta-geng-fi-repo": lambda: strip_half("left", "open repo", True),
    "cta-geng-fi-get": lambda: strip_half("right", "↓ download for windows", False),
    "proj-bashsite": card_bashsite,
    "cta-bashsite-repo": lambda: strip_half("left", "open repo", True),
    "cta-bashsite-site": lambda: strip_half("right", "↗ visit yupbash.vip", False),
}

if __name__ == "__main__":
    for name in sys.argv[1:] or BLOCKS:
        (P / f"{name}.svg").write_text(BLOCKS[name]())
        print("wrote", name)
