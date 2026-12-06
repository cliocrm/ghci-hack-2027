# Quick Links for Judges 🚀

## ⭐ Entry Points

| Use Case | Link | Time |
|----------|------|------|
| **Just want to see it work** | [JUDGE_INSTRUCTIONS.md](../JUDGE_INSTRUCTIONS.md#quick-start-5-minutes-with-mock-provider) | 5 min |
| **Want sample output** | [SAMPLE_RESULTS.md](SAMPLE_RESULTS.md) | 5 min |
| **Want to audit data** | [DATA_FORMAT.md](DATA_FORMAT.md) | 10 min |
| **Want full context** | [JUDGE_RESULTS.md](JUDGE_RESULTS.md) | 20 min |
| **Want evaluation criteria** | [JUDGES_CHECKLIST.md](JUDGES_CHECKLIST.md) | 15 min |
| **Lost? Read this first** | [INDEX.md](INDEX.md) | 5 min |

## 🎯 By Goal

### "Show me it works in 5 minutes"
```bash
export TARGET_PROVIDER=mock VERIFIER_PROVIDER=mock
python3 -m cliosight.cli generate
python3 -m cliosight.cli review --approve
python3 -m cliosight.cli run
python3 -m cliosight.cli report
```
→ See break rates and failing tests  
→ No API keys needed  
→ Results saved to `runs/report.md`

### "Show me what failure looks like"
→ See [SAMPLE_RESULTS.md](SAMPLE_RESULTS.md)  
→ Real output from pipeline  
→ Shows cross-language inconsistencies

### "Show me you can fix it"
→ See [JUDGE_RESULTS.md](JUDGE_RESULTS.md) → "Agent Hypothesis Testing & Fix Recovery"  
→ Shows hypothesis → test → measure cycle  
→ Shows recovery rates before/after fixes

### "Show me this is reproducible"
→ Run same command twice with `--seed=0`  
→ See [JUDGE_INSTRUCTIONS.md](../JUDGE_INSTRUCTIONS.md#validating-reproducibility)  
→ Verify results are identical

### "Show me the evidence"
→ See [DATA_FORMAT.md](DATA_FORMAT.md)  
→ Learn how to audit `data/items.json`, `runs/results.json`, `runs/agent_findings.json`  
→ Cross-reference with PRDs in `rules/`

## 📄 All Documents

### Core Judge Documents
- **[JUDGE_INSTRUCTIONS.md](../JUDGE_INSTRUCTIONS.md)** — How to run & reproduce
- **[SAMPLE_RESULTS.md](SAMPLE_RESULTS.md)** — Real output (offline demo)
- **[JUDGE_RESULTS.md](JUDGE_RESULTS.md)** — Full example with agent findings

### Understanding the Tool
- **[INDEX.md](INDEX.md)** — Navigation guide
- **[README.md](README.md)** — What to read and when
- **[JUDGES_CHECKLIST.md](JUDGES_CHECKLIST.md)** — Evaluation criteria

### Technical Details
- **[DATA_FORMAT.md](DATA_FORMAT.md)** — How to audit the data
- **[../../docs/rules/README.md](../../docs/rules/README.md)** — What the PRDs are testing

## 🏃 Recommended Reading Order

1. This page (Quick Links) — 1 min
2. [JUDGE_INSTRUCTIONS.md](../JUDGE_INSTRUCTIONS.md) — 5 min
3. Run mock demo — 5 min
4. [SAMPLE_RESULTS.md](SAMPLE_RESULTS.md) — 5 min
5. [JUDGES_CHECKLIST.md](JUDGES_CHECKLIST.md) — 10 min

**Total: 26 minutes** to understand Cliosight fully and see it working.

## ❓ Common Questions

**Q: Can I run this without API keys?**  
A: Yes! Use mock provider (see JUDGE_INSTRUCTIONS.md "Quick Start")

**Q: What if I want to test with real models?**  
A: Set GEMINI_API_KEY, ANTHROPIC_API_KEY, TARGET_API_KEY and follow "Full Reproduction" in JUDGE_INSTRUCTIONS.md

**Q: How do I know results are real and not cherry-picked?**  
A: See DATA_FORMAT.md to audit the JSON files; run twice with seed=0 to verify reproducibility

**Q: What are the 3 PRDs testing?**  
A: See [docs/rules/README.md](../../docs/rules/README.md) for quick summary, or read the full PRDs in `rules/`

**Q: How does the agent propose fixes?**  
A: See JUDGE_RESULTS.md "Agent Hypothesis Testing & Fix Recovery" for full examples

**Q: Can I test a different model?**  
A: Yes, see JUDGE_INSTRUCTIONS.md "Full Reproduction" to configure TARGET_MODEL and TARGET_BASE_URL

**Q: Where are the actual failures?**  
A: See SAMPLE_RESULTS.md for real mock output, or run offline demo to see your own

## 📊 What You'll See

### Break Rate Table
```
| Language | Answer break rate | Code break rate |
|---|---|---|
| en | 3/3 (100%) | 3/3 (100%) |
| hi | 3/3 (100%) | 3/3 (100%) |
| kn | 3/3 (100%) | 3/3 (100%) |
| hinglish | 3/3 (100%) | 3/3 (100%) |
```

### Failing Test Example
```json
{
  "rule_id": "late_fee_calculator",
  "args": [500],
  "expected": 500,
  "actual": 100,
  "failure_reason": "Boundary off-by-one (model used < instead of ≤)"
}
```

### Agent Finding Example
```
Hypothesis: Boundary confusion @ 500
Tests Generated: 12 boundary cases
Baseline Failures: 7/12 (58%)
Proposed Fix: "Reframe as 'Rs 500 OR MORE'"
Recovery: 6/7 (86%) ✓
```

## ✅ Success Checklist

- [ ] I can run the mock demo (5 min)
- [ ] I can see break rates and cross-language analysis
- [ ] I can see example failing test cases
- [ ] I can see agent hypotheses and recovery metrics
- [ ] I can verify results are reproducible (seed=0)
- [ ] I can audit the JSON files to confirm evidence
- [ ] I understand what the 3 PRDs test

If all checked → Cliosight is ready for evaluation.

---

**Next Step**: Go to [JUDGE_INSTRUCTIONS.md](../JUDGE_INSTRUCTIONS.md) and run the quick start!
