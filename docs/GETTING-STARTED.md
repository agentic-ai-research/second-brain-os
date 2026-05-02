# Getting Started

A friendly walkthrough for anyone — developer or not — who wants to actually
use this system on their own machine.

If you only have five minutes, read **"Is this for me?"** below. If you have an
afternoon, the rest of the page will get you to a working vault you can grow
into.

---

## Is this for me?

This system is for you if **at least two** of the following are true:

- You take notes but they never feel like they add up to anything.
- You want an AI assistant that *actually knows you* instead of starting from
  zero each time.
- You read a lot — articles, papers, books, your own old writing — and want a
  place where ideas can collide on purpose.
- You've tried Notion, Roam, Evernote, OneNote, Apple Notes, plain text files,
  and a paper notebook. They all feel like filing cabinets.
- You like the idea of a tool that grows more valuable the longer you use it.

This system is **probably not for you** if:

- You want a polished SaaS product with a "Start Free Trial" button.
- You don't want to spend any time setting things up.
- You hate Markdown.
- You want a calendar / task manager. (This is a *thinking* system, not a
  *doing* system. They complement each other but are not the same.)

**No code skills required to use it.** You will copy a few commands and edit
two configuration files. If you can follow a recipe, you can do this.

---

## What you need before you start

```mermaid
flowchart LR
  A[A computer<br/>Mac, Linux, or Windows] --> B[Obsidian<br/>free download]
  B --> C[A GitHub account<br/>free signup]
  C --> D[~30 minutes]
  D --> E[A working vault]
```

| Need                | Why                                       | How long  |
| ------------------- | ----------------------------------------- | --------- |
| Obsidian (free)     | The interface that opens the vault        | 5 minutes |
| Git installed       | Powers the version-history backup         | 2 minutes |
| A GitHub account    | Where the backup gets pushed              | 5 minutes |
| Python 3 (optional) | Needed only if you want to run the health-check scripts | 5 minutes |
| ~30 minutes         | One sitting, then you can grow it gradually | —       |

Don't have Python? You can skip the scripts and still use 90% of the system.
You can add the scripts later.

---

## Your first 30 minutes

### Step 1 — Install Obsidian (5 min)

