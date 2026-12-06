# Test Case Specifications and Correctness Verification

## Test Case Template

```
Rule ID: [rule_id]
Language: [en/hi/kn/hinglish]
Test Type: [code|answer]
Date Generated: [YYYY-MM-DD]

---

RULE EXCERPT:
[Copy the exact boundary or threshold from the rule]

TEST CASE:
Input: [specific test input]
Expected Output: [what the rule says the output should be]
Source Citation: [line or section from the rule]

CORRECTNESS VERIFICATION:
- [ ] Rule text reviewed for accuracy
- [ ] Boundary conditions checked
- [ ] Language translation verified by native speaker
- [ ] Test input is unambiguous
- [ ] Expected output follows rule exactly

NOTES:
[Any edge cases, assumptions, or clarifications]
```

## Verification Checklist per Rule

For each rule added to `rules/`, complete this before marking as reviewed:

- [ ] **Rule text**: Exact financial/legal language (not paraphrased)
- [ ] **Boundaries**: Every threshold clearly marked (≤, <, >, ≥)
- [ ] **Numbers**: All currency amounts, ages, dates verified against source
- [ ] **Thresholds**: Inclusive/exclusive boundaries confirmed
- [ ] **Translations**: Each of the four languages (en, hi, kn, hinglish) reviewed
  - [ ] English translation of Hindi/Kannada verified
  - [ ] Hinglish code-switching natural and unambiguous
- [ ] **Test cases**: At least one test for each boundary (both sides)
- [ ] **Facts**: Each required fact is atomic and verifiable from the rule

## Common Pitfalls to Avoid

1. **Off-by-one errors**: Confusing "up to" (≤) with "below" (<)
2. **Rounding ambiguity**: Interest calculations: round down, round to nearest, or banker's rounding?
3. **Date boundaries**: "Within 30 days" - is day 0 included? Start or end date?
4. **Language-specific numerals**: Mixing 100 (Arabic) with १०० (Devanagari)
5. **Pluralization**: Singular rules in English vs. varied forms in other languages
6. **Currency notation**: Rs vs. ₹ vs. rupees
