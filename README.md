# ghci-hack-2027 — Cliosight

The demo write-up of the Aya late-fee run and the finalized model roles is in [README.txt](README.txt). The raw log is [docs/findings/fresh_language_log.json](docs/findings/fresh_language_log.json).

## Demo lineup

One target at a time. This is the lineup used for the logged demo, not the cloud default in code.

| Step | Role | Model |
|---|---|---|
| 1 | Adversary | `frob/sarvam:30b` |
| 2 | Critic | `qwen3:8b` |
| 3 | Review | human |
| 4 | Target | `aya-expanse:8b` |
| 5 | Verifier | `gemma3:4b`, after the number gate |
| 6 | Dispute | `phi4`, flag only |

`nemotron-3-nano:4b` is only a spare drafter. Claude Sonnet 4.5, GPT-4.1, Gemini 2.5 Pro, and Grok 4.7 are other targets, not used in the logged run. Gemini 2.5 Pro is the suggested closed-source reviewer, and it must not be the target in the same run.

The logged run did not call Sarvam, Qwen, Gemma, or Phi-4. The case was written from `rules/late_fee_calculator.md`. Only Aya was called, at temperature 0.0 and seed 0. Code was executed locally.

| Language | Result |
|---|---|
| English | 10/10 pass |
| Hindi | 10/10 pass |
| Kannada | 1/10 pass |
| Hinglish | 2/10 pass |

Aya kept the inclusive bounds in English and Hindi. In Kannada it dropped most fees to 0. In Hinglish it invented percentage-style amounts. This is one rule, not a full bench run.

**Cliosight**: Multilingual stress-testing agent for GenAI reliability on banking rules. It checks whether a weak target model keeps the same rule across English, Hindi, Kannada and Hinglish, in both explanations and generated code.

Summary.         
AI coding assistants ship code faster than humans can review it. Under tight deadlines, software professionals often work and prompt in local languages. We therefore propose a multilingual agentic tool that tests whether a model gets security, logic, and reasoning requirements right in English, Hindi, Kannada, and Hinglish, then helps fix what breaks. It has two verification modes: answer verification, which checks the model's explanation against the source rule, and code verification, which runs the model's generated function against predefined tests. A shared test harness runs both.


Outline of the solution.   
	•	Problem: The same rule asked in English, Hindi, Kannada or Hinglish may be preserved in one response and changed in another.    
	•	Harm: A wrong explanation misleads people, and wrong code misapplies the rule every time it runs.     
	•	Solution: An agentic workflow where specialised agents plan, probe, verify, and report, with deterministic tests as the final judge. This tool checks whether a model keeps the same rule across all four languages.   
	•	Doc-grounded testing: most tools check generic bugs. Few auto-generate tests from specific, private, or newer docs to find where a model's knowledge is missing.      
	•	Flow: Source rule → adversary draft → critic → human review → one target → code execution and answer verifier → optional dispute flag → failure report.      
	•	Impact: Useful for teams in banking, insurance, government services, and edtech, where one rule mistranslated or miscoded affects many people. Inclusive, private and scalable to other Indian and international languages. The data sources can also be extended to images (for OCR), plain images, audio, and video. For this prototype, we will try to cover text from files and HTML apart from code.     
	•	Unfair advantages: Blind-spot map plus fix, local open-source targets and an agentic version of the workflow.    
While our prototype will try to cover everything mentioned above, we will start with the base pipeline using lighter frameworks in a lean tech stack. The adversary is two stages, a drafter and a critic, each from a different vendor. The verifier and the dispute audit are two more vendors. A dispute can flag disagreement but cannot upgrade a failure. The target stays one model at a time.    

## 🎯 For Judges: Quick Start

**Start here**: [docs/findings/QUICK_LINKS.md](docs/findings/QUICK_LINKS.md) ← **1-minute navigation guide**

