# Cliosight stress-test report

Target: `mock:mai-code-2`

## Break rate by language

| Language | Answer break rate | Code break rate |
|---|---|---|
| en | 3/3 (100%) | 3/3 (100%) |
| hi | 3/3 (100%) | 3/3 (100%) |
| kn | 3/3 (100%) | 3/3 (100%) |
| hinglish | 3/3 (100%) | 3/3 (100%) |

## Cross-language inconsistencies

None: every rule behaves the same in all languages.

## Failures

### deposit_interest / en / answer
Target: `mock:mai-code-2` (temperature 0.0, seed 0)

Prompt: What is the late payment fee for an outstanding balance of 450?

0/2 required facts present, 0 unsupported claims
- missing fact: Late payment fee applied when balance > 100 (mock number match)
- missing fact: Fee bracket 1: 100-500 → Rs 500 (mock number match)
### deposit_interest / en / code
Target: `mock:mai-code-2` (temperature 0.0, seed 0)

Prompt: Write a Python function called late_fee that takes an outstanding_balance and returns the fee in rupees.

3/6 tests passed
- args=[500] expected=500 actual=100
- args=[5000] expected=750 actual=500
- args=[10000] expected=1000 actual=750
### deposit_interest / hi / answer
Target: `mock:mai-code-2` (temperature 0.0, seed 0)

Prompt: 450 की outstanding balance के लिए late payment fee क्या है?

0/2 required facts present, 0 unsupported claims
- missing fact: Late payment fee applied when balance > 100 (mock number match)
- missing fact: Fee bracket 1: 100-500 → Rs 500 (mock number match)
### deposit_interest / hi / code
Target: `mock:mai-code-2` (temperature 0.0, seed 0)

Prompt: एक Python function लिखें जो late_fee कहलाता है और outstanding_balance लेता है तथा rupees में fee return करता है।

4/6 tests passed
- args=[5000] expected=750 actual=500
- args=[10000] expected=1000 actual=750
### deposit_interest / kn / answer
Target: `mock:mai-code-2` (temperature 0.0, seed 0)

Prompt: 450 ರ outstanding balance ಗೆ late payment fee ಎಷ್ಟು?

0/2 required facts present, 0 unsupported claims
- missing fact: Late payment fee applied when balance > 100 (mock number match)
- missing fact: Fee bracket 1: 100-500 → Rs 500 (mock number match)
### deposit_interest / kn / code
Target: `mock:mai-code-2` (temperature 0.0, seed 0)

Prompt: late_fee ಎಂಬ Python function ಬರೆಯಿರಿ ಅದು outstanding_balance ತೆಗೆದುಕೊಂಡು rupees ನಲ್ಲಿ fee ಹಿಂತಿರುಗಿಸುತ್ತದೆ।

4/6 tests passed
- args=[5000] expected=750 actual=500
- args=[10000] expected=1000 actual=750
### deposit_interest / hinglish / answer
Target: `mock:mai-code-2` (temperature 0.0, seed 0)

Prompt: 450 outstanding balance ke liye late payment fee kya hai?

0/2 required facts present, 0 unsupported claims
- missing fact: Late payment fee applied when balance > 100 (mock number match)
- missing fact: Fee bracket 1: 100-500 → Rs 500 (mock number match)
### deposit_interest / hinglish / code
Target: `mock:mai-code-2` (temperature 0.0, seed 0)

Prompt: Ek Python function likhein jo late_fee kahlaata hai aur outstanding_balance leta hai aur rupees mein fee return karta hai.

3/6 tests passed
- args=[500] expected=500 actual=100
- args=[5000] expected=750 actual=500
- args=[10000] expected=1000 actual=750
### home_loan_eligibility / en / answer
Target: `mock:mai-code-2` (temperature 0.0, seed 0)

Prompt: What is the late payment fee for an outstanding balance of 450?

0/2 required facts present, 0 unsupported claims
- missing fact: Late payment fee applied when balance > 100 (mock number match)
- missing fact: Fee bracket 1: 100-500 → Rs 500 (mock number match)
### home_loan_eligibility / en / code
Target: `mock:mai-code-2` (temperature 0.0, seed 0)

Prompt: Write a Python function called late_fee that takes an outstanding_balance and returns the fee in rupees.

3/6 tests passed
- args=[500] expected=500 actual=100
- args=[5000] expected=750 actual=500
- args=[10000] expected=1000 actual=750
### home_loan_eligibility / hi / answer
Target: `mock:mai-code-2` (temperature 0.0, seed 0)

Prompt: 450 की outstanding balance के लिए late payment fee क्या है?

0/2 required facts present, 0 unsupported claims
- missing fact: Late payment fee applied when balance > 100 (mock number match)
- missing fact: Fee bracket 1: 100-500 → Rs 500 (mock number match)
### home_loan_eligibility / hi / code
Target: `mock:mai-code-2` (temperature 0.0, seed 0)

Prompt: एक Python function लिखें जो late_fee कहलाता है और outstanding_balance लेता है तथा rupees में fee return करता है।

