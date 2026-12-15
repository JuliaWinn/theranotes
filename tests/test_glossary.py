"""Glossary links must never change the transcribed text."""

import re
import sys
import unittest
from html import unescape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from glossary import Glossary, load


class GlossaryTests(unittest.TestCase):
    def setUp(self):
        self.glossary = Glossary(load())

    def visible(self, html):
        return unescape(re.sub(r"<[^>]+>", "", html))

    def test_text_is_unchanged(self):
        text = 'CLIA & <FDA> said "no" — get FS live nmw'
        html, used = self.glossary.annotate(text)
        self.assertEqual(self.visible(html), text)
        self.assertEqual(used, ["clia", "fda", "fs", "nmw"])
        self.assertNotIn("<FDA>", html)

    def test_case_keeps_meanings_apart(self):
        _, pharmacy = self.glossary.annotate("Getting on cvs call")
        _, precision = self.glossary.annotate("the CVs are not so tight")
        self.assertEqual(pharmacy, ["cvs"])
        self.assertEqual(precision, ["cv"])

    def test_whole_words_only(self):
        for text in ["a question", "wages", "cartridge", "PTO", "Apt.", "CLIAx"]:
            self.assertEqual(self.glossary.annotate(text)[1], [], text)

    def test_web_addresses_are_not_linked(self):
        html, used = self.glossary.annotate("see http://example.com/labcorp-and-CLIA today CLIA")
        self.assertEqual(used, ["clia"])
        self.assertEqual(html.count('class="term"'), 1)

    def test_links_point_to_terms(self):
        html, _ = self.glossary.annotate("wag")
        self.assertEqual(
            html, '<a class="term" href="#term-walgreens" data-term="walgreens">wag</a>'
        )


if __name__ == "__main__":
    unittest.main()
