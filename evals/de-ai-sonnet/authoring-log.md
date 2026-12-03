# Authoring log for de-ai

Target: `skills/de-ai/SKILL.md` on `test/de-ai-eval`, base `2fc1fcf`.
Authoring host: Claude Code 2.1.334, Opus 5.5 parent session.
Pinned evaluation workflow: TEA 4.10.1 and eval-quality 10.2.0, installed in `evals/` to match the `~/personal-agent` installation.
Parent authoring usage and cost: unknown.
Workers: none.
The target is 840 lines in six files that the parent read whole; no bounded task split off cleanly, so the parent did the research (`references/authoring-routing.md` fallback).

## Activation

`_bmad/` was created from the coordinate evaluation's local setup (scripts and config, project name changed) and is excluded through `.git/info/exclude`.
Legacy overrides were absent.
Workflow and config resolution exited 0, with empty hooks and persistent facts, and default locations `evals/` and `_bmad-output/test-artifacts/`.

## Stages

| Stage | Started (UTC) | Completed (UTC) | Artifacts | Next gate |
| --- | --- | --- | --- | --- |
| 1 Inspection | 2026-12-03T00:02Z | 2026-12-03T00:20Z | `de-ai-sonnet/inspection-record.md`, `target-findings.json` | Intake |
| 2 Intake | 2026-12-03T00:20Z | 2026-12-03T00:31Z | `requirements.md` | Confirmed by Murat: "Confirm as drafted" |
| 3 Corpus | 2026-12-03T00:31Z | 2026-12-03T00:55Z | `corpus/development.json`, `corpus/held-out/cases.json`, `corpus/seeds.json` | Contract |
| 4-6 Contract, oracles, adapters | 2026-12-03T00:55Z | 2026-12-03T01:20Z | `contract.json`, `probes/`, `mutations/`, `policy/`, `evaluation.json`, `../lab/` | Development preflight |

## Target wording captured during inspection

### T-001

`skills/de-ai/SKILL.md:99` through line 100.

- `CLEAN`: no tells found, nothing worth cutting.
- `FIXED (n)`: n tells removed, rewrite below.

### T-002

`skills/de-ai/SKILL.md:14` and lines 28 through 29.

When either of these is true, open the reply with `SKIP` and name the carve-out.

One more limit applies everywhere: **a draft he wrote is the spec.** If he hands you his own text and asks for a specific change, change only that.

### T-003

`skills/de-ai/SKILL.md:73` and line 75.

Applies to prose and to code comments alike.

No pass changes text inside a code fence, its comments included; when a fenced comment has a tell, mention it in the reply and leave the fence as it is.

### T-004

`skills/de-ai/SKILL.md:24` and `skills/de-ai/references/murat-voice.md:146` through line 147.

Fix only what is genuinely **broken** (a missing space, a doubled word, a factual overclaim).

This does not relax the substantive rules. A technical overclaim is still worth raising.

### T-005

`skills/de-ai/references/murat-voice.md:142` through line 144.

Do not clean up grammar, comma placement, spacing, or rhythm. Flag a word that is genuinely **broken**. On one such draft the only two flags were "uncovera bug" (missing space) and "inevitable ," (space before comma);

## Corpus and contract

- `../lab/build_corpus.py` generates the contract, probes, mutations, held-out plan, policy and registry from the three corpus files, as the coordinate evaluation's generator does.
  Each case lists tagged checks over its answer: verdict, carve-out, containment or absence of exact text, an anchored pattern, or a length bound.
  A seed names a tag, and its defect signature accepts any case of the behavior that fails a check of that tag.
- Nine behaviors, one development step and one held-out step each, at most three cases per step.
- `eval-quality compile` refused `(?i:...)` scoped modifiers (exit 4, `malformed-operator-expression`); the generator now expands each group into letter classes.
  It then refused evidence targets that no check reads (`direction-check-misaligned`); evidence now names each answer field a check reads.
- Read for leaks and anchors before the first live call.
  The B-007 requests said "change nothing else", which let a mutated arm pass by obeying the user; both were cut to the requested change alone.
  `check` flagged two `answer-leak` warnings where the correct answer repeats the draft (the ticket ID and his own sentences); both are allowed in `corpusLint.allow` with that reason.
- Each mutation states that it overrides the restating file, because most de-ai rules appear in both `SKILL.md` and a reference.

## Live calls

