"""Snowboard 'product views': top, side, front, base, shown one after another with a label.

Run: python3 tools/gen_views.py --print   -> prints the four views
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gen_frame import CW  # noqa: E402

W = 70           # board outline width in columns


def outline(inner_rows):
    """Rounded board outline (nose/tail) around 3 inner rows of width W-2."""
    a, b, c = inner_rows
    return [
        "     " + "_" * (W - 8),
        "   .'" + " " * (W - 8) + "'.",
        "  /" + a.center(W - 4) + "\\",
        " |" + b.center(W - 2) + "|",
        "  \\" + c.center(W - 4) + "/",
        "   '." + "_" * (W - 8) + ".'",
    ]


def place(width, items):
    row = [" "] * width
    for col, text in items:
        for i, ch in enumerate(text):
            row[col + i] = ch
    return "".join(row)


def top():
    w = W - 2
    bind_l, bind_r = "|##||##|=", "=|##||##|"
    l, r = 9, w - 9 - len(bind_r)
    rows = [place(w, [(l, bind_l), (r, bind_r)]),
            place(w, [(l, bind_l), (r, bind_r), ((w - 13) // 2, "B   A   S   H")]),
            place(w, [(l, bind_l), (r, bind_r)])]
    out = outline([x[1:-1] if len(x) > W - 4 else x for x in rows])
    out[3] = " |" + rows[1] + "|"
    out[2] = "  /" + rows[0][1:-1] + "\\"
    out[4] = "  \\" + rows[2][1:-1] + "/"
    return out


def side():
    hb = ["|\\", "| \\", "|  \\___"]
    l, r = 14, W - 21
    rows = [place(W + 2, [(l, hb[k]), (r, hb[k])]) for k in range(3)]
    deck = list("  \\" + "_" * (W - 4) + "/")
    for col in (l, r):
        deck[col] = "|"
        deck[col + 6] = "|"
    base = "   '-." + "_" * (W - 10) + ".-'"
    return [""] + rows + ["".join(deck), base]


def front():
    """Board standing up, deck facing you, like on a shop wall."""
    art = [" .-----. ",
           "/       \\",
           "| [===] |",
           "|   B   |",
           "|   A   |",
           "|   S   |",
           "|   H   |",
           "| [===] |",
           "\\       /",
           " '-----' "]
    pad = " " * ((W + 2 - 9) // 2)
    return [pad + l for l in art]


def base():
    w = W - 4
    wave = "~" * (w - 8)
    mid = ">" * 16 + "   B A S H  ·  1 5 8   " + "<" * 16
    return outline([wave.center(w), mid.center(w + 2), wave.center(w)])


VIEWS = [("top", top()), ("side", side()), ("front", front()), ("base", base())]



def board_svg():
    from anim import end, late, typed
    from gen_blocks import block, esc, line
    hold, x0, top_y, lh = 2.6, (840 - 72 * CW) / 2, 100, 17
    t0 = end("board") + 0.25
    period = hold * len(VIEWS)
    groups = []
    for i, (name, rows) in enumerate(VIEWS):
        tabs = "".join(
            f'<tspan class="a">[{n}]</tspan>   ' if n == name else f'<tspan class="d"> {n} </tspan>   '
            for n, _ in VIEWS)
        tall = max(len(v) for _, v in VIEWS)
        off = (tall - len(rows)) / 2
        art = "".join(f'<text x="{x0:.1f}" y="{top_y + (r + off) * lh:.1f}" xml:space="preserve">{esc(l)}</text>'
                      for r, l in enumerate(rows) if l.strip())
        first = " first" if i == 0 else ""
        groups.append(f'<g class="vw{first}" style="animation-delay:{t0 + i * hold:.2f}s">'
                      f'<text x="{x0:.1f}" y="64" xml:space="preserve">{tabs.rstrip()}</text>{art}</g>')
    pct = 100 / len(VIEWS)
    css = (f"<style>.vw{{visibility:hidden;animation:vw {period}s steps(1,end) infinite}}"
           f"@keyframes vw{{0%{{visibility:visible}}{pct:.3f}%{{visibility:hidden}}100%{{visibility:hidden}}}}"
           f"@media (prefers-reduced-motion:reduce){{.vw{{animation:none}}.vw.first{{visibility:visible}}}}</style>")
    spec = line(276, "bash pro 158  ·  twin tip  ·  camber  ·  all mountain", "d", x=x0)
    return block(296, "\n".join([typed(32, "board"), css, late("".join(groups) + spec, t0 - 0.05)]), snow=5)


def write():
    out = Path(__file__).resolve().parent.parent / "src" / "board.svg"
    out.write_text(board_svg())
    print("wrote board")


if __name__ == "__main__":
    if "--print" in sys.argv:
        for name, rows in VIEWS:
            print("==", name)
            print("\n".join(rows))
    else:
        write()
