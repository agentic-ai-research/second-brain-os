# History

How this system came to be — the messy, useful version.

This file is the development chronology. Every system has a history. Most are
hidden in commit messages and Slack threads, which means the *reason* a piece
exists gets lost the moment the original author moves on. The point of writing
this down is to make the *why* survive.

---

## The 30-second version

```mermaid
timeline
  title  How the Second Brain OS evolved
  Origin     : ~10 years of personal blogging
             : Daily writing as cognitive practice
             : One backpack, two years of travel, lots of notebooks
  Substrate  : Obsidian + plain Markdown chosen as the floor
             : "If the format outlives every tool, it outlives me"
  Day 1      : Brain-anatomy folder system committed
             : 11 regions, each with a cognitive role
             : First 32 skill files written in a sitting
  Week 1     : Writing canon promoted to canonical
             : 12-level diagnostic operationalised
             : "Writes like a person, not a press release"
  Week 1+    : 9-AI council launched as the vault console
             : Multiple bots argue, you decide
             : Health monitor and self-heal added on day two
  Today      : 10th council member added (Builder archetype)
             : Auto-kick after 3 red cycles
             : Public showcase repo opened
  Next       : MCP library expansion
             : Council voting + dissent protocols
             : Mobile capture + voice ingest
```

If a date feels precise, it is — the project lives on git, and every
architectural shift left a commit.

---

## The pre-history (years 0 through ~10)

The system did not start as a system. It started as a habit.

For roughly a decade, the original author wrote daily — long-form blog posts,
field notes, travel logs, reading reflections — not in any structured tool but
in whatever was at hand: Word documents, plain text files, notebooks, an
abandoned Tumblr, a typewriter when the typewriter was nearby.

Three things accumulated during this period that the later vault would inherit:

1. **A voice.** Not a brand voice — a *voice*. Specific, opinionated, sometimes
   wrong. The writing canon that ships with this repo (`writing-canon/`) is an
   attempt to bottle that voice so that even an AI agent can write a paragraph
   that reads as inhabited rather than performed.
2. **A philosophy.** A blend of Stoicism, Existentialism, and a few personal
   maxims earned the hard way. This is what `PHILOSOPHY.md` distils. Not as
   doctrine — as the operating commitments behind every later design choice.
3. **A pile of notes.** Hundreds of essays, fragments, reading notes,
   correspondence. This is the *substrate*. The vault did not begin empty; it
   began as a question — *can I make this pile actually productive?*

The answer to that question is the rest of this file.

---

## Day 1 — the brain-anatomy commit

The first vault commit established the architecture that everything else
follows. Not folder names like *Projects* and *Resources* and *Archive* — those
are filing-cabinet categories. **Brain-region names**, because each brain
region performs a distinct cognitive function, and naming a folder
`PrefrontalCortex` forces the question *what kind of thinking is this?* every
time you save a note.

What landed on Day 1:

| Component                    | What it does                                  |
| ---------------------------- | --------------------------------------------- |
| 11 brain-region folders      | Each maps to a type of thinking               |
| Frontmatter standard         | Every note typed and tagged                   |
| `Index.md` + per-folder MOCs | The graph has a single root                   |
| First 32 skill files         | The procedural memory — checklists, recipes   |
| `vault-doctor.py`            | The first health-check script                 |
| `add-parent-links.py`        | Auto-wires orphaned notes into the graph      |
| Initial `.gitignore`         | Boundary between vault and credential storage |

The crucial property of the Day-1 commit: **everything was already
machine-readable**. Frontmatter typed, tags taxonomic, links bidirectional.
This was not a nice-to-have. It was the precondition for everything that came
later — including AI agents being able to navigate the vault without their
human translating.

See `vault/STRUCTURE.md` for the exact folder layout.

---

## Week 1 — the writing canon

A vault is only as good as the writing inside it. Within the first week, a
specific failure mode showed up: notes generated with help from an LLM read
*differently* from notes the author wrote alone. Not worse exactly — but
flatter, more general, less load-bearing. Several pages in, you could feel the
texture change.

The writing canon was the response. It is **not a style guide** in the
traditional sense. It is a *diagnostic* — a 12-level checklist that asks, at
each level, whether a specific failure mode is present:

1. Are banned phrases (AI-speak, corporate filler) present?
2. Are sentences doing work, or are they throat-clearing?
3. Is the structure assertive, or hedging through arrangement?
4. Does the voice feel inhabited — written by a specific human — or performed?
5. …and eight more, increasingly specific.

