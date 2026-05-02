#!/usr/bin/env python3
"""link-emails.py — Add a `## Connections` section to email-import notes.

Scans the Knowledge directory and inserts a Connections footer based on the
sender and on keywords detected in the body. Notes that already have a
`## Connections` section are skipped — this script only adds; it never
overwrites existing connection blocks.

Usage:
    python3 scripts/link-emails.py

Configuration:
  - VAULT_PATH    env var (default: <repo root>)
  - Edit SENDER_LINKS and KEYWORD_LINKS below for your own MOC layout.
"""

import os
import re
from pathlib import Path

VAULT_ROOT = Path(os.environ.get("VAULT_PATH", Path(__file__).resolve().parent.parent))
KNOWLEDGE_DIR = VAULT_ROOT / "TemporalLobe" / "Knowledge"

FRONTMATTER_RE = re.compile(r"^---\n(.*?)\n---\n", re.DOTALL)

# Map sender keyword → wikilink to add.
SENDER_LINKS: dict[str, str] = {
    "github":         "[[ParietalLobe/_MOC|GitHub Integration]]",
    "anthropic":      "[[PrefrontalCortex/_MOC|AI Projects]]",
    "claude":         "[[PrefrontalCortex/_MOC|AI Projects]]",
    "openai":         "[[PrefrontalCortex/_MOC|AI Projects]]",
    "google":         "[[ParietalLobe/_MOC|Google Integration]]",
    "apple":          "[[TemporalLobe/_MOC|Apple]]",
    "discord":        "[[ParietalLobe/_MOC|Discord Integration]]",
    "fly.io":         "[[Brainstem/_MOC|Infrastructure]]",
    "tldrnewsletter": "[[TemporalLobe/_MOC|TLDR Newsletter]]",
    "substack":       "[[TemporalLobe/_MOC|Substack]]",
}

# Map body keyword → wikilink to add.
KEYWORD_LINKS: dict[str, str] = {
    "security":   "[[Amygdala/_MOC|Security]]",
    "deploy":     "[[Brainstem/_MOC|Deployment]]",
    "kubernetes": "[[Brainstem/_MOC|Infrastructure]]",
    "docker":     "[[Brainstem/_MOC|Infrastructure]]",
    "agent":      "[[Cerebellum/_MOC|Automation]]",
    "llm":        "[[PrefrontalCortex/_MOC|AI Projects]]",
    "api":        "[[ParietalLobe/_MOC|Integrations]]",
}


def extract_from(content: str) -> str:
    m = FRONTMATTER_RE.match(content)
    if not m:
        return ""
    for line in m.group(1).split("\n"):
        if line.startswith("from:"):
            return line.split(":", 1)[1].strip().strip('"').lower()
    return ""


def find_connections(content: str, from_field: str) -> list[str]:
    connections: set[str] = set()

    for keyword, link in SENDER_LINKS.items():
        if keyword in from_field:
            connections.add(link)

    body = content.lower()
    for keyword, link in KEYWORD_LINKS.items():
        if keyword in body:
            connections.add(link)

    connections.add("[[TemporalLobe/_MOC|Temporal Lobe]]")
    return sorted(connections)


def main() -> None:
    if not KNOWLEDGE_DIR.exists():
        print(f"Knowledge dir not found: {KNOWLEDGE_DIR}")
        return

    updated = 0
    skipped = 0

    for fpath in sorted(KNOWLEDGE_DIR.rglob("*.md")):
        content = fpath.read_text(encoding="utf-8")

        if "## Connections" in content:
            skipped += 1
            continue

        from_field = extract_from(content)
        connections = find_connections(content, from_field)

        links_block = (
            "\n## Connections\n"
            + "\n".join(f"- {c}" for c in connections)
            + "\n"
        )
        new_content = content.rstrip() + "\n" + links_block
        fpath.write_text(new_content, encoding="utf-8")
        updated += 1
        print(f"  + {fpath.relative_to(VAULT_ROOT)}")

    print(f"\nDone: {updated} updated, {skipped} skipped")


if __name__ == "__main__":
    main()
