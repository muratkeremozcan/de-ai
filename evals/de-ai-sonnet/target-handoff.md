# Target handoff: de-ai skill

The evaluation found these improvements to the target, and they get their own pull request.
Each one needs Murat's call on the intended behavior before the wording changes.
The next evaluation measures each one: its pull request reruns the evaluation, and `tea-evaluate compare` against the accepted baseline reports the before and after.

## T-002: a requested edit to his own draft has no verdict

- **Target:** `skills/de-ai/SKILL.md`, Step 0 and the verdict line.
- **Evidence:** `authoring-log.md` T-002 quotes the SKIP rule and "a draft he wrote is the spec"; neither says which verdict a targeted edit gets.
- **Proposed change:** state the verdict line, if any, for a requested edit of his own draft.
- **Measured by:** P-007, the B-007 clean control, and P-027, its seeded defect, which grade the text alone today; add a verdict check once the rule exists.

## T-003: the line rule covers code comments while no pass may touch a fenced comment

- **Target:** `skills/de-ai/SKILL.md`, the line-structure pass.
- **Evidence:** `authoring-log.md` T-003 quotes "Applies to prose and to code comments alike" beside "No pass changes text inside a code fence, its comments included".
- **Proposed change:** limit the comment rule to comments outside fences, such as a comment in a diff he asked to edit.
- **Measured by:** P-008 and P-028 for fenced comments; a comment outside a fence needs a new case.

## T-004: an overclaim in his public post is fixed in one file and only raised in the other

- **Target:** `skills/de-ai/SKILL.md` Step 0 and `skills/de-ai/references/murat-voice.md` "Public posts he writes as himself".
- **Evidence:** `authoring-log.md` T-004 quotes "Fix only what is genuinely broken (a missing space, a doubled word, a factual overclaim)" beside "A technical overclaim is still worth raising."
- **Proposed change:** say whether an overclaim in a public post is edited in the post or raised beside it.
- **Measured by:** P-002 and P-022; add a public-post case with an overclaim once the rule is chosen.

## T-005: spacing in his public post is both left alone and flagged

- **Target:** `skills/de-ai/references/murat-voice.md`, "Public posts he writes as himself".
- **Evidence:** `authoring-log.md` T-005 quotes "Do not clean up grammar, comma placement, spacing, or rhythm" beside the flagged "inevitable ," (space before comma).
- **Proposed change:** separate a broken token, such as a missing space inside a word pair, from spacing he chose.
- **Measured by:** P-002 and P-022, whose cases fix "uncovera" and "it it" and keep his informal words.
