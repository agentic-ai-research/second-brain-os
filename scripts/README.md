# Scripts

All scripts are **idempotent** — safe to run repeatedly. They only add what is missing
and never delete or overwrite intentional content.

## Quick Reference

| Script | Runs | What it does |
|--------|------|-------------|
| `vault-maintain.sh` | Hourly (launchd) | Orchestrates all hygiene scripts |
| `vault-doctor.py` | On demand | Health scan: secrets, broken links, missing frontmatter |
| `add-parent-links.py` | Via maintain | Inserts `parent:` frontmatter into new notes |
| `tag-emails.py` | Via maintain | Tags email-imported notes by sender domain |
| `link-emails.py` | Via maintain | Adds `## Connections` footer to email notes |
| `session-ingest.py` | Every 30 min (launchd) | Converts external session JSONLs into markdown notes |
| `backup-vault.sh` | Daily 02:00 (launchd) | git commit+push + rsync to Google Drive |
| `council-router.py` | Every 60s (council sync) | Posts queued vault questions to the council chat |
| `council-health.py` | Every 60s (council sync) | Detects degradation patterns; writes `_HEALTH.md` |
| `council-heal.py` | Every 60s (council sync) | Auto-restarts bots stuck red for 3+ cycles |

---

## vault-doctor.py

The most important script. Run it whenever the vault feels like it has drifted.

```bash
python3 scripts/vault-doctor.py
# or with a custom path:
python3 scripts/vault-doctor.py /path/to/your/vault
```

**Output sections:**
- 🚨 Exposed secrets — patterns that match real credentials (fails with exit code 1)
- 🔗 Broken wikilinks — `[[links]]` pointing at notes that don't exist
- 📭 Missing frontmatter — notes without a `---` YAML block
- 🧭 Missing parent field — notes not yet wired into the graph
- 🏷️ Missing tags — notes with no tag classification
- 🩺 Heartbeat — how long ago the automation last ran

The script exits with code `1` if any secrets are found — useful in CI pipelines.

---

## vault-maintain.sh

The hourly orchestrator. Called by the launchd plist; can also be run manually.

```bash
bash scripts/vault-maintain.sh
```

To run on a different vault:
```bash
bash scripts/vault-maintain.sh /path/to/your/vault
```

---

## add-parent-links.py

Scans every `.md` file. If `parent:` is missing from the frontmatter, it infers the
correct parent from the folder the note lives in and inserts it.

**Customise the folder→parent map** at the top of the file:
```python
PARENT_MAP = {
    "PrefrontalCortex": "[[PrefrontalCortex/_MOC]]",
    "MyCustomFolder":   "[[MyCustomFolder/_MOC]]",
    # add your folders here
}
```

---

## backup-vault.sh

Three-layer backup. Edit the configuration variables at the top before running:

```bash
VAULT="$HOME/Brain"                               # your vault path
GDRIVE="$HOME/Library/CloudStorage/..."          # your Google Drive path
EXTERNAL_DRIVE_LABEL="YOURDRIVE"                  # your external drive name
```

Then run manually once to verify:
```bash
bash scripts/backup-vault.sh
grep BACKUP ~/Brain/heartbeat.log | tail -5
```

---

## Setting Up Automation (macOS)

### Hourly maintenance

```bash
# 1. Copy and edit the plist
cp ../config/launchd/com.yourvault.maintain.plist ~/Library/LaunchAgents/
# Edit: replace VAULT_PATH with your vault's absolute path

# 2. Load it
launchctl load ~/Library/LaunchAgents/com.yourvault.maintain.plist

# 3. Verify
launchctl list | grep yourvault
```

### Daily backup

```bash
cp ../config/launchd/com.yourvault.backup.plist ~/Library/LaunchAgents/
# Edit: replace VAULT_PATH with your vault's absolute path
launchctl load ~/Library/LaunchAgents/com.yourvault.backup.plist
```

---

## Setting Up Automation (Linux / cron)

```cron
# Hourly maintenance
0 * * * * /bin/bash /home/USER/Brain/scripts/vault-maintain.sh

# Daily backup at 02:00
0 2 * * * /bin/bash /home/USER/Brain/scripts/backup-vault.sh
```

---

## The Council Scripts

The three `council-*.py` scripts run together — typically once a minute, in
order:

```mermaid
flowchart LR
  A[council-router.py<br/>watch Questions/ →<br/>post to chat] --> B[<i>bots reply<br/>asynchronously</i>]
  B --> C[council-health.py<br/>scan transcript →<br/>write _HEALTH.md]
  C --> D[council-heal.py<br/>auto-restart<br/>red bots]
  D -.-> A
```

### council-router.py

Watches `Synapse/Council/Questions/` for notes with `status: pending`. For each
new question, it posts the body to your council chat (Telegram, in this
implementation) and stamps the note's frontmatter from `pending` to
`in-deliberation` with a correlation ID.

**Configuration:** TELEGRAM_BOT_TOKEN in `~/.council/.env`. COUNCIL_CHAT_ID
either via env var or as a constant near the top of the file. The script
refuses to run if the chat ID is still the placeholder.

**Bring your own bot.** The script does not include credentials.

### council-health.py

Reads the most recent transcript JSONL produced by your council harness and
writes a traffic-light report to `Synapse/Council/_HEALTH.md`. The report
flags three failure modes:

- 🔴 Model / infrastructure errors (rate limits, function-degraded, 4xx/5xx)
- 🔴 Tool-call leakage (raw `<tool_call>` markup appearing as plain text)
- 🟡 No-PASS pile-ups (multiple bots replying to a trivial input without
  anyone calling PASS)

**Configuration:** `COUNCIL_STATE_DIR` env var (default `~/.council`) — where
the transcript JSONL files live.

### council-heal.py

Reads `_HEALTH.md` (the output of council-health.py) and counts how many
consecutive cycles each bot has been red. After three reds, the corresponding
launchd agent is auto-restarted (`launchctl kickstart -k`). A 10-minute
cooldown prevents thrashing.

**Configuration:** edit `BOT_AGENT` near the top of the file to map your bot
display names to launchd agent labels. On Linux, swap the
`launchctl kickstart` call for `systemctl --user restart <unit>`.

The three scripts are deliberately independent. You can use the router on its
own, or the health check on its own, or all three together.

---

## session-ingest.py

A template for the common pattern: an external tool (a chat client, an AI
agent harness, a coding assistant) writes session transcripts as JSONL files,
and you want them to land in the vault as readable markdown notes.

```bash
python3 scripts/session-ingest.py
```

The script reads from `<VAULT>/sessions/*.jsonl` and writes to
`<VAULT>/Hippocampus/Experiences/sessions/YYYY-MM-DD/HH-channel-id.md`. State
is tracked in `.session-ingest-state.json` so re-runs are idempotent.

**Adapt this for your own JSONL format** — the `parse_messages` and
`render_markdown` functions are the parts you'll customise.

---

## Adding New Scripts

Follow these conventions:
1. Script is idempotent (safe to run multiple times)
2. Accepts a `VAULT_PATH` env var or argv[1] for the vault path
3. Prints a one-line summary at the end (captured by vault-maintain.sh)
4. Appends to `heartbeat.log`, never overwrites
5. Exits with code `0` on success, non-zero on hard failure
6. No hardcoded credentials. Read them from a `.env` file or env var.
