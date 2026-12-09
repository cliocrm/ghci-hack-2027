"""Offline tests for the deterministic parts. Run: python3 -m unittest discover tests"""
import unittest

from cliosight import adversary, report, verify_answer, verify_code

TESTS = [{"args": [a], "expected": e} for a, e in [(100, 0), (500, 100), (501, 500), (10001, 1000)]]

GOOD = "```python\ndef f(x):\n    return 0 if x <= 100 else 100 if x <= 500 else 500 if x <= 10000 else 1000\n```"
BAD = "```python\ndef f(x):\n    return 0 if x <= 100 else 100 if x < 500 else 500 if x <= 10000 else 1000\n```"


class CodeVerifier(unittest.TestCase):
    def test_pass(self):
        self.assertTrue(verify_code.verify(GOOD, "f", TESTS)["pass"])

    def test_boundary_failure_is_reported(self):
        v = verify_code.verify(BAD, "f", TESTS)
        self.assertFalse(v["pass"])
        self.assertEqual(v["failed_tests"][0], {"args": [500], "expected": 100, "actual": 500})

    def test_syntax_error_and_timeout(self):
        self.assertFalse(verify_code.verify("def f(:", "f", TESTS)["pass"])
        self.assertIn("Timed out", verify_code.verify("def f(x):\n    while True: pass", "f", TESTS, timeout=1)["detail"])


class Numbers(unittest.TestCase):
    def test_native_digits_and_separators(self):
        self.assertEqual(verify_answer.numbers("शुल्क ₹१,०००"), {"1000"})
        self.assertEqual(verify_answer.numbers("Rs 10,000 and 5.5"), {"10000", "5.5"})


class CritiqueGate(unittest.TestCase):
    def suite(self, **overrides):
        data = {
            "facts": ["Fee is 100 when balance is 500 or less."],
            "function_name": "late_fee",
            "tests": [{"args": [500], "expected": 100}],
            "questions": {lang: "What is the fee at 500?" for lang in ("en", "hi", "kn", "hinglish")},
            "tasks": {lang: "Write late_fee." for lang in ("en", "hi", "kn", "hinglish")},
            "notes": ["kept the inclusive bound"],
        }
        data.update(overrides)
        return data

    def test_rejects_invented_number_and_keeps_draft(self):
        rule = "Fee is 100 when balance is 500 or less."
        draft = self.suite()
        critique = self.suite(facts=["Fee is 999 when balance is 500 or less."])
        fields, meta = adversary.apply_critique(draft, critique, rule)
        self.assertFalse(meta["accepted"])
        self.assertEqual(fields["facts"], draft["facts"])
        self.assertIn("999", meta["reason"])

    def test_rejects_missing_language(self):
        rule = "Fee is 100 when balance is 500 or less."
        draft = self.suite()
        critique = self.suite()
        del critique["questions"]["kn"]
        fields, meta = adversary.apply_critique(draft, critique, rule)
        self.assertFalse(meta["accepted"])
        self.assertIn("kn", fields["questions"])

    def test_accepts_faithful_critique(self):
        rule = "Fee is 100 when balance is 500 or less."
        draft = self.suite()
        fields, meta = adversary.apply_critique(draft, self.suite(), rule)
        self.assertTrue(meta["accepted"])
        self.assertEqual(fields["function_name"], "late_fee")


class AnswerGate(unittest.TestCase):
    def test_number_gate_overrides_a_present_mark(self):
        verdict = {"facts": [{"fact": "Fee is 100", "present": True, "evidence": "model said so"}], "unsupported_claims": []}
        gated = verify_answer.apply_number_gate(verdict, "the fee is high", ["Fee is 100"], "Fee is 100")
        self.assertFalse(gated["pass"])
        self.assertEqual(gated["number_gate"], ["Fee is 100"])

    def test_stray_answer_number_cannot_pass(self):
        verdict = {"facts": [{"fact": "Fee is 100", "present": True, "evidence": "quoted"}], "unsupported_claims": []}
        gated = verify_answer.apply_number_gate(verdict, "fee is 100 or 999", ["Fee is 100"], "Fee is 100")
        self.assertFalse(gated["pass"])
        self.assertIn("999", " ".join(gated["unsupported_claims"]))

    def test_dispute_cannot_upgrade_a_failure(self):
        primary = {"pass": False, "detail": "missing fact"}
        second = {"pass": True, "detail": "looks fine"}
        merged = verify_answer.merge_dispute(primary, second)
        self.assertFalse(merged["pass"])
        self.assertTrue(merged["disputed"])

    def test_agreement_stays_a_pass(self):
        merged = verify_answer.merge_dispute({"pass": True, "detail": "ok"}, {"pass": True, "detail": "ok"})
        self.assertTrue(merged["pass"])
        self.assertFalse(merged["disputed"])


class Report(unittest.TestCase):
    def test_inconsistency_detected(self):
        recs = [
            {"rule_id": "r", "kind": "code", "lang": "en", "verdict": {"pass": True}},
            {"rule_id": "r", "kind": "code", "lang": "kn", "verdict": {"pass": False}},
        ]
        self.assertEqual(len(report.inconsistencies(recs)), 1)


if __name__ == "__main__":
    unittest.main()
