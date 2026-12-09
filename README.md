# ghci-hack-2027 — Cliosight

**Cliosight**: Multilingual stress-testing agent for GenAI reliability on banking rules. It checks whether a weak target model keeps the same rule across English, Hindi, Kannada and Hinglish, in both explanations and generated code.

Summary.         
AI coding assistants ship code faster than humans can review it. Under tight deadlines, software professionals often work and prompt in local languages. We therefore propose a multilingual agentic tool that tests whether a model gets security, logic, and reasoning requirements right in English, Hindi, Kannada, and Hinglish, then helps fix what breaks. It has two verification modes: answer verification, which checks the model's explanation against the source rule, and code verification, which runs the model's generated function against predefined tests. A shared test harness runs both.


Outline of the solution.   
	•	Problem: The same rule asked in English, Hindi, Kannada or Hinglish may be preserved in one response and changed in another.    
	•	Harm: A wrong explanation misleads people, and wrong code misapplies the rule every time it runs.     
	•	Solution: An agentic workflow where specialised agents plan, probe, verify, and report, with deterministic tests as the final judge. This tool checks whether a model keeps the same rule across all four languages.   
	•	Doc-grounded testing: most tools check generic bugs. Few auto-generate tests from specific, private, or newer docs to find where a model's knowledge is missing.      
	•	Flow: Source rule → adversary → bilingual review → test harness → target model → verifiers → failure report.      
	•	Impact: Useful for teams in banking, insurance, government services, and edtech, where one rule mistranslated or miscoded affects many people. Inclusive, private and scalable to other Indian and international languages. The data sources can also be extended to images (for OCR), plain images, audio, and video. For this prototype, we will try to cover text from files and HTML apart from code.     
	•	Unfair advantages: Blind-spot map plus fix, local open-source targets and an agentic version of the workflow.    
While our prototype will try to cover everything mentioned above, we will start with the base pipeline using lighter frameworks in a lean tech stack. The full design uses multi-model tiers in the adversary and verifier; the prototype starts with a single model in each.    

## 🎯 For Judges: Quick Start

**Start here**: [docs/findings/QUICK_LINKS.md](docs/findings/QUICK_LINKS.md) ← **1-minute navigation guide**

