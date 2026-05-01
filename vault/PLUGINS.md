# Plugin Stack

Seven community plugins. Each one has a specific job and a reason it was chosen over alternatives.

## Install Order

Install in this order — later plugins depend on earlier ones being stable.

1. Dataview
2. Templater
3. Periodic Notes
4. Homepage
5. Tag Wrangler
6. Obsidian Linter
7. Local LLM Helper (optional — requires Ollama running locally)

---

## Dataview

**ID**: `dataview`
**Purpose**: Query your vault like a database.

Used in every `_MOC.md` file to auto-list child notes:

```dataview
LIST
FROM "FolderName"
WHERE file.name != "_MOC"
SORT file.mtime DESC
```

Used in Dashboard for orphan detection:

```dataview
LIST
FROM ""
WHERE length(file.inlinks) = 0
AND length(file.outlinks) = 0
AND !contains(file.path, "Inbox")
AND !contains(file.path, ".obsidian")
SORT file.mtime ASC
LIMIT 20
```

**Config**: Enable JavaScript queries in Dataview settings.

---

## Templater

**ID**: `templater-obsidian`
**Purpose**: Dynamic templates with JavaScript execution.

Used for:
- Daily note creation (auto-fills date, weekday, links to previous note)
- Writing critique template (12-checkbox audit)

**Key setting**: Set template folder to `Templates/`. Enable "Trigger on new file creation."

**Folder template mapping**: Map `FrontalLobe/Daily_Notes` to `Templates/Daily_Note_Template.md`
so every new daily note auto-populates.

---

## Periodic Notes

**ID**: `periodic-notes`
**Purpose**: Manages daily and weekly note creation.

Config:
```json
{
  "day": {
    "enabled": true,
    "format": "YYYY-MM-DD",
    "folder": "FrontalLobe/Daily_Notes",
    "templatePath": "Templates/Daily_Note_Template"
  },
  "week": {
    "enabled": true,
    "format": "gggg-[W]ww",
    "folder": "FrontalLobe/Daily_Notes/Weekly"
  }
}
```

**Note**: Use the beta version (1.0.0-beta) for the calendar set architecture — it handles
multiple contexts (personal vs. work) cleanly.

---

## Homepage

**ID**: `homepage`
**Purpose**: Opens `Dashboard.md` when Obsidian launches.

Config:
```json
{
  "defaultView": "preview",
  "homepage": "Dashboard"
}
```

One setting, zero overhead. The dashboard becomes the control panel you see every time
you open the vault.

---

## Tag Wrangler

**ID**: `tag-wrangler`
**Purpose**: Rename, merge, and manage tags across the entire vault at once.

Use when:
- A tag has drifted (`tech/ai` vs. `domain/ai` — pick one, merge the other)
- A tag is too broad and needs splitting
- You want to see all notes under a parent tag in a tree view

Right-click any tag in the Tags panel to access all operations.

---

## Obsidian Linter

**ID**: `obsidian-linter`
**Purpose**: Validates and auto-repairs frontmatter on save.

Key rules to enable:
- Ensure frontmatter exists (inserts `---` block if missing)
- Remove duplicate frontmatter keys
- Capitalize `type:` value consistently
- Sort frontmatter keys alphabetically

Run manually on the entire vault after importing bulk notes:
Command palette → "Lint all files in the vault"

---

## Local LLM Helper

**ID**: `obsidian-local-llm-helper`
**Purpose**: Query Ollama models directly from within Obsidian.

Requires [Ollama](https://ollama.ai) running locally with at least one model pulled:
```bash
ollama pull llama3
```

Use for:
- Summarising a long reference note without leaving the vault
- Getting a quick critique of a draft paragraph against the writing canon
- Extracting action items from a meeting note

**This plugin is optional.** The vault functions fully without it.

---

## What Is Not Installed (and Why)

| Plugin | Why skipped |
|--------|-------------|
| Obsidian Sync | Replaced by git + Google Drive backup (free, more control) |
| Kanban | Task management lives in PrefrontalCortex notes, not boards |
| Excalidraw | Drawings go in OccipitalLobe as images; the plugin adds overhead |
| Calendar | Periodic Notes provides the calendar UI without a separate plugin |
| Obsidian Git | Auto-commit is handled by the backup shell script — more control, no plugin dependency |

The rule: if the vault automation scripts can do it, a plugin should not.
