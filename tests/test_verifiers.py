"""Offline tests for the deterministic parts. Run: python3 -m unittest discover tests"""
import unittest

from cliosight import report, verify_answer, verify_code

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


class Report(unittest.TestCase):
    def test_inconsistency_detected(self):
        recs = [
            {"rule_id": "r", "kind": "code", "lang": "en", "verdict": {"pass": True}},
            {"rule_id": "r", "kind": "code", "lang": "kn", "verdict": {"pass": False}},
        ]
        self.assertEqual(len(report.inconsistencies(recs)), 1)


if __name__ == "__main__":
    unittest.main()
