#!/usr/bin/env python3
"""Validate a SKILL.md-based agent skill package.

Usage:
    python3 validate_skill.py <skill-folder> [--json]

Exit code 0 when there are no errors, 1 otherwise. Warnings do not fail the build.
Stdlib only; no third-party dependencies.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

NAME_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")
FRONTMATTER_RE = re.compile(r"\A---\s*\n(.*?)\n---\s*\n", re.DOTALL)
BACKTICK_PATH_RE = re.compile(r"`((?:scripts|references|assets)/[^`\s]+)`")
PLACEHOLDER_RE = re.compile(r"(?m)^\s*(?:TODO|FIXME)\b|\byour[-_ ]name[-_ ]here\b|\bYOUR[-_]NAME\b", re.IGNORECASE)
SECRET_RE = re.compile(r"(ghp_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY-----)")
MAX_BODY_WORDS = 5000
MAX_DESCRIPTION = 1024


def parse_frontmatter(raw: str) -> dict[str, str]:
    fields: dict[str, str] = {}
    for line in raw.splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
            value = value[1:-1]
        fields[key.strip()] = value
    return fields


def validate(folder: Path) -> dict:
    errors: list[str] = []
    warnings: list[str] = []
    info: dict = {"folder": str(folder), "files": 0, "body_words": 0, "score": 100}

    if not folder.is_dir():
        return {"ok": False, "errors": [f"not a directory: {folder}"], "warnings": [], "info": info}

    skill_md = folder / "SKILL.md"
    if not skill_md.is_file():
        return {"ok": False, "errors": ["missing SKILL.md"], "warnings": [], "info": info}

    files = [p for p in folder.rglob("*") if p.is_file()]
    info["files"] = len(files)
    for path in files:
        if SECRET_RE.search(path.name):
            errors.append(f"possible secret in filename: {path}")
        if path.suffix in (".py", ".sh", ".md", ".yml", ".yaml", ".txt", ".json") and path.stat().st_size > 0:
            try:
                content = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                warnings.append(f"non-UTF-8 file: {path.relative_to(folder)}")
                continue
            if SECRET_RE.search(content):
                errors.append(f"possible hardcoded secret in {path.relative_to(folder)}")
            if path.name != "SKILL.md" and PLACEHOLDER_RE.search(content):
                warnings.append(f"placeholder text in {path.relative_to(folder)}")

    text = skill_md.read_text(encoding="utf-8")
    match = FRONTMATTER_RE.match(text)
    if not match:
        errors.append("SKILL.md must start with YAML frontmatter delimited by ---")
        return {"ok": False, "errors": errors, "warnings": warnings, "info": info}

    fields = parse_frontmatter(match.group(1))
    body = text[match.end():]
    body_words = len(body.split())
    info["body_words"] = body_words

    name = fields.get("name", "")
    desc = fields.get("description", "")

    if not name:
        errors.append("frontmatter missing required field: name")
    elif not NAME_RE.match(name):
        errors.append(f"invalid name '{name}': use lowercase kebab-case, 1-64 chars")
    elif name != folder.name:
        errors.append(f"name '{name}' does not match folder name '{folder.name}'")

    if not desc:
        errors.append("frontmatter missing required field: description")
    else:
        if len(desc) > MAX_DESCRIPTION:
            errors.append(f"description too long ({len(desc)} > {MAX_DESCRIPTION} chars)")
        if len(desc) < 40:
            warnings.append("description is short; add concrete triggers and deliverables")
        if re.match(r"^(use|you|i)\b", desc, re.IGNORECASE):
            warnings.append("description should use third person ('This skill should be used when...')")
        if not re.search(r"(when|should be used|trigger|用于|当|需要)", desc, re.IGNORECASE):
            warnings.append("description has no trigger phrase; routing may be unreliable")

    if fields.get("agent_created", "").strip().lower() != "true":
        warnings.append("frontmatter missing 'agent_created: true' (needed for host edit/delete)")

    if body_words > MAX_BODY_WORDS:
        errors.append(f"SKILL.md body too long ({body_words} > {MAX_BODY_WORDS} words)")
    if body_words < 80:
        warnings.append("SKILL.md body is very short; add concrete workflow and verification steps")
    if PLACEHOLDER_RE.search(body):
        warnings.append("SKILL.md contains placeholder text (TODO/FIXME)")

    for rel in set(BACKTICK_PATH_RE.findall(text)):
        if "<" in rel or ">" in rel:
            continue  # illustrative placeholder, not a real path
        target = folder / rel
        if not target.exists():
            errors.append(f"referenced resource does not exist: {rel}")
        elif not rel.endswith("/") and target.stat().st_size == 0:
            warnings.append(f"referenced resource is empty: {rel}")

    for sub in ("scripts", "references", "assets"):
        d = folder / sub
        if d.is_dir() and not any(p.is_file() for p in d.rglob("*")):
            warnings.append(f"empty resource directory: {sub}/")

    for script in (folder / "scripts").glob("*.py"):
        if "if __name__" not in script.read_text(encoding="utf-8", errors="ignore"):
            warnings.append(f"script may not be executable standalone: {script.relative_to(folder)}")

    info["score"] = max(0, 100 - 20 * len(errors) - 5 * len(warnings))
    return {"ok": not errors, "errors": errors, "warnings": warnings, "info": info}


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a skill package")
    parser.add_argument("folder", help="path to skill folder")
    parser.add_argument("--json", action="store_true", help="output JSON")
    args = parser.parse_args()

    result = validate(Path(args.folder).expanduser().resolve())
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        info = result["info"]
        print(f"Skill: {info.get('folder')}")
        print(f"Files: {info.get('files', 0)} | Body words: {info.get('body_words', 0)} | Score: {info.get('score', 0)}/100")
        for err in result["errors"]:
            print(f"  ERROR: {err}")
        for warn in result["warnings"]:
            print(f"  WARN:  {warn}")
        if result["ok"] and not result["warnings"]:
            print("  OK: ready to package and publish")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
