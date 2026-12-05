"""Tests use small made-up pages, so they run offline and never depend on a live site."""
from types import SimpleNamespace

from factdrift import llm
from factdrift.check import check_claims, check_html_lang, dedupe, split_scope
from factdrift.rules import extract_claims
from factdrift.text import extract

HTML = """<html lang="ko"><head><title>T</title><script>var x="No ads";</script></head>
<body><div>Banner: Inicia sesión y juega 7 días gratis.</div>
<p>Los juegos son gratis, sin pagos, suscripciones ni pruebas.</p></body></html>"""


def claims_of(text, url="https://x.test/es", product="p", locale="es"):
    return extract_claims(text, product, url, locale)


def test_extract_skips_scripts_and_reads_lang():
    t = extract(HTML, "https://x.test/es")
    assert t.html_lang == "ko"
    assert "No ads" not in t.text          # script content is not visible text
    assert "7 días gratis" in t.text


def test_rules_find_both_sides_of_a_spanish_trial_contradiction():
    found = {(c.attribute, c.value) for c in claims_of(extract(HTML).text)}
    assert ("trial", "7") in found and ("trial", "none") in found


def test_rules_flag_a_conditional_ads_claim():
    filler = "\nRated for 3+. 1K+ downloads. Six worlds of lessons, stories and AR animals to explore.\n"
    cs = claims_of("Contains ads\nIn-app purchases" + filler + "• No ads with the JUMP Pass", locale="en")
    by_value = {c.value: c for c in cs if c.attribute == "ads"}
    assert by_value["yes"].condition == ""
    assert "with the" in by_value["none"].condition


def test_rules_korean_and_language_counts():
    cs = claims_of("광고 포함 인앱 구매. 홈페이지는 51개 언어로 열립니다. 30 Languages", locale="ko")
    found = {(c.attribute, c.value) for c in cs}
    assert {("ads", "yes"), ("languages", "51"), ("languages", "30")} <= found


def test_check_compares_pages_when_no_fact_is_set():
    cs = claims_of(extract(HTML).text)
    f = check_claims(dedupe(cs), {"p": {}}, {"p": "Product"})
    assert len(f) == 1 and f[0].kind == "surfaces_disagree" and f[0].same_page


def test_check_uses_the_facts_file_when_set():
    cs = claims_of(extract(HTML).text)
    f = check_claims(dedupe(cs), {"p": {"trial": "none"}}, {"p": "Product"})
    assert f[0].kind == "contradicts_facts"
    assert [c.value for c in f[0].claims if c.value != "none"] == ["7"]


def test_conditional_disagreement_is_review_not_contradiction():
    cs = claims_of("Contains ads. Later: No ads with the JUMP Pass.", locale="en")
    f = check_claims(dedupe(cs), {"p": {}}, {"p": "Product"})
    assert f[0].severity == "review"


def test_html_lang_check():
    pages = [{"product": "p", "kind": "web", "locale": "en", "html_lang": "ko", "url": "u1"},
             {"product": "p", "kind": "web", "locale": "ko", "html_lang": "ko-KR", "url": "u2"}]
    f = check_html_lang(pages, {"p": "Product"})
    assert len(f) == 1 and "u1" in f[0].detail and "u2" not in f[0].detail


# ---- Claude answers: schema and grounding ----

PAGE_TEXT = "Banner: Inicia sesión y juega 7 días gratis.\nSin pagos, suscripciones ni pruebas."


def answer(*items):
    return {"claims": [dict(attribute=a, value=v, quote=q, applies_to="product", condition="", note="") for a, v, q in items]}


def test_validate_accepts_verbatim_quotes_and_normalises_values():
    ok, bad = llm.validate(answer(("trial", "7 days", "juega 7 días gratis")),
                           "p", "u", "es", PAGE_TEXT, "claude")
    assert not bad and ok[0].value == "7"


def test_validate_rejects_paraphrased_or_invented_quotes():
    ok, bad = llm.validate(answer(("trial", "7", "play free for 7 days")), "p", "u", "es", PAGE_TEXT, "claude")
    assert not ok and bad[0]["reason"].startswith("quote not found")


def test_validate_rejects_bad_shapes():
    ok, bad = llm.validate({"claims": [{"attribute": "price", "value": "1", "quote": "x",
                                        "applies_to": "product", "condition": "", "note": ""}]}, "p", "u", "es", PAGE_TEXT, "claude")
    assert not ok and bad[0]["reason"] == "unknown attribute"
    ok, bad = llm.validate(["not", "an", "object"], "p", "u", "es", PAGE_TEXT, "claude")
    assert not ok and bad


def test_dedupe_merges_rules_and_claude_into_one_row():
    r = claims_of(PAGE_TEXT)
    c, _ = llm.validate(answer(("trial", "7", "7 días gratis")), "p", "https://x.test/es", "es", PAGE_TEXT, "claude")
    rows = [x for x in dedupe(r + c) if x.value == "7"]
    assert len(rows) == 1 and rows[0].source == "rules+claude"


def test_claims_claude_scopes_elsewhere_are_set_aside():
    r = claims_of("La web está en 51 idiomas. La app: 30 idiomas.", locale="es")
    text = "La web está en 51 idiomas. La app: 30 idiomas."
    c, _ = llm.validate({"claims": [
        dict(attribute="languages", value="51", quote="La web está en 51 idiomas", applies_to="site_or_brand",
             condition="", note="about the website"),
        dict(attribute="languages", value="30", quote="La app: 30 idiomas", applies_to="product",
             condition="", note="")]}, "p", "https://x.test/es", "es", text, "claude")
    keep, aside = split_scope(dedupe(r + c))
    assert [x.value for x in aside] == ["51"] and aside[0].source == "rules+claude"
    assert check_claims(keep, {"p": {}}, {"p": "Product"}) == []   # no false 30-vs-51 finding


def test_valid_fix():
    good = {"replacement": "Juega 7 días gratis.", "language": "Spanish", "english_gloss": "Play 7 days free."}
    assert llm.valid_fix(good, "sin pruebas")
    assert not llm.valid_fix({**good, "replacement": "sin pruebas"}, "sin pruebas")
    assert not llm.valid_fix({"replacement": "x"}, "y")


# ---- API path, with a fake client (no network) ----

class _Err(Exception):
    pass


FAKE_ANTHROPIC = SimpleNamespace(RateLimitError=_Err, APIStatusError=_Err, APIConnectionError=_Err)


def fake_client(stop_reason, text):
    def create(**kw):
        assert kw["model"] == llm.MODEL
        assert kw["output_config"]["format"]["type"] == "json_schema"
        return SimpleNamespace(stop_reason=stop_reason, content=[SimpleNamespace(type="text", text=text)])
    return SimpleNamespace(messages=SimpleNamespace(create=create))


def test_api_call_parses_json_and_handles_refusal():
    raw = llm._json_call(fake_client("end_turn", '{"claims": []}'), FAKE_ANTHROPIC, "s", "u", llm.CLAIMS_SCHEMA)
    assert raw == {"claims": []}
    raw = llm._json_call(fake_client("refusal", ""), FAKE_ANTHROPIC, "s", "u", llm.CLAIMS_SCHEMA)
    ok, bad = llm.validate(raw, "p", "u", "es", PAGE_TEXT, "claude")
    assert not ok and "declined" in bad[0]["reason"]      # a refusal is reported, not read as "no claims"
