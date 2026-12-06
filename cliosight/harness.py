import json
import os

from . import LANGS, verify_answer, verify_code
from .llm import complete, role_config

ANSWER_SYSTEM = "Answer the question accurately and concisely, in the language of the question."
CODE_SYSTEM = "You write Python. Reply with only one Python function in a ```python code block."
FIX_SUFFIX = (
    "\n\nUse exactly this source rule. Apply every threshold and every inclusive/exclusive boundary exactly as written:\n"
)


def run(items, kinds=("answer", "code"), langs=None, fix=False, only=None, temperature=0.0, seed=0):
    """Send every reviewed item to the target model and verify the response.

    only: optional set of (rule_id, lang, kind) to run, used when re-running failures.
    fix: ground the target in the source rule (the mitigation under test).
    """
    provider, model = role_config("target")
    records = []
    for item in items:
        if not item.get("reviewed"):
            raise RuntimeError("Item %r has not been reviewed; run `review --approve` first." % item["rule_id"])
        for lang in langs or LANGS:
            for kind in kinds:
                if only is not None and (item["rule_id"], lang, kind) not in only:
                    continue
                prompt = item["questions" if kind == "answer" else "tasks"][lang]
                system = ANSWER_SYSTEM if kind == "answer" else CODE_SYSTEM
                if fix:
                    system += FIX_SUFFIX + item["rule_text"]
                response = complete("target", prompt, system=system, temperature=temperature, seed=seed)
                if kind == "answer":
                    verdict = verify_answer.verify(response, item["rule_text"], item["facts"])
                else:
                    verdict = verify_code.verify(response, item["function_name"], item["tests"])
                records.append(
                    {
                        "rule_id": item["rule_id"],
                        "lang": lang,
                        "kind": kind,
                        "prompt": prompt,
                        "system": system,
                        "response": response,
                        "target": "%s:%s" % (provider, model),
                        "temperature": temperature,
                        "seed": seed,
                        "verdict": verdict,
                    }
                )
                print("%-12s %-9s %-6s %s" % (item["rule_id"], lang, kind, "PASS" if verdict["pass"] else "FAIL"))
    return records


def save(records, path):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, indent=2)


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)
