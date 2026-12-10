#!/usr/bin/env python3
"""Validate every skill in this collection. Standard library only.

Run from the repository root:  python scripts/validate.py
Exits non-zero if any check fails.

Checks
  - SKILL.md starts with YAML frontmatter containing `name` and `description`
  - `name` equals its folder name and is lowercase-hyphenated (max 64 chars)
  - `description` is at most 1024 chars, says when to use the skill, and is
    safe as a plain YAML scalar (no ": " or " #", which break parsers)
  - skill names are unique
  - skills named inside a description actually exist
  - relative links inside each SKILL.md (references/, scripts/) resolve
  - every skill is linked from README.md, and no README link is broken
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
errors = []


def err(path, msg):
    errors.append(f"{path.relative_to(ROOT).as_posix()}: {msg}")


skills = {}
for f in sorted((ROOT / "skills").rglob("SKILL.md")):
    text = f.read_text(encoding="utf-8")
    m = re.match(r"---\r?\n(.*?)\r?\n---\r?\n", text, re.S)
    if not m:
        err(f, "missing YAML frontmatter")
        continue
    fm = {}
    for line in m.group(1).splitlines():
        if ": " in line:
            k, v = line.split(": ", 1)
            fm[k.strip()] = v.strip()
    name, desc = fm.get("name", ""), fm.get("description", "")
    if not name:
        err(f, "frontmatter has no name")
    if not desc:
        err(f, "frontmatter has no description")
    if name != f.parent.name:
        err(f, f"name '{name}' does not match folder '{f.parent.name}'")
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name) or len(name) > 64:
        err(f, f"name '{name}' must be lowercase-hyphenated, max 64 chars")
    if len(desc) > 1024:
        err(f, f"description is {len(desc)} chars (max 1024)")
    if not re.search(r"\bUse (for|when|before|after)\b", desc):
        err(f, "description should say when to use the skill ('Use when ...')")
    if ": " in desc or " #" in desc:
        err(f, "description contains ': ' or ' #' which breaks plain YAML scalars")
    if name in skills:
        err(f, f"duplicate skill name '{name}'")
    skills[name] = f
    for link in re.findall(r"\]\((?!https?:|#|mailto:)([^)#\s]+)\)", text):
        if not (f.parent / link).exists():
            err(f, f"broken relative link '{link}'")

for name, f in skills.items():
    desc = re.search(r"^description: (.*)$", f.read_text(encoding="utf-8"), re.M)
    for other in re.findall(r"\buse ([a-z0-9]+(?:-[a-z0-9]+)+)", desc.group(1) if desc else ""):
        if other not in skills:
            err(f, f"description refers to unknown skill '{other}'")

readme = (ROOT / "README.md").read_text(encoding="utf-8")
for link in re.findall(r"\]\((?!https?:)([^)#]+)\)", readme):
    if not (ROOT / link).exists():
        errors.append(f"README.md: broken link '{link}'")
for name, f in skills.items():
    if f.relative_to(ROOT).as_posix() not in readme:
        err(f, "not linked from README.md")

if errors:
    print("\n".join(errors))
    print(f"\n{len(errors)} problem(s) found")
    sys.exit(1)
print(f"OK: {len(skills)} skills valid")
