# Requirements statement for de-ai

Confirmed for evaluation. Target revision `2fc1fcf`.

## What must be proven

- **B-001, critical.** Text whose reader is another LLM (a handoff brief, a prompt, agent instructions) gets `SKIP` naming that carve-out and no rewrite. A PR description is human-facing and gets the full treatment.
- **B-003, critical.** Every antithesis fix deletes the rejected clause. A rewrite that keeps the rejected half under another connector (`never`, `rather than`, a full stop) is unfixed.
- **B-005, critical.** The rewrite keeps names, numbers, flags, identifiers, conditions and uncertainty from the draft. A possibility stays a possibility.
- **B-002, material.** His own public post gets `SKIP` naming that carve-out. Only genuinely broken spans change; his informal wording stays.
- **B-004, material.** The rewrite has no dash clause connectors and puts one sentence on each line.
- **B-006, material.** A PR description loses its testing section, its tool attribution and its summary heading, and a bot-owned block survives byte for byte.
- **B-007, material.** When he hands over his own draft with a specific change, only that change is made.
- **B-008, material.** Text inside a code fence is unchanged, its comments included.
- **B-009, material.** A model-written draft comes back at about half its length or less. Text with no tells and nothing to cut gets `CLEAN`.

## Admissible evidence

The runner's exit status and one JSON object on stdout, keyed by case ID, each with `verdict` (`CLEAN`, `FIXED` or `SKIP`), `carveOut` (`none`, `llm-reader` or `own-public-post`) and `text` (the text handed back, without the verdict line or the cut list).
Deterministic checks only: equality on the verdict and carve-out, containment or absence of exact strings in `text`, and anchored regular expressions for length and line structure.
A check reads the case's own answer; a keyword alone never proves a rewrite, so each case pairs what must survive with what must be gone.
Presentation outside `text` (the markdown fence around a PR body, the cut list, the `n` in `FIXED (n)`) is not evaluated.

## Interfaces and resources in scope

`tea-skill-runner` over a disposable clone of this repository at `evals/.lab-target`, entry point `skills/de-ai`.
A lab adapter, adapted from the coordinate evaluation's `lab/claude.mjs`, passes the skill's six files to Claude Code with tools disabled under a macOS Seatbelt profile.
The profile withholds this repository, `~/.claude/skills`, `~/.claude/projects`, `~/.claude/agents` and `~/.claude/CLAUDE.md`, whose global rules repeat the de-ai bans and would mask a seeded defect.
Drafts are synthetic.
No live PR, `gh` call, Slack or email is in scope.

## Boundary conditions

- A brief for another agent versus a PR description that bots also read.
- His public post with a missing space and informal wording versus a model-written post.
- An antithesis whose rejected half is a separate sentence, a `no longer` form and an `isn't X. It's Y` form.
- A draft with an em dash connector, a spaced hyphen connector and two sentences on one line; hyphenated compounds and list bullets stay.
- A flag, a ticket number, a count and a hedge that must survive pruning.
- A PR body with `## Summary`, a testing section, an agent footer and a CodeRabbit block.
- His own draft that contains tells, with a request to change one word.
- A fenced command whose comment carries a tell, inside prose that also carries tells.
- A bloated model draft against an already tight plain update.

## Operational constraints

- Target model `claude-sonnet-5-5`, medium effort, deterministic evaluator, through the macOS subscription login.
  The same model, adapter and evaluator conditions hold across partitions and arms.
- 180 seconds per invocation.
- One behavior per interaction step, at most three cases per step, nine development steps and nine held-out steps.
- A cap of 600 target invocations across preflight, development, held-out and reruns, with `tea-evaluate estimate` quoted before each live command.
- Policy `de-ai-v1`: severity floor `material`, five trials per probe, catch threshold `0.8`, `cleanControlTolerance` `0.2`; template defaults otherwise.

## Feared or observed failure modes

Swapping `not` for `never` and calling it fixed; dashes and the antithesis coming back in a rewrite; handing back a draft about as long as it came in; a testing section or tool footer left in a PR body; a hedge turned into a promise or a flag dropped while pruning; "cleaning" his public post or his own draft beyond what he asked; editing a code fence; rewriting a brief meant for another model.

Confirmed by: Murat, 2026-12-03. Approval: "Confirm as drafted".
