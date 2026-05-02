#!/usr/bin/env python3
"""council-heal.py — Auto-recover degraded bots when health stays red.

Reads `<VAULT_PATH>/Synapse/Council/_HEALTH.md` (produced by council-health.py).
Tracks consecutive red cycles per bot in
`<VAULT_PATH>/scripts/.council-heal-state.json`.
When a bot has been degraded for THRESHOLD consecutive cycles, kicks the
corresponding launchd agent. Resets the counter on green. A cooldown prevents
re-kicking the same bot more than once per COOLDOWN_S seconds.

Idempotent. Designed to run every 60s — invoked by your council sync wrapper
AFTER council-health.py has produced the latest report.

Configuration:
  - VAULT_PATH         env var (default: ~/Brain)
  - Edit BOT_AGENT below to map your bot names to launchd agent labels.
  - On Linux, replace `launchctl kickstart` with the equivalent systemd
    `systemctl --user restart <unit>`.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

VAULT = Path(os.environ.get("VAULT_PATH", "~/Brain")).expanduser()
HEALTH = VAULT / "Synapse" / "Council" / "_HEALTH.md"
STATE = VAULT / "scripts" / ".council-heal-state.json"
LOG = VAULT / "heartbeat.log"

# How many consecutive red cycles before auto-kicking a bot.
THRESHOLD = 3

# Don't re-kick the same bot more than once within this many seconds.
COOLDOWN_S = 600

# Map bot display names (as they appear in _HEALTH.md) to launchd agent labels.
# Edit for your setup. Bot names here MUST match what council-health.py emits.
BOT_AGENT = {
    "bot_alpha": "com.example.council.bot_alpha",
    "bot_beta":  "com.example.council.bot_beta",
}

DEGRADED_RE = re.compile(r"^\-\s+🔴\s+\*\*([A-Za-z0-9_]+)\*\*", re.MULTILINE)


def log(msg: str) -> None:
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(f"[{ts}] [HEAL] {msg}\n")


def load_state() -> dict:
    if STATE.exists():
        try:
            return json.loads(STATE.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            pass
    return {"red": {}, "kick": {}}


def save_state(state: dict) -> None:
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(state, indent=2), encoding="utf-8")


def degraded_bots() -> set[str]:
    if not HEALTH.exists():
        return set()
    text = HEALTH.read_text(encoding="utf-8")
    return set(DEGRADED_RE.findall(text))


def kick(agent: str) -> bool:
    """Restart the launchd agent. Returns True on success."""
    uid = os.getuid()
    try:
        subprocess.run(
            ["launchctl", "kickstart", "-k", f"gui/{uid}/{agent}"],
            check=True, capture_output=True, text=True, timeout=15,
        )
        return True
    except subprocess.CalledProcessError as e:
        log(f"kickstart failed for {agent}: {e.stderr.strip()}")
        return False
    except subprocess.TimeoutExpired:
        log(f"kickstart timeout for {agent}")
        return False
    except FileNotFoundError:
        log(f"launchctl not found — are you on macOS? Adapt this for your platform.")
        return False


def main() -> int:
    if not HEALTH.exists():
        log("no _HEALTH.md yet — skipping")
        return 0

    state = load_state()
    red_counts: dict = state.setdefault("red", {})
    last_kick: dict = state.setdefault("kick", {})

    degraded = degraded_bots()
    now = int(time.time())
    actions: list[str] = []

    for bot, agent in BOT_AGENT.items():
        if bot in degraded:
            count = red_counts.get(bot, 0) + 1
            red_counts[bot] = count

            if count >= THRESHOLD:
                last = last_kick.get(bot, 0)
                if now - last < COOLDOWN_S:
                    actions.append(
                        f"{bot} red {count}× (in cooldown {COOLDOWN_S - (now - last)}s)"
                    )
                    continue

                if kick(agent):
                    log(f"AUTO-KICKED {bot} ({agent}) after {count} consecutive red cycles")
                    last_kick[bot] = now
                    red_counts[bot] = 0
                    actions.append(f"kicked {bot}")
                else:
                    actions.append(f"failed to kick {bot}")
            else:
                actions.append(f"{bot} red {count}/{THRESHOLD}")
        else:
            prev = red_counts.get(bot, 0)
            if prev > 0:
                log(f"{bot} recovered (was red {prev}×)")
                actions.append(f"{bot} recovered")
            red_counts[bot] = 0

    save_state(state)
    summary = "; ".join(actions) if actions else "all green"
    print(f"council-heal: {summary}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
