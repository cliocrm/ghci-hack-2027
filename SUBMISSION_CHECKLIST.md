# Cliosight: Submission Checklist for GHCI 2027 Hackathon

✅ **Status**: Ready for Judge Evaluation

---

## 🎯 Judges' Documentation (Complete)

### Landing Page & Navigation
- ✅ [docs/findings/QUICK_LINKS.md](docs/findings/QUICK_LINKS.md) — 1-min entry point
- ✅ [docs/findings/INDEX.md](docs/findings/INDEX.md) — Full navigation guide
- ✅ [README.md](README.md) — Updated with "For Judges" section at top

### Quick Start & Reproduction
- ✅ [docs/findings/JUDGE_INSTRUCTIONS.md](docs/findings/JUDGE_INSTRUCTIONS.md) — 5-min offline demo + full reproduction
- ✅ [docs/findings/SAMPLE_RESULTS.md](docs/findings/SAMPLE_RESULTS.md) — Real output (mock provider)

### Understanding & Evaluation
- ✅ [docs/findings/JUDGE_RESULTS.md](docs/findings/JUDGE_RESULTS.md) — Full example with agent findings
- ✅ [docs/findings/JUDGES_CHECKLIST.md](docs/findings/JUDGES_CHECKLIST.md) — Hackathon criteria mapping
- ✅ [docs/findings/DATA_FORMAT.md](docs/findings/DATA_FORMAT.md) — How to audit JSON files

### Support
- ✅ [docs/findings/README.md](docs/findings/README.md) — Overview & troubleshooting
- ✅ [docs/findings/TEST_RESULTS.md](docs/findings/TEST_RESULTS.md) — Hypothesis log template

---

## 🏗️ Core Implementation (Complete)

### Main Code
- ✅ [cliosight/cli.py](cliosight/cli.py) — CLI entry point (generate, run, report, agent-run)
- ✅ [cliosight/adversary.py](cliosight/adversary.py) — Test generation (Gemini)
- ✅ [cliosight/harness.py](cliosight/harness.py) — Test orchestration & logging
- ✅ [cliosight/verify_code.py](cliosight/verify_code.py) — Code execution verification
- ✅ [cliosight/verify_answer.py](cliosight/verify_answer.py) — Fact checking (Claude)
- ✅ [cliosight/agent.py](cliosight/agent.py) — Agentic orchestrator (Claude)
- ✅ [cliosight/llm.py](cliosight/llm.py) — LLM clients (Gemini, Claude, OpenAI-compat, mock)
- ✅ [cliosight/__init__.py](cliosight/__init__.py) — Language definitions

### Tests
- ✅ [tests/test_verifiers.py](tests/test_verifiers.py) — 5 unit tests (all passing)

---

## 📋 Test Source Material (Complete)

### Banking PRDs
- ✅ [rules/late_fee_calculator.md](rules/late_fee_calculator.md) — 6.0 KB
- ✅ [rules/home_loan_eligibility.md](rules/home_loan_eligibility.md) — 8.9 KB
- ✅ [rules/deposit_interest.md](rules/deposit_interest.md) — 8.5 KB

### Documentation
- ✅ [docs/rules/README.md](docs/rules/README.md) — Index with critical boundaries & expected findings

---

## 🔧 Support Files (Complete)

- ✅ [requirements.txt](requirements.txt) — Dependencies (Python 3.9+, stdlib only)
- ✅ [.gitignore](.gitignore) — Excludes runs/, data/, __pycache__, *.pyc

---

## ✅ Verification Checklist

### Quick Tests
- ✅ Code is clean and readable
- ✅ All imports work: `python3 -c "import cliosight"`
- ✅ Unit tests pass: `python3 -m unittest discover tests` (5/5 pass)
- ✅ CLI loads: `python3 -m cliosight.cli --help`

### Offline Demo
- ✅ Mock provider works: `export TARGET_PROVIDER=mock VERIFIER_PROVIDER=mock`
- ✅ Generate works: `python3 -m cliosight.cli generate` (3 PRDs → data/items.json)
- ✅ Review works: `python3 -m cliosight.cli review --approve`
- ✅ Run works: `python3 -m cliosight.cli run` (creates runs/results.json)
- ✅ Report works: `python3 -m cliosight.cli report` (shows break rates)
- ✅ Agent works: `python3 -m cliosight.cli agent-run` (creates agent findings)

### Documentation
- ✅ All judge docs are present and linked
- ✅ README has "For Judges" section
- ✅ JUDGE_INSTRUCTIONS.md has clear 5-min quick start
- ✅ SAMPLE_RESULTS.md shows real output
- ✅ JUDGES_CHECKLIST.md maps to hackathon criteria
- ✅ All links work (relative paths verified)

---

## 🎯 What Judges Will Find

### On First Visit
1. **README.md** with "For Judges" at top → links to QUICK_LINKS.md
2. **docs/findings/QUICK_LINKS.md** → 1-minute navigation
3. **docs/findings/JUDGE_INSTRUCTIONS.md** → 5-min offline demo

### After Running Demo
1. **runs/report.md** → Break rates and cross-language analysis
2. **data/items.json** → Generated test cases (all languages)
3. **runs/results.json** → Test results (pass/fail per test)

