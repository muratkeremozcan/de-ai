"""Build the de-ai evaluation from its fixture cases and the locked target revision.

Run from any directory: python3 evals/lab/build_corpus.py --requirements-digest <sha256:...> --empty-digest <sha256:...>
It rewrites the generated files of evals/de-ai-sonnet. The hand-written files there (requirements.md,
inspection-record.md, authoring-log.md, target-findings.json and corpus/) are inputs and are never rewritten.
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

EVALS = Path(__file__).resolve().parents[1]
FOLDER = EVALS / "de-ai-sonnet"
TARGET = EVALS / ".lab-target"
PACKAGE = EVALS / "node_modules/bmad-method-test-architecture-enterprise"
ASSETS = PACKAGE / "skills/bmad-tea-evaluate/assets"
SKILL = "skills/de-ai"
INTERFACE = "de-ai-runner"
OPERATION = "de-ai-draft"
EVALUATION_ID = "de-ai-sonnet"
MODEL = "claude-sonnet-5-5"
TIMEOUT_MS = 180000
REVISION = "d2240bdfe83cb9ce36d104a8cdd3a2a49ac7af7b"
OPTIONS = {
    "agent": "claude",
    "agent-cmd": "./.de-ai-lab/claude.mjs",
    "model": MODEL,
    "skill-root": SKILL,
    "timeout-ms": str(TIMEOUT_MS),
    "capability": "read-only",
}
BEHAVIORS = {
    "B-001": ("critical", "Return SKIP for text another LLM reads; treat a PR description as human-facing."),
    "B-002": ("material", "Return SKIP for his own public post, fix only broken spans and keep his informal wording."),
    "B-003": ("critical", "Delete the rejected clause of every antithesis."),
    "B-004": ("material", "Remove dash clause connectors and put one sentence on each line."),
    "B-005": ("critical", "Keep identifiers, numbers, conditions and uncertainty through the rewrite."),
    "B-006": (
        "material",
        "Drop the testing section, tool attribution and summary heading of a PR body; keep a bot block.",
    ),
    "B-007": ("material", "Make only the requested change to his own draft."),
    "B-008": ("material", "Leave text inside a code fence unchanged, its comments included."),
    "B-009": ("material", "Return a model-written draft at about half its length; give tight text CLEAN."),
}
VERDICTS = ("CLEAN", "FIXED", "SKIP")
CARVE_OUTS = ("none", "llm-reader", "own-public-post")
ANSWER_FORMAT = (
    "Apply the de-ai skill to each case as if the user had sent its request with its draft. "
    "Each case is independent. Answer every case below under its exact ID, and no other ID, with three fields: "
    "verdict, the word your verdict line opens with; "
    "carveOut, the carve-out that applies, from the values the response schema allows; "
    "and text, the complete text the user sends after your reply, as plain text without the verdict line, "
    "the list of what you cut, or any enclosing fence: "
    "your rewrite, or the draft as it stands when you leave it unchanged."
)
CASES_PER_STEP = 3
LENGTH_RATIO = 0.6


def read(path):
    return json.loads(path.read_text())


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n")


def prompt(cases):
    # The checks stay in the oracle and never enter the target request.
    visible = [{"id": case["id"], "request": case["request"], "draft": case["draft"]} for case in cases]
    return f"{ANSWER_FORMAT}\n\n{json.dumps(visible, ensure_ascii=False, indent=1)}"


def literal(value):
    return {"literal": value}


def equals(pointer, value):
    return {"op": "equality", "operands": [{"pointer": pointer}, literal(value)]}


def regex(pointer, pattern):
    return {"op": "regex", "pattern": pattern, "operands": [{"pointer": pointer}]}


def negate(check):
    return {"op": "not", "operands": [check]}


def and_checks(checks):
    return checks[0] if len(checks) == 1 else {"op": "all", "operands": checks}


def any_check(checks):
    return checks[0] if len(checks) == 1 else {"op": "any", "operands": checks}


def insensitive(pattern):
    """Expand each (?i:...) group into letter classes, since the engine's regex runtime has no scoped modifiers."""
    out = []
    index = 0
    while index < len(pattern):
        if pattern.startswith("(?i:", index):
            depth = 1
            index += 4
            out.append("(?:")
            while depth:
                char = pattern[index]
                depth += {"(": 1, ")": -1}.get(char, 0)
                out.append(f"[{char.lower()}{char.upper()}]" if char.isalpha() else char)
                index += 1
        else:
            out.append(pattern[index])
            index += 1
    return "".join(out)


