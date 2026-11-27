"""Small helpers for writing SVG by hand: escaping, text wrapping and the terminal-window frame."""
import re
import textwrap
from xml.sax.saxutils import escape

from palette import Theme, colours, fontStack, monoCharWidthEm

# Emoji and other astral-plane symbols have no fixed width in a monospace font and break the layout.
astralSymbols = re.compile("[\U00010000-\U0010FFFF☀-➿️‍]")


def strip_symbols(text: str) -> str:
    return " ".join(astralSymbols.sub("", text).split())


def esc(text: str) -> str:
    return escape(text, {'"': "&quot;"})


def measure_text(text: str, size: float) -> float:
    return len(text) * size * monoCharWidthEm


def chars_that_fit(width: float, size: float) -> int:
    return max(1, int(width / (size * monoCharWidthEm)))


def wrap_text(text: str, width: float, size: float, max_lines: int) -> list[str]:
    """Wraps to the pixel width; the last kept line ends with an ellipsis when text was cut."""
    lines = textwrap.wrap(text, chars_that_fit(width, size)) or [""]
    if len(lines) <= max_lines:
        return lines
    kept = lines[:max_lines]
    kept[-1] = kept[-1][: chars_that_fit(width, size) - 1].rstrip() + "…"
    return kept


def text(x: float, y: float, content: str, *, size: float, fill: str, weight: int = 400, anchor: str = "start") -> str:
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
        f'text-anchor="{anchor}">{esc(content)}</text>'
    )


def spans(x: float, y: float, parts: list[tuple[str, str]], *, size: float, weight: int = 400) -> str:
    """One line of differently coloured pieces, e.g. a shell prompt: [(text, colour), ...]."""
    tspans = "".join(f'<tspan fill="{fill}">{esc(piece)}</tspan>' for piece, fill in parts)
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" xml:space="preserve">{tspans}</text>'


def prompt(x: float, y: float, command: str, theme: Theme, size: float = 14) -> str:
    c = colours[theme]
    return spans(x, y, [("ilya", c["green"]), (":", c["muted"]), ("~", c["blue"]), ("$ ", c["muted"]), (command, c["text"])], size=size)


def document(*, width: float, height: float, theme: Theme, body: str, title: str) -> str:
    c = colours[theme]
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width:.0f}" height="{height:.0f}" '
        f'viewBox="0 0 {width:.0f} {height:.0f}" role="img" aria-label="{esc(title)}">'
        f"<title>{esc(title)}</title>"
        f"<style>text{{font-family:{fontStack}}}"
        "@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}.cursor{animation:blink 1.1s steps(1) infinite}"
        "@media (prefers-reduced-motion:reduce){.cursor{animation:none}}</style>"
        f'<rect x="0.5" y="0.5" width="{width - 1:.0f}" height="{height - 1:.0f}" rx="10" fill="{c["card"]}" stroke="{c["border"]}"/>'
        f"{body}</svg>"
    )


chromeHeight = 34


def window_chrome(*, width: float, theme: Theme, title: str) -> str:
    """The title bar of a terminal window: three dots on the left, the title centred."""
    c = colours[theme]
    dots = "".join(
        f'<circle cx="{18 + i * 18}" cy="{chromeHeight / 2}" r="5.5" fill="{c[key]}" opacity="0.85"/>'
        for i, key in enumerate(("dotRed", "dotAmber", "dotGreen"))
    )
    return (
        f'<path d="M0.5 10.5 a10 10 0 0 1 10 -10 h{width - 21:.0f} a10 10 0 0 1 10 10 v{chromeHeight - 10.5} h-{width - 1:.0f} z" fill="{c["chrome"]}"/>'
        f'<line x1="0.5" y1="{chromeHeight}" x2="{width - 0.5:.0f}" y2="{chromeHeight}" stroke="{c["border"]}"/>'
        f"{dots}{text(width / 2, chromeHeight / 2 + 4.5, title, size=12, fill=c['muted'], anchor='middle')}"
    )
