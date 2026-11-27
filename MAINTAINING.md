# How this profile works

`README.md` and everything in `assets/` are **generated** — never edit them by hand, the next run overwrites them.

| You want to change… | Edit |
|---|---|
| greeting, tagline, whoami, stat tiles, career, stack, links, featured repos, Telegram channel | `profile.json` (hand-written; only repo and Telegram numbers are fetched) |
| colours, fonts, card widths | `scripts/palette.py` |
| how a card looks | `scripts/cards.py` (one `draw_*` function per card) |
| the order of cards on the page | `scripts/readme.py` |

## Run it locally

Needs only Python 3.10+ (standard library, nothing to install).

```bash
python3 scripts/build.py              # fetch live data, redraw all cards, rewrite README.md
python3 scripts/build.py --offline    # redraw from scripts/state.json, no network: use while tweaking the design
python3 -m unittest discover -s scripts -p "test_*.py"
```

Without `GITHUB_TOKEN` the GitHub API allows 60 requests/hour, enough for a few runs. To lift it:
`GITHUB_TOKEN=$(gh auth token) python3 scripts/build.py`.

## Where the numbers come from

All public, no secrets:

- **GitHub REST API** — public repos, followers, stars, featured repo details.
- **`t.me/s/<channel>`** — Telegram subscriber count and the newest posts. A post's title is its first line that
  does not match `telegram.skipLinePattern` in `profile.json` (skips the greeting line).

## The GitHub Action

`.github/workflows/refresh.yml` runs at 03:23 and 15:23 UTC, on manual dispatch, and on every push to `scripts/` or
`profile.json`. It runs the tests, builds, and commits `assets/`, `README.md` and `scripts/state.json` if they changed.

**When the run is red**, open the *build* step log:

- `WARNING <source>: … drawing from the saved copy` — that source was unreachable or GitHub/Telegram changed the
  page layout. The cards still show the last good numbers. One red run is usually a network blip; if it stays red,
  the parser in `scripts/fetch.py` for that source needs updating.
- `profile.json features '<name>', but … has no public repo` — a featured repo was renamed, deleted or made private:
  fix the list in `profile.json`.
- A failing **test** step — a code change broke a card; run the tests locally.
