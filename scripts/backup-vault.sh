#!/usr/bin/env bash
# backup-vault.sh — Three-layer vault backup
#
# Layer 1: git commit + push   → GitHub private repo (version history)
# Layer 2: rsync → Google Drive → disaster recovery mirror (offsite)
# Layer 3: rsync → external drive → opportunistic fast local copy
#
# Schedule: daily at 02:00 via com.yourvault.backup.plist
#
# Prerequisites:
#   - git initialized in VAULT with remote "origin" set to a private GitHub repo
#   - GitHub CLI (gh) authenticated, OR SSH key configured for GitHub
#   - Google Drive for Desktop installed and mounted
#
# Usage:
#   bash scripts/backup-vault.sh
#   bash scripts/backup-vault.sh /path/to/vault /path/to/gdrive-backup

set -euo pipefail

# ── Configuration — edit these ───────────────────────────────────────────────
VAULT="${1:-$HOME/Brain}"
GDRIVE="${2:-$HOME/Library/CloudStorage/GoogleDrive-YOU@gmail.com/My Drive/Brain_Backup}"
EXTERNAL_DRIVE_LABEL="YOURDRIVE"   # Leave blank to skip external drive backup
LOG="$VAULT/heartbeat.log"
# ─────────────────────────────────────────────────────────────────────────────

log() { echo "[$(date '+%Y-%m-%d %H:%M')] $*" >> "$LOG"; }

if [ ! -d "$VAULT" ]; then
    echo "❌ Vault not found: $VAULT" && exit 1
fi

log "BACKUP START"

# ── Layer 1: Git version history ─────────────────────────────────────────────
cd "$VAULT"
if git rev-parse --git-dir > /dev/null 2>&1; then
    git add -A
    if ! git diff --cached --quiet; then
        git commit -m "auto: $(date '+%Y-%m-%d %H:%M')"
        if git push origin main 2>>"$LOG"; then
            log "git commit+push OK"
        else
            log "WARN: git push failed (offline?) — committed locally, will push next run"
        fi
    else
        log "git: no changes since last commit"
    fi
else
    log "WARN: vault is not a git repo — run: git init $VAULT"
fi

# ── Layer 2: rsync → Google Drive ────────────────────────────────────────────
GDRIVE_PARENT="$(dirname "$GDRIVE")"
if [ -d "$GDRIVE_PARENT" ]; then
    mkdir -p "$GDRIVE"
    rsync -a --delete \
        --exclude='.git/' \
        --exclude='node_modules/' \
        --exclude='*.jsonl' \
        --exclude='heartbeat.log' \
        --exclude='sessions/' \
        --exclude='**/.cache/' \
        "$VAULT/" "$GDRIVE/"
    log "rsync → Google Drive OK"
else
    log "WARN: Google Drive not mounted at $GDRIVE_PARENT — skipping"
fi

# ── Layer 3: rsync → external drive (opportunistic) ──────────────────────────
if [ -n "$EXTERNAL_DRIVE_LABEL" ] && [ -d "/Volumes/$EXTERNAL_DRIVE_LABEL" ]; then
    EXT="/Volumes/$EXTERNAL_DRIVE_LABEL/Brain_Backup"
    mkdir -p "$EXT"
    rsync -a --delete \
        --exclude='.git/' \
        --exclude='node_modules/' \
        --exclude='*.jsonl' \
        --exclude='**/.cache/' \
        "$VAULT/" "$EXT/"
    log "rsync → $EXTERNAL_DRIVE_LABEL OK"
fi

log "BACKUP END"

# ── Restore cheatsheet ────────────────────────────────────────────────────────
# Single file:          git -C ~/Brain checkout HEAD~1 -- path/to/note.md
# Find when it changed: git -C ~/Brain log --oneline -- path/to/note.md
# Roll back corruption: git -C ~/Brain reset --hard <sha>
# Verify backup health: grep BACKUP ~/Brain/heartbeat.log | tail -10
