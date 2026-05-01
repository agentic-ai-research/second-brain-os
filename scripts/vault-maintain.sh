#!/usr/bin/env bash
# vault-maintain.sh — Runs all idempotent vault hygiene scripts.
#
# Safe to run repeatedly. Designed to be called by launchd (macOS) or cron.
# Schedule: every hour via com.yourvault.maintain.plist
#
# Usage:
#   bash scripts/vault-maintain.sh
#   bash scripts/vault-maintain.sh /path/to/your/vault

set -e

VAULT="${1:-$HOME/Brain}"
LOG="$VAULT/heartbeat.log"
TS=$(date '+%Y-%m-%d %H:%M:%S')

if [ ! -d "$VAULT" ]; then
    echo "❌ Vault not found: $VAULT"
    exit 1
fi

echo "[$TS] [INFO] vault-maintain starting" >> "$LOG"
cd "$VAULT"

# 1. Add parent: frontmatter to any notes that are missing it
if [ -f scripts/add-parent-links.py ]; then
    PARENT_OUT=$(python3 scripts/add-parent-links.py 2>&1 | tail -1)
    echo "[$TS] [INFO] add-parent-links: $PARENT_OUT" >> "$LOG"
fi

# 2. Tag imported email notes by sender domain
if [ -f scripts/tag-emails.py ]; then
    TAG_OUT=$(python3 scripts/tag-emails.py 2>&1 | tail -1)
    echo "[$TS] [INFO] tag-emails: $TAG_OUT" >> "$LOG"
fi

# 3. Add ## Connections footers to email notes
if [ -f scripts/link-emails.py ]; then
    LINK_OUT=$(python3 scripts/link-emails.py 2>&1 | tail -1)
    echo "[$TS] [INFO] link-emails: $LINK_OUT" >> "$LOG"
fi

# 4. Archive stale agent context files (>7 days old)
if [ -f scripts/archive_stale_tasks.sh ]; then
    bash scripts/archive_stale_tasks.sh >> "$LOG" 2>&1
fi

echo "[$TS] [INFO] vault-maintain complete" >> "$LOG"
echo "✅ Vault maintenance complete. Log: $LOG"