Then choose your path:
- **5 min**: Run offline demo — [JUDGE_INSTRUCTIONS.md](docs/findings/JUDGE_INSTRUCTIONS.md#quick-start-5-minutes-with-mock-provider)
- **10 min**: See sample output — [SAMPLE_RESULTS.md](docs/findings/SAMPLE_RESULTS.md)
- **15 min**: Understand evaluation criteria — [JUDGES_CHECKLIST.md](docs/findings/JUDGES_CHECKLIST.md)

**TL;DR** (no API keys needed):
```bash
export TARGET_PROVIDER=mock VERIFIER_PROVIDER=mock ADVERSARY_PROVIDER=mock CRITIC_PROVIDER=mock DISPUTE_PROVIDER=mock
python3 -m cliosight.cli generate && python3 -m cliosight.cli review --approve && python3 -m cliosight.cli run && python3 -m cliosight.cli report
```

Full documentation in `docs/findings/`: [INDEX.md](docs/findings/INDEX.md) for navigation

---

## Overview

This tool exposes where GenAI fails: **test systems for reliability, bias, fairness, and safety**, then help fix what you find.

**Flow**: PRD → adversary draft → critic → human review → one target → code execution plus an answer verifier → optional dispute flag → failure report → agentic fix proposals.

The code defaults, if you set no environment variables, are Gemini 2.5 Flash (adversary), GPT-4.1 (critic), Claude Sonnet 4.5 (verifier), Grok 4.7 (dispute), and MAI Code 2 (target). The logged demo did not use those defaults. It used the local lineup above.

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
export GEMINI_API_KEY=...          # adversary drafter (Gemini)
export OPENAI_API_KEY=...          # critic (OpenAI). Not the target key.
export ANTHROPIC_API_KEY=...       # verifier (Anthropic) + coordinator (agent)
export XAI_API_KEY=...            # dispute audit (Grok), on by default
export TARGET_API_KEY=...          # one target at a time; there is no target queue
# Defaults: adversary gemini-2.5-flash, critic gpt-4.1, verifier claude-sonnet-4-5,
#           dispute grok-4.7, target mai-code-2
# Local demo lineup, no keys. Cloud defaults above are unchanged.
#   ADVERSARY_PROVIDER=ollama ADVERSARY_MODEL=frob/sarvam:30b
#   CRITIC_PROVIDER=ollama CRITIC_MODEL=qwen3:8b
#   VERIFIER_PROVIDER=ollama VERIFIER_MODEL=gemma3:4b
#   DISPUTE_PROVIDER=ollama DISPUTE_MODEL=phi4
#   TARGET_PROVIDER=ollama TARGET_MODEL=aya-expanse:8b
#   OLLAMA_BASE_URL=http://127.0.0.1:11434
```

## Local UI

The CLI is unchanged. A local page runs the same steps and lets you choose the drafter, critic, and verifier first.

```bash
python3 -m cliosight.cli ui
# optional: python3 -m cliosight.cli ui --open
```

Open http://127.0.0.1:8765. Pick a listed model or a custom id for the adversary, critic, verifier, and dispute audit, then generate, review, run, and report from the page. Those four choices are saved in `runs/ui_config.json` for that server process only. The target is not in that file. Set `TARGET_PROVIDER` and `TARGET_MODEL` before starting the UI. Code defaults are Gemini, OpenAI, Anthropic, and Grok. The demo lineup is the local table above, and Sarvam or Aya may appear as a custom model id. Use **Use offline mocks** when you have no API keys. There is no target queue.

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

### 1. Adversary, then critic
The drafter (Gemini 2.5 Flash in the code default, Sarvam 30B in the demo lineup) reads each PRD and generates:
- 3-6 required facts (atomic, verifiable)
- Python function name and test cases (8-12, covering all boundaries)
- Questions in en/hi/kn/hinglish asking the model to explain the rule
- Tasks in en/hi/kn/hinglish asking the model to implement the rule

The critic (GPT-4.1 in the code default, Qwen3 8B in the demo lineup) then checks that draft against the source rule. It may correct a wrong threshold, an inclusive/exclusive mistake, or a translation that changed the meaning. It may not invent numbers that are not in the rule. If the critique fails that check, the draft is kept and the rejection is recorded for review. Human review still freezes the set before anything is sent to the target.

### 2. Test Harness
Sends each question or task to one target. The code default is MAI Code 2. The logged demo used Aya Expanse 8B. The harness logs:
- Exact prompt, model version, temperature, seed
- Full response from the model
- Verifier verdicts (pass/fail)

### 3. Verifiers (Claude + Code Execution)
- **Code verifier**: Runs the generated function against test cases, compares output. A model does not judge code.
- **Answer verifier**: Claude Sonnet 4.5 in the code default, Gemma 3 4B in the demo lineup. It checks whether each required fact is present. A deterministic number gate overrides the model when a fact's numbers are missing from the answer, or when the answer introduces numbers that are not in the source rule. The logged Aya run did not use this verifier. It executed the generated function.
- **Dispute audit**: On by default. The code default is Grok 4.7. The demo lineup uses Phi-4. It can only flag a disagreement. Disagreement is not counted as a pass, and the audit model cannot upgrade a failure. Set `DISPUTE_PROVIDER=off` to skip it. Phi-4 is a weak Kannada reader, so a dispute flag from that model is not proof.

### 4. Report
Breaks down by language:
- Break rate (% of tests that failed) per language and rule
- Cross-language inconsistencies. The logged Aya run was correct in English and Hindi, and broken in Kannada and Hinglish.
- Detailed failure logs with input, expected, actual, source

### 5. Agentic Orchestrator (Claude)
Cycles through all rules autonomously:
1. Analyzes baseline failures to find patterns
2. Proposes targeted adversarial tests (e.g., "test exact boundary at 500 in Hindi")
3. Generates new tests with the adversary model
4. Proposes code-level or prompt-level fixes
5. Re-runs with the fix applied, measures recovery rate
6. Logs hypothesis, results, fix, and recovery in structured trace

## Documentation

- **[docs/findings/TEST_RESULTS.md](docs/findings/TEST_RESULTS.md)** — Test run results, findings, hypothesis log
- **[docs/rules/](docs/rules/)** — Banking PRDs with business rules, acceptance criteria, test scenarios
- **[README.md](README.md)** — This file
- **[README.txt](README.txt)** — Demo roles and the full Aya late-fee result
- **[docs/findings/fresh_language_log.json](docs/findings/fresh_language_log.json)** — Prompts, responses, and failed tests from that run

## Offline Demo

```bash
export TARGET_PROVIDER=mock VERIFIER_PROVIDER=mock ADVERSARY_PROVIDER=mock CRITIC_PROVIDER=mock DISPUTE_PROVIDER=mock
python3 -m cliosight.cli generate
python3 -m cliosight.cli review --approve
python3 -m cliosight.cli run
python3 -m cliosight.cli agent-run
```

The mock target is a scripted stand-in. It is not the Aya result above. The saved mock run in `runs/results.json` also misses a fee boundary in English, so do not describe it as an English-only pass. The mock drafter can invent a number, in which case the critic rejects that draft and the review step shows the rejection. Mock numbers are not evidence. The Aya log is the evidence for the Kannada and Hinglish failure.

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
