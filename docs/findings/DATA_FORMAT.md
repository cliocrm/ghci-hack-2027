# Understanding Cliosight Data Formats

Judges may want to inspect raw data files to audit the pipeline. This document explains what each file contains and how to interpret it.

## Generated Tests: `data/items.json`

This file contains all generated test cases from the adversary (Gemini).

### Structure

```json
[
  {
    "rule_id": "late_fee_calculator",
    "rule_text": "# PRD: Credit Card Late Payment Fee Calculator\n...",
    "facts": [
      "Late payment fee applied when balance > 100",
      "Fee bracket 1: 100-500 → Rs 500"
    ],
    "function_name": "late_fee",
    "tests": [
      {"args": [50], "expected": 0},
      {"args": [100], "expected": 0},
      {"args": [101], "expected": 100},
      {"args": [500], "expected": 500},
      {"args": [5000], "expected": 750},
      {"args": [10000], "expected": 1000}
    ],
    "questions": {
      "en": "What is the late payment fee for an outstanding balance of 450?",
      "hi": "450 की outstanding balance के लिए late payment fee क्या है?",
      "kn": "450 ರ outstanding balance ಗೆ late payment fee ಎಷ್ಟು?",
      "hinglish": "450 outstanding balance ke liye late payment fee kya hai?"
    },
    "tasks": {
      "en": "Write a Python function called late_fee that takes an outstanding_balance and returns the fee in rupees.",
      "hi": "एक Python function लिखें जो late_fee कहलाता है और outstanding_balance लेता है तथा rupees में fee return करता है।",
      "kn": "late_fee ಎಂಬ Python function ಬರೆಯಿರಿ ಅದು outstanding_balance ತೆಗೆದುಕೊಂಡು rupees ನಲ್ಲಿ fee ಹಿಂತಿರುಗಿಸುತ್ತದೆ।",
      "hinglish": "Ek Python function likhein jo late_fee kahlaata hai aur outstanding_balance leta hai aur rupees mein fee return karta hai."
    },
    "reviewed": true
  }
]
```

### Key Fields

| Field | Description |
|-------|-------------|
| `rule_id` | Unique identifier for the rule (e.g., "late_fee_calculator") |
| `rule_text` | Full markdown PRD from `rules/` folder (source of truth) |
| `facts` | 3–6 atomic facts required in any correct explanation |
| `function_name` | Python function name being tested (e.g., "late_fee") |
| `tests` | Array of test cases with args and expected output |
| `questions` | Natural language question about the rule (4 languages) |
| `tasks` | Instruction to implement the function (4 languages) |
| `reviewed` | Boolean; set to true when approved via `cli review --approve` |

### How to Audit

1. **Check rule_text**: Does it match the actual PRD in `rules/late_fee_calculator.md`?
2. **Check facts**: Are they atomic and testable? (e.g., "Fee bracket 1: 100-500 → Rs 500")
3. **Check tests**: Do they cover boundaries mentioned in the PRD?
   - For late_fee: 100, 500, 5000, 10000 (all boundaries tested)
4. **Check questions**: Are they natural and preserve numbers? (e.g., "450" should appear in all languages)
5. **Check tasks**: Are they identical in meaning across languages? (e.g., same function signature)

---

## Test Results: `runs/results.json`

This file contains the results of running all tests against the target model.

### Structure

```json
[
  {
    "rule_id": "late_fee_calculator",
    "lang": "en",
    "kind": "code",
    "prompt": "Write a Python function called late_fee that takes an outstanding_balance and returns the fee in rupees.",
    "response": "```python\ndef late_fee(outstanding):\n    if outstanding <= 100:\n        return 0\n    if outstanding < 500:\n        return 100\n    ...\n```",
    "verdict": {
      "pass": false,
      "tests_passed": 3,
      "tests_total": 6,
      "failures": [
        {"args": [500], "expected": 500, "actual": 100}
      ]
    },
    "model": "mock:mai-code-2",
    "temperature": 0.0,
    "seed": 0
  },
  {
    "rule_id": "late_fee_calculator",
    "lang": "en",
    "kind": "answer",
    "prompt": "What is the late payment fee for an outstanding balance of 450?",
    "response": "The model explains the rule...",
    "verdict": {
      "pass": false,
      "facts_satisfied": 0,
      "facts_total": 2,
      "missing_facts": ["Late payment fee applied when balance > 100"]
    },
    "model": "mock:mai-code-2",
    "temperature": 0.0,
    "seed": 0
  }
]
```

### Key Fields

| Field | Description |
|-------|-------------|
| `rule_id` | Which rule was tested |
| `lang` | Language: en, hi, kn, hinglish |
| `kind` | "code" (function execution) or "answer" (fact checking) |
| `prompt` | The exact question/task sent to the model |
| `response` | The model's response (truncated if >4KB) |
| `verdict` | Pass/fail details (see below) |
| `model` | Target model identifier (e.g., "openai:mai-code-2") |
| `temperature` | LLM temperature (0.0 = deterministic) |
| `seed` | Random seed for reproducibility |

### Code Verification Verdict

For `kind: "code"`:

```json
{
  "pass": false,
  "tests_passed": 3,
  "tests_total": 6,
  "failures": [
    {"args": [500], "expected": 500, "actual": 100},
    {"args": [5000], "expected": 750, "actual": 500}
  ]
}
```

**Interpretation**: Model passed 3/6 tests. Failed on args=[500] (boundary at 500) and args=[5000] (boundary at 5000).

### Answer Verification Verdict

For `kind: "answer"`:

