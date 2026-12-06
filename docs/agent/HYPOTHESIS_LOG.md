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

**To be filled in after agent-run**:
- Cross-language patterns
- Most effective fix strategies
- Model limitations identified
- Hypotheses confirmed/rejected
