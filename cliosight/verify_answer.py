import re
import unicodedata

from .llm import complete, parse_json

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


def verify(answer, rule_text, facts):
    rule_numbers = numbers(rule_text)
    stray = sorted(numbers(answer) - rule_numbers)
    verdict = parse_json(
        complete(
            "verifier",
            PROMPT.format(rule=rule_text, facts="\n".join("- " + f for f in facts), answer=answer),
            temperature=0.0,
            json_mode=True,
        )
    )
    missing = [f for f in verdict.get("facts", []) if not f.get("present")]
    unsupported = list(verdict.get("unsupported_claims", []))
    if stray:
        unsupported.append("Numbers not found in the source rule: " + ", ".join(stray))
    return {
        "pass": not missing and not unsupported,
        "detail": "%d/%d required facts present, %d unsupported claims"
        % (len(facts) - len(missing), len(facts), len(unsupported)),
        "missing_facts": missing,
        "unsupported_claims": unsupported,
    }
