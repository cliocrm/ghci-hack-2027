# Design Decisions and Architecture Notes

## Core Design Principles

1. **Deterministic reproducibility**: Every test run is logged with model, temperature, seed, and prompt so judges can reproduce results
2. **Multilingual-first**: Not an afterthought; every test exists in 4 variants (en, hi, kn, hinglish)
3. **Verifiable failures**: Every failure includes the input, expected output, actual output, and source rule so judges can verify the verdict
4. **Agentic autonomy**: Claude coordinates test generation, analysis, and fix proposals without human in the loop
5. **Code-level fixes**: The agent suggests concrete, implementable changes to prompts or task formulation, not vague improvements

## Module Structure

```
cliosight/
├── __init__.py          # Language definitions
├── llm.py               # LLM clients (Gemini, Claude, OpenAI-compatible)
├── adversary.py         # Test generation from rules
├── harness.py           # Runs tests against target, logs everything
├── verify_code.py       # Code execution and test validation
├── verify_answer.py     # Fact checking against source rules
├── agent.py             # Claude-coordinated loop (analyze, propose, test, fix)
├── report.py            # Break-rate tables, inconsistencies, failure details
├── cli.py               # CLI commands
```

## Why Multilingual-First Matters

A monolingual English test suite would miss:
- Language-specific parsing (Devanagari numerals)
- Code-switching in Hinglish
- Grammatical ambiguity in Hindi/Kannada
- Culture-specific assumptions about thresholds or age groups

By testing all 4 variants simultaneously, we detect cross-language inconsistencies: "model gets it right in English but wrong in Hindi" is a strong signal of bias or brittleness.
