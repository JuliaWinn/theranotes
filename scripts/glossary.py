"""Editorial glossary: link acronyms and shorthand in transcripts to their definitions.

Matching is exact and case-sensitive against each entry's listed spellings, so the
linked text is always identical to the source text.
"""

import json
import re
from html import escape as e
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
URL = re.compile(r"\S*(?:https?://|www\.)\S*")


def load():
    return json.loads((ROOT / "data/glossary.json").read_text())


class Glossary:
    def __init__(self, data):
        self.data = data
        self.terms = {t["id"]: t for t in data["terms"]}
        self.categories = {c["id"]: c["label"] for c in data["categories"]}
        self.by_spelling = {s: t["id"] for t in data["terms"] for s in t["match"]}
        spellings = sorted(self.by_spelling, key=len, reverse=True)
        self.pattern = re.compile(
            r"(?<![A-Za-z0-9])(" + "|".join(map(re.escape, spellings)) + r")(?![A-Za-z0-9])"
        )

    def find(self, text):
        """Yield (start, end, term id) for each linked occurrence, skipping web addresses."""
        text = text or ""
        urls = [m.span() for m in URL.finditer(text)]
        for match in self.pattern.finditer(text):
            if not any(a <= match.start() < b for a, b in urls):
                yield match.start(), match.end(), self.by_spelling[match.group(1)]

    def annotate(self, text):
        """Escape text, linking glossary terms. Returns (html, term ids in order seen)."""
        out, used, at = [], [], 0
        for start, end, ident in self.find(text):
            out.append(e(text[at:start]))
            out.append(
                f'<a class="term" href="#term-{ident}" data-term="{ident}">{e(text[start:end])}</a>'
            )
            if ident not in used:
                used.append(ident)
            at = end
        out.append(e(text[at:]))
        return "".join(out), used

    def sort_key(self, ident):
        return self.terms[ident]["term"].lower()

    def definition_html(self, ident):
        t = self.terms[ident]
        inferred = (
            ' <span class="term-inferred">Meaning inferred from context.</span>'
            if t.get("inferred")
            else ""
        )
        return f"{e(t['definition'])}{inferred}"

    def heading_html(self, ident):
        t = self.terms[ident]
        return f'<dfn>{e(t["term"])}</dfn> <span class="term-expansion">{e(t["expansion"])}</span>'


def validate(texts):
    """Check the glossary is well formed and that every listed spelling is used."""
    data = load()
    glossary = Glossary(data)
    ids = [t["id"] for t in data["terms"]]
    assert len(ids) == len(set(ids)), "Duplicate glossary id"
    assert all(re.fullmatch(r"[a-z0-9]+", i) for i in ids), "Glossary ids must be lowercase"
    spellings = [s for t in data["terms"] for s in t["match"]]
    assert len(spellings) == len(set(spellings)), "A spelling is listed under two terms"
    for t in data["terms"]:
        assert t["term"] and t["expansion"] and t["definition"] and t["match"], t["id"]
        assert t["category"] in glossary.categories, t["id"]
        assert set(t) <= {"id", "term", "expansion", "category", "definition", "match", "inferred"}
    found = {
        glossary.by_spelling[text[s:end]] for text in texts for s, end, _ in glossary.find(text)
    }
    seen = {text[s:end] for text in texts for s, end, _ in glossary.find(text)}
    assert not set(spellings) - seen, (
        "Glossary spellings not in any transcript",
        set(spellings) - seen,
    )
    assert found == set(ids)
    return glossary, len(ids)
