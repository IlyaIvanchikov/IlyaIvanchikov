"""Draws each card as an SVG string. Every function takes the theme and the layout and returns one finished file."""
import hashlib
from datetime import date

from palette import Layout, Theme, cardWidth, colours, languageColours
from svg import (
    chromeHeight, document, measure_text, prompt, spans, strip_symbols, text, window_chrome, wrap_text,
)

padding: dict[Layout, int] = {"desktop": 28, "phone": 20}
monthNames = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


def format_short_date(iso_day: str) -> str:
    day = date.fromisoformat(iso_day)
    return f"{day.day:02d} {monthNames[day.month - 1]} {day.year}"


def draw_hero(*, greeting: str, tagline: str, theme: Theme, layout: Layout) -> str:
    c, width, pad = colours[theme], cardWidth[layout], padding[layout]
    greeting_size = 40 if layout == "desktop" else 30
    tagline_size = 16 if layout == "desktop" else 15
    y = chromeHeight + 38
    body = [window_chrome(width=width, theme=theme, title="ilya@github: ~"), prompt(pad, y, "cat hello.txt", theme)]
    y += greeting_size + 16
    body.append(text(pad, y, greeting, size=greeting_size, fill=c["text"], weight=700))
    y += 14
    for line in wrap_text(tagline, width - 2 * pad, tagline_size, max_lines=7):
        y += tagline_size * 1.55
        body.append(text(pad, y, line, size=tagline_size, fill=c["muted"]))
    y += 38
    body.append(prompt(pad, y, "", theme))
    cursor_x = pad + measure_text("ilya:~$ ", 14)
    body.append(f'<rect class="cursor" x="{cursor_x:.1f}" y="{y - 13}" width="9" height="17" fill="{c["green"]}"/>')
    return document(width=width, height=y + 26, theme=theme, body="".join(body), title=f"{greeting} {tagline}")


def draw_badge(*, label: str, handle: str, theme: Theme) -> str:
    c, size, height = colours[theme], 14, 40
    label_width = measure_text(label, size) + 28
    width = label_width + measure_text(handle, size) + 28
    body = (
        f'<path d="M0.5 10.5 a10 10 0 0 1 10 -10 h{label_width - 10.5:.1f} v{height - 1} h-{label_width - 10.5:.1f} a10 10 0 0 1 -10 -10 z" fill="{c["chrome"]}"/>'
        f'<line x1="{label_width:.1f}" y1="0.5" x2="{label_width:.1f}" y2="{height - 0.5}" stroke="{c["border"]}"/>'
        + text(14, height / 2 + 5, label, size=size, fill=c["green"], weight=600)
        + text(label_width + 14, height / 2 + 5, handle, size=size, fill=c["text"])
    )
    return document(width=width, height=height, theme=theme, body=body, title=f"{label} {handle}")


