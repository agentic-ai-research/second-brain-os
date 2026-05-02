#!/usr/bin/env python3
"""council-health.py — Detect council degradation patterns.

Scans the most recent council transcript and surfaces three failure modes:

  1. Model / infrastructure errors (function degraded, max iterations, 4xx/5xx)
  2. Raw tool-call leakage (<tool_call>...</tool_call> appearing in plain text)
  3. No-PASS pile-up (multiple bots replying to a trivial inquiry without
     anyone calling PASS as the council protocol prescribes)

Writes a traffic-light Markdown report to:
    <VAULT_PATH>/Synapse/Council/_HEALTH.md

Idempotent. Read-only against the council state — never modifies transcripts.
Designed to be invoked every 60s by your council sync wrapper.

Configuration:
  - VAULT_PATH        env var (default: ~/Brain)
  - COUNCIL_STATE_DIR env var (default: ~/.council) — where transcript-*.jsonl lives
"""

from __future__ import annotations

import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path

VAULT = Path(os.environ.get("VAULT_PATH", "~/Brain")).expanduser()
COUNCIL = Path(os.environ.get("COUNCIL_STATE_DIR", "~/.council")).expanduser()
OUT = VAULT / "Synapse" / "Council" / "_HEALTH.md"

WINDOW = 50  # last N transcript lines to inspect

ERR_PATTERNS = [
    (re.compile(r"DEGRADED function cannot be invoked"), "Model function degraded"),
    (re.compile(r"maximum number of tool-calling iterations"), "Tool-call iteration cap hit"),
    (re.compile(r"'status':\s*4\d\d"), "4xx HTTP error"),
    (re.compile(r"'status':\s*5\d\d"), "5xx HTTP error"),
    (re.compile(r"\bRateLimitError\b|rate.limit"), "Rate limited"),
    (re.compile(r"Connection.*refused|ECONNREFUSED"), "Connection refused"),
]

TOOL_LEAK_RE = re.compile(r"<tool_call>|<parameter=", re.IGNORECASE)
TRIVIAL_INQUIRY_RE = re.compile(r"^[\s\W]{1,8}$")


def latest_transcript() -> Path | None:
    files = sorted(COUNCIL.glob("transcript-*.jsonl"))
    return files[-1] if files else None


def load_recent(path: Path, n: int) -> list[dict]:
    if not path.exists():
        return []
    try:
        lines = path.read_text(encoding="utf-8").splitlines()[-n:]
    except Exception:
        return []
    out = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return out


def text_of(msg: dict) -> str:
    return msg.get("text") or msg.get("content") or msg.get("message") or ""


def author_of(msg: dict) -> str:
    return (
        msg.get("author")
        or msg.get("from")
        or msg.get("speaker")
        or msg.get("role")
        or "?"
    )


def detect_errors(messages: list[dict]) -> list[tuple[str, str, str]]:
    hits = []
    for m in messages:
        t = text_of(m)
        if not t:
            continue
        for pat, label in ERR_PATTERNS:
            if pat.search(t):
                hits.append((author_of(m), label, t[:120]))
                break
    return hits


def detect_tool_leaks(messages: list[dict]) -> list[tuple[str, str]]:
    hits = []
    for m in messages:
        t = text_of(m)
        if t and TOOL_LEAK_RE.search(t):
            hits.append((author_of(m), t[:120]))
    return hits


def detect_no_pass_pileup(messages: list[dict]) -> list[tuple[str, int]]:
    """Find inquiries that triggered 4+ bot replies with zero PASS calls."""
    pileups = []
    last_inq = None
    last_inq_text = ""
    replies_since: list[str] = []
    pass_seen = False

    for m in messages:
        author = author_of(m)
        text = text_of(m)

        if author == "_inquiry_":
            if (
                last_inq
                and len(replies_since) >= 4
                and not pass_seen
                and TRIVIAL_INQUIRY_RE.match(last_inq_text)
            ):
                pileups.append((last_inq_text.strip()[:60], len(replies_since)))
            last_inq = m
            last_inq_text = text
            replies_since = []
            pass_seen = False
            continue

        if last_inq is None:
            continue
        if author in {"_inquiry_", "?"}:
            continue
        if "PASS" in text and "reason" in text.lower():
            pass_seen = True
        replies_since.append(author)

    if (
        last_inq
        and len(replies_since) >= 4
        and not pass_seen
        and TRIVIAL_INQUIRY_RE.match(last_inq_text)
    ):
        pileups.append((last_inq_text.strip()[:60], len(replies_since)))
    return pileups


