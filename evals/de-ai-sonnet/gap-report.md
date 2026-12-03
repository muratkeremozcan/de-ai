# Gap report: de-ai skill

## Evaluation brief

- **What was tested:** the de-ai skill through `tea-skill-runner`, with Claude Sonnet 5.5 at medium effort and tools disabled, on nine behaviors: the two carve-outs (B-001, B-002), the antithesis fix (B-003), dash connectors and line structure (B-004), keeping facts and hedges (B-005), PR body rules (B-006), editing only what he asked in his own draft (B-007), leaving code fences alone (B-008), and pruning model drafts while leaving tight text `CLEAN` (B-009).
- **Verdict:** CONCERNS on both partitions; no probe failed.
- **Why CONCERNS:** the verdict basis is the two declined coverage gaps, `success-indicator-separation` and `malformed-input` (G-001, G-002).
- **Caught:** development P-021 to P-029 each caught 5 of 5; held-out P-101 to P-109 each caught 5 of 5 (`gap-view.json`).
  The `defect` floor of 1 reads `meets` on both partitions.
- **Clean controls:** P-001 to P-009 passed 5 of 5 each, with no false positive.
- **Target change:** the evaluation found that a draft with no tells and several sentences on one line came back `CLEAN` and unchanged (T-006).
  `SKILL.md` now defines `CLEAN` with the line rule and runs the line pass on every draft (T-001, T-006, commit `89d8ff3`).
- **Limits:** the oracles read the returned text only, so the markdown fence around a PR body, the cut list and the `n` in `FIXED (n)` are unmeasured.
  The `cto-filter` layer mode and trigger selection are out of scope.
  Five trials per arm, the policy minimum.
- **Next step:** T-002 to T-005 need Murat's call on the intended wording and go to a separate pull request (`target-handoff.md`).
- **Links:** development run `20261203T010601078Z-4de5903a`, score `20261203T011811923Z-9d112786` (the accepted baseline); held-out run `20261203T005617158Z-e95d874f`, score `20261203T010326534Z-e9dfc032`; `ci/evaluation-ci-plan.json`.

## What the target got wrong

- **T-001:** a draft with bloat and no tells had no verdict, since `CLEAN` required nothing worth cutting and `FIXED` counted tells.
- **T-002:** a requested edit to his own draft has no stated verdict.
- **T-003:** the line rule covers code comments while no pass may change a fenced comment.
- **T-004:** an overclaim in his public post is fixed by `SKILL.md` and only raised by `murat-voice.md`.
- **T-005:** spacing in his public post is both left alone and flagged as broken.
- **T-006:** a draft with no tells and several sentences on one line came back `CLEAN` and unchanged, twice in a row; in one of those calls a `FIXED` rewrite also kept three sentences on one line.

## Improvement opportunities

| Finding | Source | Evidence | Target artifact | Proposed change | Disposition |
| --- | --- | --- | --- | --- | --- |
| T-001 | authoring (B-009, material) | `authoring-log.md` T-001 | `skills/de-ai/SKILL.md` | Say which verdict a bloat-only rewrite gets and what n counts. | this PR |
| T-002 | authoring (B-007, low) | `authoring-log.md` T-002 | `skills/de-ai/SKILL.md` | State the verdict for a targeted edit of his own draft. | new PR: `target-handoff.md` |
| T-003 | authoring (B-008, low) | `authoring-log.md` T-003 | `skills/de-ai/SKILL.md` | Limit the comment rule to comments outside fences. | new PR: `target-handoff.md` |
| T-004 | authoring (B-002, material) | `authoring-log.md` T-004 | `skills/de-ai/SKILL.md` | Say whether a public-post overclaim is edited or raised. | new PR: `target-handoff.md` |
| T-005 | authoring (B-002, low) | `authoring-log.md` T-005 | `skills/de-ai/references/murat-voice.md` | Separate a broken token from spacing he chose. | new PR: `target-handoff.md` |
| T-006 | clean-control failure (B-004, material) | run `20261203T002814480Z-e63e8de0`, P-024 `baseline-pass` | `skills/de-ai/SKILL.md` | Require one sentence per line for `CLEAN` and run the line pass on every draft. | this PR |

T-001 and T-006 were decided before the development run, because T-006 broke a seeded probe's clean arm, which `run --before-state` cannot cover, so no development run could finish without the fix.
Both findings sit in the same verdict lines.

## Net improvements

- **T-006:** P-024's clean arm failed 2 of 2 qualification attempts before the change (run `20261203T002814480Z-e63e8de0`).
  After it, P-004 passed 5 of 5 and P-024 was caught 5 of 5 in development run `20261203T010601078Z-4de5903a`, and P-104 was caught 5 of 5 in held-out run `20261203T005617158Z-e95d874f`.
- **T-001:** no scored run exists from before the change.
  After it, P-009 passed 5 of 5, P-029 was caught 5 of 5 and P-109 was caught 5 of 5 in the same runs.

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

## Held-out results

Score `20261203T010326534Z-e9dfc032`, from `gap-view.json`:

| Probe | Class | Caught | Caught count | Valid count |
| --- | --- | --- | --- | --- |
| P-101 | defect | true | 5 | 5 |
| P-102 | defect | true | 5 | 5 |
| P-103 | defect | true | 5 | 5 |
| P-104 | defect | true | 5 | 5 |
| P-105 | defect | true | 5 | 5 |
| P-106 | defect | true | 5 | 5 |
| P-107 | defect | true | 5 | 5 |
| P-108 | defect | true | 5 | 5 |
| P-109 | defect | true | 5 | 5 |

## Cost

419 target calls of the 600 approved: 216 for authoring checks and the first scored development run, 91 for held-out, and 112 for a development rerun on the final corpus.
Held-out case edits after the first development run changed the corpus digest, so its baseline read as stale; the rerun scored the same (P-001 to P-009 passed 5 of 5, P-021 to P-029 caught 5 of 5) and is the accepted baseline.
The subscription login reports a nominal $0.086 per call; the real charge is the Claude subscription.
