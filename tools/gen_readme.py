"""Write README.md: one <picture> per block, dark by default, day variant for GitHub's light theme."""
from pathlib import Path

V = 17  # bump on every publish so GitHub's image cache refreshes
ROOT = Path(__file__).resolve().parent.parent
REPO = "https://github.com/YupBash"
BLOCKS = [
    # (name, alt, link, width %) -- images whose widths add up to 100 sit side by side
    ("header", "BASH in snow-capped block letters. whoami: just a random guy who likes building what he likes.", None, 100),
    ("board", "A 3D ASCII snowboard rocking from its topsheet to its base: 158 cm, twin, camber", None, 100),
    ("about", "neofetch with a spinning snowflake: snow os, shell bash, study hr management (2nd year), editor claude code, status building stuff", None, 100),
    ("stack", "Stack: rust 85%, html 7%, javascript 3%, python 2%, css 2%; cold resistance 100%, sleep schedule 404; tools: claude code, git", None, 100),
    ("proj-geng-fi", "geng-fi: youtube music for windows, made for gaming. About 25 MB of RAM; the music goes down when a game starts.", f"{REPO}/geng-fi", 50),
    ("proj-bashsite", "BashSite: my corner of the internet, yupbash.vip. A hand-made Y2K site with liquid chrome in WebGL.", f"{REPO}/BashSite", 50),
    ("cta-geng-fi-repo", "Open the geng-fi repo", f"{REPO}/geng-fi", 25),
    ("cta-geng-fi-get", "Download geng-fi for Windows", f"{REPO}/geng-fi/releases/latest", 25),
    ("cta-bashsite-repo", "Open the BashSite repo", f"{REPO}/BashSite", 25),
    ("cta-bashsite-site", "Visit yupbash.vip", "https://yupbash.vip", 25),
    ("contact-head", "cat contact.txt", None, 100),
    ("contact-discord", "Discord: Bash", "https://discordapp.com/users/852685497108267019", 50),
    ("contact-instagram", "Instagram @yupbash", "https://www.instagram.com/yupbash", 50),
    ("contact-tiktok", "TikTok @yupbash", "https://www.tiktok.com/@yupbash", 50),
    ("contact-site", "Website: yupbash.vip", "https://yupbash.vip", 50),
    ("follow", "follow yupbash? [Y/n]", REPO, 100),
    ("exit", "exit: Stay here.", None, 100),
    ("footer", "ASCII mountains", None, 100),
]


def picture(name, alt, width):
    return (f'<picture><source media="(prefers-color-scheme: light)" srcset="./assets/light/{name}.svg?v={V}" />'
            f'<img src="./assets/{name}.svg?v={V}" width="{width}%" align="top" alt="{alt}" /></picture>')


def main():
    parts = []
    for name, alt, href, width in BLOCKS:
        pic = picture(name, alt, width)
        parts.append(f'<a href="{href}">{pic}</a>' if href else pic)
    (ROOT / "README.md").write_text('<div align="center">\n\n' + "".join(parts) + "\n\n</div>\n")


if __name__ == "__main__":
    main()
