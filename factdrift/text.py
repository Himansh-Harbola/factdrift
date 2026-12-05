"""Turn HTML into the text a visitor can read, plus the page's declared language."""
from __future__ import annotations

import re
from dataclasses import dataclass
from html.parser import HTMLParser

SKIP = {"script", "style", "noscript", "template", "svg", "head"}
BLOCK = {"p", "div", "li", "br", "h1", "h2", "h3", "h4", "h5", "h6", "section", "article",
         "header", "footer", "tr", "td", "th", "dt", "dd", "button", "a", "span", "label",
         "summary", "details", "nav", "main", "aside", "figcaption", "option"}


@dataclass
class PageText:
    text: str
    html_lang: str | None
    title: str | None


class _Extractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.skip_depth = 0
        self.html_lang: str | None = None
        self.title: str | None = None
        self._in_title = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html" and self.html_lang is None:
            self.html_lang = a.get("lang")
        if tag == "title":
            self._in_title = True
        if tag in SKIP:
            self.skip_depth += 1
        elif tag in BLOCK:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        if tag in SKIP and self.skip_depth:
            self.skip_depth -= 1
        elif tag in BLOCK:
            self.parts.append("\n")

    def handle_data(self, data):
        if self._in_title and self.title is None:
            self.title = data.strip()
        if not self.skip_depth:
            self.parts.append(data)


def normalize_ws(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def extract(body: str, url: str = "") -> PageText:
    if url.endswith(".txt") or not body.lstrip().startswith("<"):
        return PageText(body, None, None)
    p = _Extractor()
    p.feed(body)
    lines = [normalize_ws(x) for x in "".join(p.parts).split("\n")]
    text = "\n".join(x for x in lines if x)
    return PageText(text, p.html_lang, p.title)
