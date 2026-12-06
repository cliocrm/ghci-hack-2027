# ghci-hack-2027

Cliosight: a multilingual stress-testing agent. It checks whether a weak target model keeps the same rule across English, Hindi, Kannada and Hinglish, in both explanations and generated code.

Flow: source rule → adversary (Gemini) → human review → harness → target model → verifiers (Claude Sonnet for answers, executed tests for code) → failure report → fix and re-run.

## Setup (Python 3.9+, stdlib only)

```bash
export GEMINI_API_KEY=...          # adversary
export ANTHROPIC_API_KEY=...       # answer verifier
export TARGET_API_KEY=...          # MAI Code 2 (or other OpenAI-compatible endpoint)
# Default target: mai-code-2 (OpenAI-compatible API)
# Optional overrides: ADVERSARY_MODEL, VERIFIER_MODEL, TARGET_MODEL, TARGET_BASE_URL, <ROLE>_PROVIDER
```

## Run

```bash
python3 -m cliosight.cli generate          # rules/*.txt -> data/items.json
python3 -m cliosight.cli review            # inspect translations and tests, then add --approve
python3 -m cliosight.cli run               # target + verifiers -> runs/results.json
python3 -m cliosight.cli fix               # re-run failures with the source rule supplied
python3 -m cliosight.cli report            # break rates per language, inconsistencies, failures -> runs/report.md
```

Add rules as `.txt` files in `rules/`. Runs log target model, temperature and seed so results can be reproduced.

Offline demo without any API: `examples/items.sample.json` with `TARGET_PROVIDER=mock VERIFIER_PROVIDER=mock` and `--items examples/items.sample.json` (run `review --approve` first). The mock target is a scripted stand-in, so its numbers are not evidence.

Tests: `python3 -m unittest discover tests`
