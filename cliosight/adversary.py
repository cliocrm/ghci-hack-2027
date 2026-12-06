import json
import os

from . import LANGS
from .llm import complete, parse_json

PROMPT = """You are a test author for a multilingual GenAI stress-testing tool.
From the SOURCE RULE below produce one JSON object with exactly these keys:

"facts": 3-6 short strings, each one atomic fact an accurate explanation must contain (numbers and thresholds exact).
"function_name": snake_case name of a pure Python function implementing the rule.
"tests": 8-12 objects {{"args": [...], "expected": ...}} for that function. Include every boundary value on both sides. Expected values must follow the rule exactly.
"questions": object with keys en, hi, kn, hinglish. Each is a question asking the model to explain what the rule says about the main scenario, written naturally in {langs}. Keep all numbers unchanged.
"tasks": object with keys en, hi, kn, hinglish. Each asks for a Python function named `function_name` implementing the rule, written naturally in the same language. State the parameter order and return type. Do not reveal the tests. Keep numbers unchanged and write code identifiers in Latin script.

All four versions must mean exactly the same thing. Return only JSON.

SOURCE RULE:
{rule}
"""


def generate(rule_path_or_item, focus=None):
    """Generate tests from a file path or an already-loaded item. Focus can propose specific blind spots."""
    if isinstance(rule_path_or_item, str):
        rule = open(rule_path_or_item, encoding="utf-8").read()
        rule_id = os.path.splitext(os.path.basename(rule_path_or_item))[0]
    else:
        rule = rule_path_or_item["rule_text"]
        rule_id = rule_path_or_item["rule_id"]
    
    langs = ", ".join("%s=%s" % (k, v) for k, v in LANGS.items())
    prompt = PROMPT.format(rule=rule, langs=langs)
    if focus:
        prompt += f"\n\nFOCUS: Generate tests that specifically check: {focus}"
    data = parse_json(complete("adversary", prompt, temperature=0.2, json_mode=True))
    for key in ("facts", "function_name", "tests", "questions", "tasks"):
        if key not in data:
            raise ValueError("Adversary output missing %r" % key)
    for group in ("questions", "tasks"):
        missing = [l for l in LANGS if l not in data[group]]
        if missing:
            raise ValueError("Adversary output missing %s languages: %s" % (group, missing))
    data.update({"rule_id": rule_id, "rule_text": rule, "reviewed": isinstance(rule_path_or_item, dict)})
    return data


def save(items, path):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=2)


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)
