# Publishing a Skill to GitHub

## Package structure

```
skill-forge/
├── SKILL.md            # required: frontmatter + instructions
├── README.md           # GitHub landing page
├── LICENSE             # MIT or Apache-2.0
├── .gitignore
├── scripts/            # executable deterministic helpers
├── references/         # on-demand docs
└── assets/             # output templates
```

The repository root should **be** the skill folder (so `SKILL.md` sits at root), or contain one folder named exactly like the skill. Root-level `SKILL.md` makes `git clone` → copy folder trivial.

## README structure that converts

1. One-line value proposition: what workflow it replaces and for whom.
2. Badges: license, stars, Python version, PRs welcome.
3. Install: exact copy-paste command / destination path for WorkBuddy (`~/.workbuddy/skills/<name>`) and Claude Code (`.claude/skills/<name>`).
4. Quick start: one realistic user sentence + the resulting deliverable.
5. What's inside: short map of `scripts/`, `references/`, `assets/`.
6. Requirements: Python 3.9+, no third-party packages if possible.
7. Contributing & License.

## Pre-push checklist

- [ ] `python3 scripts/validate_skill.py .` reports 0 errors
- [ ] Every script has been executed on a real input
- [ ] No API keys, tokens, personal paths, or client data in any file
- [ ] `agent_created: true` present in `SKILL.md` frontmatter
- [ ] README install path matches the actual folder name
- [ ] LICENSE chosen and copyright line filled
- [ ] GitHub topics set (e.g. `ai-agent`, `skills`, `workbuddy`, `claude-code`, `automation`)
- [ ] Description in GitHub repo settings mirrors `SKILL.md` description
- [ ] Release tag `v1.0.0` created for stable versions

## Distribution options

- **Direct clone / copy**: `git clone` then copy folder into the host's skills directory.
- **Zip release**: `zip -r <name>.zip <name>` attached to a GitHub Release; keep `SKILL.md` at the archive root or inside `<name>/` consistently.
- **Plugin bundle**: combine a Skill with MCP connectors or CLI tools when the workflow needs external services.

## Finding early users

Post the concrete before/after demo (input → output, time saved) where the target users already are: developer communities, Chinese tech forums (V2EX / 掘金 / 即刻), agent-skill directories, and README showcase threads. A short demo video or a 10-line transcript of a real run beats a list of features.
