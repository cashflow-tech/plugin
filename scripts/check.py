#!/usr/bin/env python3
"""Check the plugin's JSON files, versions, skill frontmatter and tool-call examples.

Run from anywhere: python3 scripts/check.py [plugin-dir]. Needs PyYAML.
Cashflow runs its own, stricter contract check before a skill reaches the chat
agent (scripts/ci/check-plugin-contract.mjs in adam-messinger/cashflow).
"""
import json
import re
import sys
from pathlib import Path

import yaml

MANIFESTS = [
    "plugin.json",
    ".claude-plugin/plugin.json",
    ".antigravity-plugin/plugin.json",
    ".claude-plugin/marketplace.json",
]

# Calls Cashflow refuses, or answers in the wrong order. Keys may be quoted or bare.
BANNED = [
    (r'"?sort"?\s*:\s*"-amount"', 'sort "-amount" puts refunds first; use "amount" for the largest expenses'),
    (r'"?(?:conditions|actions)"?\s*:\s*\{', "rule fields are flat (description_pattern, set_category_name, set_party_name)"),
    (r'"?entity"?\s*:\s*"document"', 'admin entity "document" is deprecated; use files / files_write'),
]


def check(root: Path) -> list[str]:
    errors = []

    documents = {}
    for path in sorted(root.rglob("*.json")):
        rel = path.relative_to(root).as_posix()
        if rel.startswith((".git/", "node_modules/")):
            continue
        try:
            documents[rel] = json.loads(path.read_text(encoding="utf-8"))
        except ValueError as error:
            errors.append(f"{rel}: invalid JSON: {error}")

    versions = {}
    for rel in MANIFESTS:
        if rel not in documents:
            if not (root / rel).exists():
                errors.append(f"{rel}: missing")
            continue
        # The marketplace file keeps the version on its plugin entry.
        entry = (documents[rel].get("plugins") or [documents[rel]])[0]
        versions[rel] = entry.get("version")
        if not versions[rel]:
            errors.append(f"{rel}: no version")
    if len(set(versions.values())) > 1:
        errors.append("version mismatch: " + ", ".join(f"{rel}={v}" for rel, v in versions.items()))

    skills = sorted((root / "skills").glob("*/SKILL.md"))
    if not skills:
        errors.append("skills/: no SKILL.md files found")
    for path in skills:
        rel = path.relative_to(root).as_posix()
        match = re.match(r"---\n(.*?)\n---\n", path.read_text(encoding="utf-8"), re.S)
        if not match:
            errors.append(f"{rel}: no YAML frontmatter")
            continue
        try:
            meta = yaml.safe_load(match[1])
        except yaml.YAMLError as error:
            errors.append(f"{rel}: invalid YAML frontmatter: {error}")
            continue
        if not isinstance(meta, dict):
            errors.append(f"{rel}: frontmatter is not a mapping")
            continue
        if meta.get("name") != path.parent.name:
            errors.append(f"{rel}: name must be {path.parent.name!r}")
        if not isinstance(meta.get("description"), str) or not meta["description"].strip():
            errors.append(f"{rel}: no description")

    for path in sorted((root / "skills").rglob("*.md")):
        rel = path.relative_to(root).as_posix()
        text = path.read_text(encoding="utf-8")
        for pattern, why in BANNED:
            for match in re.finditer(pattern, text):
                errors.append(f"{rel}:{text.count(chr(10), 0, match.start()) + 1}: {why}")

    return errors


if __name__ == "__main__":
    problems = check(Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent.parent).resolve())
    print("\n".join(problems) or "Plugin check passed.")
    sys.exit(bool(problems))
