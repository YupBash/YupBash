"""Generate the middle blocks (square corners) into src/. Run: python3 tools/gen_blocks.py [names...]"""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gen_frame import CW, css, flakes  # noqa: E402

P = Path(__file__).resolve().parent.parent / "src"
X = 34
PROMPT = '<tspan class="a">bash@peak:~$</tspan> '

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


def cmd(y, command):
    return f'<text x="{X}" y="{y}" xml:space="preserve">{PROMPT}{esc(command)}</text>'


def line(y, text, cls="", x=X):
    c = f' class="{cls}"' if cls else ""
    return f'<text{c} x="{x:.1f}" y="{y}" xml:space="preserve">{esc(text)}</text>'


def whoami():
    return block(96, "\n".join([
        cmd(32, "whoami"),
        line(60, "just a random guy who likes building what he likes."),
    ]), snow=4)


LANGS = [("rust", 85), ("html", 7), ("javascript", 3), ("python", 2), ("css", 2)]


def bar(x, y, label, pct, start):
    cells = max(1, int(pct / 10 + 0.5))
    lab = f"{label:<11}["
    parts = [line(y, lab + " " * 10 + "]", x=x), line(y, f"{pct}%", "d", x=x + (len(lab) + 12) * CW)]
    for i in range(10):
        cx = x + (len(lab) + i) * CW
        if i < cells:
            parts.append(f'<text class="a cell" x="{cx:.1f}" y="{y}" style="animation-delay:{start + i * 0.07:.2f}s">█</text>')
        else:
            parts.append(f'<text class="d" x="{cx:.1f}" y="{y}">░</text>')
    return "\n".join(parts)


def stack():
    rows = [cmd(32, "./drop-in --line=powder"), line(58, "loading rider profile ...... ok", "d")]
    for i, (lab, pct) in enumerate(LANGS):
        col, r = divmod(i, 3)
        rows.append(bar(X + col * 420, 90 + r * 26, lab, pct, 0.3 + i * 0.25))
    rows.append(line(176, f"{'tools':<11}", ""))
    rows.append(line(176, "claude code", "a", x=X + 12 * CW))
    return block(202, "\n".join(rows), snow=6, extra=True)


def run_header():
    return block(52, cmd(32, "git log --best-runs"), snow=2)


def run_card(name, desc, lang):
    right = 806 - len(lang) * CW
    return block(84, "\n".join([
        line(30, f"* {name}", "a"),
        f'<text class="a nudge" x="{X + (len(name) + 3) * CW:.1f}" y="30">→</text>',
        line(56, desc, "d", x=X + 2 * CW),
        line(30, lang, "d", x=right),
    ]), snow=3, extra=True)


def contact_header():
    return block(52, cmd(32, "cat contact.txt"), snow=2)


def contact_row(label, handle):
    return block(40, "\n".join([
        line(26, f"{label:<10}→ ", "d"),
        line(26, handle, "a", x=X + 12 * CW),
    ]), snow=1)


BLOCKS = {
    "whoami": whoami,
    "stack": stack,
    "run-header": run_header,
    "run-geng-fi": lambda: run_card("geng-fi", "youtube music for windows, no browser, ~25 MB of ram", "rust"),
    "run-bashsite": lambda: run_card("BashSite", "my corner of the internet: yupbash.vip", "html · js"),
    "contact-header": contact_header,
    "btn-discord": lambda: contact_row("discord", "Bash"),
    "btn-instagram": lambda: contact_row("instagram", "@yupbash"),
    "btn-tiktok": lambda: contact_row("tiktok", "@yupbash"),
    "btn-site": lambda: contact_row("site", "yupbash.vip"),
}

if __name__ == "__main__":
    for name in sys.argv[1:] or BLOCKS:
        (P / f"{name}.svg").write_text(BLOCKS[name]())
        print("wrote", name)