Then choose your path:
- **5 min**: Run offline demo — [JUDGE_INSTRUCTIONS.md](docs/findings/JUDGE_INSTRUCTIONS.md#quick-start-5-minutes-with-mock-provider)
- **10 min**: See sample output — [SAMPLE_RESULTS.md](docs/findings/SAMPLE_RESULTS.md)
- **15 min**: Understand evaluation criteria — [JUDGES_CHECKLIST.md](docs/findings/JUDGES_CHECKLIST.md)

**TL;DR** (no API keys needed):
```bash
export TARGET_PROVIDER=mock VERIFIER_PROVIDER=mock
python3 -m cliosight.cli generate && python3 -m cliosight.cli review --approve && python3 -m cliosight.cli run && python3 -m cliosight.cli report
```

Full documentation in `docs/findings/`: [INDEX.md](docs/findings/INDEX.md) for navigation

---

## Overview

This tool exposes where GenAI fails: **test systems for reliability, bias, fairness, and safety**, then help fix what you find.

**Flow**: PRD (Product Requirements Document) → test generation (Gemini) → human review → harness → target model (MAI Code 2) → verifiers (Claude for answers, execution for code) → failure report → agentic fix proposals and recovery measurement.

## Included Banking PRDs

Three realistic banking application PRDs are included as test material:

1. **Late Fee Calculator** (`late_fee_calculator.md`)
   - Non-linear fee brackets based on outstanding balance
   - Boundary conditions: 100, 500, 5000, 10000 (all inclusive upper bounds)
   - Risk: Off-by-one boundary confusion in non-English

2. **Home Loan Eligibility** (`home_loan_eligibility.md`)
   - 7 binary criteria, ALL must be met (AND logic, not OR)
   - Boundary conditions: age 25-65, employment ≥2 years, loan tenure ≤70 at maturity
   - Risk: Eligibility logic (AND vs OR), age/tenure boundaries, self-employed conditionals

3. **Deposit Interest Calculator** (`deposit_interest.md`)
   - Tiered rates: 2.5% (≤10k), 3.0% (10k-50k), 3.5% (>50k)
   - Daily calculation, quarterly credit, minimum Rs 1
   - Risk: Tier boundaries, rounding (floor not banker's), rate change mid-month, closure logic

Each PRD includes:
- Detailed business rules with exact thresholds
- Technical specification (input/output, pseudocode)
- Acceptance criteria and test scenarios
- Multilingual considerations and regulatory notes
- Known risks and common failure modes

## Setup (Python 3.9+, stdlib only)

```bash
export GEMINI_API_KEY=...          # adversary (test generator)
export ANTHROPIC_API_KEY=...       # verifier (fact checker) + coordinator (agent)
export TARGET_API_KEY=...          # MAI Code 2 or other OpenAI-compatible endpoint
# Optional: ADVERSARY_MODEL, VERIFIER_MODEL, TARGET_BASE_URL, <ROLE>_PROVIDER
```

## Local UI

The CLI is unchanged. A local page runs the same steps and lets you choose the adversary and verifier models first.

```bash
python3 -m cliosight.cli ui
# optional: python3 -m cliosight.cli ui --open
```

Open http://127.0.0.1:8765. Pick a listed model or a custom id for each role, then generate, review, run, and report from the page. Choices are saved in `runs/ui_config.json` and applied as `ADVERSARY_PROVIDER`, `ADVERSARY_MODEL`, `VERIFIER_PROVIDER`, and `VERIFIER_MODEL` for that server process only. Use **Use offline mocks** when you have no API keys. The target model still comes from `TARGET_PROVIDER` and `TARGET_MODEL`.

## Run

```bash
# Generate tests from PRDs
python3 -m cliosight.cli generate

# Review translations and test cases
python3 -m cliosight.cli review --approve

# Baseline: test against target model
python3 -m cliosight.cli run

# Fix: re-run failures with source rule grounded in system message
python3 -m cliosight.cli fix

# Report: break rates, inconsistencies, failure details
python3 -m cliosight.cli report

# Agent: autonomous orchestrator (analyze → propose fixes → measure recovery)
python3 -m cliosight.cli agent-run
```

## How It Works

### 1. Adversary (Gemini)
Reads each PRD and generates:
- 3-6 required facts (atomic, verifiable)
- Python function name and test cases (8-12, covering all boundaries)
- Questions in en/hi/kn/hinglish asking the model to explain the rule
- Tasks in en/hi/kn/hinglish asking the model to implement the rule

### 2. Test Harness
Sends each question/task to MAI Code 2 (the target), logs:
- Exact prompt, model version, temperature, seed
- Full response from the model
- Verifier verdicts (pass/fail)

### 3. Verifiers (Claude + Code Execution)
- **Code verifier**: Runs the generated function against test cases, compares output
- **Answer verifier**: Claude checks if each required fact is present and unsupported claims are flagged

### 4. Report
Breaks down by language:
- Break rate (% of tests that failed) per language and rule
- Cross-language inconsistencies ("correct in English, broken in Hindi")
- Detailed failure logs with input, expected, actual, source

### 5. Agentic Orchestrator (Claude)
Cycles through all rules autonomously:
1. Analyzes baseline failures to find patterns
2. Proposes targeted adversarial tests (e.g., "test exact boundary at 500 in Hindi")
3. Generates new tests with Gemini
4. Proposes code-level or prompt-level fixes
5. Re-runs with the fix applied, measures recovery rate
6. Logs hypothesis, results, fix, and recovery in structured trace

## Documentation

- **[docs/findings/TEST_RESULTS.md](docs/findings/TEST_RESULTS.md)** — Test run results, findings, hypothesis log
- **[docs/rules/](docs/rules/)** — Banking PRDs with business rules, acceptance criteria, test scenarios
- **[README.md](README.md)** — This file

## Offline Demo

```bash
export TARGET_PROVIDER=mock VERIFIER_PROVIDER=mock
python3 -m cliosight.cli generate
python3 -m cliosight.cli review --approve
python3 -m cliosight.cli run
python3 -m cliosight.cli agent-run
```

The mock target is a scripted stand-in that gets the Rs 500 boundary wrong outside English, so results show cross-language inconsistencies. Numbers are not evidence; use with real APIs for actual testing.

## Tests

```bash
python3 -m unittest discover tests
```

Unit tests cover code verification, fact extraction, boundary detection, and report generation.

## Why This Matters

Trust in AI is now infrastructure. The tools that test it are far scarcer than the tools that build it. This tool:
- **Exposes where GenAI breaks** on real, high-stakes rules (finance, lending, insurance)
- **Verifies independently** using executable tests and fact-checking, not just prompts
- **Works multilingually**: Same rule in 4 Indian languages, same test rigor
- **Measures fixes**: Proposes concrete changes and reports recovery rate
- **Is reproducible**: Every test logged with model, seed, and prompt; judges can replay

---

**Team**: Cliosight (GHCI 2027 Hackathon)  
**Goal**: Build tools to test AI, not just build with AI  
**Status**: Active development