def render_report(transcript: Path, errors, leaks, pileups) -> str:
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    overall = "🟢 Healthy"
    if errors or leaks:
        overall = "🔴 Degraded"
    elif pileups:
        overall = "🟡 Discipline drift"

    lines = [
        "---",
        "type: state",
        "tags: [domain/council, concept/health, concept/monitor]",
        'parent: "[[Synapse/Council/_MOC]]"',
        "---",
        "",
        "# 🩺 Council Health",
        "",
        f"**Status:** {overall}  ",
        f"**Window:** last {WINDOW} messages of `{transcript.name}`  ",
        f"**Checked:** {now}",
        "",
    ]

    lines += ["## Model / Infrastructure Errors", ""]
    if errors:
        for author, label, snippet in errors[:8]:
            lines.append(f"- 🔴 **{author}** — {label}")
            lines.append(f"  > `{snippet}`")
    else:
        lines.append("- 🟢 None detected")
    lines.append("")

    lines += ["## Tool-Call Leakage", ""]
    if leaks:
        for author, snippet in leaks[:6]:
            lines.append(f"- 🔴 **{author}** emitted raw `<tool_call>` markup")
            lines.append(f"  > `{snippet[:80]}…`")
    else:
        lines.append("- 🟢 None detected")
    lines.append("")

    lines += ["## No-PASS Pile-ups", ""]
    if pileups:
        for inq, n in pileups[:6]:
            lines.append(
                f"- 🟡 Inquiry `{inq}` triggered **{n} replies** without anyone calling PASS"
            )
    else:
        lines.append("- 🟢 None detected — discipline holding")
    lines.append("")

    if errors or leaks or pileups:
        lines += ["## Recommended actions", ""]
        if any("degraded" in lbl.lower() for _, lbl, _ in errors):
            lines.append(
                "- Model function degraded → wait for auto-recovery, "
                "or trigger fallback to your local model"
            )
        if any("iteration cap" in lbl for _, lbl, _ in errors):
            lines.append("- Iteration cap hit → restart the affected bot's launchd agent")
        if leaks:
            lines.append(
                "- Tool-call leakage → restart the affected bot; "
                "the tool parser entered a bad state"
            )
        if pileups:
            lines.append(
                "- Pile-up on trivial input → review the chair bot's prompt; "
                "the PASS rule is not being enforced"
            )
        lines.append("")

    return "\n".join(lines)


def main() -> int:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    transcript = latest_transcript()
    if not transcript:
        OUT.write_text("# 🩺 Council Health\n\nNo transcript found.\n", encoding="utf-8")
        print("council-health: no transcript")
        return 0

    messages = load_recent(transcript, WINDOW)
    errors = detect_errors(messages)
    leaks = detect_tool_leaks(messages)
    pileups = detect_no_pass_pileup(messages)

    report = render_report(transcript, errors, leaks, pileups)
    try:
        old_content = OUT.read_text(encoding="utf-8")
    except FileNotFoundError:
        old_content = ""
    if report != old_content:
        OUT.write_text(report, encoding="utf-8")
        status = "DEGRADED" if (errors or leaks) else ("DRIFT" if pileups else "OK")
        print(
            f"council-health: {status} — "
            f"errors={len(errors)} leaks={len(leaks)} pileups={len(pileups)}"
        )
    else:
        print("council-health: no change")
    return 0


if __name__ == "__main__":
    sys.exit(main())
