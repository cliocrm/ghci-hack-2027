# ghci-hack-2027 — Cliosight

**Cliosight GenAI Stress Tester**: Multilingual stress-testing agent for GenAI reliability on banking rules. It checks whether a weak target model keeps the same rule across English, Hindi, Kannada and Hinglish, in both explanations and generated code. 	

Summary
=======

AI coding assistants ship code faster than humans can review it. Under tight deadlines, software professionals often work and prompt in local languages. We therefore propose a multilingual agentic tool that tests whether a model gets security, logic, and reasoning requirements right in English, Hindi, Kannada, and Hinglish, then helps fix what breaks. It has two verification modes: answer verification, which checks the model's explanation against the source rule, and code verification, which runs the model's generated function against predefined tests. A shared test harness runs both.


Outline of the solution		
=======================

	•	Problem: The same rule asked in English, Hindi, Kannada or Hinglish may be preserved in one response and changed in another.     
	
	•	Harm: A wrong explanation misleads people, and wrong code misapplies the rule every time it runs.   
	
	•	Solution: An agentic workflow where specialised agents plan, probe, verify, and report, with deterministic tests as the final judge. This tool checks whether a model keeps the same rule across all four languages.   
	
	•	Doc-grounded testing: most tools check generic bugs. Few auto-generate tests from specific, private, or newer docs to find where a model's knowledge is missing.      
	
	•	Flow: Source rule → adversary draft → critic → human review → one target → code execution and answer verifier → optional dispute flag → failure report.      
	
	•	Impact: Useful for teams in banking, insurance, government services, and edtech, where one rule mistranslated or miscoded affects many people. Inclusive, private and scalable to other Indian and international languages. The data sources can also be extended to images (for OCR), plain images, audio, and video. For this prototype, we will try to cover text from files and HTML apart from code.   
	
	•	Unfair advantages: Blind-spot map plus fix, local open-source targets and an agentic version of the workflow.    
	
The prototype runs locally. The adversary is two stages, a drafter and a critic. The verifier and the dispute audit are two more local models. A dispute can flag disagreement but cannot upgrade a failure. The target stays one model at a time.    

The demo write-up of the Aya late-fee run and the finalized model roles is in [README.txt](README.txt). The raw log is [docs/findings/fresh_language_log.json](docs/findings/fresh_language_log.json).

## Demo lineup

One target at a time. These local models are the lineup. No API key is used.

| Step | Role | Model |
|---|---|---|
| 1 | Adversary | `frob/sarvam:30b` |
| 2 | Critic | `qwen3:8b` |
| 3 | Review | human |
| 4 | Target | `aya-expanse:8b` |
| 5 | Verifier | `gemma3:4b`, after the number gate |
| 6 | Dispute | `phi4`, flag only |

`nemotron-3-nano:4b` is only a spare drafter if Sarvam is too slow. The logged run called only Aya. Review is a person, not a model.

The logged run did not call Sarvam, Qwen, Gemma, or Phi-4. The case was written from `rules/late_fee_calculator.md`. Only Aya was called, at temperature 0.0 and seed 0. Code was executed locally.

| Language | Result |
|---|---|
| English | 10/10 pass |
| Hindi | 10/10 pass |
| Kannada | 1/10 pass |
| Hinglish | 2/10 pass |

Aya kept the inclusive bounds in English and Hindi. In Kannada it dropped most fees to 0. In Hinglish it invented percentage-style amounts. This is one rule, not a full bench run.


## 🎯 For Judges: Quick Start

**Start here**: [docs/findings/QUICK_LINKS.md](docs/findings/QUICK_LINKS.md) ← **1-minute navigation guide**

