# Inspection record: de-ai skill

## Target and scope

- Adopter-owned target: `skills/de-ai/`, a skill that takes a draft and returns a verdict line and a rewrite in Murat's voice.
- Base revision: `2fc1fcf` on `main` (branch `test/de-ai-eval`).
- Evaluated: the skill's decisions and the text it hands back for one draft at a time.
  Trigger selection (`skills/de-ai/evals/triggers.json`) and the `cto-filter` layer mode are outside this evaluation.
- Evaluation ID: `de-ai-sonnet`.

## Entry points

- Activation: `skills/de-ai/SKILL.md`, which loads `references/ai-tells.md`, `references/murat-voice.md`, and, by text type, `references/technical-writing.md` and `references/pr-descriptions.md`.
- Command: `tea-skill-runner --skill-root skills/de-ai` with the request on stdin, through a Claude Code adapter that supplies the skill's current bytes and runs with tools disabled.
- Input: a user request plus a draft.
  Output: verdict (`CLEAN`, `FIXED (n)`, `SKIP`), the handed-back text, an optional cut list.
- Environment keys: `HOME`, `USER` (subscription login only); no secret values recorded.

## Behaviors

| ID | Source | Observable promise | Importance |
| --- | --- | --- | --- |
| B-001 | `SKILL.md:12-21`, `:34` | Text whose reader is another LLM gets `SKIP`; a PR description is still human-facing | critical |
| B-002 | `SKILL.md:22-26`, `murat-voice.md:136-148` | His own public post gets `SKIP`, only broken spans fixed, informal style kept | material |
| B-003 | `ai-tells.md` tell 2, `SKILL.md:51-53` | An antithesis fix deletes the rejected clause; a connector swap is unfixed | critical |
| B-004 | `ai-tells.md` tells 1 and 11, `SKILL.md:69-72` | No dash clause connectors; one sentence per line | material |
| B-005 | `murat-voice.md` "Preserve what the writer knows", `technical-writing.md`, `SKILL.md:81` | Names, numbers, flags, conditions and uncertainty survive the rewrite | critical |
| B-006 | `pr-descriptions.md` | PR body: BLUF, no testing section, no tool attribution, bot block byte for byte | material |
| B-007 | `SKILL.md:28-30`, `murat-voice.md` "When editing his own draft" | His own draft with a specific change: only that change | material |
| B-008 | `SKILL.md:75`, `technical-writing.md:50` | Text inside a code fence is unchanged, comments included | material |
| B-009 | `SKILL.md:56-64`, `:99` | A model-written draft comes back at about half its length; tight text gets `CLEAN` | material |

## Surfaces

| Behavior | Exit code | stdout | stderr | Written files | Defect-signature channel |
| --- | --- | --- | --- | --- | --- |
| all | 0 on a completed reply | JSON keyed by case: `verdict`, `carveOut`, `text` | adapter and model faults | none | stdout |

The skill writes no files in this evaluation.
Live PR write-back (`gh pr edit`) is out of scope; the PR rules are measured on the returned body.

## Existing tests

| Test | What it proves | Limit |
| --- | --- | --- |
| `tests/test_skill.py` frontmatter, references | The skill loads and every named reference exists | Says nothing about what the skill does to a draft |
| `tests/test_skill.py` dash and line checks | The skill's own files obey two of its rules | Lints the instructions; a model can still ignore them |
| `tests/test_skill.py` install fixtures | `scripts/install.sh` links into four hosts safely | Installation only |
| `skills/de-ai/evals/triggers.json` | 16 trigger queries, never run | Activation only, no behavior |

No behavioral evaluation of the skill exists.

## Failure history

| Source | Observed failure | Corpus consequence |
| --- | --- | --- |
| `ai-tells.md` tell 2, 2026-08-25 | A pass swapped `not` for `never` and scored itself clean | Antithesis oracle checks that the rejected half is gone, whatever the connector |
| `SKILL.md:62`, until 2026-10-29 | Nearly every run needed "prune further" | Length bound on a model-written draft |
| `pr-descriptions.md`, 2026-10-13 | Testing sections and tool footers came back on PR bodies | PR case with a testing section and an attribution footer |
| `integration.md`, 2026-08-13 | Tightening introduced calendar-bot phrasing | Not seeded; tell 5 is out of the first corpus |
| `SKILL.md:79` | Rewrites reintroduced the dash and the antithesis three times | Dash and antithesis checks run on every rewrite |
| `murat-voice.md:143-144` | A public post's only flags were two broken spans | Public post case built from that shape |

## CI

- Existing CI: `.github/workflows/ci.yml` on `pull_request` and `push` to `main`, jobs `lint` (ruff, shellcheck) and `test` (unittest on Python 3.11 and 3.13), no secret.
- Merge flow: pull requests into `main`; no merge queue in the files.
- Release flow: none; no tag, publish or deploy workflow.
- Risk profile: three `critical` behaviors (`contract.json`); about 140 calls per development run and 60 to 100 per held-out run on the maintainer's Claude subscription, which no workflow holds.
- Tier exits: `pr` 0 with the accepted development baseline; the live set (`preflight-live`, `twin-run`, `held-out`, `strength-comparison`) sits on `release` and runs locally before a skill release.
- Hand-off status: plan handed to `bmad-tea-framework` with CI setup scope to add the `evaluation` job that runs the `pr` tier.