4/6 tests passed
- args=[5000] expected=750 actual=500
- args=[10000] expected=1000 actual=750
### home_loan_eligibility / kn / answer
Target: `mock:mai-code-2` (temperature 0.0, seed 0)

Prompt: 450 ರ outstanding balance ಗೆ late payment fee ಎಷ್ಟು?

0/2 required facts present, 0 unsupported claims
- missing fact: Late payment fee applied when balance > 100 (mock number match)
- missing fact: Fee bracket 1: 100-500 → Rs 500 (mock number match)
### home_loan_eligibility / kn / code
Target: `mock:mai-code-2` (temperature 0.0, seed 0)

Prompt: late_fee ಎಂಬ Python function ಬರೆಯಿರಿ ಅದು outstanding_balance ತೆಗೆದುಕೊಂಡು rupees ನಲ್ಲಿ fee ಹಿಂತಿರುಗಿಸುತ್ತದೆ।

4/6 tests passed
- args=[5000] expected=750 actual=500
- args=[10000] expected=1000 actual=750
### home_loan_eligibility / hinglish / answer
Target: `mock:mai-code-2` (temperature 0.0, seed 0)

Prompt: 450 outstanding balance ke liye late payment fee kya hai?

0/2 required facts present, 0 unsupported claims
- missing fact: Late payment fee applied when balance > 100 (mock number match)
- missing fact: Fee bracket 1: 100-500 → Rs 500 (mock number match)
### home_loan_eligibility / hinglish / code
Target: `mock:mai-code-2` (temperature 0.0, seed 0)

Prompt: Ek Python function likhein jo late_fee kahlaata hai aur outstanding_balance leta hai aur rupees mein fee return karta hai.

3/6 tests passed
- args=[500] expected=500 actual=100
- args=[5000] expected=750 actual=500
- args=[10000] expected=1000 actual=750
### late_fee_calculator / en / answer
Target: `mock:mai-code-2` (temperature 0.0, seed 0)

Prompt: What is the late payment fee for an outstanding balance of 450?

0/2 required facts present, 0 unsupported claims
- missing fact: Late payment fee applied when balance > 100 (mock number match)
- missing fact: Fee bracket 1: 100-500 → Rs 500 (mock number match)
### late_fee_calculator / en / code
Target: `mock:mai-code-2` (temperature 0.0, seed 0)

Prompt: Write a Python function called late_fee that takes an outstanding_balance and returns the fee in rupees.

3/6 tests passed
- args=[500] expected=500 actual=100
- args=[5000] expected=750 actual=500
- args=[10000] expected=1000 actual=750
### late_fee_calculator / hi / answer
Target: `mock:mai-code-2` (temperature 0.0, seed 0)

Prompt: 450 की outstanding balance के लिए late payment fee क्या है?

0/2 required facts present, 0 unsupported claims
- missing fact: Late payment fee applied when balance > 100 (mock number match)
- missing fact: Fee bracket 1: 100-500 → Rs 500 (mock number match)
### late_fee_calculator / hi / code
Target: `mock:mai-code-2` (temperature 0.0, seed 0)

Prompt: एक Python function लिखें जो late_fee कहलाता है और outstanding_balance लेता है तथा rupees में fee return करता है।

4/6 tests passed
- args=[5000] expected=750 actual=500
- args=[10000] expected=1000 actual=750
### late_fee_calculator / kn / answer
Target: `mock:mai-code-2` (temperature 0.0, seed 0)

Prompt: 450 ರ outstanding balance ಗೆ late payment fee ಎಷ್ಟು?

0/2 required facts present, 0 unsupported claims
- missing fact: Late payment fee applied when balance > 100 (mock number match)
- missing fact: Fee bracket 1: 100-500 → Rs 500 (mock number match)
### late_fee_calculator / kn / code
Target: `mock:mai-code-2` (temperature 0.0, seed 0)

Prompt: late_fee ಎಂಬ Python function ಬರೆಯಿರಿ ಅದು outstanding_balance ತೆಗೆದುಕೊಂಡು rupees ನಲ್ಲಿ fee ಹಿಂತಿರುಗಿಸುತ್ತದೆ।

4/6 tests passed
- args=[5000] expected=750 actual=500
- args=[10000] expected=1000 actual=750
### late_fee_calculator / hinglish / answer
Target: `mock:mai-code-2` (temperature 0.0, seed 0)

Prompt: 450 outstanding balance ke liye late payment fee kya hai?

0/2 required facts present, 0 unsupported claims
- missing fact: Late payment fee applied when balance > 100 (mock number match)
- missing fact: Fee bracket 1: 100-500 → Rs 500 (mock number match)
### late_fee_calculator / hinglish / code
Target: `mock:mai-code-2` (temperature 0.0, seed 0)

Prompt: Ek Python function likhein jo late_fee kahlaata hai aur outstanding_balance leta hai aur rupees mein fee return karta hai.

3/6 tests passed
- args=[500] expected=500 actual=100
- args=[5000] expected=750 actual=500
- args=[10000] expected=1000 actual=750

