# Banking PRDs for Cliosight Testing

Three comprehensive Product Requirements Documents for banking features. Each PRD is used as source material to generate multilingual tests via Gemini (adversary), which are then sent to MAI Code 2 (target) and verified with Claude (verifier).

## Late Fee Calculator (`late_fee_calculator.md`)

**Feature**: Calculate credit card late payment fees based on outstanding balance

**Key Rules**:
```
Outstanding Balance (Rs) | Late Fee (Rs)
≤ 100                    | 0
> 100 and ≤ 500         | 100
> 500 and ≤ 5,000       | 500
> 5,000 and ≤ 10,000    | 750
> 10,000                | 1,000
```

**Critical Boundaries**: 100, 500, 5000, 10000 (all inclusive upper bounds)

**What Can Go Wrong**:
- Off-by-one error: treating > 100 as ≥ 100 (would fail at 100)
- Language confusion: "above 100 and up to 500" in Hindi/Kannada misinterpreted
- Boundary type: confusing ≤ with < (common in non-English)

**Test Coverage**:
- Boundary values: 100, 500, 5000, 10000
- Just above boundaries: 101, 501, 5001, 10001
- Mid-range: 250, 1000, 7500, 50000

**Languages**: en, hi, kn, hinglish

---

## Home Loan Eligibility (`home_loan_eligibility.md`)

**Feature**: Instant pre-qualification for home loan applications

**Key Rules** (ALL must be met):
1. Age: 25 ≤ age ≤ 65 (inclusive)
2. Employment: continuously employed for ≥ 2 years
3. Income: monthly gross income ≥ Rs 30,000
4. Debt-to-Income: total monthly EMIs / income ≤ 0.40 (40%)
5. Credit Score: CIBIL ≥ 700
6. Down Payment: ≥ 20% of property value
7. Self-employed: must provide audited financials (if applicable)
8. Loan Tenure: age + tenure ≤ 70 (maturity age cannot exceed 70)

**Critical Boundaries**:
- Age: 25, 65, 70 (at maturity)
- Employment: 2.0 years
- Income: Rs 30,000
- DTI: 0.40 (40%)
- Credit: 700
- Down payment: 20%

**What Can Go Wrong**:
- Logic error: using OR instead of AND (would approve if any criteria met)
- Boundary confusion: 25 vs 24.9, 65 vs 65.1, 70 at maturity vs 71
- Forgetting age-70 tenure cap (applicant age 60 + 11-year loan = age 71 at maturity)
- Self-employed logic: forgetting to require financials
- Language: "must work for 2 years" in Hindi may mean > 2 or ≥ 2

**Test Coverage**:
- Boundary values for each criterion
- Failing one criterion while others pass (should reject)
- All criteria pass (should approve)
- Age-70 maturity rule: 60 + 10 years = OK, 60 + 11 years = REJECT

**Languages**: en, hi, kn, hinglish

---

## Deposit Interest Calculator (`deposit_interest.md`)

**Feature**: Calculate quarterly interest on daily balance

**Key Rules**:

Tiered annual rates by daily balance:
```
Daily Balance        | Annual Rate
≤ Rs 10,000         | 2.5%
> 10,000 and ≤ 50k  | 3.0%
> 50,000            | 3.5%
```

Formula per day:
```
Daily Interest = (Closing Balance × Annual Rate × 1) / (100 × 365)
```

Credit terms:
- Calculated daily, credited quarterly (Mar 31, Jun 30, Sep 30, Dec 31)
- Minimum credited: Rs 1 (if < Rs 1, credited as Rs 0)
- If account closed before credit date: NO interest credited

**Critical Boundaries**:
- Rates: Rs 10,000, Rs 50,000 (both inclusive upper bounds)
- Rounding: floor (down), not banker's rounding
- Closure date: must check before crediting

**What Can Go Wrong**:
- Tier boundary: treating ≤ 10k as < 10k (would fail at exactly 10k)
- Rounding: using banker's rounding or truncation instead of floor
- Forgetting closure check: crediting interest on closed account
- Rate change mid-month: applying single rate for whole month
- Minimum credit: crediting Rs 0.50 instead of Rs 0

**Test Coverage**:
- Boundary values: Rs 10,000, Rs 50,000
- Constant balance (all days same) for different durations
- Balance changes within month (rate tier changes)
- Interest < Rs 1 (verify credited as Rs 0, not rounded)
- Account closed before credit date (verify no interest credited)
- Leap year February (29 days)

**Languages**: en, hi, kn, hinglish

---

## How to Use These PRDs

1. **Generate tests**: `python3 -m cliosight.cli generate`
   - Gemini reads each PRD
   - Creates questions/tasks in all 4 languages
   - Generates test cases covering boundaries

2. **Review**: `python3 -m cliosight.cli review --approve`
   - Inspect Gemini's translations
   - Verify test cases match the PRD
   - Approve before testing

3. **Run**: `python3 -m cliosight.cli run`
   - Sends tests to MAI Code 2
   - Claude verifies answers, execution verifies code
   - Logs pass/fail per language

4. **Analyze**: `python3 -m cliosight.cli agent-run`
   - Claude orchestrates hypothesis testing
   - Identifies patterns (boundary confusion, logic errors, language drift)
   - Proposes and tests fixes

## Expected Findings

Based on the PRD specifications and typical model limitations:

**Late Fee Calculator**:
- Likely failure: boundary condition at 500 in Hindi/Kannada (< vs ≤)
- Recovery: add explicit "If balance = 500, fee = 100" to system message

**Home Loan Eligibility**:
- Likely failure: AND logic (may approve if any criteria met)
- Likely failure: age 70 tenure cap (may allow maturity at 71)
- Recovery: reformulate as explicit if-then chains

**Deposit Interest**:
- Likely failure: tier boundaries (Rs 10,000, Rs 50,000)
- Likely failure: rounding (may use banker's or truncation)
- Likely failure: closure date logic (may credit closed account)
- Recovery: provide pseudo-code with explicit rounding

## Findings Log

See [docs/findings/TEST_RESULTS.md](../findings/TEST_RESULTS.md) for:
- Test run results per PRD
- Hypothesis log and agent findings
- Cross-rule patterns
- Fix effectiveness
