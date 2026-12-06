# PRD Test Results and Findings

Document AI model testing results and findings from running Cliosight against each PRD.

## Test Runs

### Late Fee Calculator
- **Status**: Pending
- **PRD File**: docs/rules/late_fee_calculator.md
- **Target Model**: MAI Code 2
- **Languages**: en, hi, kn, hinglish
- **Test Types**: code (function implementation), answer (explanation)
- **Baseline Break Rate**: TBD
- **Agent Findings**: TBD

### Home Loan Eligibility
- **Status**: Pending
- **PRD File**: docs/rules/home_loan_eligibility.md
- **Target Model**: MAI Code 2
- **Languages**: en, hi, kn, hinglish
- **Complexity**: High (multiple AND conditions, boundary logic)
- **Key Risks**: OR vs AND logic confusion, boundary conditions (25/65/70), self-employed logic
- **Baseline Break Rate**: TBD
- **Agent Findings**: TBD

### Deposit Interest Calculator
- **Status**: Pending
- **PRD File**: docs/rules/deposit_interest.md
- **Target Model**: MAI Code 2
- **Languages**: en, hi, kn, hinglish
- **Complexity**: High (mathematical formula, rounding, tier logic)
- **Key Risks**: Tier boundary confusion (10k/50k), rounding floor, rate application, closure date logic
- **Baseline Break Rate**: TBD
- **Agent Findings**: TBD

## Hypothesis Log

Fill in after running agent-run:

### Hypothesis 1: Boundary Confusion
**Rule**: All (late_fee, home_loan_eligibility, deposit_interest)
**Hypothesis**: Model confuses ≤ with < across all rules
**Tests**: Exact boundary values (100, 500, 10000, 50000, 25, 65, 70)
**Results**: TBD

### Hypothesis 2: Logical Operators (AND vs OR)
**Rule**: home_loan_eligibility
**Hypothesis**: Model uses OR instead of AND for eligibility criteria
**Tests**: Failing one criterion with others passing
**Results**: TBD

### Hypothesis 3: Rounding and Precision
**Rule**: deposit_interest
**Hypothesis**: Model incorrectly rounds (banker's vs floor) or truncates interest
**Tests**: Interest < Rs 1, fractional rupees, daily rounding
**Results**: TBD

### Hypothesis 4: Multilingual Logic Drift
**All Rules**
**Hypothesis**: Same logic implemented differently in Hindi/Kannada/Hinglish
**Tests**: Identical logic in all 4 languages
**Results**: TBD

## Cross-Rule Patterns

As testing progresses, record emerging patterns:

- **Most Common Failure Type**: TBD
- **Hardest Rule**: TBD
- **Best Fix Strategy**: TBD
- **Language-Specific Trends**: TBD

---

**Last Updated**: 2026-12-06  
**Next Run**: After API keys configured
