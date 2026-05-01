#!/usr/bin/env python3
"""Vault doctor — health check for the Obsidian Brain vault.

Reports orphans, broken links, missing frontmatter, exposed secrets, and stale
heartbeat. Read-only; never modifies the vault.

Usage:
    python3 scripts/vault-doctor.py

Set VAULT below to your vault's absolute path, or pass it as an argument:
    python3 scripts/vault-doctor.py /path/to/your/vault
"""

import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

# ── Configuration ────────────────────────────────────────────────────────────
VAULT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("~/Brain").expanduser()
SKIP_DIRS = {".obsidian", ".cache", "node_modules", "sessions", ".git", ".trash"}

# Patterns that look like real credentials. Extend as needed.
SECRET_PATTERNS = [
    re.compile(r"nvapi-[A-Za-z0-9_-]{20,}"),             # NVIDIA NIM
    re.compile(r"github_pat_[A-Za-z0-9_-]{20,}"),         # GitHub PAT
    re.compile(r"sk-or-v1-[a-f0-9]{20,}"),                # OpenRouter
    re.compile(r"sk-[A-Za-z0-9]{40,}"),                   # OpenAI
    re.compile(r"AIza[0-9A-Za-z_-]{35}"),                 # Google API
    re.compile(r"fc-[a-f0-9]{20,}"),                      # Fireworks
    re.compile(r"tvly-(?:dev-)?[A-Za-z0-9_-]{20,}"),      # Tavily
    re.compile(r"wandb_v1_[A-Za-z0-9_-]{30,}"),           # Weights & Biases
    re.compile(r"MT[A-Za-z0-9]{20,}\.[A-Za-z0-9_-]{6,}\.[A-Za-z0-9_-]{20,}"),  # Discord
    re.compile(r"xox[baprs]-[0-9A-Za-z\-]{10,}"),        # Slack
    re.compile(r"(?i)AKIA[0-9A-Z]{16}"),                  # AWS Access Key
]

FM_RE = re.compile(r"^---\n(.*?)\n---\n", re.DOTALL)
WIKILINK_RE = re.compile(r"\[\[([^\]|#\\]+)(?:\\?[#|][^\]]*)?\]\]")

# Files exempt from secret scanning (they may list credential names/formats)
SCAN_EXEMPT = {"Keys.md", "vault-doctor.py", "SECURITY.md"}
# ─────────────────────────────────────────────────────────────────────────────


def iter_notes():
    for root, dirs, files in os.walk(VAULT):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for f in files:
            if f.endswith(".md"):
                yield Path(root) / f


def main():
    if not VAULT.exists():
        print(f"❌ Vault not found: {VAULT}")
        sys.exit(2)

    notes = list(iter_notes())
    print(f"📊 Vault doctor — scanning {len(notes)} notes in {VAULT}\n")

    no_frontmatter = []
    no_parent = []
    no_tags = []
    secrets_found = []
    all_titles = set()
    all_links = []

    for n in notes:
        rel = n.relative_to(VAULT)
        try:
            content = n.read_text(encoding="utf-8")
        except Exception:
            continue

        all_titles.add(n.stem)

        m = FM_RE.match(content)
        if not m:
            no_frontmatter.append(rel)
            fm = ""
        else:
            fm = m.group(1)

        if "parent:" not in fm:
            no_parent.append(rel)
        if "tags:" not in fm:
            no_tags.append(rel)

        # Secret scan — skip exempt files
        if n.name not in SCAN_EXEMPT:
            for pat in SECRET_PATTERNS:
                for hit in pat.finditer(content):
                    secrets_found.append((rel, hit.group(0)[:30] + "..."))

        for link in WIKILINK_RE.findall(content):
            all_links.append((rel, link.strip()))

    # Broken link detection
    broken = [
        (src, tgt) for src, tgt in all_links
        if tgt.split("/")[-1] not in all_titles and tgt not in all_titles
    ]

    # Heartbeat freshness
    hb = VAULT / "heartbeat.log"
    hb_age_min = None
    if hb.exists():
        hb_age_min = round(
            (datetime.now(timezone.utc).timestamp() - hb.stat().st_mtime) / 60
        )

    # ── Report ───────────────────────────────────────────────────────────────
    def section(title, items, fmt=lambda x: str(x), limit=10):
        print(f"\n=== {title}: {len(items)} ===")
        for i in items[:limit]:
            print(f"  • {fmt(i)}")
        if len(items) > limit:
            print(f"  … ({len(items) - limit} more)")

    section("🚨 Exposed secrets",    secrets_found, lambda x: f"{x[0]} → {x[1]}")
    section("🔗 Broken wikilinks",   broken,        lambda x: f"{x[0]} → [[{x[1]}]]", limit=15)
    section("📭 Missing frontmatter", no_frontmatter)
    section("🧭 Missing parent field", no_parent)
    section("🏷️  Missing tags",       no_tags)

    print("\n=== 🩺 Heartbeat ===")
    if hb_age_min is None:
        print("  ⚪ No heartbeat.log found — automation may not be running")
    elif hb_age_min < 60:
        print(f"  🟢 Healthy (last run {hb_age_min} min ago)")
    elif hb_age_min < 1440:
        print(f"  🟡 Stale ({hb_age_min} min ago) — check launchd/cron")
    else:
        days = hb_age_min // 1440
        print(f"  🔴 Down ({days}d ago) — run `bash scripts/vault-maintain.sh`")

    print(f"\n{'✅ Vault healthy' if not secrets_found else '❌ Secrets found — rotate immediately'}")

    # Non-zero exit if secrets found (useful in CI)
    sys.exit(1 if secrets_found else 0)


if __name__ == "__main__":
    main()