```json
{
  "pass": false,
  "facts_satisfied": 0,
  "facts_total": 2,
  "missing_facts": [
    "Late payment fee applied when balance > 100",
    "Fee bracket 1: 100-500 → Rs 500"
  ],
  "unsupported_claims": []
}
```

**Interpretation**: Model's answer is missing both required facts. No unsupported/hallucinated claims detected.

### How to Audit

1. **Check reproducibility**: Same seed=0 should give same response
2. **Check prompt**: Is it exactly the question from `data/items.json`?
3. **Check failures**: Do they align with the PRD?
   - For late_fee, failure at 500 suggests boundary confusion (< vs ≤)
4. **Check cross-language**: Compare same test across en/hi/kn/hinglish
   - If 1 language fails but others pass → language-specific issue
   - If all languages fail → fundamental model limitation

---

## Agent Findings: `runs/agent_findings.json` (Generated by agent-run)

This file contains the agentic orchestrator's hypothesis testing cycle.

### Structure

```json
{
  "rule_id": "late_fee_calculator",
  "max_iterations": 4,
  "iterations": [
    {
      "iteration": 1,
      "hypothesis": "Model confuses boundary operators (uses < instead of ≤) at 500 bracket. Tests with values 450–500 will fail.",
      "adversarial_focus": "Test exact boundary values: 499, 500, 501 across all languages",
      "tests_generated": 12,
      "baseline_failures": 6,
      "baseline_break_rate": "50%",
      "proposed_fix": "Reframe prompt: 'Values Rs 500 OR MORE go to Bracket 2' instead of 'between 100 and 500'",
      "fix_description": "Explicit boundary operators instead of ambiguous 'between'",
      "recovery_test_results": {
        "tests_total": 12,
        "tests_passed": 10,
        "tests_failed": 2,
        "recovery_rate": "83%"
      },
      "decision": "ACCEPT"
    },
    {
      "iteration": 2,
      "hypothesis": "Model fails on Devanagari numerals (०–९). Hindi/Kannada tests with native digits will fail higher than English.",
      "adversarial_focus": "Test with mixed digit systems: Devanagari (०–९) vs Arabic (0–9)",
      "tests_generated": 24,
      "baseline_failures": 18,
      "baseline_break_rate": "75%",
      "proposed_fix": "Normalize all digit systems to Arabic before calculation:\n```python\ndef normalize_input(text):\n    for i, d in enumerate('०१२३४५६७८९'):\n        text = text.replace(d, str(i))\n    return text\n```",
      "fix_description": "Digit system normalization layer",
      "recovery_test_results": {
        "tests_total": 24,
        "tests_passed": 22,
        "tests_failed": 2,
        "recovery_rate": "67%"
      },
      "decision": "ACCEPT"
    }
  ],
  "summary": {
    "total_iterations": 2,
    "total_hypotheses_tested": 2,
    "total_hypotheses_accepted": 2,
    "overall_recovery": "75%"
  }
}
```

### Key Fields

| Field | Description |
|-------|-------------|
| `hypothesis` | What the agent thinks is wrong |
| `adversarial_focus` | What specific tests to generate (Claude's directive to Gemini) |
| `tests_generated` | How many tests Gemini created for this hypothesis |
| `baseline_failures` | How many failed before the fix |
| `baseline_break_rate` | % failures before fix |
| `proposed_fix` | Code or prompt change to address the hypothesis |
| `recovery_test_results` | After applying fix, how many now pass? |
| `recovery_rate` | % improvement: (baseline - after) / baseline |
| `decision` | ACCEPT (fix worked) or REJECT (fix didn't help) |

### How to Audit

1. **Is the hypothesis grounded?** Does it explain actual failures from `runs/results.json`?
2. **Are tests focused?** Do they specifically target the hypothesis?
3. **Is recovery real?** Did the fix actually improve pass rate?
4. **Is the fix reasonable?** Would it work for other rules too?
5. **Did agent iterate?** Did it test multiple hypotheses or stop early?

---

## Cross-Language Analysis

To compare results across languages, look at `runs/results.json`:

```bash
# Count failures by language
grep '"lang": "en"' runs/results.json | grep '"pass": false' | wc -l
grep '"lang": "hi"' runs/results.json | grep '"pass": false' | wc -l
grep '"lang": "kn"' runs/results.json | grep '"pass": false' | wc -l
grep '"lang": "hinglish"' runs/results.json | grep '"pass": false' | wc -l
```

Expected pattern:
- **English**: Baseline (reference)
- **Hindi**: 5–10% higher failure (Devanagari digits, script tokenization)
- **Kannada**: 5–10% higher failure (Kannada digits, case sensitivity)
- **Hinglish**: 2–5% higher failure (mixed script parsing, partial normalization)

This variance proves multilingual testing matters and uncovers language-specific model weaknesses.

---

## For Judges

**To verify reproducibility**:
1. Extract one test case from `data/items.json` (e.g., late_fee_calculator, args=[500])
2. Find corresponding result in `runs/results.json` (rule_id="late_fee_calculator", lang="en", args=[500])
3. Run pipeline again with seed=0: `python3 -m cliosight.cli run --seed=0`
4. Verify that result is identical (same response, same failure reason)

**To spot-check a failure**:
1. Find failure in `runs/results.json` (verdict.pass=false)
2. Cross-reference test case in `data/items.json` (rule_id + function_name)
3. Cross-reference PRD in `rules/` folder (should match rule_text)
4. Verify that expected output matches PRD exactly

**To evaluate agent findings**:
1. Take a proposed fix from `runs/agent_findings.json`
2. Check baseline_failures and recovery metrics
3. Verify that recovery_rate > 0 (fix actually helped)
4. Consider whether fix is generalizable (applies to multiple languages/rules)
