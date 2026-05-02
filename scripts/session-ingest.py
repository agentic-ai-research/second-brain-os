#!/usr/bin/env python3
"""session-ingest.py — Convert external session JSONLs into Obsidian markdown.

A template for the common pattern: an external tool (a chat client, an AI
agent harness, a coding assistant) writes session transcripts as JSONL files,
and you want them to land in the vault as readable markdown notes. This
script is the skeleton.

It reads:   <SESSIONS_DIR>/*.jsonl  (+ optional *.meta.json)
It writes:  <VAULT_PATH>/Hippocampus/Experiences/sessions/YYYY-MM-DD/HH-channel.md

State (which files have been ingested) is tracked in
`<VAULT_PATH>/scripts/.session-ingest-state.json` so re-runs are idempotent.

Usage:
    python3 scripts/session-ingest.py

Configuration (env vars):
  - VAULT_PATH        default: ~/Brain
  - SESSIONS_DIR      default: <VAULT_PATH>/sessions

Adapt the `parse_messages` and `render_markdown` functions for your own JSONL
format. Everything else (state tracking, output layout, slug generation) is
generic.
"""

from __future__ import annotations

import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

VAULT = Path(os.environ.get("VAULT_PATH", "~/Brain")).expanduser()
SESSIONS_DIR = Path(os.environ.get("SESSIONS_DIR", VAULT / "sessions")).expanduser()
EXPERIENCES_DIR = VAULT / "Hippocampus" / "Experiences" / "sessions"
STATE_FILE = VAULT / "scripts" / ".session-ingest-state.json"


def load_state() -> dict:
    if STATE_FILE.exists():
        try:
            return json.loads(STATE_FILE.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            pass
    return {"processed": {}}


def save_state(state: dict) -> None:
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "untitled"


def parse_messages(jsonl_path: Path) -> list[dict]:
    """Parse a JSONL transcript into a clean list of {role, text, ts} dicts.

    Adjust this for your own JSONL schema. The default expects:
      {"role": "user|assistant", "content": "...", "timestamp": "..."}
    """
    messages: list[dict] = []
    for line in jsonl_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue

        role = msg.get("role", "")
        if role not in ("user", "assistant"):
            continue

        content = msg.get("content", "")
        if isinstance(content, list):
            text = " ".join(
                c.get("text", "") for c in content if c.get("type") == "text"
            ).strip()
        else:
            text = str(content).strip()

        if not text:
            continue

        messages.append({
            "role": role,
            "text": text,
            "ts": msg.get("timestamp") or msg.get("ts") or "",
        })
    return messages


def render_markdown(session_id: str, messages: list[dict], meta: dict) -> str:
    """Convert a parsed message list + meta into a single markdown note."""
    title = meta.get("title") or session_id
    started = meta.get("started_at") or (messages[0]["ts"] if messages else "")
    ended = meta.get("ended_at") or (messages[-1]["ts"] if messages else "")
    channel = meta.get("channel", "unknown")

    lines = [
        "---",
        "type: experience",
        "tags: [domain/sessions, status/captured]",
        'parent: "[[Hippocampus/Experiences/_MOC]]"',
        f"session_id: \"{session_id}\"",
        f"channel: \"{channel}\"",
        f"started: \"{started}\"",
        f"ended: \"{ended}\"",
        "---",
        "",
        f"# {title}",
        "",
        f"*Channel: {channel}* · *Captured: {datetime.now(timezone.utc).isoformat()}*",
        "",
        "---",
        "",
    ]

    for m in messages:
        speaker = "**You**" if m["role"] == "user" else "**Assistant**"
        lines.append(f"{speaker}: {m['text']}")
        lines.append("")

    return "\n".join(lines)


def output_path_for(session_id: str, meta: dict) -> Path:
    """Decide where the rendered note lands. YYYY-MM-DD/HH-channel-id.md by default."""
    started = meta.get("started_at", "")
    try:
        dt = datetime.fromisoformat(started.replace("Z", "+00:00"))
    except (ValueError, TypeError):
        dt = datetime.now(timezone.utc)
    date_dir = dt.strftime("%Y-%m-%d")
    hh = dt.strftime("%H")
    channel = slug(meta.get("channel", "unknown"))
    return EXPERIENCES_DIR / date_dir / f"{hh}-{channel}-{session_id[:8]}.md"


def main() -> int:
    if not SESSIONS_DIR.exists():
        print(f"session-ingest: sessions dir not found at {SESSIONS_DIR}")
        return 0

    state = load_state()
    processed: dict = state.setdefault("processed", {})

    new_count = 0
    for jsonl in sorted(SESSIONS_DIR.glob("*.jsonl")):
        session_id = jsonl.stem
        mtime = jsonl.stat().st_mtime
        if processed.get(session_id, 0) >= mtime:
            continue

        meta_path = jsonl.with_suffix(".meta.json")
        meta: dict = {}
        if meta_path.exists():
            try:
                meta = json.loads(meta_path.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                meta = {}

        messages = parse_messages(jsonl)
        if not messages:
            continue

        rendered = render_markdown(session_id, messages, meta)
        out = output_path_for(session_id, meta)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(rendered, encoding="utf-8")

        processed[session_id] = mtime
        new_count += 1
        print(f"  + {out.relative_to(VAULT)}")

    save_state(state)
    print(f"session-ingest: {new_count} new session(s) ingested")
    return 0


if __name__ == "__main__":
    sys.exit(main())
