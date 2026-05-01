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
| `backup-vault.sh` | Daily 02:00 (launchd) | git commit+push + rsync to Google Drive |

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

## Adding New Scripts

Follow these conventions:
1. Script is idempotent (safe to run multiple times)
2. Accepts optional vault path as first argument
3. Prints a one-line summary at the end (captured by vault-maintain.sh)
4. Appends to `heartbeat.log`, never overwrites
5. Exits with code `0` on success, non-zero on hard failure
