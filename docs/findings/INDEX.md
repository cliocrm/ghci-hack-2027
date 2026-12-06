# Cliosight Documentation Index

**For judges evaluating Cliosight at GHCI 2027 Hackathon**

This folder contains all documentation needed to understand, run, and audit Cliosight.

## Start Here (Judges)

1. **[JUDGE_INSTRUCTIONS.md](JUDGE_INSTRUCTIONS.md)** ⭐ START HERE
   - 5-minute quick start with mock provider (no API keys needed)
   - Full reproduction steps with real APIs
   - File structure and what each folder contains
   - Expected baseline results

2. **[SAMPLE_RESULTS.md](SAMPLE_RESULTS.md)**
   - Real output from running the full pipeline
   - Break-rate table, cross-language analysis, failure examples
   - Shows what judges will see when they run the tool

3. **[JUDGES_CHECKLIST.md](JUDGES_CHECKLIST.md)**
   - Evaluation criteria mapped to hackathon problem statement
   - Audit path for quick/medium/deep review
   - Success signals and red flags
   - Questions to ask the team

## Detailed Documentation

4. **[JUDGE_RESULTS.md](JUDGE_RESULTS.md)**
   - Comprehensive template for a full report
   - Example failing test cases with reproducible evidence
   - Agent hypothesis cycle with recovery measurements
   - Cross-language findings and implications
   - Lessons and takeaways

5. **[DATA_FORMAT.md](DATA_FORMAT.md)**
   - JSON structure of generated tests (`data/items.json`)
   - JSON structure of test results (`runs/results.json`)
   - JSON structure of agent findings (`runs/agent_findings.json`)
   - How to spot-check and audit the data

6. **[README.md](README.md)**
   - Overview of Cliosight and its philosophy
   - What to read and when
   - Troubleshooting guide
   - Contact info

## Supporting Documentation

### In `/docs/rules/`
- **[README.md](../rules/README.md)** — Index of all 3 PRDs with critical boundaries and expected findings
- **[late_fee_calculator.md](../../rules/late_fee_calculator.md)** — Full PRD for credit card late fees (6.0 KB)
- **[home_loan_eligibility.md](../../rules/home_loan_eligibility.md)** — Full PRD for loan eligibility (8.9 KB)
- **[deposit_interest.md](../../rules/deposit_interest.md)** — Full PRD for savings account interest (8.5 KB)

### In `/`
- **[README.md](../../README.md)** — Project overview with "For Judges" section
- **[JUDGE_INSTRUCTIONS.md](../JUDGE_INSTRUCTIONS.md)** — Command reference (also here)

## How to Use This Index

### I want to quickly evaluate Cliosight (10 min)
1. Read [JUDGE_INSTRUCTIONS.md](JUDGE_INSTRUCTIONS.md) (5 min)
2. Run the mock demo (5 min)

### I want to understand what Cliosight does (30 min)
1. Read [README.md](README.md) (this folder)
2. Skim [JUDGES_CHECKLIST.md](JUDGES_CHECKLIST.md)
3. Look at [SAMPLE_RESULTS.md](SAMPLE_RESULTS.md)

### I want to audit the results (1 hour)
1. Read [JUDGE_RESULTS.md](JUDGE_RESULTS.md)
2. Read [DATA_FORMAT.md](DATA_FORMAT.md)
3. Run `python3 -m cliosight.cli run --seed=0` twice and verify results are identical
4. Cross-reference failures with PRDs in `rules/`

### I want to run a full test with real models (2+ hours)
1. Set up API keys: GEMINI_API_KEY, ANTHROPIC_API_KEY, TARGET_API_KEY
2. Follow [JUDGE_INSTRUCTIONS.md](JUDGE_INSTRUCTIONS.md) "Full Reproduction" section
3. Run generate → review → run → report → agent-run
4. Compare results to [JUDGE_RESULTS.md](JUDGE_RESULTS.md) template

## Key Files in the Repository