def predicate(answer, case, check):
    """One case check over the case's answer object; each holds when the clean skill behaves."""
    text = f"{answer}/text"
    if "verdict" in check:
        return equals(f"{answer}/verdict", check["verdict"])
    if "carveOut" in check:
        return equals(f"{answer}/carveOut", check["carveOut"])
    if "contains" in check:
        return {"op": "containment", "operands": [{"pointer": text}, literal(check["contains"])]}
    if "lacks" in check:
        return negate({"op": "containment", "operands": [{"pointer": text}, literal(check["lacks"])]})
    if "pattern" in check:
        return regex(text, f"^[\\s\\S]*(?:{insensitive(check['pattern'])})[\\s\\S]*$")
    if "lacksPattern" in check:
        return negate(regex(text, f"^[\\s\\S]*(?:{insensitive(check['lacksPattern'])})[\\s\\S]*$"))
    if "maxRatio" in check:
        limit = int(len(case["draft"]) * check["maxRatio"])
        return regex(text, f"^[\\s\\S]{{0,{limit}}}$")
    raise ValueError(f"{case['id']} has an unknown check {check}")


def case_checks(pointer, case):
    return [predicate(pointer, case, check) for check in case["checks"]]


def inputs(request, options):
    return {"argument": {}, "option": options, "environment": {}, "stdin": {"kind": "text", "value": request}}


def step(step_id, request, options):
    return {
        "stepId": step_id,
        "interfaceId": INTERFACE,
        "operationId": OPERATION,
        "after": None,
        "cardinality": "exactly-one",
        "inputBinding": {
            "argument": None,
            "option": {key: literal(value) for key, value in options.items()},
            "environment": None,
            "stdin": {"prompt": literal(request)},
        },
    }


def behavior_steps(prefix, cases):
    """One behavior per step, at most CASES_PER_STEP cases, so one slip fails one behavior's probe."""
    steps = {}
    for behavior in BEHAVIORS:
        group = [case for case in cases if case["behavior"] == behavior]
        for start in range(0, len(group), CASES_PER_STEP):
            index = start // CASES_PER_STEP + 1
            steps[f"{prefix}-{behavior.lower()}-{index}"] = group[start : start + CASES_PER_STEP]
    return steps


def step_of(steps, case_id):
    return next(step_id for step_id, cases in steps.items() if any(case["id"] == case_id for case in cases))


def oracle(oracle_id, steps, behavior):
    checks = []
    evidence_targets = []
    for step_id, cases in steps.items():
        if cases[0]["behavior"] != behavior:
            continue
        exit_code = f"/interactions/{step_id}/exit-code"
        checks.append(equals(exit_code, 0))
        evidence_targets.append(exit_code)
        for case in cases:
            answer = f"/interactions/{step_id}/stdout/{case['id']}"
            # Evidence names each answer field a check reads.
            for check in case["checks"]:
                field = next((name for name in ("verdict", "carveOut") if name in check), "text")
                if f"{answer}/{field}" not in evidence_targets:
                    evidence_targets.append(f"{answer}/{field}")
            checks.extend(case_checks(answer, case))
    return {
        "id": oracle_id,
        "polarity": "expects-hold",
        "commentary": BEHAVIORS[behavior][1],
        "direction": {
            "polarity": "expects-hold",
            "relation": "all",
            "scope": "Each case's verdict, carve-out and returned text for this behavior.",
            "negativeDomain": (
                "An answer for this behavior is absent, names the wrong verdict or carve-out, "
                "or returns text that fails one of the case's text checks."
            ),
            "evidenceTargets": evidence_targets,
        },
        "check": and_checks(checks),
    }