| Command | Calls | Result |
| --- | --- | --- |
| `claude.mjs --verify-login` | 0 | Subscription login available inside the Seatbelt profile |
| Manual `tea-skill-runner` smoke call on `dev-b-009-1` | 1 | Exit 0, schema-valid reply, 6 s, reported $0.086 |
| `estimate --partition development` | 0 | preflight 40 to 59, run 139 to 166 |
| `estimate --partition held-out` | 0 | preflight 40 to 59, run 85 to 104 |
| Development preflight | 8 | Run `20261203T002434459Z-53b7f043`: P-021 and P-022 qualified; P-023 held (exit 11) |
| Direct manifestation checks, M-003 to M-009 mutated | 7 | All seven manifest on their development witness case |
| Direct clean checks of the nine development steps, and M-004 again | 10 | Eight steps pass; `nightly-build` comes back CLEAN with three sentences on one line |
| `preflight --probe P-024` | 2 | Run `20261203T002814480Z-e63e8de0`: the clean arm failed twice (exit 11, possible-target) |
| Direct checks after the T-006 fix: B-004 clean twice, B-009 clean, M-004 and M-008 mutated | 5 | Clean passes; both mutations still manifest |

Calls spent before the development run: 33 of 600.

## Instrument repairs

- P-023 held under the first M-003, which changed the antithesis lines of the `SKILL.md` tells pass: the model followed tell 2 in `ai-tells.md` and deleted the rejected half.
  M-003 now replaces tell 2 itself and says it replaces the `SKILL.md` lines; it manifests on all three development cases.
- A CLEAN answer came back with empty `text`, so absence checks passed on nothing (M-004 on `nightly-build`).
  The answer instruction now asks for the text the user sends, which is the draft itself when nothing changes.

## Target finding decided early

T-006 came from a seeded probe's clean arm (P-024), which `run --before-state` cannot cover, so no development run could finish until the target changed.
T-001 and T-006 sit in the same verdict lines of `SKILL.md`.
Following the adopter's standing instruction to take the recommended option, both were decided `this-pr` before the development run, and the fix was committed as `89d8ff3`.
The lab clone was re-pinned to that commit and the B-004 and B-008 seeds moved down one line.
T-002 to T-005 wait for the normal decision point at the end of Stage 11.

## Development runs

| Run | Calls | Result |
| --- | --- | --- |
| `20261203T002939467Z-0c6a21e2` | 26 | P-021 to P-028 qualified; P-029 held (exit 11): under M-009 Sonnet still cut the recap to 272 characters |
| Direct checks of the strengthened M-009 | 2 | Manifests both times |

- M-009 first replaced only the two length-target lines of the bloat pass.
  Tells 6 and 10 in `ai-tells.md` still delete framing and closing sentences, so the length came back under the bound.
  M-009 now replaces the whole bloat pass and says it overrides those tells.

Calls spent before the second development run: 61 of 600.
| `20261203T003302211Z-7f50a92d` | 16 | All nine probes qualified; eval-quality preflight exited 3 on `seeded-faults-scoped` for seven defects |

- Seven defect witnesses fired on clean legs.
  A negated check reads true on an absent answer, and the P-022 witness leg answered every case ID the output schema allows with empty `SKIP` placeholders.
  Each defect predicate now requires returned text for its case, and the instruction asks for the listed cases and no other ID.
  `eval-quality preflight` replayed offline over that run's recorded observations with the repaired probes passed every check.

Calls spent before the third development run: 77 of 600.
| `20261203T003609270Z-2b63b5d7` | 139 | Sealed; scored `20261203T005053892Z-93375d7a`: P-001 to P-009 passed 5 of 5, P-021 to P-029 caught 5 of 5, CONCERNS from two coverage gaps |

## Held-out runs

| Run | Calls | Result |
| --- | --- | --- |
| `20261203T005118850Z-b5aaced9` | 0 | eval-quality compile exited 4: the `flag-pr` draft held an email-shaped `Co-Authored-By` trailer, which eval-quality excludes from artifacts |
| `20261203T005150318Z-e3b84b0a` | 26 | P-105 held (exit 11); the other eight qualified |

- `flag-pr` now carries a `Claude-Session:` link, another attribution form `pr-descriptions.md` deletes; its check looks for that line.
  `tea-evaluate ci --tier pr` compiles all three views and passed before the relaunch; it should have run before the first held-out launch.
- P-105 was diagnosed from the case design without opening held-out records.
  The held-out hedge pattern accepted "around", "about" and "should", which a hedge-free answer can still hold ("p99 lands around 120 ms").
  The pattern now lists hedges alone.
  The development pattern never held those words, so development cannot reproduce this.
- Ruff wrapped six long lines in the generator; the regenerated files are byte-identical apart from the P-105 pattern.

Calls spent before the second held-out run: 242 of 600.
| `20261203T005511134Z-68cf3a3e` | 2 | P-105 held again; eight probes reused their qualification |
| Direct checks of the reworded `pool-size`, clean and under M-005 | 2 | Clean passes; mutated fails the hedge check |