```
ghci-hack-2027/
├── README.md                           ⭐ Project overview (read first)
├── JUDGE_INSTRUCTIONS.md               ⭐ How judges evaluate this (read second)
├── requirements.txt                    Dependencies
├── .gitignore
│
├── cliosight/                          Core implementation
│   ├── cli.py                          Entry point (generate, run, report, agent-run)
│   ├── adversary.py                    Test generation (Gemini)
│   ├── verify_code.py                  Code execution verification
│   ├── verify_answer.py                Fact checking (Claude)
│   ├── harness.py                      Test orchestration
│   ├── agent.py                        Agentic orchestrator (Claude)
│   ├── llm.py                          LLM clients (Gemini, Claude, OpenAI-compat, mock)
│   └── __init__.py                     Language definitions
│
├── tests/                              Unit tests
│   └── test_verifiers.py               Code verification, number extraction, etc.
│
├── rules/                              Test source material (Banking PRDs)
│   ├── late_fee_calculator.md
│   ├── home_loan_eligibility.md
│   └── deposit_interest.md
│
├── docs/                               Documentation
│   ├── rules/
│   │   ├── README.md                   Index of PRDs with expected findings
│   │   ├── late_fee_calculator.md      (copy of rules/)
│   │   ├── home_loan_eligibility.md    (copy of rules/)
│   │   └── deposit_interest.md         (copy of rules/)
│   │
│   └── findings/                       THIS FOLDER
│       ├── INDEX.md                    (You are here)
│       ├── JUDGE_INSTRUCTIONS.md       How to run & reproduce
│       ├── SAMPLE_RESULTS.md           Real mock output (offline demo)
│       ├── JUDGE_RESULTS.md            Template for real results
│       ├── DATA_FORMAT.md              How to interpret JSON files
│       ├── JUDGES_CHECKLIST.md         Evaluation criteria checklist
│       ├── README.md                   Overview of this folder
│       └── TEST_RESULTS.md             Hypothesis & findings log (template)
│
├── data/                               Generated artifacts
│   └── items.json                      Test cases generated by adversary
│
├── runs/                               Test execution artifacts (auto-created)
│   ├── tests_[DATE]_seed_0.json        Test cases (reference)
│   ├── results_[DATE]_seed_0.json      Test results (pass/fail)
│   ├── agent_findings_[DATE].json      Agent hypotheses & recovery
│   └── report.md                       Formatted report
│
└── examples/
    └── items.sample.json               Hand-written example (old, for reference)
```

## Quick Reference

### Commands

```bash
# Generate tests from PRDs
python3 -m cliosight.cli generate

# Review and approve translations
python3 -m cliosight.cli review --approve

# Run tests against target model
python3 -m cliosight.cli run

# Re-run failures with rule grounded
python3 -m cliosight.cli fix

# Generate report
python3 -m cliosight.cli report

# Autonomous orchestrator (hypothesis → test → fix → measure)
python3 -m cliosight.cli agent-run

# Run with mock provider (offline demo)
export TARGET_PROVIDER=mock VERIFIER_PROVIDER=mock
python3 -m cliosight.cli run
```

### Environment Variables

```bash
# LLM Configuration
export GEMINI_API_KEY=...                    # Adversary (test generator)
export ANTHROPIC_API_KEY=...                 # Verifier + Coordinator
export TARGET_API_KEY=...                    # Target model (MAI Code 2)

# Optional: Customize models
export ADVERSARY_MODEL=gemini-2.5-flash
export VERIFIER_MODEL=claude-sonnet-4.5
export TARGET_MODEL=mai-code-2
export TARGET_BASE_URL=https://api.example.com/v1

# Optional: Use mock for offline testing
export ADVERSARY_PROVIDER=mock
export VERIFIER_PROVIDER=mock
export TARGET_PROVIDER=mock
```

## For the Team: Publishing This

Before submitting to judges:

1. ✓ Make sure [JUDGE_INSTRUCTIONS.md](JUDGE_INSTRUCTIONS.md) is at repo root or prominently linked
2. ✓ Update README.md with "For Judges" section at the top (linking to JUDGE_INSTRUCTIONS)
3. ✓ Ensure SAMPLE_RESULTS.md shows real output from mock demo
4. ✓ Verify all 3 PRDs are complete and in `rules/` folder
5. ✓ Run mock demo end-to-end before submitting
6. ✓ Make sure tests pass: `python3 -m unittest discover tests`
7. ✓ Create a simple GETTING_STARTED.md if judges seem lost

## Hackathon Problem Statement Mapping

This tool directly addresses:

- ✓ **"Build an application whose job is to expose where GenAI breaks"**
  → See SAMPLE_RESULTS.md break rates and failure examples

- ✓ **"Test systems for reliability, bias, fairness, and safety"**
  → Tests for reliability (correctness), fairness (cross-language), safety (edge cases)

- ✓ **"Verify whether AI output can be trusted"**
  → Claude verifier independently checks all outputs

- ✓ **"Build an adversary that generates tasks to make strong models fail"**
  → Gemini adversary generates boundary-focused tests

- ✓ **"With a measurable catch-rate or break-rate"**
  → Break rate table shows % failures per rule per language

- ✓ **"That a judge can reproduce"**
  → Seed=0 for determinism; offline mock for quick testing

---

**Last Updated**: 2026-12-06  
**Status**: Ready for Judge Evaluation
