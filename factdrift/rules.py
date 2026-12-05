"""Rule-based claim extraction (English, Korean, Spanish, Japanese).

Rules are cheap, deterministic and need no API key, so they run on every check.
They only catch phrasings someone wrote a pattern for; the Claude extractor
(llm.py) covers the rest and is compared against these rules in the report.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from .text import normalize_ws

ATTRIBUTES = ("ads", "trial", "languages", "renewal")


@dataclass
class Claim:
    product: str
    url: str
    locale: str
    attribute: str
    value: str
    quote: str
    context: str = ""
    condition: str = ""
    source: str = "rules"
    extra: dict = field(default_factory=dict)


# (attribute, fixed value or None to take group 1, pattern)
_P = [
    # ads
    ("ads", "none", r"\bno ads\b"),
    ("ads", "none", r"\bad[- ]free\b"),
    ("ads", "none", r"\bwithout ads\b"),
    ("ads", "none", r"광고\s?없"),
    ("ads", "none", r"광고가\s?없"),
    ("ads", "none", r"\bsin anuncios\b"),
    ("ads", "none", r"広告なし"),
    ("ads", "yes", r"\bcontains ads\b"),
    ("ads", "yes", r"\bthere are ads\b"),
    ("ads", "yes", r"광고\s?포함"),
    ("ads", "yes", r"\bcontiene anuncios\b"),
    ("ads", "yes", r"広告を含む"),
    # trial (value = number of days, or "none")
    ("trial", None, r"\b(\d{1,2})[- ]day free trial\b"),
    ("trial", None, r"\b(\d{1,2}) days? free\b"),
    ("trial", None, r"\bfree for (\d{1,2}) days\b"),
    ("trial", None, r"\b(\d{1,2}) días gratis\b"),
    ("trial", None, r"prueba gratuita de (\d{1,2}) días"),
    ("trial", None, r"(\d{1,2})일\s?무료"),
    ("trial", None, r"(\d{1,2})日間無料"),
    ("trial", "none", r"\bno (?:free )?trials?\b"),
    ("trial", "none", r"\bni pruebas\b"),
    ("trial", "none", r"\bsin pruebas\b"),
    # languages (value = count)
    ("languages", None, r"\b(\d{2,3})\s+languages\b"),
    ("languages", None, r"\b(\d{2,3})\s*\n?\s*Languages\b"),
    ("languages", None, r"(\d{2,3})\s?개\s?언어"),
    ("languages", None, r"\b(\d{2,3})\s+idiomas\b"),
    ("languages", None, r"(\d{2,3})\s?(?:の)?言語"),
    # renewal
    ("renewal", "none", r"\bno auto[- ]renewal\b"),
    ("renewal", "none", r"자동\s?갱신\s?없"),
    ("renewal", "none", r"자동\s?갱신되지\s?않"),
    ("renewal", "auto", r"\b(?:renews|starts) automatically\b"),
    ("renewal", "auto", r"\bauto[- ]renews\b"),
    ("renewal", "auto", r"자동(?:으로)?\s?(?:갱신|결제)됩니다"),
]
PATTERNS = [(a, v, re.compile(p, re.IGNORECASE)) for a, v, p in _P]

# Words near a claim that suggest it only holds in some cases.
_CONDITION = re.compile(
    r"\b(with the|with a|except|unless|only (?:on|in|with)|but|if you|pass|premium|subscribers?)\b"
    r"|단,|제외|구독 시|이용권|있지만|excepto|salvo|con el pase",
    re.IGNORECASE,
)


def _window(text: str, start: int, end: int, size: int) -> str:
    return normalize_ws(text[max(0, start - size):min(len(text), end + size)])


def extract_claims(text: str, product: str, url: str, locale: str) -> list[Claim]:
    claims: list[Claim] = []
    seen: set[tuple[str, str, int]] = set()
    for attribute, fixed, rx in PATTERNS:
        for m in rx.finditer(text):
            value = fixed if fixed is not None else str(int(m.group(1)))
            key = (attribute, value, m.start() // 40)
            if key in seen:
                continue
            seen.add(key)
            near = _window(text, m.start(), m.end(), 60)
            cond = _CONDITION.search(near)
            claims.append(Claim(
                product=product, url=url, locale=locale, attribute=attribute, value=value,
                quote=normalize_ws(m.group(0)),
                context=_window(text, m.start(), m.end(), 110),
                condition=f"near '{cond.group(0)}', check the wording" if cond else "",
            ))
    return claims
