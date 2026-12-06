# Rule Verification and Banking Domain Notes

## Banking Rules Used in Cliosight

### Source Documents
Document all source materials for each rule to ensure reproducibility and compliance auditing.

| Rule ID | Source | Document Link | Verified Date | Verifier |
|---|---|---|---|---|
| late_fee | Sample banking policy | internal/banking-rules.pdf | - | - |
| min_balance_penalty | ICICI/HDFC standard | - | - | - |
| savings_interest | RBI guidelines + bank policy | - | - | - |
| fd_penalty | Fixed Deposit standard terms | - | - | - |
| home_loan_eligibility | Mortgage lending standards | - | - | - |
| claim_rejection | Motor insurance policy | - | - | - |
| overdraft_interest | Overdraft facility terms | - | - | - |
| account_closure | Account closure guidelines | - | - | - |

## Domain-Specific Correctness Notes

### Late Payment Fees
**Banking Standard**: Fees are typically non-linear and bracket-based
- **Correctness Issue**: Model may confuse "above X and up to Y" (> X, ≤ Y) with other bracket types
- **Test Priority**: HIGH - boundary at exactly 500 is critical
- **Language Risk**: Hindi/Kannada may interpret "और" (and) as logical AND instead of range connector

### Minimum Balance Penalty
**Banking Standard**: Waived for specific age groups (minors, seniors)
- **Correctness Issue**: Model may forget conditional exemptions
- **Test Priority**: HIGH - age-based logic is complex
- **Language Risk**: Age conditions may be misinterpreted in translation

### Interest Calculations
**Banking Standard**: Daily balance × rate × days / (100 × 365)
- **Correctness Issue**: Model may confuse compound vs. simple interest
- **Test Priority**: CRITICAL - financial calculations must be exact
- **Language Risk**: Mathematical notation differs by country

### Loan Eligibility
**Banking Standard**: ALL conditions must be met (AND logic, not OR)
- **Correctness Issue**: Model may implement OR logic instead
- **Test Priority**: HIGH - single wrong criterion rejects application
- **Language Risk**: Conjunctions differ in strength across languages

## Multilingual Challenges in Finance

### Devanagari Numbers (Hindi)
```
0=०  1=१  2=२  3=३  4=४  5=५  6=६  7=७  8=८  9=९
```
- Risk: Model may not normalize these correctly
- Mitigation: Include both Arabic and Devanagari in test cases

### Kannada Script
- Complex consonant clusters (ಕ್ಷ, ಞ್ಜ)
- Banking terminology often stays in English (Rs, EMI, FD)
- Hinglish often used in informal customer communication

### Hinglish Code-Switching
Example: "Agar outstanding Rs 500 se zyada hai, to fee Rs 500 hoga"
- Risk: Model may interpret code-switching as instruction error
- Mitigation: Use naturally occurring Hinglish from customer communication samples

## Correctness Validation Process

For each rule, before marking as reviewed:

1. **Source verification**: Link to official policy or regulatory document
2. **Boundary check**: Every threshold independently verified
3. **Translation review**: Native speaker review of all 4 languages
4. **Test case validation**: Each test case manually calculated
5. **Edge case coverage**: Ensure tests include:
   - Exact boundary values
   - Just below and just above boundaries
   - Minimum and maximum values
   - Invalid inputs (if applicable)

## Regulatory and Compliance Notes

- Banking rules used are **illustrative** and not from actual bank policies
- For production use, verify against official RBI guidelines and bank terms
- Cliosight is a **testing tool**, not a compliance auditor
- Results should inform, not replace, human review of AI-generated financial logic
