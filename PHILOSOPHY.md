# Philosophy

> *This file is the design rationale. For the development story — what was
> built when, and why — see [HISTORY.md](HISTORY.md). For a friendly
> walkthrough of how to use the system, see
> [docs/GETTING-STARTED.md](docs/GETTING-STARTED.md).*

## Why Brain Anatomy?

The folder names are not decorative. Each region in the human brain performs a distinct cognitive
function. Naming vault folders after those regions enforces a discipline that purely functional
names ("Projects", "Resources", "Archive") never do: every note must answer the question *what
kind of thinking does this represent?*

| Region | Cognitive role | Vault interpretation |
|--------|---------------|---------------------|
| PrefrontalCortex | Executive function, planning, long-horizon decisions | Decisions, strategies, architectural choices |
| Hippocampus | Encoding and retrieval of specific memories | Atomic facts, lessons learned, key lookups |
| TemporalLobe | Long-term semantic memory, pattern recognition | Reference knowledge that outlasts any project |
| Cerebellum | Procedural memory, automatic skilled behaviour | Skills, checklists, automation procedures |
| FrontalLobe | Working memory, present-moment attention | Daily notes, active tasks, current thinking |
| Amygdala | Emotional salience, what feels important | Values, anchors, what you will not compromise |
| Brainstem | Autonomic regulation, background processes | Heartbeat, health checks, maintenance logs |
| Synapse | The space between neurons where signals transfer | Cross-cutting connectors: persona, manifestos, memory |

The brain does not have a "Projects" folder or a "Resources" folder. Neither should your vault.

---

## The Orphan Problem

In most personal knowledge management systems, 80–90% of notes are never linked to anything.
They are written, filed, and forgotten. The filing *feels* like thinking but the note never
connects to anything that would make it generative.

The architecture here treats an orphan note as a failure state — the same way a neuron that
never fires is functionally absent. Every note must have:

1. A `parent:` frontmatter field pointing to the nearest logical container
2. At least one `[[wikilink]]` to a related concept
3. A place in the `_MOC.md` of its folder

The `vault-doctor.py` script surfaces orphans on every run. The goal is not zero orphans forever
— it is making the cost of orphanhood visible so the habit of connecting forms naturally.

---

## Connections Are the Asset

The notes are not the asset. The *connections between notes* are the asset.

This sounds obvious and is almost universally ignored. A note about "Stoicism" and a note about
"Urban Design" sitting in separate folders are two facts. The same two notes linked through a
third note — "How Stoic indifference to outcome enables good design decisions under political
pressure" — are an *insight*.

The vault's automation enforces structure so that your attention can go to connection-making
rather than maintenance. The scripts add parent links. The linter validates frontmatter. The
backup runs at 02:00. You get to think.

---

## AI as a First-Class Citizen

Most people treat AI as a search tool: they query it, get an answer, close the window. The
architecture here treats AI as a *colleague* who has read every note in the vault and can
reason about their relationships.

For this to work, the vault must be legible to machines:

- **Frontmatter is typed.** Every note has `type:`, `tags:`, and `parent:` fields. An agent
  can query these with Dataview or grep without reading every word.
- **The persona file is canonical.** `Synapse/Memory_Cores/PERSONA_BLUEPRINT.md` is the one
  file an agent reads to understand who it is talking to. Everything else in the vault is
  downstream of this.
- **The writing canon is operational.** `Cerebellum/Skills/elegant-writing.md` is a skill
  file — short enough to fit in any context window, specific enough to actually change output.
  An agent that loads this file writes differently than one that does not.
- **Memory persists across sessions.** `memory/MEMORY.md` accumulates facts about the user
  that agents append to. The vault does not reset between conversations.

The result is a system where an AI agent can navigate your knowledge, write in your voice,
remember your preferences, and make decisions consistent with your values — because all of that
information lives in the vault in machine-readable form.

---

## The Writing Canon

Writing is the primary interface between your thinking and the world. Degraded writing means
degraded thinking reaches more people than your best thinking. The vault enforces a writing
standard — not as a style guide but as a diagnostic.

The 12-level diagnostic asks, at each level, whether a specific failure mode is present:

1. Are banned phrases (AI-speak, corporate euphemism) present?
2. Are sentences doing work, or are they throat-clearing?
3. Is the structure assertive or is it hedging through arrangement?
4. Does the voice feel inhabited — written by a specific human — or performed?

The standard comes from a lineage: Orwell's command to use short words and concrete images;
Zinsser's demand for clarity over comprehensiveness; Pinker's description of classic style as
two people looking out at the same world, talking as equals; and a 12-level prompt that
operationalises all three into a checklist any writer can run.

The canon is not prescriptive about register. A diplomatic briefing and a personal blog post
need different calibrations. What they share is the requirement that the writer's specific mind
is present in every sentence.

---

## On Credential Security

The vault sees everything. If you run AI agents over it, the agents see everything. This
creates a risk that does not exist in a filing cabinet: a vault with plaintext API keys is a
vault that will eventually push those keys to GitHub, paste them into a chat, or include them
in a generated document.

The rule is simple: **the vault knows the names of your credentials, not their values.** A
note can say "Telegram bot token — stored in 1Password under 'Council Bots'." It cannot say
"Telegram bot token: 1234567890:ABCDEF..."

The `.gitignore` enforces a minimum boundary. `vault-doctor.py` scans for patterns that look
like exposed secrets. But the first line of defence is the habit: credential values never enter
the vault.

---

## Simplicity as a Design Value

Every plugin, every script, and every folder in this system was added because it solved a
specific problem that could not be solved more simply. The system should be the minimum
viable structure that makes the vault generative, connected, and legible to both humans and
machines.

When in doubt, the question to ask is: *does this make thinking easier, or does it make
managing the system harder?* If the answer is the latter, remove it.

The brain does not have a folder for every possible thought. It has regions that specialize,
and it routes new input to the right region automatically. That is the aspiration here.
