"""Compare claims with the facts file, or with each other when no fact is set."""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field

from .rules import Claim

LABELS = {
    "ads": {"none": "no ads", "yes": "has ads"},
    "trial": {"none": "no trial"},
    "renewal": {"none": "does not renew automatically", "auto": "starts or renews automatically"},
}


def label(attribute: str, value: str) -> str:
    if attribute == "trial" and value != "none":
        return f"{value}-day free trial"
    if attribute == "languages":
        return f"{value} languages"
    return LABELS.get(attribute, {}).get(value, value)


@dataclass
class Finding:
    kind: str            # contradicts_facts | surfaces_disagree | wrong_html_lang
    severity: str        # high | review
    product: str
    attribute: str
    title: str
    claims: list[Claim] = field(default_factory=list)
    detail: str = ""
    same_page: bool = False


def _overlaps(a: Claim, b: Claim) -> bool:
    qa, qb = a.quote.lower(), b.quote.lower()
    return qa in qb or qb in qa or qa in b.context.lower() or qb in a.context.lower()


def dedupe(claims: list[Claim]) -> list[Claim]:
    """Merge rows that are the same claim, keeping track of who found it.

    Two rows are the same claim when url, attribute and value match and the quotes
    overlap. A merged row takes Claude's scope, condition and note, because the rules
    cannot tell what a sentence is about.
    """
    out: list[Claim] = []
    for c in sorted(claims, key=lambda c: c.source != "claude"):   # Claude rows first
        match = next((o for o in out if (o.url, o.attribute, o.value) == (c.url, c.attribute, c.value)
                      and _overlaps(o, c)), None)
        if match is None:
            out.append(Claim(**{**c.__dict__, "extra": dict(c.extra)}))
            continue
        if c.source not in match.source.split("+"):
            match.source = "+".join(sorted(set(match.source.split("+")) | {c.source}, key=["rules", "claude"].index))
        if "claude" not in c.source:
            continue
        match.condition = c.condition or match.condition
        for k, v in c.extra.items():
            match.extra.setdefault(k, v)
    return out


def split_scope(claims: list[Claim]) -> tuple[list[Claim], list[Claim]]:
    """Claims Claude says are about the whole site or another product are set aside."""
    keep, aside = [], []
    for c in claims:
        (aside if c.extra.get("applies_to") in ("site_or_brand", "other_product") else keep).append(c)
    return keep, aside


def check_claims(claims: list[Claim], facts: dict[str, dict], names: dict[str, str]) -> list[Finding]:
    findings: list[Finding] = []
    groups: dict[tuple[str, str], list[Claim]] = defaultdict(list)
    for c in claims:
        groups[(c.product, c.attribute)].append(c)

    for (product, attribute), group in sorted(groups.items()):
        fact = facts.get(product, {}).get(attribute)
        values = sorted({c.value for c in group})
        if fact is not None:
            wrong = [c for c in group if c.value != str(fact)]
            if wrong:
                findings.append(Finding(
                    "contradicts_facts", "high", product, attribute,
                    f"{names[product]}: {len(wrong)} place(s) contradict the confirmed fact "
                    f"({label(attribute, str(fact))})",
                    claims=sorted(group, key=lambda c: (c.value == str(fact), c.url)),
                    same_page=_same_page(wrong + [c for c in group if c.value == str(fact)]),
                ))
        elif len(values) > 1:
            unconditional = {c.value for c in group if not c.condition}
            severity = "high" if len(unconditional) > 1 else "review"
            findings.append(Finding(
                "surfaces_disagree", severity, product, attribute,
                f"{names[product]}: pages disagree on {attribute} ("
                + " vs ".join(label(attribute, v) for v in values) + ")",
                claims=sorted(group, key=lambda c: (c.value, c.url)),
                detail="" if severity == "high" else
                "At least one side carries a condition. The pages may both be true, but none of them explains when.",
                same_page=_same_page(group),
            ))
    return findings


def _same_page(group: list[Claim]) -> bool:
    by_url: dict[str, set[str]] = defaultdict(set)
    for c in group:
        by_url[c.url].add(c.value)
    return any(len(v) > 1 for v in by_url.values())


def check_html_lang(pages: list[dict], names: dict[str, str]) -> list[Finding]:
    bad = [p for p in pages if p["kind"] == "web" and p.get("html_lang")
           and p["html_lang"].split("-")[0].lower() != p["locale"].lower()]
    if not bad:
        return []
    by_product: dict[str, list[dict]] = defaultdict(list)
    for p in bad:
        by_product[p["product"]].append(p)
    out = []
    for product, ps in by_product.items():
        rows = ", ".join(f"{p['url']} says lang=\"{p['html_lang']}\"" for p in ps)
        out.append(Finding(
            "wrong_html_lang", "high", product, "html lang",
            f"{names[product]}: {len(ps)} page(s) declare the wrong language to browsers and screen readers",
            detail=rows + (". Arabic pages also need dir=\"rtl\"." if any(p["locale"] == "ar" for p in ps) else "."),
        ))
    return out
