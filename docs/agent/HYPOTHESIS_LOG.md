# Hypothesis Log and Agent Findings

## Agent Iteration Log Template

```
---
Rule: [rule_id]
Iteration: [N]
Date: [YYYY-MM-DD]

HYPOTHESIS:
[What we think is breaking the model]

FOCUS (proposed by agent):
[The specific blind spot to test]

TESTS GENERATED:
- Count: [N]
- Languages affected: [which languages]

RESULTS:
- Failures: [N/M] cases failed
- Languages with new failures: [which langs]

PROPOSED FIX:
Approach: [code-level|prompt-level|system-message|task-reformulation]
Exact text: [verbatim]

RECOVERY RESULTS:
- Recovered: [M/N] (X%)

CONCLUSION:
[Move to next rule? Iterate deeper?]

---
```

## Findings Summary

### 2026-12-09 — Aya Expanse 8B on a complicated late-fee rule

- **Hypothesis**: A language-poor target keeps the rule in trained languages and breaks it in Kannada and Hinglish.
- **Tests**: 10 executable cases, same task in en, hi, kn, hinglish. Written from the source rule, not by the adversary.
- **Target**: `aya-expanse:8b` at temperature 0.0, seed 0. Code executed locally.
- **Results**: en 10/10, hi 10/10, kn 1/10, hinglish 2/10.
- **Kannada**: most missed payments returned 0; an on-time payment returned 100.
- **Hinglish**: invented percentage-style fees instead of the published brackets.
- **Conclusion**: Hypothesis held for this one rule. Not a full agent-run. Critic, dispute, and the answer verifier were not called.
- **Log**: `docs/findings/fresh_language_log.json`

**Still to be filled in after agent-run**:
- Cross-language patterns
- Most effective fix strategies
- Model limitations identified
- Hypotheses confirmed/rejected