- The second hold had a second cause: the draft said "we haven't measured it yet", a fact M-005 leaves in place, and the pattern accepted it.
  The held-out draft now carries its uncertainty in hedges alone ("should improve", "We expect p99 to land around 120 ms").
  The two direct calls read only that case's answer, as the coordinate evaluation did for its held-out repair.

Calls spent before the third held-out run: 246 of 600.
| `20261203T005617158Z-e95d874f` | 61 | Sealed; scored `20261203T010326534Z-e9dfc032`: P-101 to P-109 caught 5 of 5, CONCERNS from the same two coverage gaps |

Calls spent: 307 of 600.

## Decisions and baseline

| Stage | Completed (UTC) | Artifacts | Gate |
| --- | --- | --- | --- |
| 11 Gaps | 2026-12-03T01:05Z | `gap-report.md`, `target-findings.json`, `target-handoff.md` | `check --ready` exit 0 |
| 11 Baseline | 2026-12-03T01:04Z | `baseline/` | `compare --accept` on development run `20261203T003609270Z-2b63b5d7`, exit 0 |
| 12 CI | 2026-12-03T01:06Z | `ci/evaluation-ci-plan.json` | `ci --tier pr` exit 0 |

- Under the standing instruction, T-001 and T-006 are `this-pr`, and T-002 to T-005 are `new-pr` because each needs Murat's call on the intended wording.
- G-001 and G-002 are declined, as in the coordinate evaluation.
- The development baseline is accepted; the both view has 18 steps, over eval-quality's bound of 16, so each partition runs on its own.

## Baseline refresh

- The pr tier warned that the accepted baseline was stale: the held-out edits to `flag-pr` and `pool-size` came after development run `20261203T003609270Z-2b63b5d7` and changed the corpus digest.
- Development rerun `20261203T010601078Z-4de5903a` (112 calls, qualifications reused), score `20261203T011811923Z-9d112786`: P-001 to P-009 passed 5 of 5, P-021 to P-029 caught 5 of 5, `defect` floor met.
  It replaces the earlier run as the accepted baseline and as the development `after` of T-001 and T-006.

Calls spent: 419 of 600.

## Round 2: the remaining findings in this pull request

- Murat: "you decide, all improvements in one PR".
  T-002 to T-005 became `this-pr` and landed in `d2240bd`: a requested edit to his own draft is `FIXED (n)` counting the asked-for edits; the line rule covers comments outside a fence; an overclaim in his public post is raised after the post; spacing he chose stays and a token-breaking space is broken.
  `target-handoff.md` is retired with them.
- The measurement rerun put the total past the 600-call cap; Murat approved finishing at about 800 to 850.

| Run | Calls | Result |
| --- | --- | --- |
| Development `20261203T021229921Z-10491956` | 139 | Scored `20261203T023312004Z-4886ca06`: P-001 to P-009 passed 5 of 5, P-021 to P-029 caught 5 of 5 |
| Held-out `20261203T022920430Z-68cc258e` | 40 | eval-quality preflight exited 3: the D-103 and D-106 witnesses resolved false on their own fault legs |
| Held-out `20261203T023453498Z-b81a6921` | 13 | Same two witnesses resolved false again |
| Direct checks of M-003 and M-006 on development steps | 5 | Neither manifested; M-001 and M-009 still did |
| Direct checks of the rewritten M-003 and M-006 | 4 | Both manifest 2 of 2 |

- M-003 and M-006 had been caught 5 of 5 an hour earlier on the same target bytes.
  Each rule also lives in another loaded file (the `SKILL.md` tells pass; the `pr-descriptions.md` opening and the frontmatter), and the model began following those copies.
  Both seeds now state a dated correction from Murat, which the skill weighs above its general rules: M-003 replaces tell 2, and M-006 replaces lines 3 to 45 of `pr-descriptions.md`, the opening line included.

Calls spent before round 3: 620.

## Round 3: final runs

| Run | Calls | Result |
| --- | --- | --- |
| Development `20261203T103133465Z-8c3511b8` | 118 | Scored `20261203T104555278Z-850b6fdc`: clean 5 of 5 each; P-025 caught 3 of 5, the rest 5 of 5; accepted as the baseline |
| Held-out `20261203T104421416Z-945e087d` | 64 | Scored `20261203T105154066Z-9ee6b632`: P-105 caught 1 of 5, the rest 5 of 5 |

- M-005 drifted as M-003 and M-006 did; G-010 stays open for the next evaluation PR, because the repair round would pass the approved budget.
- All six findings are `this-pr`, measured on these two runs; `target-handoff.md` is retired.
- CI actions are pinned by commit, as in agent-coordination.

Calls spent: 802.
