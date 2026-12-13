"""Hero: snow-capped BASH in block letters, whoami typed on the right."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from anim import end, late, typed  # noqa: E402
from gen_frame import CW, css, flakes, gusts, top_round  # noqa: E402
from ui import bullets, figlet_svg, line  # noqa: E402

P = Path(__file__).resolve().parent.parent / "src"


def hero():
    h = 262
    logo, lw, lh = figlet_svg("BASH", 34, 50, 22)
    rx = 488
    t = end("whoami")
    about = late(
        line(126, "just a random guy who likes", x=rx) + line(147, "building what he likes.", x=rx)
        + bullets(rx, 186, ["rust apps and websites", "hr student, 2nd year", "snowboard all winter"], size=13, lh=22),
        t + 0.15)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="840" height="{h}" viewBox="0 0 840 {h}">
{css(h)}
{top_round(h)}
{logo}
<text class="a" x="{806 - 11 * CW:.1f}" y="34">yupbash.vip</text>
{typed(96, "whoami", x=rx)}
{about}
{gusts([(22, 0, "~  ~~~   ~"), (246, 2.6, "~~   ~  ~")])}
{flakes(16, h)}
</svg>
"""


if __name__ == "__main__":
    (P / "header.svg").write_text(hero())
    print("wrote header")
