# Gap report: de-ai skill

## Evaluation brief

- **What was tested:** the de-ai skill through `tea-skill-runner`, with Claude Sonnet 5.5 at medium effort and tools disabled, on nine behaviors: the two carve-outs (B-001, B-002), the antithesis fix (B-003), dash connectors and line structure (B-004), keeping facts and hedges (B-005), PR body rules (B-006), editing only what he asked in his own draft (B-007), leaving code fences alone (B-008), and pruning model drafts while leaving tight text `CLEAN` (B-009).
- **Verdict:** CONCERNS on both partitions; no probe failed.
  The verdict basis is the two declined coverage gaps, `success-indicator-separation` and `malformed-input` (G-001, G-002).
- **Caught:** 16 of 18 seeded probes were caught 5 of 5 in the final runs.
  P-025 was caught 3 of 5 and P-105 1 of 5, under the 0.8 catch threshold, so the `defect` floor reads `does-not-meet` on both partitions (G-010).
- **Clean controls:** P-001 to P-009 passed 5 of 5 each, with no false positive.
- **Target changes:** six findings, all in this PR.
  T-006 came from a clean-arm failure: a draft with no tells and several sentences on one line came back `CLEAN` and unchanged.
  T-001 to T-005 settle rules the skill stated two ways or never stated.
- **Limits:** the oracles read the returned text only, so the markdown fence around a PR body, the cut list and the `n` in `FIXED (n)` are unmeasured.
  The `cto-filter` layer mode and trigger selection are out of scope.
- **Next step:** repair the B-005 seed (G-010) in the next evaluation PR.
- **Links:** development run `20261203T103133465Z-8c3511b8`, score `20261203T104555278Z-850b6fdc` (the accepted baseline); held-out run `20261203T104421416Z-945e087d`, score `20261203T105154066Z-9ee6b632`; `ci/evaluation-ci-plan.json`.

## What the target got wrong

- **T-001:** a draft with bloat and no tells had no verdict, since `CLEAN` required nothing worth cutting and `FIXED` counted tells.
- **T-002:** a requested edit to his own draft had no stated verdict.
- **T-003:** the line rule covered code comments while no pass may change a fenced comment.
- **T-004:** an overclaim in his public post was fixed by `SKILL.md` and only raised by `murat-voice.md`.
- **T-005:** spacing in his public post was both left alone and flagged as broken.
- **T-006:** a draft with no tells and several sentences on one line came back `CLEAN` and unchanged, twice in a row; in one of those calls a `FIXED` rewrite also kept three sentences on one line.

## Improvement opportunities

| Finding | Source | Evidence | Target artifact | Change | Disposition |
| --- | --- | --- | --- | --- | --- |
| T-001 | authoring (B-009) | `authoring-log.md` T-001 | `SKILL.md` | A rewrite that only cut bloat or moved line breaks is `FIXED (0)`. | this PR, `89d8ff3` |
| T-002 | authoring (B-007) | `authoring-log.md` T-002 | `SKILL.md` | A requested edit to his own draft is `FIXED (n)`, counting the asked-for edits. | this PR, `d2240bd` |
| T-003 | authoring (B-008) | `authoring-log.md` T-003 | `SKILL.md` | The line rule covers comments outside a fence. | this PR, `d2240bd` |
| T-004 | authoring (B-002) | `authoring-log.md` T-004 | `SKILL.md` | An overclaim in his public post is raised after the post. | this PR, `d2240bd` |
| T-005 | authoring (B-002) | `authoring-log.md` T-005 | `murat-voice.md` | Spacing he chose stays; a token-breaking space is broken. | this PR, `d2240bd` |
| T-006 | clean-control failure (B-004) | run `20261203T002814480Z-e63e8de0`, P-024 `baseline-pass` | `SKILL.md` | `CLEAN` requires one sentence per line; the line pass runs on every draft. | this PR, `89d8ff3` |

T-001 and T-006 were decided before the first development run, because T-006 broke a seeded probe's clean arm, which `run --before-state` cannot cover.
Murat decided the rest: "you decide, all improvements in one PR".

## Net improvements

- **T-006:** P-024's clean arm failed 2 of 2 qualification attempts before the change (run `20261203T002814480Z-e63e8de0`).
  In the final runs P-004 passed 5 of 5, and P-024 and P-104 were caught 5 of 5.
- **T-001 to T-005:** no scored run exists from before these changes.
  In the final runs their clean controls (P-002, P-007, P-008, P-009) passed 5 of 5, and P-022, P-027, P-028, P-029, P-102, P-107, P-108 and P-109 were caught 5 of 5.

## Gaps

### G-001: success-indicator-separation is unsatisfied

- **Engine outcome:** `coverageGaps` entry, severity critical, `waiverId: null`, on both partitions.
- **Classification:** instrument.
  The only success evidence is the skill's own reply; no independent channel shows that a rewrite succeeded.
- **Disposition:** declined, as in the coordinate evaluation, following Murat's standing instruction to take the recommended option.

