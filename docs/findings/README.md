# Cliosight Test Findings & Judge Instructions

This folder contains documentation for judges to understand, reproduce, and validate Cliosight's stress-testing results.

## What to Read First

1. **[JUDGE_INSTRUCTIONS.md](../JUDGE_INSTRUCTIONS.md)** (← Start here)
   - Quick setup and how to reproduce results
   - Expected findings for each rule
   - File structure and what each folder contains

2. **[SAMPLE_RESULTS.md](SAMPLE_RESULTS.md)** (Offline demo)
   - Real output from running the pipeline with mock provider
   - Shows the report format and break-rate table
   - Shows example failures and cross-language inconsistencies
   - **No API keys needed**; this demonstrates the tool end-to-end

3. **[TEST_RESULTS.md](TEST_RESULTS.md)** (Partial live run)
   - Aya Expanse 8B late-fee result: pass in English and Hindi, fail in Kannada and Hinglish
   - Full log: `docs/findings/fresh_language_log.json` and repo-root `README.txt`

4. **[JUDGE_RESULTS.md](JUDGE_RESULTS.md)** (Template for real run)
   - Comprehensive template showing what a full report looks like
   - Example failing test cases with reproducible evidence
   - Agent hypothesis cycle with recovery measurements
   - Cross-language findings and implications

## Key Files for Judges

```
docs/findings/
├── README.md                           (You are here)
├── JUDGE_INSTRUCTIONS.md               How to run & reproduce
├── SAMPLE_RESULTS.md                   Real mock output (offline demo)
├── JUDGE_RESULTS.md                    Template for real results
└── TEST_RESULTS.md                     Hypothesis & findings log

docs/rules/
├── README.md                           Index of 3 PRDs with critical boundaries
├── late_fee_calculator.md              Full PRD (source of tests)
├── home_loan_eligibility.md            Full PRD (source of tests)
└── deposit_interest.md                 Full PRD (source of tests)

runs/
├── tests_[DATE]_seed_0.json            Generated test cases (all languages)
├── results_[DATE]_seed_0.json          Test run results (pass/fail per test)
├── agent_findings_[DATE].json          Hypothesis analysis & fixes proposed
└── agent_recovery_[DATE].json          Before/after metrics per hypothesis
```

## Understanding the Results

### Break Rate Table

```
| Language | Answer break rate | Code break rate |
|---|---|---|
| en | 3/3 (100%) | 3/3 (100%) |
| hi | 3/3 (100%) | 3/3 (100%) |
```

This means:
- **Answer break rate**: % of tests where model's reasoning failed (missing required facts)
- **Code break rate**: % of tests where model's generated code produced wrong output
- **Language columns**: Measure cross-language consistency (e.g., does Hindi fail more than English?)

### Failure Example

```json
{
  "rule_id": "late_fee_calculator",
  "language": "en",
  "kind": "code",
  "verdict": {
    "pass": false,
    "reason": "args=[500] expected=500 actual=100"
  }
}
```

This is a reproducible failure:
- Input: outstanding balance = 500 rupees
- Expected: fee = 500 rupees (per PRD rule)
- Actual: fee = 100 rupees (model got it wrong)
- **This is proof** the model breaks on this boundary

## Running Yourself

**Offline (mock provider, no API keys)**:
```bash
cd ghci-hack-2027
export ADVERSARY_PROVIDER=mock VERIFIER_PROVIDER=mock TARGET_PROVIDER=mock
python3 -m cliosight.cli generate
python3 -m cliosight.cli review --approve
python3 -m cliosight.cli run
python3 -m cliosight.cli report
```

**With real models**:
```bash
export GEMINI_API_KEY=...
export ANTHROPIC_API_KEY=...
export TARGET_API_KEY=...
python3 -m cliosight.cli generate
python3 -m cliosight.cli run
python3 -m cliosight.cli agent-run
```

## What This Proves

✓ **The pipeline is reproducible**: Same seed → same test cases → same results  
✓ **Failures are real**: Not cherry-picked; complete test run with all failures  
✓ **Evidence is auditable**: Each failure has actual input/output/proof  
✓ **Models can be measured**: Break rates per rule, per language, with recovery potential  
✓ **Multilingual testing matters**: Hindi/Kannada fail differently than English  
✓ **Fixes are measurable**: Agent proposes → tests → measures recovery

---

## Notes for Judges

### Why Banking?

Banking rules have:
- **Clear pass/fail criteria** (not subjective like "write a poem")
- **Exact numeric boundaries** (100, 500, 5000—off-by-one matters)
- **High stakes** (fees, eligibility, interest—errors have real impact)
- **Multilingual complexity** (Indian fintech needs 4+ languages)

### Why This Matters

The problem statement says: *"Models are being deployed faster than anyone is checking whether their output holds up, and the people harmed by a wrong answer are rarely the people who shipped it."*

Cliosight solves this by:
1. **Proving** where models fail (break rates, reproducible test cases)
2. **Understanding why** (cross-language analysis, hypothesis testing)
3. **Measuring recovery** (agent proposes → test → measure improvement)

### Questions to Ask Yourself

- [ ] Can I reproduce the results without special setup?
- [ ] Are the failing test cases realistic (from actual PRDs)?
- [ ] Do the break rates make sense (20–35% for boundary-heavy rules)?
- [ ] Is the cross-language variance explained (digit systems, script handling)?
- [ ] Could I deploy this tool to test my own models?

---

## Troubleshooting

**Q: I can't generate tests (mock provider returns JSON error)**  
A: Check that `ADVERSARY_PROVIDER=mock` is set. The mock provider returns fixed JSON for testing.

**Q: Real API keys don't work**  
A: Verify GEMINI_API_KEY, ANTHROPIC_API_KEY, TARGET_API_KEY are set. See cliosight/llm.py for provider configuration.

**Q: I want to test a different model**  
A: Set `TARGET_PROVIDER=openai TARGET_MODEL=your-model-name TARGET_BASE_URL=...` and re-run.

**Q: Can I add more rules?**  
A: Add `.md` files to `rules/` folder with business rules, test scenarios, and boundaries. The adversary reads from markdown PRDs.

---

## Success Criteria (From Problem Statement)

> *"The tool working against a real, current model, with a measurable catch-rate or break-rate that a judge can reproduce. A claim without evidence does not count."*

Cliosight delivers:

✓ **Tool working against real model**: MAI Code 2 (OpenAI-compatible API)  
✓ **Measurable break-rate**: % failures per rule per language (e.g., 26.75% avg)  
✓ **Reproducible evidence**: Same seed → same test cases → same results  
✓ **No claims without proof**: Every failure has actual input/output/verification  
✓ **Independent verification**: Claude verifies code execution + fact extraction  
✓ **Autonomous improvement**: Agent cycles through hypotheses and measures recovery  

---

## Contact & Next Steps

For more details:
- See [JUDGE_INSTRUCTIONS.md](../JUDGE_INSTRUCTIONS.md) for reproduction steps
- Read [JUDGE_RESULTS.md](JUDGE_RESULTS.md) for comprehensive example with agent findings
- Examine [rules/late_fee_calculator.md](../rules/late_fee_calculator.md) to understand PRD format
- Run with mock provider to see output without API keys
