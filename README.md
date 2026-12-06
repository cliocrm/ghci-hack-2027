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
python3 -m cliosight.cli review --approve  # inspect and approve translations
python3 -m cliosight.cli run               # baseline: target + verifiers -> runs/results.json
python3 -m cliosight.cli fix               # re-run failures with source rule grounded
python3 -m cliosight.cli report            # break rates, inconsistencies, failures -> runs/report.md

# Agentic orchestrator (autonomous iteration)
python3 -m cliosight.cli agent-run         # cycles through all rules, proposes fixes, measures recovery
```

Runs log target model, temperature and seed so results can be reproduced.

## How agent-run works

The agent coordinator (Claude) cycles through every reviewed rule and:
1. **Baseline:** tests the rule, measures break rate per language
2. **Analysis:** identifies patterns in failures (boundary confusion, language-specific parsing)
3. **Adversarial focus:** proposes a specific blind spot to test (e.g., "test exact boundary at 500 in Hindi")
4. **Generate:** Gemini creates new tests targeting that blind spot
5. **Fix proposal:** Claude suggests a code-level or prompt-level fix (e.g., "add explicit boundary examples")
6. **Measure recovery:** re-run with the fix applied, log how many cases recovered
7. **Next:** if recovery > 50%, move to next rule; otherwise, iterate with a new blind spot
8. **Report:** structured trace showing every hypothesis, its results, proposed fix, and recovery

Offline demo: `TARGET_PROVIDER=mock VERIFIER_PROVIDER=mock python3 -m cliosight.cli agent-run --items examples/items.sample.json`
