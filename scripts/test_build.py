"""Offline checks: every card is valid XML, whatever text goes into it.

    python3 -m unittest discover -s scripts -p "test_*.py"
"""
import unittest
import xml.dom.minidom

import cards
from palette import layouts, themes

class CardsAreValidXmlTest(unittest.TestCase):
    def test_every_card_parses(self):
        repo = {"description": "A <tool> & more", "stars": 3, "language": "Go", "pushedAt": "2026-11-01", "url": ""}
        post = {"id": 1, "postedAt": "2026-11-01", "views": "10", "title": "Привет 🙌 & <hi>", "url": ""}
        for theme in themes:
            for layout in layouts:
                for svg in (
                    cards.draw_hero(greeting="Hi", tagline="x " * 80, theme=theme, layout=layout),
                    cards.draw_stats(user="u", tiles=[("1", "a")] * 8, theme=theme, layout=layout),
                    cards.draw_career(entries=[["2020 – now", "A & B", "<dev>", "x " * 90]] * 2, theme=theme, layout=layout),
                    cards.draw_stack(groups=[["ai", "MCP, " * 40]], theme=theme, layout=layout),
                    cards.draw_whoami(facts=[("k", "v " * 60)], theme=theme, layout=layout),
                    cards.draw_section_label(command="ls", theme=theme, layout=layout),
                    cards.draw_repo(name="r", repo=repo, theme=theme, layout=layout),
                    cards.draw_post(post=post, theme=theme, layout=layout),
                ):
                    xml.dom.minidom.parseString(svg)
            xml.dom.minidom.parseString(cards.draw_badge(label="x", handle="@y", theme=theme))


if __name__ == "__main__":
    unittest.main()
