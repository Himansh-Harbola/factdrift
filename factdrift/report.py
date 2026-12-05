"""Write the findings as Markdown (for GitHub) and JSON (for other tools)."""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from .check import Finding, label


def _md_escape(s: str) -> str:
    return s.replace("|", "\\|").replace("\n", " ")


def agreement(rule_claims, llm_claims) -> dict:
    """How often rules and Claude found the same (url, attribute, value)."""
    r = {(c.url, c.attribute, c.value) for c in rule_claims}
    l = {(c.url, c.attribute, c.value) for c in llm_claims}
    return {"both": len(r & l), "rules_only": sorted(r - l), "claude_only": sorted(l - r),
            "rules_total": len(r), "claude_total": len(l)}


def write(findings: list[Finding], pages: list[dict], meta: dict, out_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    sev = Counter(f.severity for f in findings)
    L: list[str] = []
    L.append(f"# factdrift report: {meta['project']}\n")
    L.append(f"Checked {len(pages)} pages on {meta['date']}. Extractors: {meta['extractors']}.\n")
    L.append(f"**{len(findings)} findings**: {sev.get('high', 0)} contradictions, "
             f"{sev.get('review', 0)} to review (a condition may explain them).\n")
    if meta.get("facts_note"):
        L.append(f"> {meta['facts_note']}\n")

    for i, f in enumerate(findings, 1):
        tag = "Contradiction" if f.severity == "high" else "Review"
        L.append(f"## {i}. {f.title}\n")
        L.append(f"*{tag}*" + (" · *both sides on the same page*" if f.same_page else "") + "\n")
        if f.detail:
            L.append(f.detail + "\n")
        if f.claims:
            L.append("| Says | Where | Quote (in context) | Condition | Found by |")
            L.append("|---|---|---|---|---|")
            for c in f.claims:
                ctx = _md_escape(c.context).replace(c.quote, f"**{c.quote}**", 1)
                note = c.extra.get("note", "")
                cond = "; ".join(x for x in (c.condition, note) if x)
                L.append(f"| {label(c.attribute, c.value)} | {c.url} | …{ctx}… | {_md_escape(cond)} | {c.source} |")
            L.append("")
        fixes = [fx for fx in meta.get("fixes", []) if fx["finding"] == i]
        if fixes:
            L.append("**Drafted fixes** (for the owner to approve):\n")
            for fx in fixes:
                L.append(f"- {fx['url']}: \"{fx['quote']}\" → \"{fx['replacement']}\" ({fx['english_gloss']})")
            L.append("")

    ag = meta.get("agreement")
    if ag:
        L.append("## Rules vs Claude\n")
        L.append(f"Claims found by both: {ag['both']}. Rules only: {len(ag['rules_only'])}. "
                 f"Claude only: {len(ag['claude_only'])}.\n")
        for name, rows in (("Rules only", ag["rules_only"]), ("Claude only", ag["claude_only"])):
            for url, attr, val in rows:
                L.append(f"- {name}: {label(attr, val)} on {url}")
        L.append("")
    aside = meta.get("aside") or []
    if aside:
        L.append("## Set aside: claims about something else\n")
        n_rules = sum("rules" in c.source for c in aside)
        L.append("Claude judged these to be about the whole site, a bundle or another product, so they are not "
                 f"compared with the product's own claims. {n_rules} of the {len(aside)} were also matched by the "
                 "rules, which on their own would have counted them against the product.\n")
        for c in aside:
            note = c.extra.get("note", "")
            L.append(f"- {label(c.attribute, c.value)}, {c.extra.get('applies_to')}: \"{_md_escape(c.quote)}\" on {c.url}"
                     + (f" ({_md_escape(note)})" if note else "") + f" [{c.source}]")
        L.append("")
    rej = meta.get("rejected") or []
    if rej:
        L.append("## Claude answers rejected by the quote check\n")
        for r in rej:
            item = r.get("item", {})
            L.append(f"- {r['url']}: {r['reason']}: \"{_md_escape(str(item.get('quote', item)))[:140]}\"")
        L.append("")

    L.append("## Pages checked\n")
    for p in pages:
        L.append(f"- {p['url']} ({p['kind']}, {p['locale']}, HTTP {p['status']})")
    md = out_dir / "report.md"
    md.write_text("\n".join(L) + "\n", encoding="utf-8")

    data = {
        "meta": {k: v for k, v in meta.items() if k not in ("fixes", "aside")},
        "set_aside": [c.__dict__ for c in meta.get("aside", [])],
        "findings": [{**{k: v for k, v in f.__dict__.items() if k != "claims"},
                      "claims": [c.__dict__ for c in f.claims]} for f in findings],
        "fixes": meta.get("fixes", []),
    }
    (out_dir / "findings.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return md
