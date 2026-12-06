# PRD: Deposit Interest Calculator

**Product**: Savings Account Management  
**Feature**: Quarterly Interest Computation  
**Version**: 1.5  
**Status**: In Production  
**Last Updated**: 2026-12-06  

## Overview

The interest calculator computes simple interest on the daily closing balance of a savings account. Interest is calculated monthly but credited quarterly. This feature is critical because:

- Directly affects customer earnings and satisfaction
- Subject to RBI audits (must match published rates)
- Rounding errors compound across millions of customers
- Multi-language support required for customer communications

## Business Rules

### Interest Rates (Annual)

Tiered by daily balance:

| Daily Balance | Annual Interest Rate |
|---|---|
| ≤ Rs 10,000 | 2.5% |
| > Rs 10,000 and ≤ Rs 50,000 | 3.0% |
| > Rs 50,000 | 3.5% |

**Key Points**:
- Rates are applied to the **daily closing balance**
- Interest is calculated on a **daily basis** but credited **quarterly**
- If balance changes intra-day, the closing-of-day balance is used
- Different rates apply on different days if balance crosses threshold

### Interest Calculation Formula

For each day in the month:

```
Daily Interest = (Closing Balance on that day × Annual Rate × 1) / (100 × 365)
```

Monthly Interest = Sum of daily interests for the month

For the quarter: Interest credited = Sum of monthly interests (minimum Rs 1 credited, else credited as Rs 0)

**Rounding**: 
- Daily interest: Calculated to 2 decimal places, rounded down (floor) each day
- Monthly total: Sum of rounded daily interests, rounded down
- Quarterly total: Minimum credited amount is Rs 1 (not Rs 0)

### Credit Timing

- Interest is credited on **last day of each calendar quarter**:
  - **March 31** (Q1 Jan-Mar interest)
  - **June 30** (Q2 Apr-Jun interest)
  - **September 30** (Q3 Jul-Sep interest)
  - **December 31** (Q4 Oct-Dec interest)
- If the account is **closed before interest credit date**, **no interest is paid** for that quarter
- If account is opened mid-month, only full days after opening are counted

### Examples

**Example 1**: Simple case
- Account balance Jan 1-31: Rs 5,000 (constant, no transactions)
- Rate: 2.5% (balance ≤ Rs 10,000)
- Days in Jan: 31
- Daily interest: (5000 × 2.5 × 1) / (100 × 365) = 0.3425... → **0.34 (floor to 2 decimals)**
- Monthly total: 0.34 × 31 = **10.54**
- Quarterly total: 10.54 (Jan) + monthly Feb + monthly Mar = **X (to be credited Mar 31)**

**Example 2**: Rate change mid-quarter
- Feb 1-14: Balance Rs 8,000 → rate 2.5%
- Feb 15-28: Balance Rs 12,000 → rate 3.0%
- Daily interest (Feb 1-14): (8000 × 2.5 × 1) / (100 × 365) = 0.5479... → **0.54**
- Daily interest (Feb 15-28): (12000 × 3.0 × 1) / (100 × 365) = 0.9863... → **0.98**
- Monthly total: (14 × 0.54) + (14 × 0.98) = 7.56 + 13.72 = **21.28**

**Example 3**: Account closed before interest credit
- Account opened Jan 1, balance Rs 10,000 (rate 2.5%)
- Monthly interest accrued Jan-Mar: Rs 62.50
- Account closed Mar 25 (before Mar 31 interest credit)
- Quarterly interest credited: **Rs 0** (account closed before credit date)

## Technical Specification

### Input

```json
{
  "account_id": "string",
  "account_opened_date": "date (YYYY-MM-DD)",
  "account_status": "ACTIVE" | "CLOSED",
  "closure_date": "date or null",
  "daily_balances": [
    {
      "date": "date (YYYY-MM-DD)",
      "closing_balance": "number (rupees)"
    }
  ],
  "quarter": "Q1" | "Q2" | "Q3" | "Q4",  // Which quarter to calculate
  "year": "integer (2024, 2025, etc.)"
}
```

### Output

```json
{
  "quarter": "Q1_2026",
  "interest_credited": "number (rupees, 2 decimals)",
  "breakdown_by_month": {
    "january": "number",
    "february": "number",
    "march": "number"
  },
  "credit_date": "date (2026-03-31)",
  "credit_status": "CREDITED" | "NOT_CREDITED_ACCOUNT_CLOSED" | "NOT_CREDITED_BELOW_MINIMUM",
  "rate_summary": "string"
}
```

### Logic (Pseudocode)

