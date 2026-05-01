# MCP Library

19 Model Context Protocol servers mapped to a real tech stack. Prioritised by impact
and build effort.

> **What is MCP?** A standard protocol that lets AI agents interact with your real
> infrastructure — databases, servers, APIs, files — rather than just reasoning about them.
> Instead of telling an AI "my database has a users table", the AI can actually query it.

---

## Tier 1 — Build These First

High impact. Available now. Each one transforms what agents can do.

### Supabase MCP
**What it does:** Lets agents read and write your Postgres database, run SQL queries,
inspect schemas, and reason about your data live.

**Build effort:** ⭐ (30 min — official server exists)
```bash
npx @modelcontextprotocol/server-postgres $DATABASE_URL
```
**Who benefits:** Any agent doing data analysis, dashboard generation, or reporting.

---

### GitHub MCP
**What it does:** Read/write to repositories, create issues, review PRs, search code.

**Build effort:** ⭐ (15 min — official server exists)
```bash
npx @modelcontextprotocol/server-github
```
**Who benefits:** Coding agents, release management, issue triage.

---

### Render MCP
**What it does:** Check service health, read deploy logs, trigger redeploys.

**Build effort:** ⭐⭐ (2–3 hours — wrap Render REST API)

Key endpoints to wrap:
- `GET /v1/services` — list all services
- `GET /v1/services/{id}/deploys` — deploy history
- `POST /v1/services/{id}/deploys` — trigger redeploy

**Who benefits:** DevOps agents monitoring backend services.

---

### Fly.io MCP
**What it does:** Check app status, read metrics, scale instances, view logs.

**Build effort:** ⭐⭐ (2–3 hours — wrap flyctl CLI)

Wrap `flyctl` commands: `status`, `logs`, `scale`, `secrets list`.

**Who benefits:** Infrastructure agents, on-call bots.

---

### Vercel MCP
**What it does:** List deployments, check build status, manage environment variables.

**Build effort:** ⭐⭐ (2 hours — Vercel REST API is well-documented)

**Who benefits:** Frontend deployment agents, preview URL generators.

---

## Tier 2 — High-Value Communication & Ops

### Telegram MCP
**What it does:** Lets agents send messages, read group history, and respond in channels.

**Build effort:** ⭐ (1 hour — python-telegram-bot or grammy)
**Note:** Required for council bot architecture. Build early.

---

### Cloudflare MCP
**What it does:** Manage DNS, check CDN cache status, view analytics.

**Build effort:** ⭐⭐ (2 hours — Cloudflare API)

---

### PostGIS / Geospatial Postgres MCP
**What it does:** Extends the Supabase MCP with spatial query support — ST_Within,
ST_Distance, GeoJSON, coordinate transforms.

**Build effort:** ⭐⭐ (3 hours — add spatial functions to the base Postgres MCP)
**Who benefits:** Any project with maps, location data, or geographic analysis.

---

### UptimeRobot MCP
**What it does:** Check uptime status of all monitored services from inside a conversation.

**Build effort:** ⭐ (1 hour — simple REST wrapper)

---

### LINE MCP
**What it does:** Send LINE messages, read channel data.

**Build effort:** ⭐⭐ (2 hours — LINE Messaging API)
**Note:** Priority for Thai-market projects where LINE dominates over Telegram.

---

## Tier 3 — Domain-Specific Intelligence

These are strategic differentiators — they expose capabilities no generic LLM has.

### Open-Data Geospatial MCP ★★★
**What it does:** Single interface to FIRMS (NASA fire data), ACLED (conflict data),
OpenStreetMap, census boundaries, climate indices.

**Build effort:** ⭐⭐⭐ (5–7 hours — but replaces copy-paste code across 4+ projects)

**Why this is the most important Tier 3 server:**
The same `fetch → parse → normalize → load → query` pattern appears in multiple
dashboards. Extract it once. Every agent gets it for free.

Endpoints to wrap:
- FIRMS: `https://firms.modaps.eosdis.nasa.gov/api/`
- ACLED: `https://api.acleddata.com/`
- OSM Overpass: `https://overpass-api.de/api/`
- OpenCage geocoding: `https://api.opencagedata.com/`

---

### STAC / Sentinel Hub MCP
**What it does:** Query satellite imagery collections, search by date+bbox, retrieve
band data, trigger analysis.

**Build effort:** ⭐⭐⭐ (6 hours — STAC API + Sentinel Hub API)
**Who benefits:** Urban analysis, environmental monitoring, land-use change detection.

---

### Mapbox MCP
**What it does:** Geocoding, directions, isochrones, tilesets, static map generation.

**Build effort:** ⭐⭐ (3 hours — Mapbox REST APIs are straightforward)

---

### depa / CityReporter MCP
**What it does:** Interface to Thai government open-data APIs and smart-city data feeds.

**Build effort:** ⭐⭐⭐ (custom — API docs vary by agency)
**Who benefits:** Projects in the Thai public-sector context.

---

## Tier 4 — Quality of Life

Lower priority but worth building when Tiers 1–3 are stable.

| Server | What it does | Build effort |
|--------|-------------|-------------|
| **Discord MCP** | Read/write Discord channels for council bots | ⭐⭐ |
| **Suno MCP** | Generate audio from text prompts | ⭐⭐ |
| **n8n MCP** | Trigger and monitor workflow automations | ⭐⭐ |
| **Notion MCP** | Sync vault notes with Notion databases | ⭐⭐ |
| **Airtable MCP** | Read/write structured project data | ⭐ |

---

## Recommended Build Order

```
Week 1:  Supabase → GitHub → Telegram → Filesystem (vault)
Week 2:  Render → Fly.io → Vercel → Cloudflare
Week 3:  PostGIS extension → UptimeRobot → LINE
Week 4:  Open-Data Geospatial ← highest strategic value in Tier 3
Week 5+: STAC → Mapbox → domain-specific servers
```

---

## Storage Location

Keep all MCP server code in a single monorepo:

```
~/Projects/dr-non-mcp/
├── servers/
│   ├── supabase/
│   ├── render/
│   ├── geospatial/
│   └── ...
├── shared/
│   └── auth.ts          # shared credential loading from env
├── package.json
└── README.md
```

Use environment variables for all credentials. Never hardcode. Load from `.env`
(gitignored) in development, from your secrets manager in production.
