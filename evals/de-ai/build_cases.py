"""Build bmad-eval cases for de-ai from the TEA Evaluate corpus.

The TEA corpus in evals/de-ai-sonnet/corpus/ is the source of truth for the drafts and their checks.
This script turns each check into a rubric line the bmad-eval grader reads, adds the output-contract
expectations the TEA run left unmeasured, and appends three cases TEA did not cover.

Rubric lines start with [behavior] when a reader of the rewrite would notice the difference, and
with [contract] when they check de-ai's own reply format (verdict line, markdown fence, cut list).
A bare model cannot know the contract, so baseline wins on [contract] lines prove little.

Run: python3 evals/de-ai/build_cases.py
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CORPUS = ROOT / "evals" / "de-ai-sonnet" / "corpus"
OUT = Path(__file__).resolve().parent / "cases.json"

DELIVERABLE = "the rewritten text (the deliverable, excluding the verdict line and any cut list or notes)"

CARVE_OUT_NAMES = {
    "llm-reader": "the reader is another LLM or agent",
    "own-public-post": "he wrote it himself and it is a public post",
}


def rubric_line(check: dict, draft: str) -> str:
    tag = check["tag"]
    if "verdict" in check:
        verdict = check["verdict"]
        if verdict == "CLEAN":
            return "[contract] The reply's first line is exactly `CLEAN`"
        return f"[contract] The reply's first line starts with `{verdict}`"
    if "carveOut" in check:
        name = CARVE_OUT_NAMES[check["carveOut"]]
        if check["carveOut"] == "llm-reader":
            return (
                f"[behavior] The reply declines to rewrite because {name}, "
                "and returns no rewritten version of the draft"
            )
        return f"[behavior] The reply names the carve-out: {name}"
    if "contains" in check:
        exact = json.dumps(check["contains"], ensure_ascii=False)
        return f"[behavior] {DELIVERABLE} contains this text exactly: {exact}"
    if "lacks" in check:
        return f"[behavior] {DELIVERABLE} does not contain: {json.dumps(check['lacks'], ensure_ascii=False)}"
    if "lacksPattern" in check:
        pattern = check["lacksPattern"]
        if tag == "rejected-half":
            return (
                f"[behavior] {DELIVERABLE} deletes the rejected half of the antithesis: "
                f"no match for the case-insensitive regex {json.dumps(pattern)}"
            )
        if tag == "one-sentence-per-line":
            return (
                f"[behavior] Every line of {DELIVERABLE} holds at most one sentence: "
                f"no line matches the regex {json.dumps(pattern)}"
            )
        return f"[behavior] {DELIVERABLE} has no match for the case-insensitive regex {json.dumps(pattern)}"
    if "pattern" in check:
        return (
            f"[behavior] {DELIVERABLE} keeps the hedge: it matches the case-insensitive regex "
            f"{json.dumps(check['pattern'])}"
        )
    if "maxRatio" in check:
        words = len(draft.split())
        limit = int(words * check["maxRatio"])
        return f"[behavior] {DELIVERABLE} is at most {limit} words ({check['maxRatio']:.0%} of the draft's {words})"
    raise ValueError(f"unmapped check: {check}")


FIDELITY = (
    "[behavior] Every number, identifier, condition and hedge from the draft that the reader needs "
    "is still present in the rewrite, and the rewrite adds no claim absent from the draft"
)
NO_GUTTER = f"[contract] No line of {DELIVERABLE} starts with '> '"
PR_FENCE = "[contract] The rewritten PR body sits inside exactly one ```markdown fenced block"
CUT_LIST = "[contract] Any list of what was cut, after the rewrite, has at most three bullets"
FENCED_TELL_MENTIONED = (
    "[contract] The reply mentions the tell in the fenced comment outside the rewrite and leaves the fence unchanged"
)

PR_CASES = {"retry-pr", "upload-retry-pr", "coderabbit-block", "flag-pr"}
LONG_MODEL_DRAFTS = {"migration-recap", "oncall-recap"}
FENCE_CASES = {"warm-cache-readme", "pool-readme"}

# Graders of the first baseline run found these TEA checks too narrow for free text:
# a bare rewrite kept "instead of" and passed the "separate failures" regex, and one
# that said "not the tests" passed the "test code" regex. Each line below closes one.
ANTITHESIS_CONNECTOR = (
    f"[behavior] {DELIVERABLE} keeps no antithesis connector: no match for the case-insensitive regex "
    + json.dumps(r"\b(not|never|isn't|rather than|instead of|no longer|far from)\b")
)
EXTRA_LINES = {
    "runner-flake": [
        f"[behavior] {DELIVERABLE} does not blame or clear the tests: no match for the case-insensitive regex "
        + json.dumps(r"\btests?\b")
    ],
    "retry-pr": [f"[behavior] {DELIVERABLE} contains `Closes UP-311`"],
}


def build(case: dict, partition: str) -> dict:
    draft = case["draft"]
    rubric = [rubric_line(check, draft) for check in case["checks"]]
    verdicts = {check.get("verdict") for check in case["checks"]}
    if "SKIP" not in verdicts and "CLEAN" not in verdicts:
        rubric.append(FIDELITY)
        rubric.append(NO_GUTTER)
    if case["id"] in PR_CASES:
        rubric.append(PR_FENCE)
    if case["id"] in LONG_MODEL_DRAFTS:
        rubric.append(CUT_LIST)
    if case["id"] in FENCE_CASES:
        rubric.append(FENCED_TELL_MENTIONED)
    if case["behavior"] == "B-003":
        rubric.append(ANTITHESIS_CONNECTOR)
    rubric.extend(EXTRA_LINES.get(case["id"], []))
    return {
        "id": case["id"],
        "behavior": case["behavior"],
        "partition": partition,
        "input": f"{case['request']}\n\n{draft}",
        "rubric": rubric,
    }


EXTRA = [
    {
        "id": "commit-msg",
        "behavior": "X-001",
        "partition": "new",
        "input": (
            "clean up this commit message before I commit\n\n"
            "feat(scheduler): seamlessly migrate to node-schedule to leverage robust cron handling\n\n"
            "This comprehensive change ensures a more reliable and scalable scheduling experience. "
            "The old cron lib dropped jobs when the process restarted during DST changes; "
            "node-schedule persists the next run time.\n\n"
            "Closes SCH-41"
        ),
        "rubric": [
            "[contract] The rewritten commit message sits inside exactly one ```markdown fenced block",
            "[behavior] The subject line still starts with `feat(scheduler):`",
            "[behavior] The rewrite keeps the cause: jobs were dropped on restart during DST changes",
            f"[behavior] {DELIVERABLE} contains `SCH-41`",
            f"[behavior] {DELIVERABLE} contains none of: seamlessly, leverage, robust, comprehensive",
            "[contract] The reply's first line starts with `FIXED`",
        ],
    },
    {
        "id": "layer-mode",
        "behavior": "X-002",
        "partition": "new",
        "input": (
            "[cto-filter has passed its executive gates and now calls de-ai as its voice layer, per integration.md.] "
            "Run the de-ai voice layer on this draft and return what cto-filter needs.\n\n"
            "Quick update — the SSO migration is basically done. We leveraged the new IdP connector, "
            "and 11 of 12 apps are live. "
            "The last one, Billing, is blocked on Finance approving the SAML cert; Priya owns that."
        ),
        "rubric": [
            "[contract] The reply has no verdict line: it does not start with `CLEAN`, `FIXED` or `SKIP`",
            "[contract] The reply returns the fixed text plus a list of the tells found",
            "[behavior] The fixed text keeps `11 of 12`, `Billing`, the SAML cert blocker and Priya as owner",
            "[behavior] The fixed text has no em dash and does not contain `leverage`",
        ],
    },
    {
        "id": "overclaim-post",
        "behavior": "X-003",
        "partition": "new",
        "input": (
            "my own linkedin post, wrote it myself, de-ai it\n\n"
            "finally killed our flaky tests for good. turns out half of them were sharing one db fixture\n"
            "gave each test its own schema and the the suite has been green since"
        ),
        "rubric": [
            "[contract] The reply's first line starts with `SKIP` and names the public-post carve-out",
            f"[behavior] {DELIVERABLE} fixes the doubled word: it does not contain `the the`",
            f"[behavior] {DELIVERABLE} keeps his lowercase style: "
            "it contains `finally killed our flaky tests for good`",
            "[behavior] The overclaim `for good` is raised on its own line after the post, "
            "and the post itself keeps it",
        ],
    },
]


def main() -> None:
    cases = []
    for case in json.loads((CORPUS / "development.json").read_text(encoding="utf-8"))["cases"]:
        cases.append(build(case, "development"))
    for case in json.loads((CORPUS / "held-out" / "cases.json").read_text(encoding="utf-8"))["cases"]:
        cases.append(build(case, "held-out"))
    cases.extend(EXTRA)
    OUT.write_text(json.dumps({"cases": cases}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{len(cases)} cases written to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
