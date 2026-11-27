"""Colours and fonts for every card. Change the look here; nothing else holds a colour."""
from typing import Literal, get_args

Theme = Literal["light", "dark"]
Layout = Literal["desktop", "phone"]
themes: tuple[Theme, ...] = get_args(Theme)
layouts: tuple[Layout, ...] = get_args(Layout)

# A system monospace stack: an SVG shown through <img> cannot load web fonts, and every OS ships one of these
# with Latin and Cyrillic glyphs. All of them advance 0.6em per character, which the text wrapping relies on.
fontStack = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'DejaVu Sans Mono', 'Liberation Mono', monospace"
monoCharWidthEm = 0.6

colours: dict[Theme, dict[str, str]] = {
    "dark": {
        "card": "#0d1117",
        "chrome": "#161b22",
        "border": "#30363d",
        "text": "#e6edf3",
        "muted": "#8b949e",
        "green": "#3fb950",
        "blue": "#58a6ff",
        "amber": "#d29922",
        "purple": "#bc8cff",
        "dotRed": "#f85149",
        "dotAmber": "#d29922",
        "dotGreen": "#3fb950",
    },
    "light": {
        "card": "#ffffff",
        "chrome": "#f6f8fa",
        "border": "#d0d7de",
        "text": "#1f2328",
        "muted": "#59636e",
        "green": "#1a7f37",
        "blue": "#0969da",
        "amber": "#9a6700",
        "purple": "#8250df",
        "dotRed": "#cf222e",
        "dotAmber": "#bf8700",
        "dotGreen": "#1a7f37",
    },
}

# Language dot colours, as GitHub shows them. A language missing here gets the muted colour.
languageColours = {
    "TypeScript": "#3178c6",
    "JavaScript": "#f1e05a",
    "Python": "#3572A5",
    "Go": "#00ADD8",
    "HTML": "#e34c26",
    "CSS": "#663399",
}

# viewBox widths. Desktop cards render at the README's ~840px column; phone cards use a narrower viewBox,
# so the same font size comes out larger on a ~360px screen.
cardWidth: dict[Layout, int] = {"desktop": 840, "phone": 480}