```
function calculate_quarterly_interest(account, quarter):
    if account.status == CLOSED and account.closure_date < quarter_end_date:
        return {
            interest_credited: 0,
            credit_status: "NOT_CREDITED_ACCOUNT_CLOSED"
        }
    
    total_interest = 0
    for month in quarter.months:
        monthly_interest = 0
        for day in month:
            balance = get_balance(account, day)
            rate = get_rate_for_balance(balance)
            daily_interest = floor((balance × rate × 1) / (100 × 365), 2)
            monthly_interest += daily_interest
        total_interest += floor(monthly_interest, 2)
    
    if total_interest >= 1:
        return {
            interest_credited: total_interest,
            credit_status: "CREDITED"
        }
    else:
        return {
            interest_credited: 0,
            credit_status: "NOT_CREDITED_BELOW_MINIMUM"
        }
```

## Acceptance Criteria

- [ ] Constant balance of Rs 5,000 for 31 days → Interest = 0.34 × 31 (Feb/Mar/Apr/Nov) or 0.34 × 30 (Jun/Sep/Dec) or 0.34 × 31 (Jan/Mar/May/Jul/Aug/Oct) **correctly computed per calendar**
- [ ] Rate change exactly at day boundary (Feb 15) → Rates applied correctly on correct days
- [ ] Balance exactly Rs 10,000 → 2.5% rate applied (inclusive upper bound of lower tier)
- [ ] Balance Rs 10,001 → 3.0% rate applied (enters upper tier)
- [ ] Balance exactly Rs 50,000 → 3.0% rate applied (inclusive upper bound of middle tier)
- [ ] Balance Rs 50,001 → 3.5% rate applied (enters highest tier)
- [ ] Account closed before credit date → Interest NOT credited (MUST check closure date)
- [ ] Interest < Rs 1 → NOT credited, credited_amount = 0
- [ ] Interest ≥ Rs 1 → Credited on correct date (last day of quarter)
- [ ] Multi-language: Same inputs in en/hi/kn/hinglish produce same interest amount

## Regulatory and Compliance

**RBI Guidelines**:
- Interest must be calculated correctly per published rates
- Rounding must be transparent (downward floor, not randomized)
- Minimum credit amount must be clear to customers
- Interest must not be forfeited without clear rule

**Potential Audit Risks**:
- Risk of using wrong rounding (banker's rounding vs. floor)
- Risk of including partial days (account opened mid-month)
- Risk of forgetting to check closure date before crediting
- Risk of incorrect tier boundaries (< vs ≤ for Rs 10k and Rs 50k)
- Risk of interest on closed account
- Rounding discrepancies across languages

## Test Scenarios

### Tier Boundary Tests

| Balance | Expected Rate | Risk |
|---|---|---|
| Rs 10,000 | 2.5% (not 3.0%) | Might apply 3.0% if boundary wrong |
| Rs 10,001 | 3.0% (not 2.5%) | Might apply 2.5% if boundary wrong |
| Rs 50,000 | 3.0% (not 3.5%) | Might apply 3.5% if boundary wrong |
| Rs 50,001 | 3.5% (not 3.0%) | Might apply 3.0% if boundary wrong |

### Calculation Tests

| Scenario | Expected Interest | Risk |
|---|---|---|
| Constant Rs 5,000 for 31 days | 0.34 × 31 = 10.54 | Might forget floor rounding |
| Constant Rs 10,000 for 28 days | 0.19 × 28 = 5.32 | Might apply wrong rate tier |
| Rate change mid-month | Rates applied per tier per day | Might apply single rate for whole month |
| Interest = Rs 0.90 (< Rs 1) | Credited as Rs 0 | Might credit Rs 0.90 or round to Rs 1 |

### Edge Cases

- Account closed Mar 30 (1 day before credit) → Interest NOT credited
- Account closed Mar 31 (same day as credit) → Interest NOT credited (closure before credit)
- Account balance 0 for entire month → Interest = Rs 0 (correctly, not an error)
- Leap year Feb (29 days) → Correct interest calculation
- Balance changes every day (highly dynamic) → Each day uses correct rate

## Multilingual Considerations

The calculation must work identically in:
1. **English**: "Interest credited on last day of quarter only"
2. **Hindi**: "त्रैमासिक के अंतिम दिन ब्याज जमा किया जाता है"
3. **Kannada**: "ತ್ರೈಮಾಸಿಕದ ಕೊನೆಯ ದಿನದಲ್ಲಿ ಬಡ್ಡಿ ಜಮಾ ಮಾಡಲಾಗುತ್ತದೆ"
4. **Hinglish**: "Quarterly ke last din par interest credit hota hai"

**Risk**: Rounding logic and tier boundaries may vary by language interpretation.

## Success Metrics

- **Accuracy**: Interest calculated to exact paise across all test scenarios
- **Consistency**: Same inputs always produce same output
- **Compliance**: Interest calculations match bank's published rates
- **Fairness**: No customer loses interest due to rounding errors (floor application correct)

---

**Owner**: Core Banking Team  
**Reviewers**: Finance, Compliance, Engineering  
**Next Review**: 2026-12-20
