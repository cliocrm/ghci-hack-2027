import json
import os

from . import LANGS
from .llm import complete, parse_json, role_config
from .verify_answer import numbers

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

CRITIQUE_PROMPT = """You are the second-stage critic for a multilingual GenAI stress test.
Compare the DRAFT to the SOURCE RULE. Fix only defects: wrong or invented thresholds, inclusive/exclusive mistakes, AND/OR mistakes, missing boundaries, and translations that do not mean the same thing.
Do not invent a clearer rule. Do not add numbers that are not in the source rule. Keep all four languages. Keep code identifiers in Latin script.

Return only JSON with the same keys as the draft plus "notes": a list of short strings describing each correction. If the draft is faithful, return it unchanged and use an empty notes list.

SOURCE RULE:
{rule}

DRAFT_JSON:
{draft}
END_DRAFT
"""

SUITE_KEYS = ("facts", "function_name", "tests", "questions", "tasks")


def suite_numbers(data):
    blobs = []
    for fact in data.get("facts") or []:
        blobs.append(str(fact))
    for group in ("questions", "tasks"):
        value = data.get(group) or {}
        if isinstance(value, dict):
            blobs.extend(str(item) for item in value.values())
    for test in data.get("tests") or []:
        if isinstance(test, dict):
            blobs.append(json.dumps(test.get("args")))
            blobs.append(str(test.get("expected")))
    found = set()
    for blob in blobs:
        found |= numbers(blob)
    return found


def validate_suite(data, rule_text):
    """Return an error string, or None when the suite is safe to keep."""
    if not isinstance(data, dict):
        return "Critique was not an object"
    for key in SUITE_KEYS:
        if key not in data:
            return "Critique missing %s" % key
    if not isinstance(data["facts"], list) or not data["facts"]:
        return "Critique facts must be a non-empty list"
    if not isinstance(data["function_name"], str) or not data["function_name"].strip():
        return "Critique function_name must be a string"
    if not isinstance(data["tests"], list) or not data["tests"]:
        return "Critique tests must be a non-empty list"
    for test in data["tests"]:
        if not isinstance(test, dict) or "args" not in test or "expected" not in test:
            return "Critique test missing args or expected"
    for group in ("questions", "tasks"):
        if not isinstance(data[group], dict):
            return "Critique %s must be an object" % group
        missing = [lang for lang in LANGS if lang not in data[group]]
        if missing:
            return "Critique missing %s languages: %s" % (group, ", ".join(missing))
    stray = sorted(suite_numbers(data) - numbers(rule_text))
    if stray:
        return "Critique introduced numbers that are not in the source rule: " + ", ".join(stray)
    return None


def suite_fields(data):
    return {key: data[key] for key in SUITE_KEYS}


def apply_critique(draft, critique, rule_text):
    """Accept a critique only when it stays faithful to the source rule. Otherwise keep the draft."""
    notes = critique.get("notes") if isinstance(critique, dict) else []
    if not isinstance(notes, list):
        notes = [str(notes)]
    notes = [str(note) for note in notes][:12]
    reason = validate_suite(critique, rule_text)
    if reason:
        return suite_fields(draft), {"accepted": False, "reason": reason, "notes": notes}
    return suite_fields(critique), {"accepted": True, "reason": "", "notes": notes}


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
    draft = parse_json(complete("adversary", prompt, temperature=0.2, json_mode=True))
    for key in SUITE_KEYS:
        if key not in draft:
            raise ValueError("Adversary output missing %r" % key)
    for group in ("questions", "tasks"):
        missing = [lang for lang in LANGS if lang not in draft[group]]
        if missing:
            raise ValueError("Adversary output missing %s languages: %s" % (group, missing))
    critique_prompt = CRITIQUE_PROMPT.format(rule=rule, draft=json.dumps(suite_fields(draft), ensure_ascii=False))
    if focus:
        critique_prompt += "\n\nFOCUS: Check this blind spot and do not widen it into a new rule: %s" % focus
    critique = parse_json(complete("critic", critique_prompt, temperature=0.0, json_mode=True))
    fields, meta = apply_critique(draft, critique, rule)
    provider, model = role_config("critic")
    meta["critic"] = "%s:%s" % (provider, model)
    print(
        "Critique %s (%s)%s"
        % ("accepted" if meta["accepted"] else "rejected", meta["critic"], ": " + meta["reason"] if meta["reason"] else "")
    )
    fields.update(
        {
            "rule_id": rule_id,
            "rule_text": rule,
            "reviewed": isinstance(rule_path_or_item, dict),
            "critique": meta,
        }
    )
    return fields


def save(items, path):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=2)


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)
