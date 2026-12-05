"""factdrift command line.

  python -m factdrift check   config/x.toml [--offline] [--claims work/claims] [--facts f.toml] [--fixes work/fixes]
  python -m factdrift prompts config/x.toml [--offline]                 # export Claude extraction prompts
  python -m factdrift extract-api config/x.toml [--offline]             # run them through the API
  python -m factdrift fixes   config/x.toml --facts f.toml [--api]      # export (or run) fix prompts
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import tomllib
from pathlib import Path

from . import llm
from .check import check_claims, check_html_lang, dedupe, split_scope
from .fetch import fetch
from .report import agreement, write
from .rules import extract_claims
from .text import extract


def load_config(path: Path) -> dict:
    return tomllib.loads(path.read_text(encoding="utf-8"))


def load_facts(cfg: dict, override: Path | None) -> dict[str, dict]:
    facts = {p["id"]: dict(p.get("facts", {})) for p in cfg["product"]}
    if override:
        for pid, vals in tomllib.loads(override.read_text(encoding="utf-8")).get("facts", {}).items():
            facts.setdefault(pid, {}).update({k: str(v) for k, v in vals.items()})
    return facts


def load_pages(cfg: dict, offline: bool, cache: Path) -> list[dict]:
    pages = []
    for prod in cfg["product"]:
        for s in prod["surface"]:
            pg = fetch(s["url"], cache, offline=offline)
            t = extract(pg.body, s["url"])
            pages.append({"product": prod["id"], "product_name": prod["name"], "url": s["url"],
                          "kind": s["kind"], "locale": s["locale"], "status": pg.status,
                          "text": t.text, "html_lang": t.html_lang, "fetched_at": pg.fetched_at})
    return pages


def rule_claims(pages):
    out = []
    for p in pages:
        if p["status"] == 200:
            out += extract_claims(p["text"], p["product"], p["url"], p["locale"])
    return out


def cmd_check(a) -> int:
    cfg = load_config(a.config)
    pages = load_pages(cfg, a.offline, a.cache)
    names = {p["id"]: p["name"] for p in cfg["product"]}
    facts = load_facts(cfg, a.facts)
    r_claims = rule_claims(pages)
    l_claims, stats = ([], {"pages_answered": 0, "rejected": []})
    if a.claims and a.claims.exists():
        l_claims, stats = llm.load_claims(pages, a.claims)
    claims, aside = split_scope(dedupe(r_claims + l_claims))
    findings = check_claims(claims, facts, names) + check_html_lang(pages, names)
    findings.sort(key=lambda f: (f.severity != "high", f.product, f.attribute))

    fixes = []
    if a.fixes and a.fixes.exists():
        for i, f in enumerate(findings, 1):
            for c in f.claims:
                fp = a.fixes / f"{llm.fix_id(c)}.json"
                if f.kind != "contradicts_facts" or not fp.exists():
                    continue          # fixes only apply once the owner has set the fact
                try:
                    fx = json.loads(fp.read_text(encoding="utf-8"))
                except json.JSONDecodeError:
                    print(f"  skipped fix {fp.name}: invalid JSON")
                    continue
                if not llm.valid_fix(fx, c.quote):
                    print(f"  skipped fix {fp.name}: missing fields or unchanged text")
                    continue
                fixes.append({"finding": i, "url": c.url, "quote": c.quote, **fx})

    extractors = "rules" + (f" + Claude ({stats['pages_answered']} of {len(pages)} pages)" if stats["pages_answered"] else "")
    any_facts = any(v for v in facts.values())
    meta = {
        "project": cfg["project"]["name"], "date": time.strftime("%d %b %Y"), "extractors": extractors,
        "facts_note": (f"Facts in use{' from ' + a.facts.as_posix() if a.facts else ''}: where a fact is set, "
                       "each finding is a page that contradicts it. Drafted fixes need the owner's approval."
                       if any_facts else
                       "No confirmed facts are set yet, so pages are compared with each other. "
                       "Each disagreement needs the product owner to say which version is true."),
        "agreement": agreement(r_claims, l_claims) if l_claims else None,
        "rejected": stats["rejected"], "fixes": fixes, "aside": aside,
    }
    md = write(findings, pages, meta, a.out)
    print(f"{len(findings)} findings -> {md}")
    for i, f in enumerate(findings, 1):
        print(f"  {i}. [{f.severity}] {f.title}")
    return 0


def cmd_prompts(a) -> int:
    pages = [p for p in load_pages(load_config(a.config), a.offline, a.cache) if p["status"] == 200]
    written = llm.export_prompts(pages, a.out)
    print(f"wrote {len(written)} prompts to {a.out}; answers go in work/claims/<id>.json")
    return 0


def cmd_extract_api(a) -> int:
    pages = [p for p in load_pages(load_config(a.config), a.offline, a.cache) if p["status"] == 200]
    llm.extract_api(pages, a.claims)
    return 0


def cmd_fixes(a) -> int:
    cfg = load_config(a.config)
    pages = load_pages(cfg, a.offline, a.cache)
    facts = load_facts(cfg, a.facts)
    claims = rule_claims(pages)
    if a.claims and a.claims.exists():
        claims += llm.load_claims(pages, a.claims)[0]
    targets = [c for c in split_scope(dedupe(claims))[0]
               if facts.get(c.product, {}).get(c.attribute) not in (None, c.value)]
    # A claim with a condition ("stories are read aloud in 30 languages") may be true
    # even when the product-wide fact differs, so a person decides; no fix is drafted.
    held = [c for c in targets if c.condition]
    targets = [c for c in targets if not c.condition]
    for c in held:
        print(f"  left for a person (has a condition): \"{c.quote}\" on {c.url}")
    a.out.mkdir(parents=True, exist_ok=True)
    if a.api:
        anthropic, client = llm._client()
    for c in targets:
        fact = facts[c.product][c.attribute]
        user = llm.fix_user_prompt(c, fact)
        fid = llm.fix_id(c)
        if a.api:
            raw = llm._json_call(client, anthropic, llm.FIX_SYSTEM, user, llm.FIX_SCHEMA)
            (a.fixes / f"{fid}.json").parent.mkdir(parents=True, exist_ok=True)
            (a.fixes / f"{fid}.json").write_text(json.dumps(raw, ensure_ascii=False, indent=2), encoding="utf-8")
        else:
            (a.out / f"{fid}.md").write_text(
                f"# factdrift fix task {fid}\n\nAnswer with JSON only and save it as `work/fixes/{fid}.json`.\n\n"
                f"## System prompt\n\n{llm.FIX_SYSTEM}\n\n## Output schema\n\n```json\n"
                f"{json.dumps(llm.FIX_SCHEMA, indent=2)}\n```\n\n## User message\n\n{user}\n", encoding="utf-8")
    print(f"{len(targets)} claims contradict the facts; " +
          ("fixes written to " + str(a.fixes) if a.api else f"prompts written to {a.out}"))
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="factdrift")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def common(p):
        p.add_argument("config", type=Path)
        p.add_argument("--offline", action="store_true", help="use cached pages only")
        p.add_argument("--cache", type=Path, default=Path(".cache"))

    p = sub.add_parser("check"); common(p)
    p.add_argument("--claims", type=Path, default=Path("work/claims"))
    p.add_argument("--facts", type=Path)
    p.add_argument("--fixes", type=Path, default=Path("work/fixes"))
    p.add_argument("--out", type=Path, default=Path("reports"))
    p.set_defaults(fn=cmd_check)

    p = sub.add_parser("prompts"); common(p)
    p.add_argument("--out", type=Path, default=Path("work/prompts"))
    p.set_defaults(fn=cmd_prompts)

    p = sub.add_parser("extract-api"); common(p)
    p.add_argument("--claims", type=Path, default=Path("work/claims"))
    p.set_defaults(fn=cmd_extract_api)

    p = sub.add_parser("fixes"); common(p)
    p.add_argument("--facts", type=Path, required=True)
    p.add_argument("--claims", type=Path, default=Path("work/claims"))
    p.add_argument("--api", action="store_true")
    p.add_argument("--out", type=Path, default=Path("work/fix_prompts"))
    p.add_argument("--fixes", type=Path, default=Path("work/fixes"))
    p.set_defaults(fn=cmd_fixes)

    a = ap.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    return a.fn(a)
