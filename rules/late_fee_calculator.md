# PRD: Credit Card Late Payment Fee Calculator

**Product**: Credit Card Management System  
**Feature**: Late Payment Fee Calculation  
**Version**: 1.0  
**Status**: In Development  
**Last Updated**: 2026-12-06  

## Overview

The late payment fee system is a critical revenue component and customer communication tool. When a credit card customer misses the minimum amount due by the due date, the system must automatically calculate and apply the correct fee based on their outstanding balance at the statement date.

This feature is critical for:
- Customer billing accuracy
- Regulatory compliance (RBI guidelines)
- Fairness (fees must match published tariffs)
- Multi-language support (Indian customers)

## Business Rules

### Fee Calculation Matrix

The late payment fee is **non-linear** and bracket-based, applied once per billing cycle:

| Outstanding Balance (Rs) | Late Fee (Rs) |
|---|---|
| ≤ 100 | 0 |
| > 100 and ≤ 500 | 100 |
| > 500 and ≤ 5,000 | 500 |
| > 5,000 and ≤ 10,000 | 750 |
| > 10,000 | 1,000 |

**Key Points**:
- Balance of exactly Rs 100 → no fee (inclusive upper bound on 0-fee tier)
- Balance of Rs 101 → Rs 100 fee (enters next bracket)
- Balance of Rs 500 → Rs 100 fee (inclusive upper bound on 100-fee tier)
- Balance of Rs 501 → Rs 500 fee (enters next bracket)
- **Fee is charged once per billing cycle**, even if payment remains missed for multiple cycles
- Fee is charged in **addition to** interest on the outstanding amount

### Application Timing

- Fees are calculated on the **last day of the billing cycle**
- Based on the **statement date balance**, not the current balance
- If the customer pays the full amount before the fee posting date, the fee may still be applied (depends on payment timing)
- Fees are **non-waivable** except for specific exemptions (see below)

### Exemptions

The late payment fee is **waived** in the following cases:

1. **System error or bank error**: Explicitly confirmed by the bank
2. **Customer dispute resolution**: If the charge is found to be incorrect after audit
3. **Temporary financial hardship**: Subject to bank discretion and customer request (not automatic)
4. **First-time minor default**: Bank policy may waive fee for first missed payment <30 days past due (not guaranteed)

## Technical Specification

### Input

```
{
  "customer_id": string,
  "statement_date": date (YYYY-MM-DD),
  "outstanding_balance_at_statement_date": number (in rupees),
  "payment_status": "on_time" | "missed",
  "days_overdue": integer,
  "exemption_code": string | null
}
```

### Output

```
{
  "late_fee": number (in rupees, 0 if no fee),
  "fee_applied_date": date,
  "fee_reason": string,
  "exemption_applied": boolean,
  "regulatory_reference": string
}
```

### Logic (Pseudocode)

```
function calculate_late_fee(outstanding_balance, payment_missed):
    if not payment_missed:
        return 0
    
    if outstanding_balance <= 100:
        return 0
    elif outstanding_balance <= 500:
        return 100
    elif outstanding_balance <= 5000:
        return 500
    elif outstanding_balance <= 10000:
        return 750
    else:
        return 1000
```

## Acceptance Criteria

- [ ] Fees are calculated correctly for all bracket boundaries
- [ ] Edge case: Balance of exactly 100, 500, 5000, 10000 returns fee from LOWER bracket (inclusive upper bound)
- [ ] Edge case: Balance of 101, 501, 5001, 10001 returns fee from UPPER bracket
- [ ] Fee is applied only once per billing cycle (not compounded daily)
- [ ] Fees are applied even if balance is paid down (based on statement date, not current date)
- [ ] System correctly handles multiple payment instructions in a cycle
- [ ] API returns clear reason for fee applied or not applied
- [ ] Multi-language support: Calculations identical in English, Hindi, Kannada, Hinglish prompts

## Regulatory and Compliance

**RBI Guidelines**: As per RBI Master Circular on Customer Service in Banks, penalty charges must be:
- Reasonable and not excessive
- Clearly disclosed in tariff
- Consistent with published rates
- Not charged in certain circumstances (e.g., customer hardship)

**Potential Audit Risks**:
- Risk of overcharging due to boundary confusion (< vs ≤)
- Risk of waiving fees incorrectly (must track exemptions)
- Risk of applying fees to customer hardship cases
- Multi-language inconsistencies: Same rule in Hindi/Kannada may be misinterpreted

## Test Scenarios

### Happy Path
- Balance 50 → fee 0 ✓
- Balance 250 → fee 100 ✓
- Balance 1000 → fee 500 ✓
- Balance 7500 → fee 750 ✓
- Balance 50000 → fee 1000 ✓

### Critical Boundaries
- Balance 100 → fee 0 (NOT 100) ⚠️ Common error: treating as < instead of ≤
- Balance 500 → fee 100 (NOT 500) ⚠️ Common error: treating as < instead of ≤
- Balance 5000 → fee 500 (NOT 750) ⚠️ Common error: treating as < instead of ≤
- Balance 10000 → fee 750 (NOT 1000) ⚠️ Common error: treating as < instead of ≤

### Edge Cases
- Balance 0 → fee 0 (no payment missed, or zero balance?)
- Balance 0.01 → fee 0 (fractional rupee)
- Negative balance (credit) → fee 0
- Balance with currency conversion (not in scope for this feature)

## Multilingual Considerations

The same calculation must work identically in:
1. **English**: "Balance above 100 and up to 500 incurs Rs 100 fee"
2. **Hindi**: "बकाया 100 से ऊपर और 500 तक Rs 100 शुल्क"
3. **Kannada**: "ಬಾಕಿ 100 ರಿಂದ ಹೆಚ್ಚು ಮತ್ತು 500 ರವರೆಗೆ Rs 100 ಶುಲ್ಕ"
4. **Hinglish**: "Agar balance 100 se zyada aur 500 tak hai, to fee Rs 100 hoga"

**Risk**: Model may interpret range boundaries differently across languages.

## Success Metrics

- **Accuracy**: 100% correctness on boundary test cases across all languages
- **Latency**: Fee calculated in <100ms
- **Consistency**: Same inputs always produce same outputs (deterministic)
- **Compliance**: Zero audit findings on fee calculation correctness

---

**Owner**: Finance Systems Team  
**Reviewers**: Compliance, Product, Engineering  
**Next Review**: 2026-12-20
