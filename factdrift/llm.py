"""Claude claim extraction and fix drafting.

Two ways to run the same prompt and schema:

1. API: `extract_api()` calls the Anthropic Messages API (needs `pip install anthropic`
   and ANTHROPIC_API_KEY or an `ant auth login` profile).
2. Export/import: `export_prompts()` writes one prompt file per page; any Claude agent
   (e.g. a Claude Code session) answers it into work/claims/<id>.json, and
   `load_claims()` imports the answers.

Either way, every quote is checked against the page text before it is accepted, so a
claim the model made up (or paraphrased) is rejected, not reported.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from .check import label
from .rules import Claim
from .text import normalize_ws

MODEL = "claude-opus-5-5"
ATTR_ENUM = ["ads", "trial", "languages", "renewal"]

EXTRACT_SYSTEM = """You read one public web page, store listing or llms.txt file about a product and list every factual claim it makes about these attributes:

- ads: does the product show ads? value "none" or "yes"
- trial: is there a free trial? value = number of days as digits (e.g. "7"), or "none"
- languages: how many languages does it support? value = the number as digits
- renewal: does a paid plan renew or start charging automatically? value "auto" or "none"

Rules:
- quote must be copied character for character from the page text, short (the words that make the claim, at most about 25 words). Never translate or paraphrase the quote.
- applies_to: who the claim is about. "product" if it is about the named product; "site_or_brand" if it is about the whole website, help center, company or a bundle of several products; "other_product" if it is about a different product; "unclear" if the page does not say.
- condition: only a circumstance under which the claim AND its opposite could both be true (e.g. "no ads with the JUMP Pass", "never on the writing screen", "school plans only"). Describe it in English. Ordinary mechanics are not conditions: "renews unless you cancel" is simply auto-renewal, so condition is "". Otherwise "".
- note: one short English sentence if something else matters for judging the claim (e.g. it is a customer review, or the number and its label sit apart on the page); otherwise "".
- One entry per distinct claim. If the same claim appears twice in the same words, list it once.
- Pages can be in any language. Report values in the normalised form above.
- If the page makes no such claims, return an empty list."""

CLAIMS_SCHEMA = {
    "type": "object",
    "properties": {
        "claims": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "attribute": {"type": "string", "enum": ATTR_ENUM},
                    "value": {"type": "string"},
                    "quote": {"type": "string"},
                    "applies_to": {"type": "string", "enum": ["product", "site_or_brand", "other_product", "unclear"]},
                    "condition": {"type": "string"},
                    "note": {"type": "string"},
                },
                "required": ["attribute", "value", "quote", "applies_to", "condition", "note"],
                "additionalProperties": False,
            },
        }
    },
    "required": ["claims"],
    "additionalProperties": False,
}

FIX_SYSTEM = """You rewrite one sentence on a product page so that it states the product owner's confirmed fact. Keep the page's language, tone and length. Change only what is needed to make the sentence true. If the sentence is a label (like "0 No Ads"), return a label of the same shape."""

FIX_SCHEMA = {
    "type": "object",
    "properties": {
        "replacement": {"type": "string"},
        "language": {"type": "string"},
        "english_gloss": {"type": "string"},
    },
    "required": ["replacement", "language", "english_gloss"],
    "additionalProperties": False,
}


def page_id(url: str) -> str:
    return hashlib.sha1(url.encode()).hexdigest()[:10]


def extract_user_prompt(product_name: str, url: str, text: str) -> str:
    return f"Product: {product_name}\nURL: {url}\n\n<page_text>\n{text}\n</page_text>"


# ---------- grounding check ----------

def grounded(quote: str, text: str) -> bool:
    q = normalize_ws(quote).lower()
    return bool(q) and q in normalize_ws(text).lower()


def validate(raw: dict, product: str, url: str, locale: str, text: str,
             source: str) -> tuple[list[Claim], list[dict]]:
    """Schema-check and ground one page's answer. Returns (accepted, rejected)."""
    accepted, rejected = [], []
    if isinstance(raw, dict) and raw.get("refused"):
        return [], [{"reason": "Claude declined to answer for this page; check it by hand", "item": {}}]
    items = raw.get("claims") if isinstance(raw, dict) else None
    if not isinstance(items, list):
        return [], [{"reason": "answer is not {claims: [...]}", "item": raw}]
    for it in items:
        if not isinstance(it, dict) or set(CLAIMS_SCHEMA["properties"]["claims"]["items"]["required"]) - set(it):
            rejected.append({"reason": "missing fields", "item": it})
            continue
        if it["attribute"] not in ATTR_ENUM or it["applies_to"] not in ("product", "site_or_brand", "other_product", "unclear"):
            rejected.append({"reason": "unknown attribute", "item": it})
            continue
        if not grounded(it["quote"], text):
            rejected.append({"reason": "quote not found verbatim on the page", "item": it})
            continue
        value = str(it["value"]).strip().lower()
        if it["attribute"] in ("trial", "languages") and value not in ("none",):
            digits = "".join(ch for ch in value if ch.isdigit())
            if not digits:
                rejected.append({"reason": "value is not a number", "item": it})
                continue
            value = str(int(digits))
        n = normalize_ws(text)
        i = n.lower().find(normalize_ws(it["quote"]).lower())
        accepted.append(Claim(
            product=product, url=url, locale=locale, attribute=it["attribute"], value=value,
            quote=normalize_ws(it["quote"]), context=n[max(0, i - 110): i + len(it["quote"]) + 110],
            condition=it.get("condition", ""), source=source,
            extra={"note": it.get("note", ""), "applies_to": it.get("applies_to", "unclear")},
        ))
    return accepted, rejected