Then choose your path:
- **5 min**: Run offline demo — [JUDGE_INSTRUCTIONS.md](docs/findings/JUDGE_INSTRUCTIONS.md#quick-start-5-minutes-with-mock-provider)
- **10 min**: See sample output — [SAMPLE_RESULTS.md](docs/findings/SAMPLE_RESULTS.md)
- **15 min**: Understand evaluation criteria — [JUDGES_CHECKLIST.md](docs/findings/JUDGES_CHECKLIST.md)

**TL;DR** (local models, Ollama already running):
```bash
export ADVERSARY_PROVIDER=ollama ADVERSARY_MODEL=frob/sarvam:30b
export CRITIC_PROVIDER=ollama CRITIC_MODEL=qwen3:8b
export VERIFIER_PROVIDER=ollama VERIFIER_MODEL=gemma3:4b
export DISPUTE_PROVIDER=ollama DISPUTE_MODEL=phi4
export TARGET_PROVIDER=ollama TARGET_MODEL=aya-expanse:8b
export OLLAMA_BASE_URL=http://127.0.0.1:11434
python3 -m cliosight.cli generate && python3 -m cliosight.cli review --approve && python3 -m cliosight.cli run && python3 -m cliosight.cli report
```

Full documentation in `docs/findings/`: [INDEX.md](docs/findings/INDEX.md) for navigation

---

## Overview

This tool exposes where GenAI fails: **test systems for reliability, bias, fairness, and safety**, then help fix what you find.

**Flow**: PRD → adversary draft → critic → human review → one target → code execution plus an answer verifier → optional dispute flag → failure report → agentic fix proposals.

Every role in that flow is a local Ollama model from the lineup above. The logged demo called only the target.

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

Install Ollama, pull the six local models, and start it. No API key is required.

```bash
ollama serve
ollama pull frob/sarvam:30b
ollama pull qwen3:8b
ollama pull gemma3:4b
ollama pull phi4
ollama pull aya-expanse:8b
ollama pull nemotron-3-nano:4b
export ADVERSARY_PROVIDER=ollama ADVERSARY_MODEL=frob/sarvam:30b
export CRITIC_PROVIDER=ollama CRITIC_MODEL=qwen3:8b
export VERIFIER_PROVIDER=ollama VERIFIER_MODEL=gemma3:4b
export DISPUTE_PROVIDER=ollama DISPUTE_MODEL=phi4
export TARGET_PROVIDER=ollama TARGET_MODEL=aya-expanse:8b
export OLLAMA_BASE_URL=http://127.0.0.1:11434
```

## Local UI

The CLI is unchanged. A local page runs the same steps and lets you choose the drafter, critic, and verifier first.

```bash
python3 -m cliosight.cli ui
# optional: python3 -m cliosight.cli ui --open
```

Open http://127.0.0.1:8765. Set the local target environment variables above before starting the page. The page can choose the adversary, critic, verifier, and dispute model. Those four choices are saved in `runs/ui_config.json` for that server process only. The target is not saved there. Sarvam and Aya may appear as custom model ids. There is no target queue.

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
The drafter, Sarvam 30B, reads each PRD and generates:
- 3-6 required facts (atomic, verifiable)
- Python function name and test cases (8-12, covering all boundaries)
- Questions in en/hi/kn/hinglish asking the model to explain the rule
- Tasks in en/hi/kn/hinglish asking the model to implement the rule

The critic, Qwen3 8B, then checks that draft against the source rule. It may correct a wrong threshold, an inclusive/exclusive mistake, or a translation that changed the meaning. It may not invent numbers that are not in the rule. If the critique fails that check, the draft is kept and the rejection is recorded for review. Human review still freezes the set before anything is sent to the target.

### 2. Test Harness
Sends each question or task to one local target. This demo uses Aya Expanse 8B. The harness logs:
- Exact prompt, model version, temperature, seed
- Full response from the model
- Verifier verdicts (pass/fail)

### 3. Verifiers
- **Code verifier**: Runs the generated function against test cases and compares output. A model does not judge code.
- **Answer verifier**: Gemma 3 4B checks whether each required fact is present. A deterministic number gate overrides the model when a fact's numbers are missing from the answer, or when the answer introduces numbers that are not in the source rule. The logged Aya run did not use Gemma. It executed the generated function.
- **Dispute audit**: Phi-4 can only flag a disagreement. Disagreement is not counted as a pass, and Phi-4 cannot upgrade a failure. Phi-4 is a weak Kannada reader, so its flag is not proof. Set `DISPUTE_PROVIDER=off` to skip it.

### 4. Report
Breaks down by language:
- Break rate (% of tests that failed) per language and rule
- Cross-language inconsistencies. The logged Aya run was correct in English and Hindi, and broken in Kannada and Hinglish.
- Detailed failure logs with input, expected, actual, source

### 5. Agentic orchestrator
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

A scripted mock can run the same commands with every `PROVIDER` set to `mock`. That stand-in is not the Aya result. The Aya log is the evidence for the Kannada and Hinglish failure.

## Tests

```bash
python3 -m unittest discover tests
```

Unit tests cover code verification, fact extraction, boundary detection, and report generation.

## Next improvements

The write-up is ahead of the code. These are the gaps to close, in order:

1. Make the local lineup the code default. A plain `python3 -m cliosight.cli run` still looks for the old cloud models unless the environment variables above are set.
2. Save the target in the UI config. `runs/ui_config.json` stores the adversary, critic, verifier, and dispute model, but not the target. Aya, Sarvam, and Nemotron should be in the dropdowns.
3. Run one full pass, not only the hand-written case. The logged run never called Sarvam, Qwen, Gemma, or Phi-4. Generate the late-fee tests with Sarvam, let Qwen critique them, approve them, then run Aya.
4. Show the executed function, not Phi-4's opinion. Phi-4 cannot read Kannada, so a dispute flag is not proof. Keep Phi-4 off for the live demo, or label it as unused.
5. Add the home-loan and deposit rules only after the late-fee pass is clean. One finished rule is stronger than three unfinished ones.
6. Fix the mock drafter before anyone uses the offline path. Its canned late-fee facts can contradict the real Aya log.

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
