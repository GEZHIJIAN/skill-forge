---
name: skill-forge
description: "Turn any repetitive workflow, messy SOP, or job description into a publishable, validated AI agent skill (SKILL.md + scripts + references + assets + README + LICENSE). This skill should be used when the user wants to create, scaffold, audit, refactor, package, or publish a skill for WorkBuddy, Claude Code, or other SKILL.md-based agents, or asks to 'write a skill for X', 'turn this into a skill', '写一个 skill', '做个技能', or 'check my skill before publishing'."
agent_created: true
---

# Skill Forge

Convert a human-described workflow into a self-contained, reusable skill package that an agent can trigger reliably and a human can publish with confidence.

## Core principle

A skill is not a long prompt. It is a **reusable production line**:
- `SKILL.md` — trigger metadata + lean procedural instructions (always < 5k words)
- `scripts/` — deterministic code for anything repeated verbatim
- `references/` — domain knowledge loaded only when relevant
- `assets/` — templates and files copied into the final output

Put code in scripts, knowledge in references, templates in assets, and only orchestration in `SKILL.md`.

## Workflow

### 1. Extract concrete usage examples

Ask for (or infer) 2–3 concrete inputs and expected outputs before writing anything. Resolve:
- What exact user sentence should trigger this skill?
- What is the input (file, text, URL, folder)?
- What is the deliverable (format, destination, acceptance criteria)?
- Which steps are deterministic (scriptable) vs judgment (instructions)?

Do not start with abstract descriptions of the domain. Start with a real task.

### 2. Design the resource split

For each step of the example, decide where it lives:
- Repeated rewriting of the same code/commands → `scripts/`
- Schemas, policies, style guides, large lookup tables → `references/`
- Boilerplate copied into deliverables → `assets/`
- Decision rules, order of operations, quality gates → `SKILL.md`

If a reference file exceeds 10k words, add grep patterns in `SKILL.md` so the agent can find sections without loading the whole file. Never duplicate the same information in both `SKILL.md` and `references/`.

### 3. Scaffold deterministically

Run the bundled scaffolder to create a compliant directory:

```bash
python3 scripts/scaffold_skill.py <skill-name> \
  --description "Third-person, trigger-rich description" \
  --output <target-skills-dir>
```

Default `<target-skills-dir>` for a personal skill is `~/.workbuddy/skills`; for a repo-wide skill use `<repo>/.workbuddy/skills`. Skill names must be lowercase kebab-case and match the folder name.

### 4. Write trigger-ready frontmatter

`description` is the only metadata seen on every turn, so engineer it as a router:
- Write in third person: "This skill should be used when...", never "Use this skill when..."
- Include concrete action verbs, deliverables, and both English and Chinese trigger phrases when the audience is bilingual
- Keep it specific enough to avoid colliding with unrelated skills, broad enough to catch paraphrases
- Always include `agent_created: true` so the host can edit or delete the skill later

Write the body in imperative/infinitive form ("To do X, run Y"), not second person. Answer four questions: purpose, when to trigger, how to execute (referencing every bundled resource), and how to verify success.

### 5. Validate before delivering

```bash
python3 scripts/validate_skill.py <path/to/skill-folder>
python3 scripts/validate_skill.py <path/to/skill-folder> --json
```

The validator checks frontmatter, naming, description quality, body length, broken resource links, leftover TODOs, and packaging hygiene. Fix every error and every actionable warning.

### 6. Test on a real task

Run the skill on one genuine user task from step 1. Watch for:
- Did the trigger fire on the intended phrasing?
- Did the agent load only the resources it needed?
- Did scripts run without re-deriving code?
- Is the output usable without manual repair?

Iterate on `SKILL.md` and resources based on observed friction, then re-validate.

### 7. Package and publish

```bash
python3 scripts/package_skill.py <path/to/skill-folder>   # if available from the host
# or
zip -r <skill-name>.zip <skill-name>
```

For GitHub distribution, include a `README.md` with a one-line value proposition, install steps, a copy-paste example, and a usage demo; include `LICENSE`, `.gitignore`, and GitHub topics. See `references/publishing-checklist.md`.

## Quality gates

- SKILL.md body under 5,000 words; lean is a feature
- Every referenced script, reference, and asset path actually exists
- All scripts executable and tested with a real input
- No secrets, absolute machine-specific paths, or hardcoded personal data
- No unfilled placeholder tokens in shipped files
- `agent_created: true` present in frontmatter

## Resources

- `references/authoring-guide.md` — progressive disclosure, description engineering, common anti-patterns
- `references/publishing-checklist.md` — GitHub launch checklist, README structure, distribution formats
- `assets/template/` — minimal compliant skill skeleton
- `scripts/scaffold_skill.py` — generate a new skill directory
- `scripts/validate_skill.py` — lint and score a skill package