# ---------- export / import ----------

def export_prompts(pages: list[dict], out_dir: Path) -> list[Path]:
    """pages: dicts with product, product_name, url, locale, text."""
    out_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for p in pages:
        pid = page_id(p["url"])
        body = (
            f"# factdrift extraction task {pid}\n\n"
            f"Answer with JSON only, matching the schema, and save it as `work/claims/{pid}.json`.\n\n"
            f"## System prompt\n\n{EXTRACT_SYSTEM}\n\n"
            f"## Output schema\n\n```json\n{json.dumps(CLAIMS_SCHEMA, indent=2)}\n```\n\n"
            f"## User message\n\n{extract_user_prompt(p['product_name'], p['url'], p['text'])}\n"
        )
        path = out_dir / f"{pid}.md"
        path.write_text(body, encoding="utf-8", newline="\n")
        written.append(path)
    return written


def load_claims(pages: list[dict], claims_dir: Path, source: str = "claude") -> tuple[list[Claim], dict]:
    claims, stats = [], {"pages_answered": 0, "accepted": 0, "rejected": []}
    for p in pages:
        f = claims_dir / f"{page_id(p['url'])}.json"
        if not f.exists():
            continue
        stats["pages_answered"] += 1
        try:
            raw = json.loads(f.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            stats["rejected"].append({"url": p["url"], "reason": f"invalid JSON: {e}"})
            continue
        ok, bad = validate(raw, p["product"], p["url"], p["locale"], p["text"], source)
        claims += ok
        stats["accepted"] += len(ok)
        stats["rejected"] += [{"url": p["url"], **b} for b in bad]
    return claims, stats


# ---------- API ----------

def _client():
    try:
        import anthropic
    except ImportError as e:
        raise SystemExit("API mode needs the SDK: pip install anthropic") from e
    return anthropic, anthropic.Anthropic()


def _json_call(client, anthropic, system: str, user: str, schema: dict) -> dict:
    try:
        resp = client.messages.create(
            model=MODEL,
            max_tokens=16000,
            system=system,
            messages=[{"role": "user", "content": user}],
            output_config={"effort": "medium", "format": {"type": "json_schema", "schema": schema}},
        )
    except anthropic.RateLimitError:
        raise SystemExit("Rate limited by the API after retries; try again later.")
    except anthropic.APIStatusError as e:
        raise SystemExit(f"API error {e.status_code}: {e.message}")
    except anthropic.APIConnectionError:
        raise SystemExit("Could not reach the API.")
    if resp.stop_reason == "refusal":
        # Recorded, not treated as "no claims": a silent empty answer would hide drift.
        return {"refused": True}
    if resp.stop_reason == "max_tokens":
        raise SystemExit("Answer was cut off (max_tokens); the page may be too long.")
    text = next(b.text for b in resp.content if b.type == "text")
    return json.loads(text)


def extract_api(pages: list[dict], claims_dir: Path) -> None:
    """Writes work/claims/<id>.json per page, the same files the import path reads."""
    anthropic, client = _client()
    claims_dir.mkdir(parents=True, exist_ok=True)
    for p in pages:
        raw = _json_call(client, anthropic, EXTRACT_SYSTEM,
                         extract_user_prompt(p["product_name"], p["url"], p["text"]), CLAIMS_SCHEMA)
        (claims_dir / f"{page_id(p['url'])}.json").write_text(
            json.dumps(raw, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"  {len(raw.get('claims', []))} claims  {p['url']}")


def fix_user_prompt(claim: Claim, fact_value: str) -> str:
    return (f"Attribute: {claim.attribute}\nConfirmed fact: {label(claim.attribute, fact_value)}\n"
            f"Page: {claim.url} (language code {claim.locale})\n"
            f"Sentence on the page: {claim.quote}\nAround it: {claim.context}")


def valid_fix(fx: dict, original: str) -> bool:
    keys = FIX_SCHEMA["required"]
    return (isinstance(fx, dict) and all(isinstance(fx.get(k), str) and fx[k].strip() for k in keys)
            and normalize_ws(fx["replacement"]) != normalize_ws(original))


def fix_id(claim: Claim) -> str:
    return hashlib.sha1(f"{claim.url}|{claim.quote}".encode()).hexdigest()[:10]
