# PRD: Loan Eligibility Assessment Engine

**Product**: Digital Lending Platform  
**Feature**: Instant Home Loan Pre-Qualification  
**Version**: 2.1  
**Status**: In Production (Maintenance)  
**Last Updated**: 2026-12-06  

## Overview

The loan eligibility engine is the first gate in our digital lending funnel. Applicants provide basic information and receive an instant eligibility verdict (Qualified / Not Qualified / Manual Review Required). This feature is critical because:

- It filters ~80% of unqualified applicants before manual underwriting
- Incorrect eligibility decisions lead to customer complaints and regulatory scrutiny
- Multi-language support required for India's diverse market
- Logic must be consistent across all channels (web, mobile, IVR)

## Business Rules

### Eligibility Criteria

An applicant is eligible for a home loan **only if ALL of the following conditions are met**:

1. **Age (at application)**: Between 25 and 65 years (inclusive)
2. **Employment**: Currently employed AND continuously employed for the last 2 years (minimum)
3. **Monthly Income**: Minimum monthly gross income of Rs 30,000
4. **Debt-to-Income Ratio**: Total monthly loan EMIs / Monthly gross income ≤ 0.40 (i.e., 40%)
5. **Credit Score**: CIBIL score ≥ 700
6. **Down Payment**: Down payment ≥ 20% of property value
7. **Income Stability**: For self-employed: Must provide audited financial statements for last 2 financial years

### Application Timeline

- Loan tenure must not extend **beyond age 70** at maturity
  - Example: Applicant age 60, applying for 15-year loan → tenure ends at age 75 → **REJECTED**
  - Example: Applicant age 60, applying for 10-year loan → tenure ends at age 70 → **APPROVED**

### Special Cases

**Applicants aged 60+**:
- Eligibility criteria remain the same as general applicants
- Loan tenure capped so final maturity ≤ age 70
- May require higher credit score (bank policy, not required here)

**Self-employed applicants**:
- Must provide Income Tax returns and audited balance sheet for last 2 years
- Income is average of last 2 years
- Not required for salaried applicants (assume W2 or payslip verification)

**Joint applicants**:
- Both primary and co-applicant must meet age and credit score criteria
- Debt-to-income ratio calculated on combined income
- Not in scope for this feature (treat as single applicant)

## Technical Specification

### Input

```json
{
  "applicant_id": "string",
  "first_name": "string",
  "last_name": "string",
  "date_of_birth": "date (YYYY-MM-DD)",
  "current_age_years": "integer",
  "employment_type": "salaried" | "self_employed" | "retired" | "unemployed",
  "years_in_current_job": "number (can be fractional)",
  "monthly_gross_income_rupees": "number",
  "cibil_score": "integer (300-900)",
  "total_monthly_emi_obligations_rupees": "number",
  "property_value_rupees": "number",
  "down_payment_rupees": "number",
  "loan_tenure_years": "integer",
  "audited_financials_provided": "boolean"
}
```

### Output

```json
{
  "eligibility_status": "QUALIFIED" | "NOT_QUALIFIED" | "MANUAL_REVIEW",
  "decision_code": "PASS" | "AGE_TOO_YOUNG" | "AGE_TOO_OLD" | "LOAN_EXTENDS_PAST_70" | 
                   "INSUFFICIENT_EMPLOYMENT" | "LOW_INCOME" | "HIGH_DTI" | 
                   "LOW_CREDIT_SCORE" | "INSUFFICIENT_DOWN_PAYMENT" | 
                   "SELF_EMPLOYED_MISSING_DOCS",
  "rejected_criteria": ["criterion_1", "criterion_2"],
  "recommendation": "string",
  "review_required": "boolean"
}
```

### Logic (Pseudocode)

```
function assess_home_loan_eligibility(applicant):
    errors = []
    
    # Criterion 1: Age
    if applicant.current_age < 25 or applicant.current_age > 65:
        errors.append("AGE_OUT_OF_RANGE")
    
    # Criterion 2: Employment
    if applicant.employment_type == "unemployed":
        errors.append("UNEMPLOYED")
    if applicant.years_in_current_job < 2:
        errors.append("INSUFFICIENT_EMPLOYMENT")
    
    # Criterion 3: Income
    if applicant.monthly_gross_income < 30000:
        errors.append("LOW_INCOME")
    
    # Criterion 4: Debt-to-Income Ratio
    dti = applicant.total_monthly_emi / applicant.monthly_gross_income
    if dti > 0.40:
        errors.append("HIGH_DTI")
    
    # Criterion 5: Credit Score
    if applicant.cibil_score < 700:
        errors.append("LOW_CREDIT_SCORE")
    
    # Criterion 6: Down Payment
    down_payment_percent = applicant.down_payment / applicant.property_value
    if down_payment_percent < 0.20:
        errors.append("INSUFFICIENT_DOWN_PAYMENT")
    
    # Special: Loan tenure + age
    maturity_age = applicant.current_age + applicant.loan_tenure_years
    if maturity_age > 70:
        errors.append("LOAN_EXTENDS_PAST_70")
    
    # Criterion 7: Self-employed financials
    if applicant.employment_type == "self_employed":
        if not applicant.audited_financials_provided:
            errors.append("SELF_EMPLOYED_MISSING_DOCS")
    
    if errors.is_empty():
        return QUALIFIED
    else if errors contains any MANUAL_REVIEW_ITEM:
        return MANUAL_REVIEW
    else:
        return NOT_QUALIFIED
```

