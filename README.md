# Second Brain OS

<p align="center">
  <img src="docs/hero.png" alt="Dr Non's Neurological Obsidian Vault — connecting Obsidian as an MCP to AI coding platforms" width="100%"/>
</p>

<p align="center">
  <strong>A complete operating system for knowledge, thought, and human–AI collaboration.</strong><br/>
  <a href="docs/GETTING-STARTED.md">🚀 Get Started</a> ·
  <a href="docs/HOW-IT-FEELS.md">🪞 How It Feels</a> ·
  <a href="HISTORY.md">📜 History</a> ·
  <a href="docs/DIAGRAMS.md">📊 Diagrams</a> ·
  <a href="vault/STRUCTURE.md">🧠 Vault</a> ·
  <a href="ai-integration/AGENT-DESIGN.md">🤖 AI</a> ·
  <a href="mcp/LIBRARY.md">🔌 MCP</a> ·
  <a href="writing-canon/elegant-writing.md">✍️ Writing</a>
</p>

---

> **New here, or not a developer?**
> Start with [**docs/GETTING-STARTED.md**](docs/GETTING-STARTED.md) — a friendly,
> no-code-needed walkthrough. For a feel of what it's like to *use* the system,
> read [**docs/HOW-IT-FEELS.md**](docs/HOW-IT-FEELS.md). For the development
> story, read [**HISTORY.md**](HISTORY.md). Everything else on this page is
> reference for when you have specific questions.

---

This is not a productivity template. It is an architecture — a structured way of thinking about how you store, connect, and grow knowledge, and how you wire artificial intelligence into that process so the interface between human and machine becomes smooth, natural, and genuinely useful.