The lineage that produced it: **Orwell → Strunk & White → Zinsser → Pinker →
the 12-level diagnostic**. The canon is not original; it is downstream of
several centuries of people trying to fix the same problem.

What it changed in practice:

- AI agents loaded the canon as context before generating any note. Output
  improved noticeably from one session to the next.
- The author used the canon as a final-pass checklist on important paragraphs.
- A new file type — `Cerebellum/Skills/elegant-writing.md` — became the
  canonical reference for "how to write here."

See `writing-canon/elegant-writing.md` for the operational version.

---

## Week 1+ — the council

By the end of the first week, a new question had become uncomfortable: *if AI
agents are going to read and write inside this vault anyway, why not let them
argue with each other before producing an answer?*

The result is **the council** — a set of AI bots that read the same vault, hold
different archetypes (skeptic, builder, philosopher, contrarian, etc.), and
respond to questions independently. The human reads the disagreement, makes a
decision, and the decision goes back into the vault as a record.

What was built:

| Component               | Role                                                     |
| ----------------------- | -------------------------------------------------------- |
| Question router         | Watches a queue file; dispatches each question to bots   |
| Per-bot profiles        | Persona prompts that establish each bot's archetype      |
| Health monitor          | Tracks each bot's response rate and freshness            |
| Per-session blackboard  | Each session produces a markdown record of the debate    |
| Verdict line            | Each session ends with `CONSENSUS` or `DISAGREEMENT`     |
| Self-heal (added day 2) | Bots stuck red for 3+ cycles get auto-kicked and revived |

The council is documented in `ai-integration/AGENT-DESIGN.md`.

The number of council members has grown from 9 to 10 as new archetypes were
needed. The original 9 covered breadth; the 10th was added when the existing
council kept dismissing pragmatic-builder questions as "out of scope" — an
archetype gap that needed filling. This kind of growth is expected; archetypes
are added when a category of question keeps getting bad answers.

---

## Self-heal — the meta-pattern

Within 36 hours of the council launching, two failure modes had appeared:

1. **A bot would degrade silently.** Token budget exhausted, model timeout, a
   subtle bug in the launchd config. The bot kept "responding" but produced
   useless output.
2. **Manual recovery did not scale.** Restarting one bot is fine. Restarting
   four every morning before opening the laptop is a tax.

The self-heal script (`scripts/council-heal.py`) was the answer:

- The health monitor produces a report every cycle.
- A small state file tracks how many cycles each bot has been red.
- After **3 consecutive red cycles**, the bot is auto-kicked (its launchd agent
  is unloaded and reloaded), with a 10-minute cooldown to prevent thrashing.
- The kick is logged to the vault so the human can see, after the fact, that a
  recovery happened.

This is a small piece of code — under 50 lines — but it is the **meta-pattern
of the whole system**: the vault watches itself, repairs itself, and tells you
afterwards. Your attention goes to the work, not the babysitting.

---

## What's coming next

The roadmap is deliberately short because most of what gets imagined never gets
shipped, and the things that do ship rarely match the imagining.

Three directions are active:

- **MCP library expansion.** The current `mcp/LIBRARY.md` documents a starter
  set of servers. The longer-term goal is a *typed* library where each server
  has documented inputs, outputs, and failure modes — so an AI agent can pick
  the right tool the way a human picks the right command.
- **Council voting and dissent protocols.** Right now, disagreement is a
  feature — the human decides. As the council grows, lightweight voting rules
  (consensus required for action, minority-report archives) become useful.
- **Mobile capture and voice ingest.** The vault lives on a desktop. The
  thoughts arrive everywhere else. A mobile-first capture path that lands
  cleanly in the Inbox is the missing surface area.

None of these are committed. They are the current best guesses.

---

## A note on what is *not* in this history

This file deliberately excludes:

- The author's name, location, and biographical details. The vault was built by
  a specific human; the system, by design, can be used by anyone. The
  showcase here is the *blueprint*, not the autobiography.
- Specific tool brands beyond what is unavoidable (Obsidian, Git, GitHub).
  Substitute Logseq, GitLab, or your own filing system as you see fit; the
  architecture survives the substitution.
- Promises about future capability. Anything not in the repo today is not
  guaranteed to ever exist in the repo. This is on purpose.

The system is meant to be read, forked, adapted, and improved. The history is
documented so the *why* survives the inevitable rewrites.

---

*Continue to [`PHILOSOPHY.md`](PHILOSOPHY.md) for the design rationale, or
[`docs/GETTING-STARTED.md`](docs/GETTING-STARTED.md) if you want to use the
system yourself.*
