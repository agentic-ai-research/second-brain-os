# Vault Structure

## The Two Rules

Every architectural decision follows from two rules:

1. **Every note has a parent.** The `parent:` frontmatter field points to the nearest logical
   container — usually a `_MOC.md` file. The MOC points to its folder's root. The root points
   to `Index.md`. The graph is a tree, not a swamp.

2. **Every folder has a `_MOC.md`.** The Map of Content auto-lists its children via Dataview.
   When you open a folder, the MOC tells you everything inside it.

---

## Frontmatter Standard

Every note must have:

```yaml
---
type: note          # note | decision | reference | skill | template | blueprint | state | lesson
tags: [domain/x, concept/y]
parent: "[[FolderName/_MOC]]"
---
```

Optional fields (add when relevant):
```yaml
date: 2026-05-01
status: active      # active | archived | draft
project: "[[ProjectName]]"
```

The `vault-doctor.py` script flags any note missing `type:`, `tags:`, or `parent:`.

---

## Tag Taxonomy

Tags follow a two-level hierarchy: `category/value`.

**Categories:**

| Prefix | Used for |
|--------|---------|
| `domain/` | Subject area: `domain/ai`, `domain/urbanism`, `domain/policy` |
| `concept/` | Abstract idea: `concept/identity`, `concept/backup`, `concept/automation` |
| `project/` | Specific project: `project/dashboard`, `project/council` |
| `status/` | Note lifecycle: `status/active`, `status/draft`, `status/archived` |
| `source/` | Where it came from: `source/email`, `source/book`, `source/conversation` |

Avoid flat tags. `#ai` and `#backup` are ambiguous and unsortable. `domain/ai` and
`concept/backup` are instantly navigable.

---

## Folder Purposes (Detailed)

### `Index.md`
The root of the graph. Does not live in any folder — it is the vault root. Links to all nine
MOCs. Every agent starts here. No note links *above* Index.

### `PrefrontalCortex/`
Executive function. Notes here are **decisions and plans** — things you chose, with the
reasoning recorded.

Sub-structure:
```
PrefrontalCortex/
├── _MOC.md
└── Decisions/          # Dated decision notes: YYYY-MM-DD-decision-slug.md
```

Decision note template:
```yaml
---
type: decision
tags: [domain/x, concept/y]
parent: "[[PrefrontalCortex/_MOC]]"
date: YYYY-MM-DD
status: active
---
# Title

## The Problem
## Recommended Approach
## What This Does Not Cover
```

### `Hippocampus/`
Specific memories. Atomic facts. Lessons. This is the vault's lookup layer.

Sub-structure:
```
Hippocampus/
├── _MOC.md
├── Atomic_Memories/    # One concept per note, heavily linked
├── Lessons/            # Post-mortems, things learned the hard way
└── Keys.md             # Credential *names* only — never values
```

### `TemporalLobe/`
Long-term semantic knowledge. Reference material that outlasts any project. Pinker goes here.
Urban design theory goes here. Anything you would cite in a paper goes here.

```
TemporalLobe/
├── _MOC.md
└── Reference/
```

### `Cerebellum/`
Procedural knowledge. Skills. Step-by-step procedures. Things you do automatically after
you have learned them — but that needed to be written down while you were learning.

```
Cerebellum/
├── _MOC.md
└── Skills/             # One skill per file: elegant-writing.md, git-workflow.md, etc.
```

### `FrontalLobe/`
Working memory. The present moment.

```
FrontalLobe/
├── _MOC.md
└── Daily_Notes/
    ├── YYYY-MM-DD.md   # Daily notes
    └── Weekly/
        └── YYYY-Www.md # Weekly reviews
```

### `Amygdala/`
Values. What matters. The notes here answer: *what would I not compromise on?*

### `Brainstem/`
Background processes. Maintenance logs. Health check outputs. Notes here are written by
automation, not by you.

### `OccipitalLobe/`
Visual. Maps, diagrams, screenshots, annotated images.

### `ParietalLobe/`
Spatial and physical work. Urban projects, site analysis, physical research.

### `Synapse/`
The connective tissue. Notes that do not belong to one brain region — they connect across all.

```
Synapse/
├── _MOC.md
├── Manifestos/         # CULTURAL_MANTRA.md, design principles
└── Memory_Cores/       # PERSONA_BLUEPRINT.md — the canonical identity file
```

**`PERSONA_BLUEPRINT.md` is the most important file in the vault for AI integration.**
Every agent that needs to write in your voice, reason about your values, or maintain persona
consistency reads this file first. See [`ai-integration/AGENT-DESIGN.md`](../ai-integration/AGENT-DESIGN.md).

### `Hypothalamus/`
System regulation. READMEs explaining how the vault itself works. Config notes.
The rule: **no credentials here, and nothing sensitive**.

### `Inbox/`
The entry point for all unprocessed material. Email imports, web clips, rough notes, voice
memos transcribed to text. Everything lands here. The `add-parent-links.py` script
handles the initial tagging. You handle the filing.

```
Inbox/
└── attachments/        # Images, PDFs, binaries
```

### `Templates/`
Templater template files. Not linked in the graph — they are infrastructure.

### `scripts/`
Python and Bash automation. Not linked in the graph. See [`scripts/README.md`](../scripts/README.md).

---

## The Dashboard

`Dashboard.md` lives in the vault root and is the homepage (opens on startup via Homepage plugin).

Sections:
1. **Quick Links** — pinned MOCs and frequently used notes
2. **Recently Modified** — last 10 changed notes
3. **Orphan Monitor** — notes with no links (surfaced for immediate attention)
4. **Automation Health** — heartbeat freshness (red if scripts haven't run in >2 hours)
5. **Tag Cloud** — DataviewJS-rendered tag frequency

The dashboard does not need manual maintenance. Dataview keeps it current.
