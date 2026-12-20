"""Check that a quoted passage really appears in the source document.

A model can produce a fluent quotation that the source never contained.
This module compares quotes against the extracted text after normalising
the differences that do not change meaning: case, whitespace, curly
quotes, dash variants and words split across a line break.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from typing import List

MIN_QUOTE_CHARS = 10

_TRANSLATE = str.maketrans(
    {
        "\u2018": "'",
        "\u2019": "'",
        "\u201a": "'",
        "\u201b": "'",
        "\u2032": "'",
        "\u201c": '"',
        "\u201d": '"',
        "\u201e": '"',
        "\u2033": '"',
        "\u2010": "-",
        "\u2011": "-",
        "\u2012": "-",
        "\u2013": "-",
        "\u2014": "-",
        "\u2015": "-",
        "\u2212": "-",
        "\u00ad": "",  # soft hyphen
        "\u2022": " ",  # bullet
        "\u25cf": " ",
        "\u00a0": " ",
    }
)

_HYPHEN_BREAK = re.compile(r"(\w)-\s*\n\s*(\w)")
_SPACE = re.compile(r"\s+")
_ELLIPSIS = re.compile(r"\s*(?:\.\.\.|\u2026|\[\s*\.\.\.\s*\])\s*")


def normalise(text: str) -> str:
    text = unicodedata.normalize("NFKC", text)
    text = text.translate(_TRANSLATE)
    text = _HYPHEN_BREAK.sub(r"\1\2", text)
    text = _SPACE.sub(" ", text)
    return text.strip().lower()


@dataclass
class QuoteResult:
    quote: str
    found: bool
    reason: str = ""


def find_quote(quote: str, source_normalised: str) -> QuoteResult:
    """``source_normalised`` must already be passed through :func:`normalise`.

    An ellipsis inside the quote ("led a team ... closed 40 deals") is allowed:
    each fragment must appear, in order.
    """
    if not isinstance(quote, str) or not quote.strip():
        return QuoteResult(str(quote), False, "empty quote")
    fragments = [normalise(f) for f in _ELLIPSIS.split(normalise(quote).replace("\u2026", "..."))]
    fragments = [f.strip(" \"'") for f in fragments]
    fragments = [f for f in fragments if f]
    if not fragments:
        return QuoteResult(quote, False, "empty quote")
    if sum(len(f) for f in fragments) < MIN_QUOTE_CHARS:
        return QuoteResult(quote, False, f"too short to verify (under {MIN_QUOTE_CHARS} characters)")
    pos = 0
    for frag in fragments:
        idx = source_normalised.find(frag, pos)
        if idx < 0:
            return QuoteResult(quote, False, f"not found in source: {frag[:80]!r}")
        pos = idx + len(frag)
    return QuoteResult(quote, True)


def check_quotes(quotes: List[str], source_text: str) -> List[QuoteResult]:
    source = normalise(source_text)
    return [find_quote(q, source) for q in quotes]
