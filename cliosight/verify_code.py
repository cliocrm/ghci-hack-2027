import json
import re
import subprocess
import sys

RUNNER = r"""
import json, sys
spec = json.load(sys.stdin)
ns = {}
exec(spec["code"], ns)
fn = ns[spec["function_name"]]
out = []
for t in spec["tests"]:
    try:
        out.append({"actual": fn(*t["args"])})
    except Exception as e:
        out.append({"error": "%s: %s" % (type(e).__name__, e)})
print("@@RESULT@@" + json.dumps(out))
"""


def extract_code(text):
    blocks = re.findall(r"```(?:python|py)?\s*\n(.*?)```", text, re.S)
    if blocks:
        return max(blocks, key=len)
    return text


def verify(response, function_name, tests, timeout=10):
    code = extract_code(response)
    spec = {"code": code, "function_name": function_name, "tests": tests}
    try:
        proc = subprocess.run(
            [sys.executable, "-I", "-c", RUNNER],
            input=json.dumps(spec),
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        return {"pass": False, "detail": "Timed out after %ss" % timeout, "failed_tests": []}
    marker = proc.stdout.rfind("@@RESULT@@")
    if marker == -1:
        err = (proc.stderr.strip().splitlines() or ["no output"])[-1]
        return {"pass": False, "detail": "Code did not run: " + err, "failed_tests": []}
    results = json.loads(proc.stdout[marker + len("@@RESULT@@") :])
    failed = []
    for test, res in zip(tests, results):
        if "error" in res:
            failed.append({"args": test["args"], "expected": test["expected"], "actual": res["error"]})
        elif res["actual"] != test["expected"]:
            failed.append({"args": test["args"], "expected": test["expected"], "actual": res["actual"]})
    return {
        "pass": not failed,
        "detail": "%d/%d tests passed" % (len(tests) - len(failed), len(tests)),
        "failed_tests": failed,
    }
