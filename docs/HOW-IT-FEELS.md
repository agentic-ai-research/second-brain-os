# How It Feels to Use This

Three short scenes from inside a working vault. No code. No screenshots. Just
the texture of using the system day-to-day.

If you are deciding whether to set this up, this page tells you what you're
deciding *for*.

---

## Scene 1 — A typical morning

It is 07:14. You open your laptop. Obsidian launches, and the first thing you
see is the Dashboard — a single page with four panels:

- **Today** — your daily note for today, already created by the Periodic Notes
  plugin while you were asleep. The template is filled in: date, weather,
  three open prompts ("What am I working on? What did I learn yesterday? What
  am I avoiding?").
- **Recent activity** — the last ten notes you touched, with a one-line
  excerpt. You see a thread you started two days ago about a difficult
  conversation. The thought has been sitting there, waiting.
- **Health** — a small green dot. The doctor ran while you were asleep. No
  exposed credentials, no broken links, no orphans you didn't already know
  about. Three new notes need a `parent:` field. You'll fix them later.
- **Council** — the last session has a verdict line at the top: `DISAGREEMENT
  — bot_skeptic and bot_builder reach different conclusions; bot_philosopher
  abstains.` You'll read it after coffee.

You write three sentences in the daily note. One of them surprises you — a
phrase you hadn't expected to type. You select the phrase, hit `[[`, and link
it to a new file. The new file has nothing in it yet. That's fine. The vault
holds it open.

You close the laptop. The whole interaction took eleven minutes. The vault is
~four notes richer than it was last night and you are not.

This is the texture of a good day. The vault did its job: it made it cheap to
write down something you would otherwise have lost.

---

## Scene 2 — Asking the council a question

It is afternoon. You are stuck on a real question — not "what's the capital
of Latvia," but the kind of question where the answer changes what you do
tomorrow. Today's version: *should I take the consulting offer or finish the
book?*

You open `Synapse/Council/Questions/`. You create a new file:
`2026-05-02-consulting-vs-book.md`. You write the question, the context, what
you have already decided you don't want to do, and what specifically you want
the council to address. Three paragraphs total. You save.

A minute later, the question disappears from `Questions/` and reappears in
`Synapse/Council/Sessions/2026-05-02-consulting-vs-book/`. The router has
seen it. Each bot is now writing in parallel.

Five minutes after that, the session folder has six markdown files inside it.
One per bot. Each opens with the bot's archetype declared in the frontmatter:

- `bot_skeptic.md` — questions the framing. Why is this binary? Both options
  are full-time. What about the third option you haven't named?
- `bot_builder.md` — picks the consulting offer. Cash flow now buys writing
  time later. Builder logic.
- `bot_philosopher.md` — refuses to choose. Treats the question as an
  expression of avoidance. Asks what you actually want to be doing in five
  years.
- `bot_contrarian.md` — picks the book. Most people would pick the
  consulting. The fact that you are asking means you already know.
- `bot_pragmatist.md` — proposes a hybrid. Half-time consulting, mornings on
  the book.
- `bot_archivist.md` — notes that you asked a similar question fourteen
  months ago and includes the link to the prior decision.

The verdict file at the top says `DISAGREEMENT — no consensus across six
bots.`

You read all six. You disagree with most of them. You agree with one in a
specific way you couldn't have articulated before reading it. You write a
decision file: `PrefrontalCortex/Decisions/2026-05-02-the-book.md`. Three
paragraphs. The first sentence is *I am going to finish the book; here is why
the consulting offer is actually the wrong question.* You link it back to the
council session.

You did not delegate the decision to the bots. You used them the way you might
use six honest friends in a room: to surface arguments you wouldn't have
generated alone, and then to choose for yourself.

The council sessions stay in the vault. In a year, when you are facing a
similar choice, the archivist bot will surface this one.

---

## Scene 3 — When something breaks

It is Saturday morning. You sit down at the laptop, expecting to write, and
something is off. The dashboard's health panel is yellow. You click into it.

```
🩺 Heartbeat: 🟡 Stale (74 min ago) — check launchd/cron
```

You open a terminal:

```bash
python3 scripts/vault-doctor.py
```

The output:

```
📊 Vault doctor — scanning 1843 notes in ~/Brain

=== 🚨 Exposed secrets: 0 ===
=== 🔗 Broken wikilinks: 2 ===
  • FrontalLobe/Daily_Notes/2026-05-01.md → [[Tuesday-meeting]]
  • Hippocampus/Atomic_Memories/api-rate-limits.md → [[OpenAI-pricing-2025]]
=== 📭 Missing frontmatter: 0 ===
=== 🧭 Missing parent field: 3 ===
=== 🏷️  Missing tags: 1 ===

=== 🩺 Heartbeat ===
  🟡 Stale (74 min ago) — check launchd/cron

✅ Vault healthy
```

Nothing scary. Two broken wikilinks (one is a typo, one is a renamed file you
forgot to grep for). Three notes that need a parent (you wrote them on the
phone yesterday and didn't fill in the frontmatter). A stale heartbeat,
because the launchd job didn't run an hour ago.

Total time to fix:
- The two broken links: 90 seconds.
- The three missing parents: ten seconds — `python3 scripts/add-parent-links.py`
  finds the right parent automatically.
- The stale heartbeat: you check the launchd log, find that your Mac restarted
  overnight and the agent didn't reload. One command — `launchctl load
  ~/Library/LaunchAgents/com.yourvault.maintain.plist` — and it's running
  again.

Total time: under three minutes.

The thing to notice is what *did not* happen:
- No data loss. Every note was where you left it.
- No mystery. The doctor told you exactly what was wrong, line by line.
- No multi-step diagnosis. The error messages were full sentences.
- No reaching for documentation. You knew what to do because you set this up
  yourself.

This is what "self-healing" actually looks like in practice. It is not magic.
It is a small set of scripts that surface problems early, in plain language,
with the fix one command away. The vault breaks the way a garden breaks: a
few weeds, no catastrophe, easily handled in the time it takes to notice.

---

## What these scenes have in common

```mermaid
flowchart LR
  A[Friction is low] --> D[The vault gets used]
  B[The system is legible] --> D
  C[Errors are surfaced early] --> D
  D --> E[Thinking is what you spend your attention on]
  E --> F[The vault gets richer]
  F --> A
```

Three threads run through all three scenes:

1. **The interface stays out of the way.** No menus to navigate. No tickets to
   file. You write. You read. You decide.
2. **The system explains itself in plain language.** When something is wrong,
   the message is a sentence, not an error code. When the council reaches a
   verdict, the verdict is a verdict, not a JSON blob.
3. **Your attention goes to thinking.** The scripts handle hygiene. The
   council handles breadth. The doctor handles diagnosis. You handle the
   one thing none of them can do, which is decide what you actually believe.

If those three things sound like what you want from a notes system, this one
is worth setting up.

If they don't — that's also a fine answer. Not every tool is for every person.
There is no shame in closing this tab and going to write in a paper notebook,
which is also an excellent system, and one that has been working for a few
hundred years.