Built on [Obsidian](https://obsidian.md). Refined through years of daily note-taking, deep research, and building a multi-agent AI ecosystem from scratch. The full development chronology lives in [HISTORY.md](HISTORY.md).

---

## What This Is

A full vault blueprint covering:

| Layer | What it does |
|-------|-------------|
| **Vault structure** | Brain-anatomy folder system — each region has a cognitive role |
| **Plugin stack** | Seven community plugins, each earning its place |
| **Automation scripts** | Hourly health checks, parent-link maintenance, auto-tagging |
| **Backup system** | Git + GitHub (version history) + rsync to Google Drive (disaster recovery) |
| **Writing canon** | A 12-level diagnostic for removing AI-speak and writing like a specific human being |
| **MCP library** | 19 Model Context Protocol servers mapped to a real project tech stack |
| **Agent integration** | How to wire Obsidian into a multi-bot AI council |

---

## The Core Idea

Your notes are not documents. They are **neurons**. A note with no links is a thought that never fired. The architecture here is designed around one question:

> *How do you build a knowledge system that gets smarter the more you use it — and that an AI agent can navigate as fluently as you can?*

The answer has three pillars:

1. **Structure that mirrors cognition.** The folder system uses brain-anatomy names not for aesthetics but because each region maps to a distinct type of thinking: short-term (Hippocampus), long-term patterns (TemporalLobe), decisions (PrefrontalCortex), reflexes and automation (Cerebellum).

2. **Connections over containers.** Files link to parents. Parents link to MOCs. MOCs link to the Index. Every note has a place in the graph — no orphans.

3. **AI as a first-class citizen.** The vault is designed so that an LLM agent reading `PERSONA_BLUEPRINT.md` + `Index.md` + the current daily note has enough context to reason, write, and decide in your voice without further prompting.

---

## Quick Start

```bash
# 1. Clone this repo
git clone https://github.com/YOUR_USERNAME/second-brain-os.git my-brain

# 2. Open the vault in Obsidian
# File → Open Vault → select the my-brain folder

# 3. Enable community plugins
# Settings → Community plugins → turn off Safe mode → install from the list in vault/PLUGINS.md

# 4. Run the setup script
cd my-brain/scripts
chmod +x vault-maintain.sh
./vault-maintain.sh

# 5. Set up automated maintenance
cp ../config/launchd/com.yourvault.maintain.plist ~/Library/LaunchAgents/
# Edit the plist to replace VAULT_PATH with your actual path
launchctl load ~/Library/LaunchAgents/com.yourvault.maintain.plist
```

---

## Vault Structure

```
Brain/
├── Index.md                    ← The single entry point. Every MOC traces back here.
├── Dashboard.md                ← Live Dataview dashboard. Opens on startup.
│
├── PrefrontalCortex/           ← Decisions, plans, long-horizon thinking
│   ├── _MOC.md
│   └── Decisions/
│
├── Hippocampus/                ← Atomic memories, lessons, keys (no plaintext secrets)
│   ├── _MOC.md
│   ├── Atomic_Memories/
│   └── Lessons/
│
├── TemporalLobe/               ← Reference material, long-term knowledge, patterns
│   ├── _MOC.md
│   └── Reference/
│
├── Cerebellum/                 ← Skills, procedures, automation know-how
│   ├── _MOC.md
│   └── Skills/
│
├── FrontalLobe/                ← Daily notes, journal, active work
│   ├── _MOC.md
│   └── Daily_Notes/
│
├── Amygdala/                   ← Values, emotional anchors, what matters
│   └── _MOC.md
│
├── Brainstem/                  ← Background processes, maintenance logs
│   └── _MOC.md
│
├── OccipitalLobe/              ← Visual materials, maps, diagrams
│   └── _MOC.md
│
├── ParietalLobe/               ← Spatial work, physical/urban projects
│   └── _MOC.md
│
├── Synapse/                    ← Cross-brain connectors: manifestos, persona, memory cores
│   ├── _MOC.md
│   ├── Manifestos/
│   └── Memory_Cores/
│
├── Hypothalamus/               ← System regulation: READMEs, config, maintenance rules
│
├── Inbox/                      ← Unprocessed input. Everything lands here first.
│   └── attachments/
│
├── Templates/                  ← Templater templates
│
└── scripts/                    ← Python + Bash automation
```

**The rules:**
- Every note has `parent:` frontmatter pointing one level up the graph
- Every folder has a `_MOC.md` with a Dataview query listing its children
- `Index.md` is the root — all MOCs link to it, nothing links above it
- `Inbox/` is the only folder where orphan notes are permitted (temporarily)

---

## Plugin Stack

| Plugin | Role | Why it earned its place |
|--------|------|------------------------|
| **Dataview** | SQL-like queries over your notes | Powers the Dashboard, MOC auto-lists, orphan detection |
| **Templater** | Dynamic templates with JS | Daily note creation, writing critique checklist |
| **Periodic Notes** | Daily/weekly note management | Wires daily notes to FrontalLobe with the right template |
| **Homepage** | Opens Dashboard on startup | One-line config, zero overhead |
| **Tag Wrangler** | Bulk tag rename/merge | Keeps the tag taxonomy clean as it evolves |
| **Obsidian Linter** | Frontmatter validation | Auto-inserts missing fields, normalises YAML |
| **Local LLM Helper** | On-device AI queries | Lets Ollama models read and reason over vault content |

See [`vault/PLUGINS.md`](vault/PLUGINS.md) for configuration details and install order.

---

## Automation Scripts

```
scripts/
├── vault-maintain.sh       # Orchestrator — runs all hygiene scripts
├── vault-doctor.py         # Health scan: broken links, missing frontmatter, exposed secrets
├── add-parent-links.py     # Inserts parent: frontmatter into notes that lack it
├── tag-emails.py           # Tags imported email notes by sender domain
├── link-emails.py          # Adds ## Connections footer to email notes
├── session-ingest.py       # Template for ingesting external session JSONLs into the vault
├── backup-vault.sh         # Three-layer backup: git commit+push + rsync to Google Drive + external
├── council-router.py       # Posts queued vault questions to the council chat
├── council-health.py       # Detects council degradation patterns (writes _HEALTH.md)
└── council-heal.py         # Auto-restarts bots stuck red for 3+ cycles
```

The `vault-doctor.py` script is the most important. Run it any time you feel the vault has drifted:

```bash
python3 scripts/vault-doctor.py
```

It scans for:
- Exposed credentials (API keys, tokens) in any note
- Broken `[[wikilinks]]`
- Notes missing `parent:` frontmatter
- Tags missing from the taxonomy
- Stale heartbeat (automation hasn't run in >2 hours)

See [`scripts/README.md`](scripts/README.md) for full documentation.

---

## Backup System

Two layers, automated daily at 02:00:

**Layer 1 — Git + GitHub** (version history)
Every change gets committed and pushed to a private GitHub repository. Full per-commit rollback. If a script corrupts 200 notes, `git reset --hard <sha>` restores them.

**Layer 2 — rsync → Google Drive** (disaster recovery)
A full vault mirror, excluding caches and secrets. Survives Mac failure, theft, or drive death.

**Layer 3 — rsync → external drive** (opportunistic)
Runs automatically if an external drive is mounted. Skips silently if not.

Setup:
```bash
# Edit backup-vault.sh: set VAULT and GDRIVE to your paths
# Then:
cp config/launchd/com.yourvault.backup.plist ~/Library/LaunchAgents/
launchctl load ~/Library/LaunchAgents/com.yourvault.backup.plist
```

Restore a single file:
```bash
git -C ~/Brain checkout HEAD~1 -- path/to/note.md
```

---

## Writing Canon

The vault ships with a complete writing system based on a 12-level diagnostic for de-AI-ifying prose. The system is built on the lineage:

**Orwell → Strunk & White → Zinsser → Pinker → 12-Level Diagnostic**

The central question it asks of every paragraph:

> *Does this feel as though a specific human being with a specific history and a specific argument they have stress-tested against its own weaknesses was present when it was written?*

Key files:

| File | Purpose |
|------|---------|
| [`writing-canon/elegant-writing.md`](writing-canon/elegant-writing.md) | Operational checklist — start here |
| [`writing-canon/writing-banned-list.md`](writing-canon/writing-banned-list.md) | Words and phrases that expose AI authorship |
| [`writing-canon/writing-inhabited-test.md`](writing-canon/writing-inhabited-test.md) | The final pass — does this sound like *you*? |
| [`writing-canon/writing-12-level-diagnostic.md`](writing-canon/writing-12-level-diagnostic.md) | The full diagnostic when the checklist isn't enough |

For AI agents: the `elegant-writing.md` skill file is designed to be loaded into context as the writing standard when generating summaries, blog drafts, or voice-matched content.

---

## MCP Library

[Model Context Protocol](https://modelcontextprotocol.io/) servers let AI agents interact with your real infrastructure. The [`mcp/LIBRARY.md`](mcp/LIBRARY.md) documents 19 servers across four tiers, mapped to a typical modern tech stack:

**Tier 1 — Core infrastructure** (build these first)
Supabase, Render, Fly.io, Vercel, GitHub

**Tier 2 — Communication & ops**
Telegram, Cloudflare, Postgres/PostGIS, LINE

**Tier 3 — Domain-specific intelligence**
Open-Data Geospatial, STAC satellite imagery, Mapbox

**Tier 4 — Quality of life**
Discord, Suno, n8n workflow automation

Each entry includes: what it does, build effort, dependencies, and which projects benefit most.

---

## AI Integration

The vault is designed so an AI agent can:

1. **Read your identity** — `Synapse/Memory_Cores/PERSONA_BLUEPRINT.md` provides biographical context, philosophical framework, and voice standard
2. **Navigate your knowledge** — `Index.md` → MOC files → leaf notes; the graph is fully connected
3. **Write in your voice** — `Cerebellum/Skills/elegant-writing.md` is the writing standard loaded into agent context
4. **Remember across sessions** — `memory/MEMORY.md` accumulates persistent facts about you; agents append to it
5. **Check its own health** — `vault-doctor.py` output is readable by both humans and agents

See [`ai-integration/AGENT-DESIGN.md`](ai-integration/AGENT-DESIGN.md) for the full multi-agent architecture.

---

## Philosophy

The design rationale behind every decision lives in [`PHILOSOPHY.md`](PHILOSOPHY.md).

The short version: most productivity systems are filing systems in disguise. This one is a thinking system. The difference is whether the connections between notes are more valuable than the notes themselves.

---

## Security

The vault ships with a `.gitignore` that excludes:
- Any file in `Hippocampus/Keys.md` (credential reference sheet — pointers only, no values)
- `Hypothalamus/` directory (system regulation — may contain sensitive config)
- `sessions/`, `state/`, `memory/` (runtime AI state)
- `*.jsonl` (conversation logs)
- `heartbeat.log`
- `node_modules/` and `.cache/` directories

**Never store plaintext credentials in the vault.** Use a password manager or secrets vault (1Password, Bitwarden, macOS Keychain) and put only the *name* of the credential in `Keys.md`, not the value.

---

## License

MIT. Use it, fork it, adapt it. If you build something interesting on top of it, a link back is appreciated but not required.

---

*Built by a polymath who believes knowledge systems should feel like thinking, not filing.*