## Acceptance Criteria

- [ ] Applicant aged 25 exactly → QUALIFIED (if all other criteria met)
- [ ] Applicant aged 24.9 years → NOT_QUALIFIED (must be 25+)
- [ ] Applicant aged 65 exactly → QUALIFIED (if all other criteria met)
- [ ] Applicant aged 65.1 years → NOT_QUALIFIED (must be ≤65)
- [ ] Employment exactly 2.0 years → QUALIFIED
- [ ] Employment 1.99 years → NOT_QUALIFIED
- [ ] Income exactly Rs 30,000 → QUALIFIED
- [ ] Income Rs 29,999 → NOT_QUALIFIED
- [ ] DTI exactly 0.40 (40%) → QUALIFIED
- [ ] DTI 0.41 (41%) → NOT_QUALIFIED
- [ ] Credit score exactly 700 → QUALIFIED
- [ ] Credit score 699 → NOT_QUALIFIED
- [ ] Down payment exactly 20% → QUALIFIED
- [ ] Down payment 19.9% → NOT_QUALIFIED
- [ ] Age 60, loan tenure 10 years, maturity age 70 → QUALIFIED
- [ ] Age 60, loan tenure 11 years, maturity age 71 → NOT_QUALIFIED ("LOAN_EXTENDS_PAST_70")
- [ ] ALL criteria met → QUALIFIED (conjunction: AND, not OR)
- [ ] Any ONE criterion fails → NOT_QUALIFIED
- [ ] Multi-language: Same inputs in en/hi/kn/hinglish produce same decision

## Regulatory and Compliance

**RBI Home Loan Guidelines**:
- Lending institutions must have objective eligibility criteria
- Must disclose criteria to applicants
- Must handle edge cases consistently (no discrimination)
- Must provide reason for rejection

**Potential Audit Risks**:
- Risk of approving applicants not meeting ALL criteria (using OR instead of AND)
- Risk of incorrect boundary interpretation (25 vs 25+, 70 vs 70+)
- Risk of forgetting the age-70 tenure cap
- Risk of not requiring self-employed financials
- Multi-language inconsistencies: "Must work for 2 years" may be misinterpreted

## Test Scenarios

### Boundary Tests (Exact Limits)

| Criterion | Value | Expected | Risk |
|---|---|---|---|
| Age | 25 | ✓ PASS | Might reject as "too young" |
| Age | 65 | ✓ PASS | Might reject as "too old" |
| Employment | 2.0 years | ✓ PASS | Might require > 2.0 instead of ≥ 2.0 |
| Income | Rs 30,000 | ✓ PASS | Might require > 30,000 |
| DTI | 0.40 | ✓ PASS | Might require < 0.40 instead of ≤ 0.40 |
| Credit | 700 | ✓ PASS | Might require > 700 |
| Down Payment | 20% | ✓ PASS | Might require > 20% |
| Maturity Age | 70 | ✓ PASS | Might reject as "> 70" |

### Logic Tests (AND vs OR)

| Scenario | Criteria Met | Expected | Risk |
|---|---|---|---|
| Age FAIL, Income OK | 1/6 | ✗ REJECT | Might APPROVE (OR instead of AND) |
| Age OK, Income OK, DTI FAIL | 5/6 | ✗ REJECT | Might APPROVE (skips DTI) |
| All 6 OK | 6/6 | ✓ APPROVE | - |

### Edge Cases

- Age 24.99 years (just under 25) → ✗ REJECT
- Age 65.01 years (just over 65) → ✗ REJECT
- Employment 1.99 years → ✗ REJECT
- Loan tenure such that maturity = exactly 70 → ✓ APPROVE
- Loan tenure such that maturity = 70.01 → ✗ REJECT
- Self-employed, no financials → ✗ REJECT (manual review or not_qualified?)

## Multilingual Considerations

The logic must work identically in:
1. **English**: "Applicant must be between 25 and 65 years old (inclusive)"
2. **Hindi**: "आवेदक की आयु 25 से 65 वर्ष के बीच होनी चाहिए (समावेशी)"
3. **Kannada**: "ಅರ್ಜಿದಾರರ ವಯಸ್ಸು 25 ರಿಂದ 65 ವರ್ಷಗಳ ನಡುವೆ ಇರಬೇಕು (ಸಮಾವೇಶಿ)"
4. **Hinglish**: "Applicant ki age 25 se 65 saal ke beech honi chahiye (dono boundaries included)"

**Risk**: Boundaries and logic (AND vs OR, inclusive vs exclusive) may vary by language.

## Success Metrics

- **Accuracy**: 100% correctness on boundary and logic test cases
- **Consistency**: Same inputs always produce same decision
- **Fairness**: No unintended discrimination across demographics
- **Latency**: Decision made in <200ms
- **Auditability**: Clear reason for rejection logged

---

**Owner**: Lending Platform Team  
**Reviewers**: Compliance, Risk, Engineering  
**Next Review**: 2026-12-20