def draw_stats(*, user: str, tiles: list[tuple[str, str]], theme: Theme, layout: Layout) -> str:
    """tiles: [(value, label), ...], drawn as a grid of big numbers."""
    c, width, pad = colours[theme], cardWidth[layout], padding[layout]
    columns = 3 if layout == "desktop" else 2
    tile_width, tile_height = (width - 2 * pad) / columns, 78
    top = chromeHeight + 34
    body = [window_chrome(width=width, theme=theme, title="stats"), prompt(pad, top, f"gh stats --user {user}", theme)]
    grid_top = top + 22
    for index, (value, label) in enumerate(tiles):
        x = pad + (index % columns) * tile_width
        y = grid_top + (index // columns) * tile_height
        body.append(f'<rect x="{x + 4:.1f}" y="{y:.1f}" width="{tile_width - 8:.1f}" height="{tile_height - 10}" rx="6" fill="{c["chrome"]}" stroke="{c["border"]}"/>')
        body.append(text(x + 18, y + 32, value, size=24, fill=c["green"], weight=700))
        body.append(text(x + 18, y + 52, label, size=12, fill=c["muted"]))
    rows = -(-len(tiles) // columns)
    height = grid_top + rows * tile_height + 14
    summary = ", ".join(f"{label}: {value}" for value, label in tiles)
    return document(width=width, height=height, theme=theme, body="".join(body), title=f"GitHub stats: {summary}")


def draw_career(*, entries: list[list[str]], theme: Theme, layout: Layout) -> str:
    """entries: [[period, company, role, summary], ...], newest first, drawn as `git log` output."""
    c, width, pad = colours[theme], cardWidth[layout], padding[layout]
    y = chromeHeight + 34
    body = [window_chrome(width=width, theme=theme, title="career"), prompt(pad, y, "git log --oneline career", theme)]
    for index, (period, company, role, summary) in enumerate(entries):
        commit_hash = hashlib.sha1(f"{period}{company}".encode()).hexdigest()[:7]
        y += 34
        head = [(commit_hash + " ", c["amber"])]
        if index == 0:
            head.append(("(HEAD -> now) ", c["green"]))
        head.append((company, c["text"]))
        if layout == "desktop":
            head.append((f" · {role}", c["muted"]))
            body.append(text(width - pad, y, period, size=13, fill=c["muted"], anchor="end"))
        body.append(spans(pad, y, head, size=15, weight=600))
        if layout == "phone":  # too narrow for one line: role and period go underneath
            y += 21
            body.append(text(pad + measure_text("1234567 ", 15), y, f"{role} · {period}", size=13, fill=c["text"]))
        for line in wrap_text(summary, width - 2 * pad - measure_text("1234567 ", 15), 13, max_lines=3):
            y += 20
            body.append(text(pad + measure_text("1234567 ", 15), y, line, size=13, fill=c["muted"]))
    summary_text = "; ".join(f"{period} {company}, {role}: {summary}" for period, company, role, summary in entries)
    return document(width=width, height=y + 28, theme=theme, body="".join(body), title=f"Career: {summary_text}")


def draw_stack(*, groups: list[list[str]], theme: Theme, layout: Layout) -> str:
    """groups: [[name, "item, item, ..."], ...], drawn as a YAML file."""
    c, width, pad, size = colours[theme], cardWidth[layout], padding[layout], 14
    key_width = max(len(name) for name, _ in groups) + 2
    value_x = pad + measure_text("x" * key_width, size)
    y = chromeHeight + 34
    body = [window_chrome(width=width, theme=theme, title="stack.yml"), prompt(pad, y, "cat stack.yml", theme)]
    y += 10
    for name, items in groups:
        for index, line in enumerate(wrap_text(items, width - pad - value_x, size, max_lines=3)):
            y += size * 1.7
            if index == 0:
                body.append(spans(pad, y, [(name, c["purple"]), (":", c["muted"])], size=size))
            body.append(text(value_x, y, line, size=size, fill=c["green"]))
    summary_text = "; ".join(f"{name}: {items}" for name, items in groups)
    return document(width=width, height=y + 26, theme=theme, body="".join(body), title=f"Stack: {summary_text}")


def draw_whoami(*, facts: list[tuple[str, str]], theme: Theme, layout: Layout) -> str:
    c, width, pad, size = colours[theme], cardWidth[layout], padding[layout], 15
    key_width = max(len(key) for key, _ in facts) + 2
    value_x = pad + measure_text("x" * key_width, size)
    y = chromeHeight + 34
    body = [window_chrome(width=width, theme=theme, title="whoami"), prompt(pad, y, "whoami --verbose", theme)]
    y += 10
    for key, value in facts:
        for index, line in enumerate(wrap_text(value, width - pad - value_x, size, max_lines=3)):
            y += size * 1.65
            if index == 0:
                body.append(text(pad, y, key, size=size, fill=c["blue"]))
            body.append(text(value_x, y, line, size=size, fill=c["text"]))
    summary = "; ".join(f"{key}: {value}" for key, value in facts)
    return document(width=width, height=y + 26, theme=theme, body="".join(body), title=f"whoami: {summary}")


def draw_section_label(*, command: str, theme: Theme, layout: Layout) -> str:
    width, pad = cardWidth[layout], padding[layout]
    return document(width=width, height=52, theme=theme, body=prompt(pad, 32, command, theme, size=16), title=command)


def draw_repo(*, name: str, repo: dict, theme: Theme, layout: Layout) -> str:
    c, width, pad = colours[theme], cardWidth[layout], padding[layout]
    body = [
        spans(pad, 38, [("~/", c["muted"]), (name, c["blue"])], size=18, weight=700),
        text(width - pad, 38, f"★ {repo['stars']}", size=15, fill=c["amber"], weight=600, anchor="end"),
    ]
    y = 44
    for line in wrap_text(repo["description"], width - 2 * pad, 14, max_lines=2):
        y += 23
        body.append(text(pad, y, line, size=14, fill=c["text"]))
    footer_y = 44 + 2 * 23 + 32
    footer_x = pad
    if repo["language"]:
        dot_colour = languageColours.get(repo["language"], c["muted"])
        body.append(f'<circle cx="{pad + 6}" cy="{footer_y - 4.5}" r="6" fill="{dot_colour}"/>')
        body.append(text(pad + 18, footer_y, repo["language"], size=13, fill=c["muted"]))
        footer_x = pad + 18 + measure_text(repo["language"], 13) + 22
    body.append(text(footer_x, footer_y, f"pushed {format_short_date(repo['pushedAt'])}", size=13, fill=c["muted"]))
    title = f"{name}: {repo['description']} {repo['stars']} stars"
    return document(width=width, height=footer_y + 22, theme=theme, body="".join(body), title=title)


def draw_post(*, post: dict, theme: Theme, layout: Layout) -> str:
    c, width, pad = colours[theme], cardWidth[layout], padding[layout]
    meta = format_short_date(post["postedAt"]) + (f"  ·  {post['views']} views" if post["views"] else "")
    body = [text(pad, 30, meta, size=12, fill=c["muted"]), text(width - pad, 30, f"#{post['id']} →", size=12, fill=c["blue"], anchor="end")]
    title = strip_symbols(post["title"])
    y = 30
    for line in wrap_text(title, width - 2 * pad, 15, max_lines=2):
        y += 24
        body.append(text(pad, y, line, size=15, fill=c["text"], weight=600))
    return document(width=width, height=30 + 2 * 24 + 22, theme=theme, body="".join(body), title=f"{title} ({meta})")