[Download Obsidian](https://obsidian.md). It is free, runs locally, and never
sends your notes to anyone's server. Open it once to make sure it launches.

### Step 2 — Clone this repo (5 min)

In a terminal:

```bash
# Pick a folder you'll remember. Your home directory is fine.
cd ~

# Clone the showcase repo and rename the folder to something personal
git clone https://github.com/agentic-ai-research/second-brain-os.git Brain
cd Brain
```

You now have a folder called `Brain` with the full blueprint inside.

### Step 3 — Open the vault in Obsidian (2 min)

In Obsidian: **File → Open Vault → Open folder as vault →** select your
`Brain` folder.

Obsidian will ask if you trust the author. Say yes (you cloned it, so the
author is *you*).

### Step 4 — Look around (5 min)

Click on `README.md`. Click on `vault/STRUCTURE.md`. Click on
[`docs/DIAGRAMS.md`](DIAGRAMS.md) — that page renders 14 diagrams that explain
how everything fits together.

You don't need to understand it all yet. The point is to **see the shape**.

### Step 5 — Write your first daily note (8 min)

Create a new file: `FrontalLobe/Daily_Notes/YYYY-MM-DD.md` (use today's
date). Add this at the top:

```yaml
---
type: note
date: 2026-05-02
tags: [domain/personal, status/active]
parent: "[[FrontalLobe/_MOC]]"
---
```

Then write — anything. What you're working on. What you read. A question.
A frustration. The point is to put one thought into the system and watch it
actually live somewhere.

### Step 6 — Commit it (5 min)

Back in the terminal:

```bash
git add FrontalLobe/Daily_Notes/
git commit -m "first daily note"
```

That's it. Your thought is now in version control. If you delete it tomorrow
by accident, `git log` will help you find it again.

**You now have a working vault.** Everything else is optional and can be added
gradually.

---

## Your first week — turn the system on

The Day-1 vault is a folder of Markdown. The system *becomes a system* when
you turn on the plugins, write a persona blueprint, and start using the daily
note routine. None of these are mandatory. Each one adds value on its own.

### Turn on community plugins (10 min)

**Settings → Community plugins → turn off Safe mode → Browse**

Install these seven, in this order:

| #     | Plugin            | Why first?                                       |
| ----- | ----------------- | ------------------------------------------------ |
| 1     | Dataview          | Powers the Dashboard and the per-folder MOCs     |
| 2     | Templater         | Lets you fill new notes from a template          |
| 3     | Periodic Notes    | One-click daily-note creation                    |
| 4     | Homepage          | Opens the Dashboard automatically on startup     |
| 5     | Tag Wrangler      | Makes tag renames painless as your taxonomy grows |
| 6     | Obsidian Linter   | Auto-fixes frontmatter when you save             |
| 7     | Local LLM Helper  | Optional — only if you have Ollama installed     |

Detailed config in [`vault/PLUGINS.md`](../vault/PLUGINS.md).

### Write your persona blueprint (15 min)

This is the most important file in the entire vault. It tells AI agents who
you are so they can write *as* you, not at you.

Open `vault/PERSONA-BLUEPRINT.template.md`, copy it to
`Synapse/Memory_Cores/PERSONA_BLUEPRINT.md`, and fill in the placeholders.

Five fields are non-optional:

1. **Biographical identity** (name, age, what you do)
2. **Core identity** in two words ("Skeptical engineer", "Kindly archivist",
   "Reluctant manager" — be specific)
3. **What you actually believe** (not platitudes — your real working
   philosophy)
4. **What you will not do** (the things that violate your sense of self)
5. **Your voice** (one or two sentences describing how you sound when you're
   on)

If you load this file into any AI assistant and ask it to write a paragraph
in your voice, the difference from a cold-start prompt is immediate.

### Set up the backup (10 min)

Create a private GitHub repository (Settings → Repositories → New → Private).
Then:

```bash
cd ~/Brain
git remote add origin git@github.com:YOUR_USERNAME/YOUR_REPO_NAME.git
git push -u origin main
```

Now your vault is mirrored to GitHub. Every commit pushes automatically once
you've set up the daily backup script (see step below).

### Run the doctor (5 min)

```bash
python3 scripts/vault-doctor.py
```

This is a read-only health check. It will probably flag a few things — orphan
notes, missing tags. Don't fix them all at once. Fix one or two and move on.

---

## Your first month — let it grow

Three habits compound the value of the vault. None of them require willpower
once the friction is gone.

### Habit 1 — Capture before you organise

When a thought arrives, drop it into `Inbox/`. Don't worry about which folder
it belongs in. The Inbox is the only place orphan notes are permitted. Once a
week, move things out.

### Habit 2 — Add `parent:` to every note

The `parent:` frontmatter field is how the graph stays connected. The
[`add-parent-links.py`](../scripts/add-parent-links.py) script does this for
you automatically — but the *habit* of writing it yourself is how you
internalise the architecture.

### Habit 3 — Run the doctor weekly

```bash
python3 scripts/vault-doctor.py
```

Five minutes a week, and the vault stays healthy. Treat the orphan list as a
to-do list of "thoughts I haven't connected yet."

---

## Optional — wire up an AI council

This is the advanced surface and absolutely not required.

If you have one or more AI bots — running locally on your machine via Ollama,
or via a cloud API — you can wire them into the vault as a *council*. Each bot
holds a persona; each question gets dispatched to all of them; you read the
disagreement and decide.

See [`ai-integration/AGENT-DESIGN.md`](../ai-integration/AGENT-DESIGN.md) for
the full architecture and [`scripts/README.md`](../scripts/README.md) for the
council-related scripts.

A reasonable order to add capability:

1. **Just the vault.** No AI. Use it like a smart Markdown notebook for one
   month.
2. **Add one AI assistant.** Load the persona blueprint into Claude or GPT.
   Notice how the responses change.
3. **Add a local model.** Install Ollama, pick a 7B model, point it at the
   vault.
4. **Add a council.** Two or three bots with distinct archetypes. Read their
   disagreements.
5. **Add the self-heal.** Once you have three or more bots, the maintenance
   tax becomes real. The self-heal script is the answer.

Each step is months apart. Skipping ahead is allowed and not punished.

---

## Common mistakes

Six failure modes appear early. Knowing about them shortens the curve.

| Mistake                                 | Why it happens                                                   | The fix                                                                    |
| --------------------------------------- | ---------------------------------------------------------------- | -------------------------------------------------------------------------- |
| Treating the vault as a filing cabinet  | Old habits from Evernote / Notion                                | Write `parent:` and at least one `[[wikilink]]` in every note              |
| Pasting credentials into a note         | The vault is convenient and you trust your laptop                | Never. Use 1Password / Keychain. Vault sees credential *names*, not values |
| Skipping the persona blueprint          | "I'll get to it later"                                           | Do it on Day 2. The vault feels half-built without it.                     |
| Over-categorising                       | Trying to predict every future folder                            | Start with the 11 brain regions. Add new ones only when forced to.         |
| Not running the doctor                  | "It's working, why touch it?"                                    | Run it weekly. The vault drifts faster than you think.                     |
| Forgetting that orphans are a feature   | Inbox notes feel uncomfortable                                   | The discomfort *is* the point. It motivates connection.                    |

---

## When to ignore the system

Equally important. The system is a tool. It is not a religion.

**Ignore it when:**

- You are in flow on creative work and writing into your vault would interrupt it. Use a notebook, a typewriter, the back of a napkin. Transcribe later.
- You are upset and need to write something private. Write it outside the vault. Some thoughts should not be machine-readable.
- The vault has stopped feeling generative and started feeling like maintenance. Step away. Come back when curiosity returns.
- You are trying to use it to remember a phone number. Use your phone's contacts.
- You are travelling and your laptop is at home. The system survives a week of you not feeding it.

The vault is meant to support thinking, not replace it. If a session ends and
you have a stronger sense of what you think — that session worked. If a
session ends and you have a tidier folder — that session was busywork.

---

## Where to go next

```mermaid
flowchart LR
  A[You are here] --> B[docs/HOW-IT-FEELS.md<br/>Three day-in-the-life scenarios]
  A --> C[vault/STRUCTURE.md<br/>The folder system in detail]
  A --> D[ai-integration/AGENT-DESIGN.md<br/>Wiring up the council]
  A --> E[HISTORY.md<br/>How this came to be]
  A --> F[PHILOSOPHY.md<br/>Why the architecture is what it is]
```

Pick the link that matches what you actually want to know next. None of them
are required reading. The system rewards depth, but it does not punish
shallow.

Welcome.
