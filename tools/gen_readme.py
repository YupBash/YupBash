"""Write README.md: one <picture> per block, dark by default, day variant for GitHub's light theme."""
from pathlib import Path

V = 15  # bump on every publish so GitHub's image cache refreshes
ROOT = Path(__file__).resolve().parent.parent
BLOCKS = [
    ("header", "BASH — dev", None),
    ("board", "ASCII snowboard views: top, side, front, base — bash pro 158", None),
    ("whoami", "whoami: just a random guy who likes building what he likes.", None),
    ("neofetch", "neofetch with a spinning snowflake: snow os, shell bash, study hr management (2nd year), editor claude code, status building stuff", None),
    ("stack", "Stack: rust 85%, html 7%, javascript 3%, python 2%, css 2%; cold resistance 100%, sleep schedule 404; tools: claude code, git", None),
    ("run-header", "git log --best-runs", None),
    ("run-geng-fi", "geng-fi — youtube music for windows, no browser", "https://github.com/YupBash/geng-fi"),
    ("run-bashsite", "BashSite — yupbash.vip", "https://github.com/YupBash/BashSite"),
    ("now-playing", "geng-fi --now-playing: come n go (yeat), kassav (sim01), babydoll (dominic fike), dnb (gemroz)", None),
    ("contact-header", "cat contact.txt", None),
    ("btn-discord", "Discord: Bash", "https://discordapp.com/users/852685497108267019"),
    ("btn-instagram", "Instagram @yupbash", "https://www.instagram.com/yupbash"),
    ("btn-tiktok", "TikTok @yupbash", "https://www.tiktok.com/@yupbash"),
    ("btn-site", "yupbash.vip", "https://yupbash.vip"),
    ("follow", "follow yupbash? [Y/n]", "https://github.com/YupBash"),
    ("exit", "exit: Stay here.", None),
    ("footer", "ASCII mountains", None),
]


def picture(name, alt):
    return (f'<picture><source media="(prefers-color-scheme: light)" srcset="./assets/light/{name}.svg?v={V}" />'
            f'<img src="./assets/{name}.svg?v={V}" width="100%" align="top" alt="{alt}" /></picture>')


def main():
    parts = []
    for name, alt, href in BLOCKS:
        pic = picture(name, alt)
        parts.append(f'<a href="{href}">{pic}</a>' if href else pic)
    (ROOT / "README.md").write_text('<div align="center">\n\n' + "".join(parts) + "\n\n</div>\n")


if __name__ == "__main__":
    main()
