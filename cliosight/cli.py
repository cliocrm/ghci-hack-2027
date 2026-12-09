"""Generate tests from banking PRD documents."""
import argparse
import glob
import os
import sys

from . import adversary, agent, harness, report
from .llm import LLMError

ITEMS = "data/items.json"
RESULTS = "runs/results.json"
FIXED = "runs/results_fixed.json"
REPORT = "runs/report.md"


def cmd_generate(args):
    paths = sorted(glob.glob(os.path.join(args.rules, "*.txt"))) + sorted(glob.glob(os.path.join(args.rules, "*.md")))
    if not paths:
        sys.exit("No .txt or .md rules in %s" % args.rules)
    items = []
    for p in paths:
        print("Generating tests for %s ..." % p)
        items.append(adversary.generate(p))
    adversary.save(items, args.items)
    print("Wrote %s. Review the translations and tests, then run `review --approve`." % args.items)


def cmd_review(args):
    items = adversary.load(args.items)
    for item in items:
        print("== %s ==" % item["rule_id"])
        print("facts:", *item["facts"], sep="\n  - ")
        for lang in item["questions"]:
            print("[%s] Q: %s\n     T: %s" % (lang, item["questions"][lang], item["tasks"][lang]))
        print("tests:", len(item["tests"]), "function:", item["function_name"])
    if args.approve:
        for item in items:
            item["reviewed"] = True
        adversary.save(items, args.items)
        print("Approved %d item(s)." % len(items))


def cmd_run(args):
    items = adversary.load(args.items)
    records = harness.run(items, temperature=args.temperature, seed=args.seed)
    harness.save(records, args.results)
    print("Wrote %s" % args.results)


def cmd_fix(args):
    items = adversary.load(args.items)
    before = harness.load(args.results)
    failed = {(r["rule_id"], r["lang"], r["kind"]) for r in before if not r["verdict"]["pass"]}
    if not failed:
        print("Nothing to fix.")
        return
    after = harness.run(items, fix=True, only=failed, temperature=args.temperature, seed=args.seed)
    harness.save(after, args.fixed)
    recovered = sum(r["verdict"]["pass"] for r in after)
    print("Recovered %d of %d failing cases with the source rule supplied." % (recovered, len(after)))


def cmd_report(args):
    records = harness.load(args.results)
    fixed = harness.load(args.fixed) if os.path.exists(args.fixed) else None
    text = report.render(records, fixed)
    os.makedirs(os.path.dirname(args.report) or ".", exist_ok=True)
    with open(args.report, "w", encoding="utf-8") as f:
        f.write(text)
    print(text)


def cmd_ui(args):
    from .web import serve
    serve(args.host, args.port, open_browser=args.open)


def cmd_agent_run(args):
    items = adversary.load(args.items)
    orchestrator = agent.Agent(max_iterations_per_rule=4)
    trace = orchestrator.run(items)
    text = agent.render_agent_report(trace)
    os.makedirs(os.path.dirname(args.report) or ".", exist_ok=True)
    with open(args.report, "w", encoding="utf-8") as f:
        f.write(text)
    print(text)


def main(argv=None):
    p = argparse.ArgumentParser(prog="cliosight", description=__doc__)
    p.add_argument("--items", default=ITEMS)
    p.add_argument("--results", default=RESULTS)
    p.add_argument("--fixed", default=FIXED)
    sub = p.add_subparsers(dest="cmd", required=True)

    g = sub.add_parser("generate", help="adversary: build multilingual questions, tasks and tests from rules")
    g.add_argument("--rules", default="rules")
    g.set_defaults(fn=cmd_generate)

    r = sub.add_parser("review", help="print generated items; --approve marks them reviewed")
    r.add_argument("--approve", action="store_true")
    r.set_defaults(fn=cmd_review)

    for name, fn, help_ in (("run", cmd_run, "run harness + verifiers against the target"), ("fix", cmd_fix, "re-run failures with the source rule supplied")):
        s = sub.add_parser(name, help=help_)
        s.add_argument("--temperature", type=float, default=0.0)
        s.add_argument("--seed", type=int, default=0)
        s.set_defaults(fn=fn)

    rep = sub.add_parser("report", help="write and print the failure report")
    rep.add_argument("--report", default=REPORT)
    rep.set_defaults(fn=cmd_report)

    agent = sub.add_parser("agent-run", help="agentic orchestrator: test, analyze, propose fixes, cycle through all rules")
    agent.add_argument("--report", default="runs/agent_report.md")
    agent.set_defaults(fn=cmd_agent_run)

    ui = sub.add_parser("ui", help="local web UI with adversary and verifier model choices")
    ui.add_argument("--host", default="127.0.0.1")
    ui.add_argument("--port", type=int, default=8765)
    ui.add_argument("--open", action="store_true", help="open a browser tab")
    ui.set_defaults(fn=cmd_ui)

    args = p.parse_args(argv)
    try:
        args.fn(args)
    except (LLMError, RuntimeError, ValueError) as e:
        sys.exit("error: %s" % e)


if __name__ == "__main__":
    main()
