# Agent Design

How to wire AI agents into the vault so they reason *with* you, not just *at* you.

---

## The Core Principle

An AI agent without persistent context is a calculator. An AI agent with a well-structured
vault as its memory is closer to a research assistant who has read every note you've ever
written and can connect ideas across years of thinking.

The vault achieves this by making five things machine-readable:

| File | What it gives the agent |
|------|------------------------|
| `Synapse/Memory_Cores/PERSONA_BLUEPRINT.md` | Who you are, your values, your voice |
| `Index.md` | The map — where everything is and how it connects |
| `Cerebellum/Skills/elegant-writing.md` | How to write in your style |
| `memory/MEMORY.md` | Persistent facts accumulated across sessions |
| `FrontalLobe/Daily_Notes/YYYY-MM-DD.md` | What you're working on right now |

An agent that loads these five files at session start has enough context to reason,
write, and decide in a way that is consistent with your identity and your current work.

---

## PERSONA_BLUEPRINT.md — The Identity File

This is the most important file for AI integration. It is a structured biography:

```yaml
---
type: blueprint
tags: [domain/identity, concept/persona]
parent: "[[Synapse/_MOC]]"
---

# Persona Blueprint

## Biographical Identity
- Name, age, location
- Core identity (how you describe yourself in two words)

## Academic / Professional Background
- Your disciplines and where you studied them
- How they connect

## Philosophical Framework
- Your actual beliefs (not platitudes)
- The specific thinkers who shaped you
- Your mantra, if you have one

## Voice Standard
- What writing canon you follow
- What register you use in different contexts
- Cross-reference to elegant-writing.md
```

**Instructions for agents:** Load `PERSONA_BLUEPRINT.md` before any task that involves
writing in the user's voice, making decisions on their behalf, or summarising their work.

---

## MEMORY.md — Persistent Session Memory

Located at `memory/MEMORY.md`. This file is **appended by agents at the end of every session**
with facts that should persist.

Format: plain sentences, one per line. Agents read the whole file at session start.

Example contents:
```
The user's name is [name]. They prefer concise answers over comprehensive ones.
The user is working on a geospatial dashboard project. Main stack: Supabase + PostGIS.
The user dislikes the word "leverage" in any writing context.
The council group Telegram chat ID is stored in memory/council_chat_id.md.
```

**Security note:** `memory/` is excluded from git via `.gitignore`. Agents can write
freely here without risking credential exposure or accidental public disclosure.

---

## The Agent Invocation Pattern

When an agent needs to write in your voice:

```
System prompt:
  Load PERSONA_BLUEPRINT.md.
  Load Cerebellum/Skills/elegant-writing.md.
  Load memory/MEMORY.md.
  Write as [name]. Apply the elegant-writing diagnostic to all output.
  Do not use: delve, underscore, leverage, nuanced, tapestry, robust.
  Do not start with a question. Do not end with "I hope this helps."
```

When an agent needs to navigate the vault:
```
  Read Index.md to get the map.
  Follow [[wikilinks]] to the relevant MOC.
  Read the MOC to find candidate notes.
  Read the candidate notes.
  Synthesise — do not quote extensively.
```

---

## Multi-Agent Architecture

The vault supports a council of specialised agents, each with a distinct role:

```
                    ┌─────────────────────┐
                    │   VAULT (shared      │
                    │   knowledge base)    │
                    └──────────┬──────────┘
                               │ read/write
              ┌────────────────┼─────────────────┐
              │                │                 │
              ▼                ▼                 ▼
    ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
    │ CHAIR BOT    │  │ SECRETARY    │  │ SPECIALIST   │
    │              │  │ BOT          │  │ BOTS         │
    │ Runs         │  │ Keeps        │  │ Each has a   │
    │ council      │  │ running      │  │ domain:      │
    │ deliberation │  │ summary of   │  │ risk, ethics,│
    │              │  │ session      │  │ strategy...  │
    └──────────────┘  └──────────────┘  └──────────────┘
```

**Council rules:**
- Each bot has a distinct model (diversity of thought — no echo chamber)
- All bots read the shared vault; none write to it without human approval
- Session memory is written to `memory/MEMORY.md` after human review
- The Chair calls votes; the Secretary records decisions to `PrefrontalCortex/Decisions/`

---

## MCP Integration

Model Context Protocol servers extend agents with real-world tool access. See
[`mcp/LIBRARY.md`](../mcp/LIBRARY.md) for the full server inventory.

Quick start with the most impactful Tier 1 servers:

```bash
# 1. Supabase MCP — your database in the agent's hands
npx @modelcontextprotocol/server-postgres postgresql://localhost/yourdb

# 2. GitHub MCP — read/write to your repos
npx @modelcontextprotocol/server-github

# 3. Filesystem MCP — read/write to your vault
npx @modelcontextprotocol/server-filesystem ~/Brain
```

Then in your Claude Desktop `config.json`:
```json
{
  "mcpServers": {
    "brain": {
      "command": "npx",
      "args": ["@modelcontextprotocol/server-filesystem", "/Users/you/Brain"]
    },
    "github": {
      "command": "npx",
      "args": ["@modelcontextprotocol/server-github"]
    }
  }
}
```

---

## Local LLM Integration (Privacy-First)

For notes you don't want to send to cloud APIs:

1. Install [Ollama](https://ollama.ai): `brew install ollama`
2. Pull a model: `ollama pull llama3` or `ollama pull qwen2.5`
3. Enable the Local LLM Helper plugin in Obsidian
4. Point it at `http://localhost:11434`

The plugin runs inference locally. No data leaves your machine. Useful for:
- Summarising private notes
- Drafting personal reflections
- Critiquing writing against the canon without cloud exposure

---

## The Vault as an Agent's Long-Term Memory

Most AI systems forget everything between sessions. This vault does not.

The flow:
```
Session 1:  Agent reads MEMORY.md (empty or short)
            Agent works with you
            At end: Agent appends 3-5 new facts to MEMORY.md

Session 2:  Agent reads MEMORY.md (now has Session 1 facts)
            Agent works with you — remembers Session 1 context
            At end: Agent appends more facts

Session N:  Agent has accumulated N sessions of context
            Knows your preferences, projects, decisions, voice
```

Over time, `MEMORY.md` becomes a compressed record of your collaboration with AI —
a shared memory that neither you nor the AI has to recreate from scratch each time.