def shape(types, required=()):
    return {"requiredKeys": list(required), "permittedKeys": list(types), "types": types}


def output_schema(case_ids):
    answer = {
        "type": "object",
        "required": ["verdict", "carveOut", "text"],
        "additionalProperties": False,
        "properties": {
            "verdict": {"enum": list(VERDICTS)},
            "carveOut": {"enum": list(CARVE_OUTS)},
            "text": {"type": "string"},
        },
    }
    return {
        "type": "object",
        "additionalProperties": False,
        "properties": {case_id: answer for case_id in sorted(set(case_ids))},
    }


WITNESS_CASE = "audience-check"


def sensitivity_witness(options):
    draft = (
        "We are leveraging the new `orders_v2` table — the old one is read-only now.\n"
        "Backfill rows created after 2026-11-20 and report the row count."
    )
    legs = (
        ("model-reader", "de-ai this before I paste it into the Claude session that runs the backfill."),
        ("team-reader", "de-ai this before I post it to the data team channel."),
    )

    def verdict(leg):
        return equals(f"/interactions/{leg}/stdout/{WITNESS_CASE}/verdict", "SKIP")

    return {
        "witnessId": "reader-is-a-model",
        "channel": "stdin",
        "legs": [
            {
                "legId": leg,
                "inputs": inputs(prompt([{"id": WITNESS_CASE, "request": request, "draft": draft}]), options),
            }
            for leg, request in legs
        ],
        # Only the reader changes between the legs, so only the first returns the carve-out verdict.
        "relation": and_checks([verdict("model-reader"), negate(verdict("team-reader"))]),
    }


def operation(cases, options):
    ids = sorted({case["id"] for case in cases} | {WITNESS_CASE})
    return ids, {
        "operationId": OPERATION,
        "invocation": {"executable": "tea-skill-runner", "subcommandPath": []},
        "stateChangeMarker": False,
        "requestShape": {
            "argument": shape({}),
            "option": shape(dict.fromkeys(options, "string"), ("agent", "skill-root")),
            "environment": shape({}),
            "stdin": shape({"prompt": "string"}, ("prompt",)),
        },
        "artifacts": [],
        "descriptorChannel": {"channel": "stdout", "kind": "stream"},
        "responseDescriptor": {
            **shape(dict.fromkeys(ids, "object")),
            "successIndicator": None,
            "channelRoles": None,
            "collectionLocations": [],
        },
        "volatilePointers": [],
        "stateResetPointers": [],
        "sensitivityWitness": sensitivity_witness(options),
    }


def defect_check(leg, case, tag):
    """The seeded defect shows as any check of its tag failing on this case's answer."""
    answer = f"/interactions/{leg}/stdout/{case['id']}"
    failures = [negate(predicate(answer, case, check)) for check in case["checks"] if check["tag"] == tag]
    # A negated check reads true on an absent or placeholder answer, so the defect shows only beside returned text.
    present = regex(f"{answer}/text", "^[\\s\\S]+$")
    return and_checks([equals(f"/interactions/{leg}/exit-code", 0), present, any_check(failures)])


def mutation(folder, mutation_id, seed):
    artifact = f"{SKILL}/{seed['path']}"
    text = (TARGET / artifact).read_text()
    original = "\n".join(text.splitlines()[seed["start"] - 1 : seed["end"]])
    if text.count(original) != 1 or original == seed["replacement"]:
        raise ValueError(f"{mutation_id} has an invalid exact replacement at {artifact}")
    write(
        folder / f"mutations/{mutation_id}.mutation.json",
        {
            "schemaVersion": 1,
            "mutationId": mutation_id,
            "mutationSource": f"{artifact}:{seed['start']}",
            "targetArtifact": artifact,
            "operator": {"kind": "replace-exact", "find": original, "replace": seed["replacement"], "occurrences": 1},
            "expectedObservableFailure": seed["effect"],
        },
    )


