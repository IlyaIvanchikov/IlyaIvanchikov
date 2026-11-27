"""Writes README.md: the cards in order, each as a <picture> that picks the light/dark and desktop/phone file."""
from svg import esc

phoneQuery = "(max-width: 600px)"


def picture(stem: str, alt: str, *, width: str = "100%", has_phone: bool = True, height: int | None = None) -> str:
    """GitHub honours <source media> inside <picture>, so one tag serves all four variants of a card."""
    sources = []
    if has_phone:
        sources.append(f'<source media="(prefers-color-scheme: dark) and {phoneQuery}" srcset="assets/{stem}-phone-dark.svg">')
        sources.append(f'<source media="{phoneQuery}" srcset="assets/{stem}-phone-light.svg">')
    sources.append(f'<source media="(prefers-color-scheme: dark)" srcset="assets/{stem}-desktop-dark.svg">')
    size = f'height="{height}"' if height else f'width="{width}"'
    return f'<picture>{"".join(sources)}<img src="assets/{stem}-desktop-light.svg" {size} alt="{esc(alt)}"></picture>'


def link(url: str, inner: str) -> str:
    return f'<a href="{esc(url)}">{inner}</a>'


def build_readme(*, profile: dict, alts: dict[str, str], post_stems: list[tuple[str, dict]]) -> str:
    """alts: the alt text of each card stem, written by build.py from the same numbers the card shows."""
    badges = " ".join(
        link(item["url"], picture(f"badge-{item['label']}", f"{item['label']} {item['handle']}", has_phone=False, height=40))
        for item in profile["links"]
    )
    repo_rows = "\n".join(
        link(f"https://github.com/{profile['githubUser']}/{name}", picture(f"repo-{name}", alts[f"repo-{name}"]))
        for name in profile["featuredRepos"]
    )
    more_repos = " · ".join(f'<a href="https://github.com/{profile["githubUser"]}/{name}">{name}</a>' for name in profile["moreRepos"])
    post_rows = "\n".join(link(post["url"], picture(stem, alts[stem])) for stem, post in post_stems)
    channel = profile["telegram"]["channel"]
    return f"""{picture("hero", alts["hero"])}

<p align="center">
{badges}
</p>

{picture("whoami", alts["whoami"])}

{picture("stats", alts["stats"])}

{picture("career", alts["career"])}

{picture("stack", alts["stack"])}

{picture("label-projects", "ls ~/projects")}

{repo_rows}

<p align="center"><sub>more: {more_repos}</sub></p>

{link(f"https://t.me/{channel}", picture("label-telegram", f"Latest posts on Telegram @{channel}"))}

{post_rows}

<p align="center"><sub>cards redrawn twice a day by a GitHub Action from public data · <a href="MAINTAINING.md">how this works</a></sub></p>
"""
