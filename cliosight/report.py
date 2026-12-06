from . import LANGS


def _rate(records, **match):
    rows = [r for r in records if all(r[k] == v for k, v in match.items())]
    if not rows:
        return "-"
    fails = sum(not r["verdict"]["pass"] for r in rows)
    return "%d/%d (%d%%)" % (fails, len(rows), round(100 * fails / len(rows)))


def break_table(records):
    lines = ["| Language | Answer break rate | Code break rate |", "|---|---|---|"]
    for lang in LANGS:
        lines.append("| %s | %s | %s |" % (lang, _rate(records, lang=lang, kind="answer"), _rate(records, lang=lang, kind="code")))
    return "\n".join(lines)


def inconsistencies(records):
    """Rules whose outcome differs between languages for the same kind."""
    out = []
    keys = sorted({(r["rule_id"], r["kind"]) for r in records})
    for rule_id, kind in keys:
        by_lang = {r["lang"]: r["verdict"]["pass"] for r in records if r["rule_id"] == rule_id and r["kind"] == kind}
        if len(set(by_lang.values())) > 1:
            ok = [l for l, p in by_lang.items() if p]
            bad = [l for l, p in by_lang.items() if not p]
            out.append("- `%s` (%s): correct in %s, broken in %s" % (rule_id, kind, ", ".join(ok), ", ".join(bad)))
    return out


def failure_details(records):
    blocks = []
    for r in records:
        v = r["verdict"]
        if v["pass"]:
            continue
        lines = ["### %s / %s / %s" % (r["rule_id"], r["lang"], r["kind"]), "Target: `%s` (temperature %s, seed %s)" % (r["target"], r["temperature"], r["seed"]), "", "Prompt: " + r["prompt"], "", v["detail"]]
        for t in v.get("failed_tests", []):
            lines.append("- args=%s expected=%s actual=%s" % (t["args"], t["expected"], t["actual"]))
        for f in v.get("missing_facts", []):
            lines.append("- missing fact: %s (%s)" % (f.get("fact"), f.get("evidence", "")))
        for c in v.get("unsupported_claims", []):
            lines.append("- unsupported: " + c)
        blocks.append("\n".join(lines))
    return blocks


def render(records, fixed=None):
    parts = ["# Cliosight stress-test report", "", "Target: `%s`" % (records[0]["target"] if records else "n/a"), "", "## Break rate by language", "", break_table(records), ""]
    incons = inconsistencies(records)
    parts += ["## Cross-language inconsistencies", ""] + (incons or ["None: every rule behaves the same in all languages."]) + [""]
    if fixed:
        parts += ["## After fix (source rule supplied to the target)", "", break_table(fixed), ""]
    details = failure_details(records)
    parts += ["## Failures", ""] + (details or ["No failures."])
    return "\n".join(parts) + "\n"
