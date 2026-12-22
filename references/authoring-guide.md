# Skill Authoring Guide

## The three-level loading model

1. **Metadata** (`name` + `description`) — always in context. Budget ~100 words. Its only job is correct routing.
2. **SKILL.md body** — loaded when triggered. Budget < 5,000 words. Orchestration only.
3. **Bundled resources** — loaded on demand or executed directly. Unlimited size; scripts run without entering context.

If a document exceeds 10k words, include grep patterns in `SKILL.md` so the agent can locate the relevant section rather than reading everything.

## Engineering the description

The description is matched against user messages on every turn. A weak description causes either missed triggers or collisions with other skills.

Good pattern:
> "This skill should be used when the user wants to <action> on <input> and expects <output>. Triggers include '<phrase 1>', '<phrase 2>', '<中文触发词>'."

Rules:
- Third person, never "Use this skill when..." (the host appends the description to a system prompt addressed to the agent).
- Name concrete inputs and outputs, not vague virtues ("helps with productivity" is useless).
- Include paraphrases and the user's likely language.
- Avoid claiming domains owned by other installed skills; narrow with an explicit deliverable.

## Splitting content correctly

| Content type | Location | Why |
|---|---|---|
| Code rewritten the same way each run | `scripts/` | Deterministic, token-efficient, testable |
| Schemas, policies, domain rules, long tables | `references/` | Loaded only when needed |
| Files copied into the deliverable | `assets/` | Never needs to enter context |
| Decision rules, order of operations, quality gates | `SKILL.md` | Core procedural knowledge |

Avoid duplicating a rule in both `SKILL.md` and `references/`. Duplication causes drift when the skill is updated.

## Writing style

Use imperative/infinitive verb-first instructions ("To convert a CSV, run `scripts/convert.py`"), not second person ("You should..."). Write for another agent instance that has no memory of how this skill was built. Reference every bundled resource explicitly so nothing ships unused.

## Common anti-patterns

- **The 8,000-word novel**: bloats every trigger. Move detail to `references/`.
- **Prompt-only skill**: no scripts for deterministic work, so every run re-derives the same code and makes new mistakes.
- **No verification step**: the agent has no way to know it succeeded. Add a validator script or explicit acceptance criteria.
- **Machine-specific paths or secrets**: breaks portability and creates real security risk.
- **Overlapping triggers**: two skills with near-identical descriptions will fight. Differentiate by deliverable.
- **Skipping the real-task test**: a skill that looks good on paper often fails on the second sentence of an actual request.

## Iteration loop

1. Run the skill on a genuine task.
2. Note where the agent hesitated, loaded too much, or produced repairable errors.
3. Convert repeated fixes into a script or a sharper instruction.
4. Re-run `validate_skill.py` and test again on a different input.
