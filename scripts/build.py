"""Builds the whole profile: fetches public data, draws every card into assets/, writes README.md.

    python3 scripts/build.py            # live: fetch everything, then draw
    python3 scripts/build.py --offline  # no network: redraw from scripts/state.json (for design changes)

Every successful fetch is saved to scripts/state.json. When a source fails, the cards are drawn from the
saved copy and the script exits with code 1, so the GitHub Action turns red but still commits what is fresh.
"""
import json
import sys
from pathlib import Path

import cards
import fetch
from palette import layouts, themes
from readme import build_readme

root = Path(__file__).resolve().parent.parent
assetsDir = root / "assets"
statePath = root / "scripts" / "state.json"


def load_sources(profile: dict, *, offline: bool) -> tuple[dict, list[str]]:
    """Returns the data of every source and the names of the sources that fell back to the saved copy."""
    saved = json.loads(statePath.read_text()) if statePath.exists() else {}
    if offline:
        if not saved:
            sys.exit(f"--offline needs {statePath}, run once without --offline first")
        return saved, []

    user, telegram = profile["githubUser"], profile["telegram"]
    readers = {
        "github": lambda: fetch.fetch_github(user),
        "telegram": lambda: fetch.fetch_telegram(telegram["channel"], telegram["postCount"], telegram["skipLinePattern"]),
    }
    sources, stale = {}, []
    for name, read in readers.items():
        try:
            sources[name] = read()
        except fetch.SourceError as error:
            if name not in saved:
                sys.exit(f"{name}: {error}, and no saved copy in {statePath} to fall back to")
            print(f"WARNING {name}: {error}; drawing from the saved copy", file=sys.stderr)
            sources[name], stale = saved[name], stale + [name]
    return sources, stale


def write_card(stem: str, draw) -> None:
    """draw(theme, layout) -> svg; writes <stem>-<layout>-<theme>.svg for every combination."""
    for theme in themes:
        for layout in layouts:
            (assetsDir / f"{stem}-{layout}-{theme}.svg").write_text(draw(theme, layout))


def main() -> None:
    offline = "--offline" in sys.argv
    profile = json.loads((root / "profile.json").read_text())
    sources, stale = load_sources(profile, offline=offline)
    github, telegram = sources["github"], sources["telegram"]

    assetsDir.mkdir(exist_ok=True)
    for old_card in assetsDir.glob("*.svg"):  # posts and years come and go; drop cards nobody links any more
        old_card.unlink()
    alts: dict[str, str] = {}

    alts["hero"] = f"{profile['greeting']} {profile['tagline']}"
    write_card("hero", lambda theme, layout: cards.draw_hero(greeting=profile["greeting"], tagline=profile["tagline"], theme=theme, layout=layout))

    for item in profile["links"]:
        for theme in themes:
            (assetsDir / f"badge-{item['label']}-desktop-{theme}.svg").write_text(cards.draw_badge(label=item["label"], handle=item["handle"], theme=theme))

    facts = [(key, value) for key, value in profile["whoami"]]
    alts["whoami"] = "whoami: " + "; ".join(f"{key}: {value}" for key, value in facts)
    write_card("whoami", lambda theme, layout: cards.draw_whoami(facts=facts, theme=theme, layout=layout))

    tiles = [(value, label) for value, label in profile["statTiles"]] + [
        (telegram["subscribers"], "telegram readers"),
        (str(github["publicRepos"]), "public repos"),
        (str(github["starsEarned"]), "stars earned"),
    ]
    alts["stats"] = "In numbers: " + ", ".join(f"{label} {value}" for value, label in tiles)
    write_card("stats", lambda theme, layout: cards.draw_stats(user=profile["githubUser"], tiles=tiles, theme=theme, layout=layout))

    alts["career"] = "Career: " + "; ".join(f"{period} {company}, {role}" for period, company, role, _ in profile["career"])
    write_card("career", lambda theme, layout: cards.draw_career(entries=profile["career"], theme=theme, layout=layout))
    alts["stack"] = "Stack: " + "; ".join(f"{name}: {items}" for name, items in profile["stack"])
    write_card("stack", lambda theme, layout: cards.draw_stack(groups=profile["stack"], theme=theme, layout=layout))

    write_card("label-projects", lambda theme, layout: cards.draw_section_label(command="ls ~/projects", theme=theme, layout=layout))
    for name in profile["featuredRepos"]:
        if name not in github["repos"]:
            sys.exit(f"profile.json features '{name}', but {profile['githubUser']} has no public repo with that name")
        repo = github["repos"][name]
        alts[f"repo-{name}"] = f"{name}: {repo['description']} {repo['stars']} stars"
        write_card(f"repo-{name}", lambda theme, layout, name=name, repo=repo: cards.draw_repo(name=name, repo=repo, theme=theme, layout=layout))

    channel = profile["telegram"]["channel"]
    write_card("label-telegram", lambda theme, layout: cards.draw_section_label(command=f"tail -n {len(telegram['posts'])} @{channel}", theme=theme, layout=layout))
    post_stems = []
    for post in telegram["posts"]:
        stem = f"post-{post['id']}"
        alts[stem] = post["title"]
        post_stems.append((stem, post))
        write_card(stem, lambda theme, layout, post=post: cards.draw_post(post=post, theme=theme, layout=layout))

    (root / "README.md").write_text(build_readme(profile=profile, alts=alts, post_stems=post_stems))
    if not offline:
        statePath.write_text(json.dumps(sources, ensure_ascii=False, indent=1) + "\n")
    print(f"drew {len(list(assetsDir.glob('*.svg')))} cards into {assetsDir}")
    if stale:
        sys.exit(f"stale sources drawn from the saved copy: {', '.join(stale)}")


if __name__ == "__main__":
    main()
