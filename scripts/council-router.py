#!/usr/bin/env python3
"""council-router.py — Route vault questions to the AI council.

Watches `Synapse/Council/Questions/` for notes with `status: pending`. For each:
  1. Reads question text + mode from the note (frontmatter + body).
  2. Posts the question to the council chat (Telegram, in this implementation).
  3. Stamps the note's frontmatter:
       status: pending  ->  in-deliberation
       correlation_id: <chat_message_id>

Idempotent. Safe to run repeatedly. Designed to be invoked every 60s by launchd
or cron.

Configuration:
  - Telegram credentials are loaded from `~/.council/.env` (TELEGRAM_BOT_TOKEN).
    See `config/.env.example` for the format.
  - Council chat ID can be set via the COUNCIL_CHAT_ID environment variable, or
    will fall back to the placeholder below — replace it with your own chat ID.

This script does NOT come with bot credentials. You bring your own.
"""

import json
import os
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

# ── Configuration — edit these for your setup ────────────────────────────────
VAULT = Path(os.environ.get("VAULT_PATH", "~/Brain")).expanduser()
QUESTIONS_DIR = VAULT / "Synapse" / "Council" / "Questions"
ENV_FILE = Path(os.environ.get("COUNCIL_ENV", "~/.council/.env")).expanduser()
COUNCIL_CHAT_ID = os.environ.get("COUNCIL_CHAT_ID", "<<YOUR_TELEGRAM_CHAT_ID>>")
# ─────────────────────────────────────────────────────────────────────────────

FM_RE = re.compile(r"^(---\n)(.*?)(\n---\n)", re.DOTALL)


def load_env(path: Path) -> dict[str, str]:
    """Load KEY=VALUE pairs from a .env file. Lines starting with # are ignored."""
    env: dict[str, str] = {}
    if not path.exists():
        return env
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, _, v = line.partition("=")
        env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def parse_frontmatter(content: str) -> tuple[dict[str, str], str, str, str]:
    """Return (frontmatter_dict, fm_prefix, fm_body, fm_suffix). Empty dict if no FM."""
    m = FM_RE.match(content)
    if not m:
        return {}, "", "", ""
    fm_body = m.group(2)
    fm: dict[str, str] = {}
    for line in fm_body.splitlines():
        if ":" not in line:
            continue
        k, _, v = line.partition(":")
        fm[k.strip()] = v.strip().strip('"').strip("'")
    return fm, m.group(1), fm_body, m.group(3)


def extract_question(content: str) -> str:
    """Pull the first ## Question section's body."""
    m = re.search(r"##\s*Question\s*\n+(.+?)(?=\n##\s|\Z)", content, re.DOTALL)
    if not m:
        body = FM_RE.sub("", content, count=1).strip()
        return body[:1500]
    return m.group(1).strip()[:1500]


def telegram_send(token: str, chat_id: str, text: str) -> dict:
    """Send a message via the Telegram Bot API."""
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    data = urllib.parse.urlencode({
        "chat_id": chat_id,
        "text": text,
        "disable_web_page_preview": "true",
    }).encode("utf-8")
    req = urllib.request.Request(url, data=data, method="POST")
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def update_note(path: Path, message_id: int) -> None:
    """Flip status to in-deliberation and set correlation_id."""
    content = path.read_text(encoding="utf-8")
    m = FM_RE.match(content)
    if not m:
        return
    fm = m.group(2)
    fm = re.sub(r"^status:\s*.*$", "status: in-deliberation", fm, flags=re.MULTILINE)
    if "correlation_id:" in fm:
        fm = re.sub(
            r"^correlation_id:\s*.*$",
            f'correlation_id: "{message_id}"',
            fm,
            flags=re.MULTILINE,
        )
    else:
        fm = fm.rstrip() + f'\ncorrelation_id: "{message_id}"'
    new = m.group(1) + fm + m.group(3) + content[m.end():]
    path.write_text(new, encoding="utf-8")


def main() -> int:
    if not QUESTIONS_DIR.exists():
        print(f"council-router: no Questions dir at {QUESTIONS_DIR}")
        return 0

    env = load_env(ENV_FILE)
    token = env.get("TELEGRAM_BOT_TOKEN")
    if not token:
        print(f"council-router: TELEGRAM_BOT_TOKEN missing from {ENV_FILE}")
        return 1

    if COUNCIL_CHAT_ID.startswith("<<"):
        print("council-router: COUNCIL_CHAT_ID not configured. "
              "Set it via env var or edit the script header.")
        return 1

    posted, skipped, failed = 0, 0, 0

    for note in sorted(QUESTIONS_DIR.glob("*.md")):
        if note.name.startswith("."):
            continue
        try:
            content = note.read_text(encoding="utf-8")
        except Exception:
            continue

        fm, _, _, _ = parse_frontmatter(content)
        if fm.get("type") != "council-question":
            skipped += 1
            continue
        if fm.get("status") != "pending":
            skipped += 1
            continue

        question = extract_question(content)
        mode = fm.get("mode", "DECIDE").upper()
        if mode not in {"DECIDE", "VERIFY", "EXPLORE", "DEBATE"}:
            mode = "DECIDE"

        msg = f"🎯 INQUIRY [mode={mode}]: {question}"

        try:
            resp = telegram_send(token, COUNCIL_CHAT_ID, msg)
        except Exception as e:
            print(f"council-router: send failed for {note.name}: {e}")
            failed += 1
            continue

        if not resp.get("ok"):
            print(f"council-router: API rejected {note.name}: {resp.get('description')}")
            failed += 1
            continue

        message_id = resp["result"]["message_id"]
        update_note(note, message_id)
        print(f"council-router: posted {note.name} (msg_id={message_id})")
        posted += 1

    print(f"council-router: {posted} posted, {skipped} skipped, {failed} failed")
    return 0 if failed == 0 else 2


if __name__ == "__main__":
    sys.exit(main())
