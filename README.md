# factdrift

factdrift finds the places where a product's own pages, store listings and llms.txt say different things about the same fact. It works in any language.

I built it after going through circuscompany's public pages for a job application. The same facts (ads, free trials, renewal, how many languages) are written by hand in many places and in up to 51 languages, and the copies drift apart. Nobody notices until a parent reads "No Ads" on the website and "Contains ads" on Google Play.

## What the first run found

I ran it on 11 public pages: WAGZAK JUMP's web page, llms.txt, both Play listings and the membership page, the QUIGA games site in three languages, and QUIGA 128 in three languages. The full report is in [reports/report.md](reports/report.md).

| # | Finding | Where |
|---|---|---|
| 1 | The games site says "juega 7 días gratis" (Spanish) and "7日間無料" (Japanese) in a banner, while the FAQ on the same page says there are no trials | games.quiga.io/es, /ja |
| 2 | The English, Japanese and Arabic MBTI pages tell browsers and screen readers they are Korean (`lang="ko"`) | mbti.quiga.io/en, /ja, /ar |
| 3 | JUMP's web page and llms.txt say no ads; both Play listings carry the "Contains ads" label. The Play description says "No ads with the JUMP Pass", which no other page mentions | wagzak.io/en/jump, llms.txt, Play |
| 4 | JUMP's own page says "30 Languages" in one block and "51 languages, worldwide" in another. Play says 30 | wagzak.io/en/jump, Play |
| 5 | JUMP's web page says the subscription begins after the trial; the Play listing says "No auto-renewal". This may differ by channel (in-app pass vs web subscription), but no page says so | wagzak.io/en/jump, Play |
| 6 | To review, not a contradiction: the games pages promise no video ads during play and show one banner below the game. Both can be true | games.quiga.io |

No facts file is set for circuscompany, because only the product owner knows which version is true. So factdrift compares the pages with each other and lists every disagreement for a decision.

## How it works

```
fetch pages ──> visible text ──> claims ──> merge ──> compare ──> report
 (cached)        (+ <html lang>)    │          │          │
                                    │          │          └ with the facts file if set,
                          rules ────┤          │            otherwise page against page
                          Claude ───┘          └ Claude decides what each claim is about;
                          (quotes checked        claims about the whole site or another
                           word for word)        product are set aside
```

1. **Rules** (`factdrift/rules.py`) catch common phrasings in English, Korean, Spanish and Japanese ("No Ads", "광고 포함", "7 días gratis", "30 Languages"). They are free, fast and need no API key, so they run every time.
2. **Claude** (`factdrift/llm.py`) reads the same page text with one prompt and a strict JSON schema. For each claim it also says what the claim is about (`applies_to`) and under what condition it holds.
3. **The quote check.** Every claim Claude returns must quote the page character for character. A paraphrased or invented quote is rejected and listed in the report, not counted.
4. **Scope.** Rules can't tell that "홈페이지는 51개 언어로 열립니다" is about the website rather than the JUMP app. Claude can, so a merged claim takes Claude's scope. On the first run Claude set aside 20 claims as being about the whole site, a bundle or another product. The rules had matched 6 of them and would have counted them against the product.
5. **Fixes.** Once an owner writes the true value into the facts file, `factdrift fixes` drafts a corrected sentence for each page that disagrees, in that page's language. Claims with a condition (for example "Aesop stories are read aloud in 30 languages") are left for a person, because they may be true even if the product-wide number differs.

On the first run, rules and Claude agreed on 29 claims. Claude found 20 more that the rules had no pattern for (like "Un anuncio debajo de la pantalla del juego"). The rules found nothing Claude missed, and no Claude quote failed the check.

## What ran, and how

- The rules, checks and report ran with the code in this repo.
- The Claude extraction for the published report was done by Claude Opus agents in a Claude Code session. Each agent was given the prompt files that `factdrift prompts` writes, so it got exactly the system prompt, schema and page text the API mode sends. Their answers are in `work/claims/`, and `factdrift check` validated them like any other model output.
- **The API mode (`extract-api`, `fixes --api`) is written against the Anthropic Python SDK and covered by a test with a fake client, but I haven't run it against the live API yet.** The machine I built this on had no API key.
- The example fixes in [reports/example_owner_decisions/](reports/example_owner_decisions/report.md) use made-up owner decisions from `config/example_owner_decisions.toml`. They show the fix step working. They are not circuscompany's real decisions.

## Run it

Python 3.11 or newer. The core has no dependencies.

```bash
python -m factdrift check config/circuscompany.toml            # fetch pages, rules + any Claude answers in work/claims
```

With Claude through the API:

```bash
pip install anthropic
ant auth login          # or set ANTHROPIC_API_KEY
python -m factdrift extract-api config/circuscompany.toml       # writes work/claims/<page>.json
python -m factdrift check config/circuscompany.toml
```

With any Claude agent instead of the API:

```bash
python -m factdrift prompts config/circuscompany.toml           # one prompt file per page in work/prompts/
# answer each prompt into work/claims/<id>.json, then:
python -m factdrift check config/circuscompany.toml
```

Drafting fixes once the facts are known:

```bash
python -m factdrift fixes config/circuscompany.toml --facts config/example_owner_decisions.toml          # prompts
python -m factdrift fixes config/circuscompany.toml --facts config/example_owner_decisions.toml --api    # or via the API
python -m factdrift check config/circuscompany.toml --facts config/example_owner_decisions.toml --out reports/example_owner_decisions
```

Tests: `python -m pytest tests` (the test pages are made up, so the tests run offline).

To check another product, copy `config/circuscompany.toml` and list its pages. Add facts under `[product.facts]` as the owner confirms them.

## Limits

- Four attributes for now: ads, trial, renewal, language count. Prices and content counts are the obvious next ones.
- It reads the HTML the server sends. Text that only appears after JavaScript runs is missed.
- A claim set aside as being about another product (QUIGA 128's "The games on quiga.io do not carry ads", next to an ad below every game) isn't yet compared with that other product's pages.
- If a page changes after the Claude answers were made, their quotes stop matching and the check rejects them. That's on purpose: re-run the extraction.

## Layout

```
factdrift/        fetch.py, text.py, rules.py, llm.py, check.py, report.py, cli.py
config/           circuscompany.toml (pages per product), example_owner_decisions.toml
work/claims/      Claude's answers, one JSON per page
work/fixes/       Claude's drafted fixes for the example decisions
reports/          report.md and findings.json from the first run
tests/            pytest suite on made-up pages
```
