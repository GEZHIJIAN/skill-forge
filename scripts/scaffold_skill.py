#!/usr/bin/env python3
"""Scaffold a compliant, publishable SKILL.md-based agent skill.

Usage:
    python3 scaffold_skill.py <skill-name> --description "..." [--output DIR] [--public]

Creates:
    <output>/<skill-name>/
    ├── SKILL.md
    ├── scripts/
    ├── references/
    └── assets/
        └── template/ (only with --public)
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

NAME_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Scaffold a skill directory")
    parser.add_argument("name", help="lowercase kebab-case skill name")
    parser.add_argument("--description", required=True, help="third-person trigger-rich description")
    parser.add_argument(
        "--output",
        default=str(Path.home() / ".workbuddy" / "skills"),
        help="parent directory (default: ~/.workbuddy/skills)",
    )
    parser.add_argument("--public", action="store_true", help="also add README.md, LICENSE and .gitignore")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    name = args.name.strip()
    description = args.description.strip()

    if not NAME_RE.match(name):
        print(f"error: invalid skill name '{name}'. Use lowercase letters, digits and hyphens (1-64 chars).", file=sys.stderr)
        return 2
    if len(description) < 30:
        print("error: description should be at least 30 characters and describe concrete triggers.", file=sys.stderr)
        return 2

    root = Path(args.output).expanduser() / name
    if root.exists():
        print(f"error: {root} already exists", file=sys.stderr)
        return 2

    for sub in ("scripts", "references", "assets"):
        (root / sub).mkdir(parents=True, exist_ok=True)

    skill_md = f"""---
name: {name}
description: "{description.replace(chr(34), chr(39))}"
agent_created: true
---

# {name.replace('-', ' ').title()}

## Purpose

Describe in two sentences what this skill produces and why it exists.

## When to use

This skill should be used when the user asks to <concrete action> with <concrete input> and expects <concrete output>.

## Workflow

1. Collect the required input: <input>.
2. Use helpers in `scripts/` for deterministic work.
3. Consult `references/` only when <condition>.
4. Copy templates from `assets/` into the deliverable and fill in <fields>.
5. Verify <acceptance criteria> before returning the result.

## Quality gates

- <measurable check 1>
- <measurable check 2>

## Resources

- `scripts/` — deterministic helpers
- `references/` — load-on-demand documentation
- `assets/` — templates copied into outputs
"""
    (root / "SKILL.md").write_text(skill_md, encoding="utf-8")
    (root / "scripts" / ".gitkeep").write_text("", encoding="utf-8")
    (root / "references" / ".gitkeep").write_text("", encoding="utf-8")
    (root / "assets" / ".gitkeep").write_text("", encoding="utf-8")

    if args.public:
        (root / "README.md").write_text(
            f"""# {name}

{description}

## Install

Copy this folder into `~/.workbuddy/skills/{name}` (user scope) or `<repo>/.workbuddy/skills/{name}` (project scope).

## Usage

Describe a concrete task in natural language; the skill triggers automatically.

## What's inside

- `SKILL.md` — trigger metadata and workflow
- `scripts/` — deterministic helpers
- `references/` — on-demand domain knowledge
- `assets/` — output templates

## License

MIT
""",
            encoding="utf-8",
        )
        (root / "LICENSE").write_text(
            "MIT License\n\nCopyright (c) 2026\n\n"
            "Permission is hereby granted, free of charge, to any person obtaining a copy "
            "of this software and associated documentation files (the \"Software\"), to deal "
            "in the Software without restriction, including without limitation the rights "
            "to use, copy, modify, merge, publish, distribute, sublicense, and/or sell "
            "copies of the Software, and to permit persons to whom the Software is "
            "furnished to do so, subject to the following conditions:\n\n"
            "The above copyright notice and this permission notice shall be included in all "
            "copies or substantial portions of the Software.\n\n"
            "THE SOFTWARE IS PROVIDED \"AS IS\", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR "
            "IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, "
            "FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE "
            "AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER "
            "LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, "
            "OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE "
            "SOFTWARE.\n",
            encoding="utf-8",
        )
        (root / ".gitignore").write_text("__pycache__/\n*.pyc\n.DS_Store\n*.zip\n", encoding="utf-8")

    print(f"created: {root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