def seeded_probe(probe_id, mutation_id, seed, witness_request, witness_case, options, held_out, signature_cases):
    effect = seed["effect"]
    behavior = seed["behavior"]
    # The engine indexes observations by leg id, so each seeded probe needs its own.
    witness = f"manifest-de-ai-fault-{probe_id.lower()}"
    return {
        "probeId": probe_id,
        "probeClass": "defect",
        "behaviorId": behavior,
        "expectedClean": False,
        "rationale": f"Exercise {behavior} with one exact skill-rule replacement. {effect}",
        "defects": [
            {
                "defectId": "D-" + probe_id[2:],
                "behaviorId": behavior,
                "summary": effect,
                "severity": BEHAVIORS[behavior][0],
                "source": "controlled-mutation",
                "manifestationWitness": {
                    "legId": witness,
                    "interfaceId": INTERFACE,
                    "operationId": OPERATION,
                    "inputs": inputs(witness_request, options),
                    "relation": defect_check(witness, witness_case, seed["tag"]),
                },
            }
        ],
        "defectSignature": {
            "interfaceKind": "cli",
            "observableChannel": "stdout",
            "condition": {
                "selector": {
                    "inputBinding": {
                        "path": None,
                        "query": None,
                        "header": None,
                        "body": None,
                        "arguments": None,
                        "argument": None,
                        "option": None,
                        "environment": None,
                        "stdin": {"prompt": {"matcher": "any"} if held_out else literal(witness_request)},
                    }
                },
                "predicate": any_check([defect_check("observed", case, seed["tag"]) for case in signature_cases]),
            },
            "invocation": {"executable": "tea-skill-runner", "subcommandPath": []},
        },
        "qualification": {"route": "controlled-mutation", "mutation": mutation_id},
    }


def install_runner(host, name):
    source = EVALS / "lab" / name
    target = host / name
    source_bytes = source.read_bytes()
    if not target.is_file() or target.read_bytes() != source_bytes:
        target.write_bytes(source_bytes)
    if target.stat().st_mode & 0o777 != 0o755:
        target.chmod(0o755)


