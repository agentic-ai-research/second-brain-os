#!/usr/bin/env python3
"""add-parent-links.py — Idempotent parent: frontmatter injector.

For every .md note that lacks a parent: field, infers the correct parent
from the folder it lives in and inserts it into the frontmatter.

Safe to run repeatedly — already-linked notes are untouched.

Usage:
    python3 scripts/add-parent-links.py
    python3 scripts/add-parent-links.py /path/to/your/vault
"""

import os
import re
import sys
from pathlib import Path

VAULT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("~/Brain").expanduser()

SKIP_DIRS = {".obsidian", ".git", ".trash", ".cache", "node_modules", "sessions", "Templates"}
SKIP_FILES = {"Dashboard.md", "Index.md", "_MOC.md", "heartbeat.log"}

# Maps top-level folder name → the parent link to insert.
# Extend this map to match your vault's folder structure.
PARENT_MAP = {
    "PrefrontalCortex": "[[PrefrontalCortex/_MOC]]",
    "Hippocampus":       "[[Hippocampus/_MOC]]",
    "TemporalLobe":      "[[TemporalLobe/_MOC]]",
    "Cerebellum":        "[[Cerebellum/_MOC]]",
    "FrontalLobe":       "[[FrontalLobe/_MOC]]",
    "Amygdala":          "[[Amygdala/_MOC]]",
    "Brainstem":         "[[Brainstem/_MOC]]",
    "OccipitalLobe":     "[[OccipitalLobe/_MOC]]",
    "ParietalLobe":      "[[ParietalLobe/_MOC]]",
    "Synapse":           "[[Synapse/_MOC]]",
    "Hypothalamus":      "[[Index]]",
    "Inbox":             "[[Index]]",
}

FM_RE = re.compile(r"^(---\n)(.*?)(\n---\n)", re.DOTALL)


def get_parent(path: Path) -> str | None:
    """Return the parent link for a note, based on its top-level folder."""
    try:
        rel = path.relative_to(VAULT)
    except ValueError:
        return None
    parts = rel.parts
    if len(parts) < 1:
        return None
    top = parts[0]
    return PARENT_MAP.get(top)


def inject_parent(content: str, parent: str) -> str:
    """Insert parent: into frontmatter. Creates frontmatter if absent."""
    m = FM_RE.match(content)
    if m:
        fm_body = m.group(2)
        if "parent:" in fm_body:
            return content  # already has parent, skip
        new_fm = fm_body + f'\nparent: "{parent}"'
        return m.group(1) + new_fm + m.group(3) + content[m.end():]
    else:
        # No frontmatter at all — prepend a minimal block
        return f'---\nparent: "{parent}"\n---\n\n' + content


def main():
    updated = 0
    skipped = 0

    for root, dirs, files in os.walk(VAULT):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for fname in files:
            if not fname.endswith(".md") or fname in SKIP_FILES:
                continue
            path = Path(root) / fname
            parent = get_parent(path)
            if not parent:
                skipped += 1
                continue

            try:
                original = path.read_text(encoding="utf-8")
            except Exception:
                continue

            new_content = inject_parent(original, parent)
            if new_content != original:
                path.write_text(new_content, encoding="utf-8")
                updated += 1

    print(f"add-parent-links: {updated} notes updated, {skipped} skipped (unmapped folders)")


if __name__ == "__main__":
    main()
