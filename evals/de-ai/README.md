# bmad-eval runs for de-ai

These runs used `bmad-eval` on 2026-12-03, after the TEA evaluation in `evals/de-ai-sonnet/`.
Each case ran through the Claude CLI with Opus 5.5 in a clean room with the skill installed.
The skill loaded and read its references through tools, which the TEA run (tools off) did not exercise.
Sonnet graders scored each reply against its rubric under `references/grader.md` of `bmad-eval`.

## Files

- `build_cases.py` builds `cases.json` from the TEA corpus and adds the checks and cases TEA did not cover.
  Rubric lines tagged `[contract]` check de-ai's reply format, so a bare model cannot pass them by design.
- `triggers.json` holds 27 trigger queries: the 16 earlier ones and 11 near misses.
- `../suites/de-ai-routing/` holds routing queries run with every installed skill present.
  `trigger-matrix-heldout.json` was written before the description change and never used to shape it.

## Results

All results use 3 runs per case or query.

| Mode | Before | After |
| --- | --- | --- |
| Baseline, `[behavior]` checks | bare model 177/276 (64%) | skill 267/276 (97%) |
| Routing with all skills installed | 12/14 | 14/14 |
| Routing, held-out queries | 5/8 | 8/8 |
| Trigger, de-ai alone | 27/27 | 27/27 |
| Variant, fidelity check on 10 cases | prior skill 14/24 | with the fidelity lines 21/24 |
| Variant, antithesis cases | round-1 skill 17/21 runs fully passing | with the kept-clause line 20/21 |

## What changed in the skill

- **Description.** With 62 skills installed, de-ai never loaded for a commit message cleanup, "cut the fluff" on an email, "tidy up my commit msg" or "shorten this email to my landlord".
  It now names commit messages and the clean-up, trim and shorten asks.
- **Fidelity.** 8 of the skill's 10 baseline failures were small invented or lost details: "the latest invoice", "live" for "migrated", a dropped "Closes" or "for checkout".
  `SKILL.md` now names both kinds of drift in its final comparison.
- **Antithesis.** Deleting the rejected half led the model to sharpen the kept half with facts the draft never gave.
  `SKILL.md` now says the kept clause stays in the writer's words.

## Open findings

- Two replies kept drafting chatter, "Hmm, wait" and "Wait...", followed by a second rewrite (commit-msg and strict-tz-rollout, 1 run in 3 each).
- Five cases pass for the bare model as well as for the skill: `manager-note`, `login-loop`, `jest-change`, `pool-size` and `layer-mode`.
  They guard against regressions and show nothing the skill adds over the bare model.
- The fidelity check is the graders' judgment and does most of the discriminating; the regex checks pass any rewrite that drops the rejected half.
- In trigger mode an agent can read the staged skill file with `cat` and fire the canary on an unrelated query (the date parser query, 1 run in 3).

## Rerun

The harness is recorded in `_bmad/custom/bmad-eval.user.toml`.
It needs `--strict-mcp-config` and `ENABLE_CLAUDEAI_MCP_SERVERS=false`; without them a run reached the maintainer's Gmail through the claude.ai connectors.

```bash
python3 evals/de-ai/build_cases.py
uv run ~/.claude/skills/bmad-eval/scripts/run_evals.py --cases evals/de-ai/cases.json --skill-path skills/de-ai --mode baseline --runs 3
uv run ~/.claude/skills/bmad-eval/scripts/run_triggers.py --skill-path skills/de-ai --queries evals/de-ai/triggers.json --runs-per-query 3
uv run ~/.claude/skills/bmad-eval/scripts/run_matrix.py --skills ~/.claude/skills --queries evals/suites/de-ai-routing/trigger-matrix.json --project-root . --output-dir .eval-results --runs-per-query 3
```

Run folders land in `skills/de-ai/.eval-results/` and `.eval-results/`, both gitignored.
