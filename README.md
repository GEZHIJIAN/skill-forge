# skill-forge

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://www.python.org/)
[![PRs welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](#contributing)

**Turn any repetitive workflow into a publishable, validated AI agent skill — in minutes, not by guessing at prompt format.**

一句话：把「我每天都要做的那件事」变成能让 AI 稳定复用的 Skill，并帮你校验、打包、发布到 GitHub。

## Why this exists

Most people write skills as one giant `SKILL.md` prompt: bloated, unrepeatable, and impossible to maintain. A good skill is a small production line:

| Layer | Purpose |
|---|---|
| `SKILL.md` | Trigger metadata + lean orchestration (< 5k words) |
| `scripts/` | Deterministic code that should never be rewritten from scratch |
| `references/` | Domain knowledge loaded only when relevant |
| `assets/` | Templates copied into the final output |

`skill-forge` encodes that structure into an agent workflow plus two stdlib-only tools, so both humans and agents can produce skills that actually trigger and pass review.

## Install

**WorkBuddy (user scope, available in all projects):**
```bash
git clone https://github.com/GEZHJIAN/skill-forge.git
cp -R skill-forge ~/.workbuddy/skills/skill-forge
```

**WorkBuddy (project scope, shared with collaborators):**
```bash
cp -R skill-forge <your-repo>/.workbuddy/skills/skill-forge
```

**Claude Code:**
```bash
cp -R skill-forge ~/.claude/skills/skill-forge
```

No pip install, no API keys, Python 3.9+ only.

## Quick start

Just talk to your agent:

> "帮我把「每周把散乱的日报汇总成周报」做成一个 skill，以后我直接说整理周报就能用。"

> "Turn my invoice-renaming workflow into a skill and check it before publishing."

The skill will ask for 2–3 concrete examples, split the workflow into scripts / references / assets, scaffold the folder, write trigger-ready frontmatter, validate it, and test on a real task.

### CLI tools

```bash
# Scaffold a new skill
python3 scripts/scaffold_skill.py weekly-digest \
  --description "This skill should be used when the user wants to aggregate daily logs or work notes into a weekly report..." \
  --output ~/.workbuddy/skills --public

# Validate any skill folder (0 errors = ready to ship)
python3 scripts/validate_skill.py ~/.workbuddy/skills/weekly-digest
python3 scripts/validate_skill.py ~/.workbuddy/skills/weekly-digest --json
```

The validator checks YAML frontmatter, kebab-case naming, description routing quality, body length, broken resource links, placeholder text, hardcoded secrets, and empty resource directories, then prints a 0–100 score.

## What's inside

```
skill-forge/
├── SKILL.md                          # the skill itself
├── scripts/
│   ├── scaffold_skill.py             # deterministic scaffolding
│   └── validate_skill.py             # lint + score + JSON report
├── references/
│   ├── authoring-guide.md            # progressive disclosure, description engineering
│   └── publishing-checklist.md       # GitHub launch checklist
└── assets/
    └── template/SKILL.md             # minimal compliant starter
```

## Publish your own skill

See [references/publishing-checklist.md](references/publishing-checklist.md) for README structure, install paths, topics, release tags, and where to find early users.

## Support

If skill-forge saved you time, you can support its development via [PayPal](https://www.paypal.me/shenbaiyouse) or use the **Sponsor** button in the repository sidebar.

## Contributing

Issues and PRs welcome — especially new validator rules, more language trigger examples, and real-world skill showcases. Please run `python3 scripts/validate_skill.py .` before opening a PR.

## License

MIT — see [LICENSE](LICENSE).