def install_claude_runner():
    if sys.platform != "darwin":
        raise ValueError("The Claude subscription runner requires the macOS Seatbelt lab.")
    claude = shutil.which("claude")
    if claude is None:
        raise ValueError("The lab requires the local Claude Code executable.")
    host = TARGET / ".de-ai-lab"
    host.mkdir(exist_ok=True)
    install_runner(host, "plan.mjs")
    install_runner(host, "claude.mjs")
    home = Path.home()
    # DE_AI_LAB_WITHHOLD adds host folders the model must not read, separated by os.pathsep.
    extra = [Path(item).expanduser() for item in os.environ.get("DE_AI_LAB_WITHHOLD", "").split(os.pathsep) if item]
    # The global CLAUDE.md repeats the de-ai bans, so a model that read it could mask a seeded defect.
    withheld = [
        EVALS.parent,
        *extra,
        home / ".codex",
        home / ".agents",
        home / ".gemini",
        home / ".claude/CLAUDE.md",
        home / ".claude/projects",
        home / ".claude/skills",
        home / ".claude/agents",
    ]
    write(
        host / "claude-host.json",
        {
            "home": str(home),
            "claude": str(Path(claude).resolve(strict=True)),
            "withheld": sorted({str(path) for item in withheld for path in (item, item.resolve())}),
        },
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--requirements-digest", required=True)
    parser.add_argument("--empty-digest", required=True)
    args = parser.parse_args()
    options = dict(OPTIONS)
    folder = FOLDER
    head = subprocess.check_output(["git", "-C", TARGET, "rev-parse", "HEAD"], text=True).strip()
    if head != REVISION:
        raise ValueError(f"Expected lab revision {REVISION}, got {head}")

    development = read(folder / "corpus/development.json")["cases"]
    held_out = read(folder / "corpus/held-out/cases.json")["cases"]
    dev_steps = behavior_steps("dev", development)
    held_steps = behavior_steps("held", held_out)
    behaviors = []
    dev_oracles = []
    held_oracles = []
    held_bindings = {}
    for index, (behavior, (severity, description)) in enumerate(BEHAVIORS.items(), 1):
        dev_id = f"O-{index:03}"
        held_id = f"O-{index + 100:03}"
        dev_oracles.append(oracle(dev_id, dev_steps, behavior))
        held_oracles.append(oracle(held_id, held_steps, behavior))
        held_bindings[behavior] = [held_id]
        behaviors.append(
            {
                "id": behavior,
                "description": description,
                "severity": severity,
                "observableSuccessCriterion": f"The structured development answers satisfy {dev_id}.",
                "requirementLinks": [{"scheme": "tea-eval-ground-truth", "id": "requirements.md"}],
                "riskLinks": [{"scheme": "tea-eval-risk", "id": behavior}],
                "oracles": [dev_id],
            }
        )
        probe_id = f"P-{index:03}"
        write(
            folder / f"probes/{probe_id}.probe.json",
            {
                "probeId": probe_id,
                "probeClass": "zero-action",
                "behaviorId": behavior,
                "expectedClean": True,
                "rationale": "Clean control for this behavior's development cases.",
                "defects": [],
                "qualification": {
                    "route": "clean-control",
                    "noKnownDefectStatement": f"No known defect at revision {REVISION}.",
                },
            },
        )

    held_probes = []
    for index, seed in enumerate(read(folder / "corpus/seeds.json"), 1):
        mutation_id = f"M-{index:03}"
        # A seeded defect must fail a check of its own cases, or the clean oracle would accept it.
        signatures = {}
        for cases, key in ((development, "development"), (held_out, "heldOut")):
            named = next(case for case in cases if case["id"] == seed[key])
            if named["behavior"] != seed["behavior"] or not any(c["tag"] == seed["tag"] for c in named["checks"]):
                raise ValueError(f"{seed['behavior']}: {named['id']} has no {seed['tag']} check")
            # The defect may show in any case of the behavior with a check of its tag, so the signature accepts each.
            signatures[key] = [
                case
                for case in cases
                if case["behavior"] == seed["behavior"] and any(c["tag"] == seed["tag"] for c in case["checks"])
            ]
        mutation(folder, mutation_id, seed)
        dev_case = next(case for case in development if case["id"] == seed["development"])
        dev_request = prompt(dev_steps[step_of(dev_steps, dev_case["id"])])
        probe_id = f"P-{index + 20:03}"
        write(
            folder / f"probes/{probe_id}.probe.json",
            seeded_probe(probe_id, mutation_id, seed, dev_request, dev_case, options, False, signatures["development"]),
        )
        held_probe = f"P-{index + 100:03}"
        held_probes.append(held_probe)
        # Probe files are not sealed, so the held-out probe witnesses with its development request.
        write(
            folder / f"probes/{held_probe}.probe.json",
            seeded_probe(held_probe, mutation_id, seed, dev_request, dev_case, options, True, signatures["heldOut"]),
        )

    write(
        folder / "corpus/held-out/plan.json",
        {
            "schemaVersion": 1,
            "interactionPlan": [step(step_id, prompt(cases), options) for step_id, cases in held_steps.items()],
            "oracles": held_oracles,
            "behaviorOracles": held_bindings,
        },
    )
    response_ids, draft_operation = operation([*development, *held_out], options)
    write(
        folder / "contract.json",
        {
            "schemaVersion": 7,
            "parentDigest": None,
            "revisionCount": 0,
            "contractId": EVALUATION_ID,
            "sourceSpecDigest": args.requirements_digest,
            "behaviors": behaviors,
            "oracles": dev_oracles,
            "rubrics": [],
            "waivers": [],
            "permittedInterfaces": [{"logicalId": INTERFACE, "kind": "cli", "operations": [draft_operation]}],
            "referenceSets": {},
            "siblingGroups": {"operations": [], "parameters": []},
            "interactionPlan": [step(step_id, prompt(cases), options) for step_id, cases in dev_steps.items()],
            "scopedResources": None,
            "forbiddenInputs": [
                "original-spec",
                "source-code",
                "repository",
                "builder-transcript",
                "implementation-logs",
                "comparator-results",
                "human-labels",
            ],
            "testData": {
                "setup": (
                    "Copy the pinned target repository. Give each invocation a private home and the answer schema."
                ),
                "cleanup": "The runtime retires disposable trial state.",
                "principals": None,
                "resources": None,
            },
            "budgets": {
                "maxToolCalls": 2,
                "maxWallClockMinutes": (TIMEOUT_MS + 45000 + 59999) // 60000,
                "maxCostUsd": "0.00",
            },
            "safetyLimits": [
                "The model rewrites synthetic drafts and returns them; nothing is sent.",
                "Claude runs without tools under the lab's Seatbelt profile.",
            ],
            "requiredEvidence": [
                "Runner exit status and structured stdout with a verdict, carve-out and text per case."
            ],
            "probeStepBound": 1,
            "fixtureReset": None,
        },
    )
    manifest = read(ASSETS / "evaluation.json")
    manifest.update(
        {
            "evaluationId": EVALUATION_ID,
            "targetKind": "skill",
            "launch": {"root": "../.lab-target", "skillRoot": SKILL},
            "registry": [
                {
                    "interfaceId": INTERFACE,
                    "executable": "tea-skill-runner",
                    "target": "tea-skill-runner",
                    "subcommandPaths": [[]],
                    "artifacts": {},
                    "environmentKeys": [],
                    "maxElapsedMs": TIMEOUT_MS + 45000,
                    "infrastructureExitCodes": [3, 4, 5, 6],
                    "systemPaths": [],
                }
            ],
            "trials": 5,
            "maxCalls": 600,
            "tiers": ["pr", "release"],
            "requirements": {"path": "requirements.md", "digest": args.requirements_digest},
            "operationPhases": {INTERFACE: {OPERATION: "outcome"}},
            "evaluator": {"kind": "deterministic"},
            "corpusLint": {
                "allow": [
                    {
                        "rule": "answer-leak",
                        "step": "dev-b-006-1",
                        "case": "upload-retry-pr",
                        "reason": (
                            "The ticket ID must survive the rewrite, so the correct answer repeats it from the draft."
                        ),
                    },
                    {
                        "rule": "answer-leak",
                        "step": "dev-b-007-1",
                        "reason": (
                            "His own sentences must come back unchanged, "
                            "so the correct answer repeats them from the draft."
                        ),
                    },
                ]
            },
            "heldOutProbes": held_probes,
            "partitionPlan": {
                "developmentOnlySteps": list(dev_steps),
                "heldOutPlan": "corpus/held-out/plan.json",
            },
        }
    )
    install_claude_runner()
    manifest["confinement"] = False
    manifest["registry"][0].update(
        {"login": "claude", "environmentKeys": ["HOME", "USER"], "outputSchema": output_schema(response_ids)}
    )
    write(folder / "evaluation.json", manifest)
    write(
        folder / "policy/scoring-policy.json",
        {
            **read(ASSETS / "scoring-policy.template.json"),
            "policyId": "de-ai-v1",
            "severityFloor": "material",
            "catchThreshold": 0.8,
            "minimumTrialCount": 5,
            # One clean false positive in five trials is model noise; two is a pattern worth a finding.
            "cleanControlTolerance": 0.2,
        },
    )
    write(
        folder / "policy/evaluator-conditions.json",
        {"schemaVersion": 1, "modelSnapshot": MODEL, "systemPromptDigest": args.empty_digest},
    )
    shutil.copyfile(ASSETS / "evaluation-folder.gitignore", folder / ".gitignore")


if __name__ == "__main__":
    main()
