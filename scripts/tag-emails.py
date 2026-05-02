#!/usr/bin/env python3
"""tag-emails.py — Add domain-appropriate tags to email-import notes.

Scans the Knowledge directory (where ingested emails land) and adds tags based
on the sender. Notes that already have a `tags:` field are skipped — this
script only fills in what's missing.

Usage:
    python3 scripts/tag-emails.py

Configuration:
  - VAULT_PATH    env var (default: <repo root>)
  - Edit SENDER_TAGS below to add or remove tag mappings.
"""

import os
import re
from pathlib import Path

VAULT_ROOT = Path(os.environ.get("VAULT_PATH", Path(__file__).resolve().parent.parent))
KNOWLEDGE_DIR = VAULT_ROOT / "TemporalLobe" / "Knowledge"

FRONTMATTER_RE = re.compile(r"^---\n(.*?)\n---\n", re.DOTALL)

# Map sender keyword → list of tags to apply.
# Edit for your own newsletter / notification mix.
SENDER_TAGS: dict[str, list[str]] = {
    "github":         ["tech/github", "domain/devops"],
    "anthropic":      ["tech/claude", "domain/ai"],
    "claude":         ["tech/claude", "domain/ai"],
    "openai":         ["tech/openai", "domain/ai"],
    "google":         ["tech/google"],
    "apple":          ["tech/apple"],
    "discord":        ["tech/discord"],
    "fly.io":         ["tech/flyio", "domain/devops"],
    "tldrnewsletter": ["domain/newsletter"],
    "substack":       ["domain/newsletter"],
    "hackernews":     ["domain/newsletter", "tech/hn"],
    "morningbrew":    ["domain/newsletter", "domain/business"],
}


def extract_from(fm_text: str) -> str:
    for line in fm_text.split("\n"):
        if line.startswith("from:"):
            return line.split(":", 1)[1].strip().strip('"').lower()
    return ""


def has_tags(fm_text: str) -> bool:
    return "tags:" in fm_text


def compute_tags(from_field: str) -> list[str]:
    tags = {"domain/email"}
    for keyword, tag_list in SENDER_TAGS.items():
        if keyword in from_field:
            tags.update(tag_list)
    return sorted(tags)


def add_tags_to_frontmatter(fm_text: str, tags: list[str]) -> str:
    tag_str = "[" + ", ".join(tags) + "]"
    return fm_text.rstrip() + f"\ntags: {tag_str}"


def main() -> None:
    if not KNOWLEDGE_DIR.exists():
        print(f"Knowledge dir not found: {KNOWLEDGE_DIR}")
        return

    updated = 0
    skipped = 0

    for fpath in sorted(KNOWLEDGE_DIR.rglob("*.md")):
        content = fpath.read_text(encoding="utf-8")
        m = FRONTMATTER_RE.match(content)
        if not m:
            skipped += 1
            continue

        fm = m.group(1)
        if has_tags(fm):
            skipped += 1
            continue

        from_field = extract_from(fm)
        tags = compute_tags(from_field)
        new_fm = add_tags_to_frontmatter(fm, tags)
        new_content = f"---\n{new_fm}\n---\n{content[m.end():]}"
        fpath.write_text(new_content, encoding="utf-8")
        updated += 1
        print(f"  + {fpath.relative_to(VAULT_ROOT)} → {tags}")

    print(f"\nDone: {updated} tagged, {skipped} skipped")


if __name__ == "__main__":
    main()