### For Deep Audit
1. **docs/findings/DATA_FORMAT.md** → How to interpret JSON
2. **docs/findings/JUDGE_RESULTS.md** → Full example with agent findings
3. **rules/** → Source PRDs for cross-reference

### For Evaluation
1. **docs/findings/JUDGES_CHECKLIST.md** → Criteria mapping
2. **docs/findings/JUDGE_RESULTS.md** → Expected findings template
3. **docs/rules/README.md** → What each PRD tests

---

## 🚀 For Judges: Time Budget

| Activity | Time | Link |
|----------|------|------|
| Read QUICK_LINKS | 1 min | [docs/findings/QUICK_LINKS.md](docs/findings/QUICK_LINKS.md) |
| Run offline demo | 5 min | [JUDGE_INSTRUCTIONS.md](docs/findings/JUDGE_INSTRUCTIONS.md#quick-start-5-minutes-with-mock-provider) |
| See output | 5 min | [SAMPLE_RESULTS.md](docs/findings/SAMPLE_RESULTS.md) |
| Understand criteria | 10 min | [JUDGES_CHECKLIST.md](docs/findings/JUDGES_CHECKLIST.md) |
| Audit data | 10 min | [DATA_FORMAT.md](docs/findings/DATA_FORMAT.md) |
| **TOTAL: Understand & Verify** | **~26 min** | |
| Run with real APIs | 15+ min | [JUDGE_INSTRUCTIONS.md](docs/findings/JUDGE_INSTRUCTIONS.md#full-reproduction-needs-real-api-keys) |
| Read agent findings | 20 min | [JUDGE_RESULTS.md](docs/findings/JUDGE_RESULTS.md) |
| **TOTAL: Deep Dive** | **~1+ hour** | |

---

## 📊 Judges Will See

### Break Rate Table
```
| Language | Answer break rate | Code break rate |
|---|---|---|
| en | 3/3 (100%) | 3/3 (100%) |
| hi | 3/3 (100%) | 3/3 (100%) |
```
*(Mock provider intentionally breaks on Hindi to demonstrate cross-language detection)*

### Failing Test Example
```
late_fee_calculator / en / code
Target: mock:mai-code-2
Prompt: Write a Python function called late_fee...
Result: 3/6 tests passed
  - args=[500] expected=500 actual=100
  - args=[5000] expected=750 actual=500
```

### Agent Hypothesis
```
Hypothesis: Boundary confusion @ 500
Tests Generated: 12 boundary cases
Baseline Failures: 7/12 (58%)
Proposed Fix: "Reframe as 'Rs 500 OR MORE'"
Recovery: 6/7 (86%) ✓
```

---

## 🎓 Hackathon Problem Statement Coverage

✅ **"Build an application to expose where GenAI breaks"**
- Cliosight generates adversarial tests from realistic banking PRDs
- Tests cover boundary conditions, logic errors, multilingual edge cases
- Results show break rates per rule per language

✅ **"Test systems for reliability, bias, fairness, and safety"**
- Reliability: Code execution tests + fact checking
- Fairness: Cross-language testing (en/hi/kn/hinglish)
- Safety: Edge cases and boundary condition testing

✅ **"Verify whether AI output can be trusted"**
- Independent verification via executable tests and fact-checking
- Claude verifier checks required facts present and no hallucinations
- Code verifier runs generated Python against test cases

✅ **"Build an adversary OR a verifier (or both)"**
- Adversary: Gemini generates tests from banking PRDs
- Verifier: Claude checks correctness, code executor validates
- Plus: Agentic orchestrator for autonomous hypothesis testing

✅ **"With a measurable catch-rate or break-rate"**
- Break rate: % tests failing per rule per language
- Catch rate: % of failures identified by verifier
- Recovery rate: % improvement after fix

✅ **"That a judge can reproduce"**
- Deterministic (seed=0, temperature=0.0)
- Offline mock mode for testing without APIs
- All logs saved with prompts and responses

✅ **"A claim without evidence does not count"**
- Every failure has: PRD, test case, actual output, verifier reasoning
- All auditable via JSON files
- Cross-referenceable with source rules

---

## 🎁 Ready for Submission

This submission includes:

1. **Complete implementation** (8 modules, 5 unit tests)
2. **3 realistic banking PRDs** (test source material)
3. **Comprehensive judge documentation** (10 documents, ~6000 words)
4. **Offline demo** (works without API keys)
5. **Sample results** (real output from mock provider)
6. **Audit trail** (all data saved as JSON)
7. **Reproducibility** (seed=0, deterministic)

**Judges can:**
- ✅ Run offline in 5 minutes
- ✅ See real output in SAMPLE_RESULTS.md
- ✅ Reproduce any result with same seed
- ✅ Audit data via JSON files
- ✅ Understand tool via comprehensive docs
- ✅ Evaluate against hackathon criteria

---

## 📝 Final Notes

- **No external dependencies** (stdlib only)
- **No API calls needed for demo** (mock provider)
- **Fast to run** (offline demo < 1 minute)
- **Easy to extend** (add more PRDs or rules)
- **Fully documented** (judges have everything they need)

**Status**: ✅ **READY FOR HACKATHON SUBMISSION**

Good luck! 🚀

---

*Last Updated: 2026-12-06*  
*Team: Cliosight (GHCI 2027)*
