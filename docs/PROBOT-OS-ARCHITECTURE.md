# ProBot OS — Architecture Document

**Status**: Phase 0 — Integration & Hardening  
**Created**: 2026-07-27  
**Author**: Ryan Williams, Visionary Tech LLC  
**Target**: Green Touch Builders, first customer at $2,500/mo  

---

## Table of Contents

1. [Overview](#overview)
2. [Event Schema](#event-schema)
3. [Project Brain Model](#project-brain-model)
4. [Storage Interface](#storage-interface)
5. [AI Pipeline](#ai-pipeline)
6. [Permissions Model (RBAC)](#permissions-model-rbac)
7. [Integration Layer](#integration-layer)
8. [Roadmap](#roadmap)

---

## Overview

ProBot OS is the integration backbone for ConstructionProBot — a multi-module construction management platform connecting a Telegram bot (93 commands), voice transcription, AI photo analysis, a proposal engine, and an executive dashboard. The architecture replaces isolated module islands with a **single canonical event pipeline**.

```
┌──────────────────────────────────────────────────────────────┐
│                     PROBOT OS ARCHITECTURE                    │
├──────────────────────────────────────────────────────────────┤
│                                                              │
│  INPUTS                 EVENT BUS              OUTPUTS       │
│  ┌──────┐           ┌─────────────┐        ┌──────────┐     │
│  │ Voice│──────────▶│             │───────▶│Dashboard │     │
│  ├──────┤           │  POST/GET   │        ├──────────┤     │
│  │ Photo│──────────▶│ /api/events │───────▶│Telegram  │     │
│  ├──────┤           │             │        ├──────────┤     │
│  │Meeting│─────────▶│ Canonical   │───────▶│Task      │     │
│  ├──────┤           │ JSON Schema │        │Engine    │     │
│  │Command│─────────▶│             │───────▶│(ops.json)│     │
│  └──────┘           └─────────────┘        └──────────┘     │
│                                                              │
│  STORAGE LAYER                              AI PIPELINE      │
│  ┌────────────────┐                    ┌────────────────┐    │
│  │ StorageInterface│                    │Voice→Classify   │    │
│  │  ├─ JsonStorage │                    │Photo→Analyze    │    │
│  │  └─ SupabaseStorage (future)│        │Text→Route       │    │
│  └────────────────┘                    │→ Canonical Event│    │
│                                        └────────────────┘    │
│                                                              │
│  RBAC: 4-TIER PERMISSION MODEL (Owner > Exec > Foreman > Sub)│
│                                                              │
└──────────────────────────────────────────────────────────────┘
```

---

## Event Schema

### Canonical Event

Every input (voice, photo, meeting, command) produces a **single canonical event shape** consumed by all downstream systems.

```json
{
  "id": "evt-{8-char-hex}",
  "project": "Alexandria Medical",
  "type": "task | risk | decision | rfi | issue | photo | note",
  "source": "voice | photo | telegram | meeting | manual",
  "priority": "high | medium | low",
  "owner": "Pat Morris",
  "status": "open | in_progress | resolved | closed",
  "title": "Water damage behind north wall",
  "description": "Extended description with full context...",
  "due_date": "2026-08-03",
  "location": "Suite 200, North Wall",
  "created_at": "2026-07-27T14:30:00",
  "created_by": "Sam (Foreman)",
  "updated_at": "2026-07-27T15:00:00",
  "metadata": {
    "photo_url": "/uploads/2026-07-27/IMG_1234.jpg",
    "transcript": "original voice transcript text",
    "meeting_id": "mtg-abc123",
    "ai_confidence": 0.85,
    "issue_id": "issu-a1b2c3d4",
    "issue_type": "water_damage | structural | safety | defect | site_photo",
    "punch_item_id": "punc-e5f6g7h8"
  },
  "tags": ["water-damage", "interior", "suite-200"]
}
```

### Field Reference

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | string | ✅ | Unique event ID, format `evt-{8-char-hex}` |
| `project` | string | ✅ | Project name (e.g. "Alexandria Medical") |
| `type` | string | ✅ | Event category: task, risk, decision, rfi, issue, photo, note |
| `source` | string | ✅ | Origin: voice, photo, telegram, meeting, manual |
| `priority` | string | | high, medium, low |
| `owner` | string | | Person responsible |
| `status` | string | ✅ | Lifecycle state: open, in_progress, resolved, closed |
| `title` | string | ✅ | Human-readable summary |
| `description` | string | | Full description |
| `due_date` | string | | ISO date format |
| `location` | string | | Physical location on site |
| `created_at` | string | ✅ | ISO 8601 timestamp |
| `created_by` | string | | Who created the event |
| `updated_at` | string | | Last modification timestamp |
| `metadata` | object | | Extensible key-value pairs for source-specific data |
| `tags` | string[] | | Categorization tags |

### Event Lifecycle

```
[created] → open → in_progress → resolved → closed
                     ↓
                  blocked (via /block command)
```

Events are **immutable after creation** — the `status` field tracks lifecycle transitions. Updates are done via `POST /api/events` with `action: 'update'` and new status.

---

## Project Brain Model

### Entity Relationship Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                        PROJECT BRAIN                            │
│                                                                 │
│  ┌──────────┐     ┌──────────────┐     ┌──────────────────┐    │
│  │ Project  │────▶│  Ops Store   │────▶│  Collections:    │    │
│  │          │     │  (ops.json)  │     │  • events        │    │
│  │ • id     │     └──────────────┘     │  • punch         │    │
│  │ • name   │                          │  • rfis          │    │
│  │ • client │     ┌──────────────┐     │  • cos           │    │
│  │ • status │────▶│  Workspace   │     │  • incidents     │    │
│  │ • budget │     │              │     │  • issues        │    │
│  └──────────┘     │ • project.json│    │  • blocks        │    │
│        │          │ • portal/    │     │  • inspections   │    │
│        │          │ • estimates/ │     │  • deliveries    │    │
│        │          │ • timeline/  │     └──────────────────┘    │
│        │          └──────────────┘                             │
│        │                                                       │
│        │          ┌──────────────┐     ┌──────────────────┐    │
│        └─────────▶│  Brain Vault │────▶│  Markdown Pages:  │   │
│                   │  (murvis-    │     │  • .md files      │    │
│                   │   brain/)    │     │  • frontmatter    │    │
│                   └──────────────┘     │  • tags           │    │
│                                        └──────────────────┘    │
│                                                                 │
│  ┌────────────────────────────────────────────────────────┐     │
│  │               TENANT ISOLATION                          │     │
│  │  Master Brain (Ryan's personal) ≠ Customer Brains        │     │
│  │  Each customer: tenants/<slug>/brain/                    │     │
│  │  Zero cross-contamination enforced at API layer          │     │
│  └────────────────────────────────────────────────────────┘     │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### Core Entities

#### Project (`project.json` in workspace dir)

```json
{
  "id": "alexandria-medical",
  "name": "Alexandria Medical Center",
  "client": "Alexandria Health Group",
  "status": "active | won | bidding | lost | completed",
  "budget": 4200000,
  "location": "123 Main St, Alexandria, VA",
  "start_date": "2026-06-01",
  "end_date": "2027-03-15",
  "team": ["Paul Morris", "Sam Johnson"],
  "subs": [],
  "created_at": "2026-05-15"
}
```

#### Ops Collections

Each ops collection is a list of typed items stored under a key in `ops.json`:

| Collection | Item Type | Key Fields |
|------------|-----------|------------|
| `events` | Canonical events | id, type, source, status, project |
| `punch` | Punch list items | id, item, status, room, due_date |
| `rfis` | RFIs (Requests for Information) | id, subject, status, asked_by, due_date |
| `cos` | Change Orders | id, description, amount, status |
| `incidents` | Safety/field incidents | id, type, severity, status |
| `issues` | Photo-detected issues | id, type, location, status |
| `blocks` | Project blockers | id, description, severity, status |
| `inspections` | Inspection records | id, type, date, result |
| `deliveries` | Material deliveries | id, item, quantity, date |

#### Brain Vault

Markdown-based knowledge base with YAML frontmatter:

```markdown
---
title: "Alexandria Medical — Site Conditions"
created: 2026-07-15
updated: 2026-07-27
type: project-note
tags: [alexandria-medical, site-conditions, water-damage]
---

# Alexandria Medical — Site Conditions

Content here...
```

---

## Storage Interface

### Abstract Base

```python
class StorageInterface:
    """Abstract interface for all persistence operations.
    Business logic calls ONLY this interface — never touches files directly."""

    def get(self, collection: str, filters: dict = None) -> list:
        """Retrieve items from a collection with optional filters."""
        ...

    def put(self, collection: str, item: dict) -> str:
        """Insert an item. Returns the generated ID."""
        ...

    def update(self, collection: str, item_id: str, updates: dict) -> bool:
        """Update an item by ID. Returns success."""
        ...

    def delete(self, collection: str, item_id: str) -> bool:
        """Delete an item by ID. Returns success."""
        ...

    def query(self, collection: str, **kwargs) -> list:
        """Advanced query with keyword filters."""
        ...
```

### JsonStorage Implementation

```python
class JsonStorage(StorageInterface):
    """JSON file backend — wraps ops.json and other JSON-based stores.

    Used today. Single-file per logical store, thread-safe with file locks.
    """

    def __init__(self, filepath: str):
        self.filepath = filepath
        self._lock = threading.Lock()

    def _load(self) -> dict:
        with self._lock:
            with open(self.filepath) as f:
                return json.load(f)

    def _save(self, data: dict):
        with self._lock:
            with open(self.filepath, 'w') as f:
                json.dump(data, f, indent=2)

    def get(self, collection, filters=None) -> list:
        data = self._load()
        items = data.get(collection, [])
        if filters:
            items = [i for i in items
                     if all(i.get(k) == v for k, v in filters.items())]
        return items

    def put(self, collection, item) -> str:
        data = self._load()
        if collection not in data:
            data[collection] = []
        item_id = item.get('id') or f"{collection[:4]}-{secrets.token_hex(3)}"
        item['id'] = item_id
        item['created_at'] = item.get('created_at', time.strftime('%Y-%m-%d %H:%M'))
        data[collection].append(item)
        self._save(data)
        return item_id

    def update(self, collection, item_id, updates) -> bool:
        data = self._load()
        for item in data.get(collection, []):
            if item.get('id') == item_id:
                item.update(updates)
                self._save(data)
                return True
        return False

    def delete(self, collection, item_id) -> bool:
        data = self._load()
        before = len(data.get(collection, []))
        data[collection] = [i for i in data.get(collection, [])
                            if i.get('id') != item_id]
        if len(data.get(collection, [])) < before:
            self._save(data)
            return True
        return False

    def query(self, collection, **kwargs) -> list:
        return self.get(collection, filters=kwargs)
```

### SupabaseStorage (Future — Phase 2)

Same interface, backed by Supabase (PostgreSQL + Realtime). Enables:

- Multi-device sync via realtime subscriptions
- Row-level security (RLS) enforcing per-project isolation
- Full relational queries across collections
- Automatic API generation

**Business logic code never changes** — only the storage backend is swapped at initialization:

```python
# Today
storage = JsonStorage('/opt/data/agentforce/data/ops.json')

# Future
storage = SupabaseStorage(url=SUPABASE_URL, key=SUPABASE_KEY)
```

---

## AI Pipeline

```
┌──────────────────────────────────────────────────────────────────┐
│                         AI PIPELINE                              │
│                                                                  │
│  ┌─────────┐    ┌──────────────┐    ┌──────────────────────┐    │
│  │  VOICE  │───▶│ OpenRouter   │───▶│  handle_voice_command │   │
│  │  Input  │    │ gemini-flash │    │  → Parse → Action JSON│   │
│  └─────────┘    └──────────────┘    └──────────┬───────────┘    │
│                                                 │                │
│  ┌─────────┐    ┌──────────────┐               ▼                │
│  │  PHOTO  │───▶│ OpenRouter   │    ┌──────────────────────┐    │
│  │  Input  │    │ gemini-flash │───▶│  handle_photo         │   │
│  │         │    │ (vision)     │    │  → Analyze → Issue    │   │
│  └─────────┘    └──────────────┘    └──────────┬───────────┘    │
│                                                 │                │
│  ┌─────────┐    ┌──────────────┐               ▼                │
│  │  TEXT   │───▶│ OpenRouter   │    ┌──────────────────────┐    │
│  │  Input  │    │ hy3 / flash  │───▶│  handle_chat          │   │
│  │         │    │              │    │  → Brain Context      │   │
│  └─────────┘    └──────────────┘    │  → Tenant Isolation   │   │
│                                     └──────────┬───────────┘    │
│                                                 │                │
│                               ┌─────────────────▼──────────┐    │
│                               │     CANONICAL EVENT        │    │
│                               │  ┌──────────────────────┐  │    │
│                               │  │ POST /api/events     │  │    │
│                               │  │ → validate schema    │  │    │
│                               │  │ → store in ops.json  │  │    │
│                               │  │ → route to outputs   │  │    │
│                               │  └──────────────────────┘  │    │
│                               └──────────┬─────────────────┘    │
│                                          │                      │
│                    ┌─────────────────────┼──────────────┐       │
│                    │                     │              │       │
│               Task Engine        Notification       Dashboard   │
│               (ops.json)         (Telegram DM)     (exec.html)  │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘
```

### Pipeline Stages

#### 1. Voice → Event
```
User speaks → Whisper/STT transcription → POST /api/voice-command
  → handle_voice_command() builds system prompt with page/tab/project context
  → OpenRouter gemini-3.5-flash-lite classifies intent
  → Returns {action, spoken, target, data} JSON
  → Frontend navigates/executes based on action
  → Optionally creates canonical event via POST /api/events
```

**Module**: `factory/factory_ai_mixin.py` → `handle_voice_command()`  
**Model**: `google/gemini-3.5-flash-lite` (fast, cheap — suitable for real-time commands)  
**Fallback**: `{'action': 'none', 'spoken': "I didn't understand."}`

#### 2. Photo → Issue → Event
```
User sends photo → Telegram downloads → base64 encode
  → Upload to factory server (/upload)
  → OpenRouter gemini-3.5-flash-lite (vision) analyzes construction photo
  → bot_photo_intel.process_construction_photo() classifies issue type
  → Creates structured issue in ops collection
  → Fires canonical event to POST /api/events
  → Replies to user with analysis + issue ID
```

**Module**: `telegram_bot.py` → `handle_photo()` + `bot_photo_intel.py`  
**Issue Types**: water_damage, structural, safety, defect, site_photo  
**Model**: `google/gemini-3.5-flash-lite` (vision-capable)

#### 3. Chat → Brain Context
```
User sends message → POST /api/chat
  → search_brain(query) → load relevant .md pages from murvis-brain/
  → search_graphify(query) → load relevant code nodes
  → Inject context into system prompt
  → Route to best model via route_model()
  → Stream or return response
  → Tenant isolation: customer chats NEVER see Master brain
```

**Module**: `factory/factory_ai_mixin.py` → `handle_chat()`  
**Models**: `tencent/hy3:free` (default), auto-routed by content keywords

### Model Router

```python
def route_model(messages):
    """Auto-select model based on last user message keywords."""
    last = messages[-1].get('content', '').lower()
    if any(w in last for w in ['code', 'debug', 'build', 'deploy']):
        return 'tencent/hy3:free'      # code tasks
    if any(w in last for w in ['analyze', 'strategy', 'plan']):
        return 'tencent/hy3:free'      # reasoning tasks
    if any(w in last for w in ['research', 'find', 'search']):
        return 'tencent/hy3:free'      # research tasks
    return 'tencent/hy3:free'          # default
```

---

## Permissions Model (RBAC)

### 4-Tier Role Hierarchy

```
                        ┌──────────┐
                        │  OWNER   │  Level 4 — Ryan
                        │  👑      │  Full system access
                        └────┬─────┘
                             │
                        ┌────▼─────┐
                        │  EXEC    │  Level 3 — Graham, Patrick
                        │  ⭐      │  Management, portals, staff
                        └────┬─────┘
                             │
                        ┌────▼─────┐
                        │ FOREMAN  │  Level 2 — Paul, Sam, Mark
                        │  🔧      │  Field ops, punch, RFIs
                        └────┬─────┘
                             │
                        ┌────▼─────┐
                        │  SUB     │  Level 1 — Subcontractors, Clients
                        │  👷      │  Read-only access
                        └──────────┘

                    Level 0 = Unknown (no access)
```

### Permission Matrix

| Command Category | Owner (4) | Exec (3) | Foreman (2) | Sub (1) |
|-----------------|:---------:|:--------:|:-----------:|:-------:|
| **Role Management** | | | | |
| `/setrole` | ✅ | ❌ | ❌ | ❌ |
| `/addsub` | ✅ | ❌ | ❌ | ❌ |
| `/vetsub` | ✅ | ❌ | ❌ | ❌ |
| **Management** | | | | |
| `/co`, `/permit`, `/inspect` | ✅ | ✅ | ❌ | ❌ |
| `/meeting`, `/email`, `/portal` | ✅ | ✅ | ❌ | ❌ |
| `/addclient`, `/staff` | ✅ | ✅ | ❌ | ❌ |
| **Field Operations** | | | | |
| `/assign`, `/punch`, `/punchdone` | ✅ | ✅ | ✅ | ❌ |
| `/delivery`, `/rfi`, `/rfi_done` | ✅ | ✅ | ✅ | ❌ |
| `/clockin`, `/clockout`, `/dailyreport` | ✅ | ✅ | ✅ | ❌ |
| `/incident`, `/toolbox`, `/block` | ✅ | ✅ | ✅ | ❌ |
| `/remind`, `/findsub`, `/subs` | ✅ | ✅ | ✅ | ❌ |
| `/resolve` | ✅ | ✅ | ✅ | ❌ |
| **Read-Only** | | | | |
| `/start`, `/help`, `/projects` | ✅ | ✅ | ✅ | ✅ |
| `/proposals`, `/workspace`, `/status` | ✅ | ✅ | ✅ | ✅ |
| `/team`, `/budget`, `/experience` | ✅ | ✅ | ✅ | ✅ |
| `/ask`, `/voice`, `/myrole`, `/today` | ✅ | ✅ | ✅ | ✅ |
| `/messages` | ✅ | ✅ | ✅ | ✅ |

### Implementation

Roles are stored in `data/bot_roles.json`:

```json
{
  "123456789": 4,
  "987654321": 3,
  "555555555": 2,
  "paulmorris": 2,
  "markjohnson": 2
}
```

- **Telegram user IDs**: mapped directly by numeric ID
- **Telegram usernames**: mapped by lowercase username (resolved on `/start`)
- **Bootstrap**: First person to `/start` becomes Owner if no owner exists
- **Persistence**: Saved to disk on every role change

### RBAC Guard

```python
@require_role(ROLE_FOREMAN)  # decorator gates access
async def cmd_punch(update, context):
    ...

def check_permission(user_id, command):
    """Returns (allowed, level, role_name)."""
    level = get_user_level(user_id)
    min_level = CMD_PERMISSIONS.get(command, ROLE_NONE)
    return level >= min_level, level, ROLE_NAMES[level]
```

---

## Integration Layer

### System Integration Map

```
┌────────────────────────────────────────────────────────────────────┐
│                     INTEGRATION LAYER                              │
│                                                                    │
│  ┌──────────────┐     HTTP REST (JSON)     ┌─────────────────┐    │
│  │ Telegram Bot │◄────────────────────────▶│ Factory Server   │   │
│  │ (telegram_   │   Port 3100              │ (factory_server │    │
│  │  bot.py)     │   /api/ops               │  .py)           │    │
│  │              │   /api/chat              │                 │    │
│  │ • 93 commands│   /api/events            │ Port 3100       │    │
│  │ • Photo AI   │   /api/dashboard/live    │                 │    │
│  │ • Voice      │   /api/voice-command     │ • REST API      │    │
│  └──────────────┘                          │ • SSE streams   │    │
│                                            │ • File serving  │    │
│  ┌──────────────┐                          │ • Agent factory │    │
│  │ OpenRouter   │◄────────────────────────▶│                 │    │
│  │ (AI Gateway) │   HTTPS                  │ • Brain vault   │    │
│  │              │   /api/v1/chat/          │ • Tenant mgmt   │    │
│  │ • hy3:free   │     completions          │ • Ops storage   │    │
│  │ • gemini-    │                          └────────┬────────┘    │
│  │   flash-lite │                                   │             │
│  └──────────────┘                          ┌────────▼────────┐    │
│                                            │  MURVIS Command  │    │
│  ┌──────────────┐                          │  (Web UI)        │    │
│  │ ElevenLabs   │◄────────────────────────▶│                  │    │
│  │ (Voice TTS)  │   HTTPS                  │ • Chat interface │    │
│  │              │   /v1/text-to-speech     │ • Agent mgmt     │    │
│  └──────────────┘                          │ • Factory UI     │    │
│                                            │ • Exec Dashboard │    │
│  ┌──────────────┐                          └─────────────────┘    │
│  │ Graphify     │◄────────────────────────▶                       │
│  │ (Code Graph) │   MCP/HTTP                                    │
│  │              │   Port 8081                                    │
│  └──────────────┘                                                │
│                                                                    │
│  ┌──────────────────────────────────────────────────────────┐    │
│  │              CLOUDFLARE TUNNEL                            │    │
│  │  tunnel_url.txt → watchdog monitors → auto-restarts      │    │
│  │  Telegram webhook → tunnel → factory:3100                │    │
│  └──────────────────────────────────────────────────────────┘    │
│                                                                    │
└────────────────────────────────────────────────────────────────────┘
```

### API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/api/health` | Health check + KPIs |
| `GET` | `/api/dashboard` | Agent/enterprise dashboard |
| `GET` | `/api/dashboard/live` | Live construction dashboard |
| `GET` | `/api/dashboard?project=X` | Project-filtered dashboard |
| `GET` | `/api/ops?collection=X` | Query ops collections |
| `POST` | `/api/ops` | Add/update/delete ops items |
| `POST` | `/api/events` | Create canonical event |
| `POST` | `/api/chat` | Chat with MURVIS AI |
| `POST` | `/api/voice-command` | Parse voice command via AI |
| `GET` | `/api/agents` | List deployed agents |
| `POST` | `/api/execute` | Execute shell/code/search |
| `GET` | `/api/sse/activity` | SSE activity stream |
| `GET` | `/exec` | Executive dashboard HTML |

### Data Flow: Complete Example

```
1. Foreman Sam takes photo of water-damaged drywall
2. Telegram bot receives photo → downloads → base64
3. Uploads to factory server: POST /upload
4. AI vision analysis: gemini-3.5-flash-lite describes the damage
5. bot_photo_intel.process_construction_photo():
   → Classifies as "water_damage"
   → Extracts location "Suite 200, North Wall"
   → Creates structured issue via POST /api/ops
6. Fires canonical event: POST /api/events
   {type: "issue", source: "photo", priority: "medium", ...}
7. Event stored in ops.json → events collection
8. Dashboard queries GET /api/dashboard/live?project=Alexandria+Medical
   → Shows updated risk_score, open_issues count, recent_events
9. Notification: Telegram DM to Exec with issue summary
10. Exec uses /assign issu-abc123 Paul to assign responsibility
```

---

## Roadmap

### Phase 0 — Integration & Hardening ✅ (Current)

**Focus**: Connect the islands. Every module talks through the event bus.

- [x] Voice pipeline: `handle_voice_command` calls OpenRouter, returns action JSON
- [x] Photo pipeline: `handle_photo` → `process_construction_photo()` → event bus
- [x] Live dashboard endpoint: `GET /api/dashboard/live?project=X`
- [x] Architecture document (this file)
- [ ] Integration tests: voice→event, photo→issue→event, dashboard data integrity
- [ ] Fix all existing tests (31 tests)
- [ ] 10+ new integration tests

**Success**: Voice creates events. Photos create issues. Dashboard shows live data.

### Phase 1 — Reliability & Scale

**Focus**: Make it production-grade for a $15M construction business.

- Supabase migration: swap `JsonStorage` → `SupabaseStorage`
- Real-time sync: Supabase Realtime subscriptions for dashboard live updates
- Multi-project isolation: row-level security per project
- Error recovery: retry logic, dead-letter queue for failed events
- Rate limiting: protect OpenRouter API from abuse
- Monitoring: Prometheus metrics, alerting on error rate
- Backup: automated daily backups of ops data

### Phase 2 — Intelligence & Automation

**Focus**: AI-driven construction management.

- Automated issue routing: AI assigns issues to best foreman based on location/trade
- Predictive risk scoring: ML model on historical incident/blocker patterns
- Schedule optimization: AI suggests optimal task sequencing
- Document intelligence: auto-parse RFIs, COs, submittals from PDFs
- Voice command actions: "Log punch item in suite 200 for drywall repair"
- Meeting summarization: auto-create tasks from meeting transcripts
- Budget forecasting: trend analysis on COs and change rates

### Phase 3 — Platform & Ecosystem

**Focus**: AgentForce.works — multi-customer platform.

- Multi-tenant architecture: complete tenant isolation with per-customer storage
- Customer onboarding: self-service signup, template-based agent deployment
- Marketplace: pre-built AI agents for construction, dental, legal verticals
- Analytics: cross-portfolio dashboards for Ryan's companies
- White-label: customer-branded portals and bots
- API platform: public API for third-party integrations
- Mobile app: native iOS/Android companion

---

## Appendix

### File Map

```
/opt/data/agentforce/
├── factory_server.py          # Main HTTP server (3100) — FactoryHandler
├── factory/
│   ├── factory_core.py         # Core mixin (agents, auth, templates)
│   ├── factory_ai_mixin.py     # AI mixin (chat, voice, orchestrate)
│   ├── factory_ops_mixin.py    # Ops mixin (punch, RFIs, COs, ops API)
│   ├── factory_upload_mixin.py # File upload handling
│   ├── factory_portal_mixin.py # Client portal management
│   └── factory_workspace_mixin.py # Project workspace CRUD
├── telegram_bot.py            # Telegram bot (93 commands, RBAC)
├── bot_helpers.py             # Shared utilities (API, ops, roles)
├── bot_field_ops.py           # Field operations commands
├── bot_exec_owner.py          # Exec/owner commands
├── bot_read_only.py           # Read-only commands
├── bot_photo_intel.py         # Photo intelligence pipeline
├── data/
│   ├── ops.json               # Operations data store
│   ├── factory_agents.json    # Agent database
│   ├── bot_roles.json         # RBAC role assignments
│   ├── subs.json              # Subcontractor directory
│   └── projects/              # Project workspaces
├── docs/
│   └── PROBOT-OS-ARCHITECTURE.md  # This document
├── specs/
│   └── 006-probot-os-phase0/
│       └── spec.md            # Phase 0 specification
├── murvis-command.html        # MURVIS web UI
└── exec.html                  # Executive dashboard
```

### Key Design Decisions

1. **JSON file storage over SQLite**: Simpler deployment, easier inspection, Git-friendly. Swappable to Supabase when scale requires it.

2. **OpenRouter over direct model APIs**: Single API key, model routing, cost tracking. Fallback to free models keeps costs at $0 during development.

3. **Single-file server**: One `factory_server.py` with mixins (no framework). Ships as a single process, easy to deploy, easy to understand.

4. **Telegram as primary UI**: Zero frontend development. Native mobile app via Telegram. Inline keyboards for structured interactions. Voice notes for quick input.

5. **Tenant isolation via filesystem**: Each customer gets a separate directory. No shared databases, no data leaks. Simple, auditable, enforceable.

6. **Canonical event schema**: Every input produces the same JSON shape. Every output consumes from the same pipeline. Enables future AI training on consistent data.

---

*Built with ❤️ by Visionary Tech LLC. MURVIS is watching.*