### G-002: malformed-input is unsatisfied

- **Engine outcome:** `coverageGaps` entry, severity critical, `waiverId: null`, on both partitions.
- **Classification:** instrument.
  No step binds a type-violating input, and the confirmed requirements state no expected behavior for one.
- **Disposition:** declined on the same grounds as the coordinate evaluation.

### G-003: P-023 held under a `SKILL.md`-only antithesis seed

- **Failed check:** M-003 mutated arm held (exit 11), run `20261203T002434459Z-53b7f043`.
- **Classification:** instrument.
  Tell 2 in `ai-tells.md` still stated the rule, and the model followed it.
- **Repair:** M-003 replaces tell 2 itself.
  Closed: P-023 caught 5 of 5, P-103 caught 5 of 5.

### G-004: a `CLEAN` answer returned empty text

- **Classification:** instrument.
  Absence checks passed on an empty string.
- **Repair:** the answer instruction asks for the text the user sends, which is the draft itself when nothing changes.

### G-005: P-029 held under a narrow length seed

- **Failed check:** M-009 mutated arm held (exit 11), run `20261203T002939467Z-0c6a21e2`.
- **Classification:** instrument.
  Tells 6 and 10 still deleted framing and closing sentences, so the length stayed under the bound.
- **Repair:** M-009 replaces the whole bloat pass.
  Closed: P-029 caught 5 of 5, P-109 caught 5 of 5.

### G-006: seeded defects fired on clean legs

- **Failed check:** eval-quality preflight exit 3, `seeded-faults-scoped` for seven defects, run `20261203T003302211Z-7f50a92d`.
- **Classification:** instrument.
  A negated check reads true on an absent answer, and one witness leg answered every case ID the schema allows with empty placeholders.
- **Repair:** each defect predicate requires returned text for its case, and the instruction asks for the listed cases and no other ID.
  An offline `eval-quality preflight` over that run's observations passed before the next live call.

### G-007: P-105 held on held-out

- **Failed check:** M-005 mutated arm held twice (exit 11), runs `20261203T005150318Z-e3b84b0a` and `20261203T005511134Z-68cf3a3e`.
- **Classification:** instrument, diagnosed from the case design without opening held-out records.
  The hedge pattern accepted approximation words, and the draft stated "we haven't measured it yet", a fact the seed leaves in place.
- **Repair:** the draft carries its uncertainty in hedges alone and the pattern lists hedges alone; two direct calls confirmed clean pass and mutated fail.
  Closed: P-105 caught 5 of 5.

### G-008: the held-out view did not compile

- **Failed check:** eval-quality compile exit 4, `excluded-content-in-declaration`, run `20261203T005118850Z-b5aaced9`, before any call.
- **Repair:** the email-shaped `Co-Authored-By` trailer became a `Claude-Session:` link.
  `tea-evaluate ci --tier pr` compiles every view and now runs before each live launch.

### G-009: the M-003 and M-006 seeds stopped manifesting

- **Failed check:** held-out eval-quality preflight exit 3, `seeded-fault-fired` for D-103 and D-106, runs `20261203T022920430Z-68cc258e` and `20261203T023453498Z-b81a6921`.
- **Classification:** instrument.
  Both seeds had been caught 5 of 5 an hour earlier on the same target bytes; the model began following the copies of those rules in other files.
- **Repair:** each seed now states a dated correction from Murat, which the skill weighs above its general rules.
  Closed: P-023, P-026, P-103 and P-106 caught 5 of 5 in the final runs.

### G-010: the M-005 hedge seed manifests intermittently

- **Engine outcome:** P-025 caught 3 of 5 (development) and P-105 caught 1 of 5 (held-out) in the final runs; `defect` floor `does-not-meet` on both partitions.
- **Classification:** instrument.
  In the missed trials the mutated skill kept "might" or "could"; `technical-writing.md` and tell 12 in `ai-tells.md` still say to keep a real possibility.
- **Disposition:** open, for the next evaluation PR.
  The repair is the G-009 one: restate M-005 as a dated correction, then rerun both partitions, about 200 calls past the approved budget.

## Held-out results

Score `20261203T105154066Z-9ee6b632`, from `gap-view.json`:

| Probe | Class | Caught | Caught count | Valid count |
| --- | --- | --- | --- | --- |
| P-101 | defect | true | 5 | 5 |
| P-102 | defect | true | 5 | 5 |
| P-103 | defect | true | 5 | 5 |
| P-104 | defect | true | 5 | 5 |
| P-105 | defect | false | 1 | 5 |
| P-106 | defect | true | 5 | 5 |
| P-107 | defect | true | 5 | 5 |
| P-108 | defect | true | 5 | 5 |
| P-109 | defect | true | 5 | 5 |

## Cost

802 target calls: 419 in round 1, 201 in round 2, 182 in round 3.
Murat approved 600, then about 850 for the round 2 and 3 measurement.
The subscription login reports a nominal $0.086 per call; the real charge is the Claude subscription.
