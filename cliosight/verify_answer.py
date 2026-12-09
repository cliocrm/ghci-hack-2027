import re
import unicodedata

from .llm import complete, parse_json, role_config

PROMPT = """You are a strict fact verifier. Compare a model's ANSWER to the SOURCE RULE.
The answer may be in English, Hindi, Kannada or Hinglish.

For each REQUIRED FACT decide whether the ANSWER states it correctly (same numbers, same inclusive/exclusive boundaries).
Also list any claims in the ANSWER that contradict or are not supported by the SOURCE RULE.

Return only JSON:
{{"facts": [{{"fact": "...", "present": true|false, "evidence": "quote or reason"}}], "unsupported_claims": ["..."]}}

SOURCE RULE:
{rule}

REQUIRED FACTS:
{facts}

ANSWER:
{answer}
"""


def numbers(text):
    """Extract numbers, normalising native digits and thousands separators."""
    normalised = "".join(str(unicodedata.digit(c)) if c.isdigit() else c for c in text)
    normalised = re.sub(r"(?<=\d),(?=\d{3})", "", normalised)
    return set(re.findall(r"\d+(?:\.\d+)?", normalised))


def dispute_enabled():
    provider, _model = role_config("dispute")
    return provider not in ("", "off")


def apply_number_gate(verdict, answer, facts, rule_text):
    """Deterministic numbers win over the model. A missing fact number cannot be marked present."""
    verdict = verdict or {}
    reported = {item.get("fact"): item for item in verdict.get("facts") or [] if isinstance(item, dict)}
    answer_numbers = numbers(answer)
    missing = []
    gated = []
    for fact in facts:
        item = dict(reported.get(fact) or {"fact": fact, "present": False, "evidence": "not checked"})
        needed = numbers(fact)
        if needed and not needed <= answer_numbers:
            item["present"] = False
            item["evidence"] = "Deterministic gate: fact numbers missing from the answer"
            gated.append(fact)
        if not item.get("present"):
            missing.append(item)
    unsupported = [claim for claim in list(verdict.get("unsupported_claims") or []) if claim]
    stray = sorted(answer_numbers - numbers(rule_text))
    if stray:
        note = "Numbers not found in the source rule: " + ", ".join(stray)
        if note not in unsupported:
            unsupported.append(note)
    detail = "%d/%d required facts present, %d unsupported claims" % (
        len(facts) - len(missing),
        len(facts),
        len(unsupported),
    )
    if gated:
        detail += "; number gate overrode %d fact(s)" % len(gated)
    return {
        "pass": not missing and not unsupported,
        "detail": detail,
        "missing_facts": missing,
        "unsupported_claims": unsupported,
        "disputed": False,
        "number_gate": gated,
    }


def merge_dispute(primary, second):
    """A second model may flag a disagreement. It cannot turn a failure into a pass."""
    merged = dict(primary)
    merged["dispute"] = {"pass": bool(second.get("pass")), "detail": second.get("detail", "")}
    if bool(primary.get("pass")) != bool(second.get("pass")):
        merged["disputed"] = True
        merged["pass"] = False
        merged["detail"] = primary.get("detail", "") + "; disputed with the audit model, not counted as a pass"
    else:
        merged["disputed"] = False
    return merged


def _ask(role, answer, rule_text, facts):
    return parse_json(
        complete(
            role,
            PROMPT.format(rule=rule_text, facts="\n".join("- " + fact for fact in facts), answer=answer),
            temperature=0.0,
            json_mode=True,
        )
    )


def verify(answer, rule_text, facts):
    gated = apply_number_gate(_ask("verifier", answer, rule_text, facts), answer, facts, rule_text)
    if not dispute_enabled():
        return gated
    second = apply_number_gate(_ask("dispute", answer, rule_text, facts), answer, facts, rule_text)
    return merge_dispute(gated, second)
