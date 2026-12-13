"""Shared page timeline: commands type themselves one after another, outputs appear after.

Every block is its own image, but GitHub loads them together, so one global
timeline (seconds from page load) keeps the session in order.
"""
from gen_frame import CW

X = 34
CPS = 0.036                       # seconds per typed character
A, BG = "#8fd3ff", "#0b0d10"

# (key, command, how long its output takes before the next command starts)
SEQ = [
    ("showroom", "./showroom --spin board", 0.45),
    ("whoami", "whoami", 0.35),
    ("neofetch", "neofetch", 0.6),
    ("stack", "./drop-in --line=powder", 1.6),
    ("run", "git log --best-runs", 0.6),
    ("music", "geng-fi --now-playing", 0.8),
    ("contact", "cat contact.txt", 1.5),
    ("exit", "exit", 0.5),
]


def _timeline():
    t, out = 0.4, {}
    for key, command, hold in SEQ:
        end = t + len(command) * CPS
        out[key] = (t, end, command)
        t = end + 0.2 + hold
    out["footer"] = (t, t, "")
    return out


TL = _timeline()


def typed(y, key):
    """Prompt + command; a cover with a cursor slides right one character per step."""
    start, end, command = TL[key]
    n = len(command)
    x0, w = X + 13 * CW, n * CW
    esc = command.replace("&", "&amp;").replace("<", "&lt;")
    return f"""<text x="{X}" y="{y}" xml:space="preserve"><tspan class="a">bash@peak:~$</tspan> {esc}</text>
<style>@keyframes ty_{key}{{from{{visibility:visible;transform:translateX(0)}}to{{visibility:visible;transform:translateX({w:.1f}px)}}}}</style>
<g class="cov" style="animation:ty_{key} {end - start:.2f}s steps({n},end) {start:.2f}s backwards">\
<rect x="{x0:.1f}" y="{y - 15}" width="{w + CW + 6:.1f}" height="21" fill="{BG}"/>\
<rect x="{x0:.1f}" y="{y - 13}" width="{CW}" height="16" fill="{A}"/></g>"""


def late(svg, t):
    """Hidden until t seconds after load (visible at once when motion is off)."""
    return f'<g class="late" style="animation-delay:{t:.2f}s">{svg}</g>'


def end(key):
    return TL[key][1]
