# ProBot OS Phase 0 — Tasks

## T1: Build Event Bus
**Agent**: 1
**File**: `factory/factory_event_bus.py` (NEW)
**Depends on**: nothing (sibling agents are independent)

Create an `EventBusMixin` class with:

1. **Event schema validation**: `_validate_event(event: dict) -> list[str]` returns list of missing/bad fields
   - Required: project, type, source, title
   - Type must be in: task, risk, decision, rfi, issue, photo, note
   - Source must be in: voice, photo, telegram, meeting, manual
   - Priority must be in: high, medium, low (default: medium)

2. **Event creation**: `handle_event_post(self)` — POST /api/events handler
   - Read JSON body
   - Validate schema
   - Auto-generate id: `evt-{secrets.token_hex(4)}`
   - Add created_at timestamp
   - Save to ops collection 'events'
   - Return {ok: true, id: event_id}

3. **Event query**: `handle_event_get(self)` — GET /api/events handler
   - Support ?project=X and ?type=Y query params
   - Filter ops 'events' collection
   - Return {events: [...], count: N}

4. **Wire into factory_server.py**:
   - Add import: `from factory.factory_event_bus import EventBusMixin`
   - Add to FactoryHandler bases: `EventBusMixin` before SimpleHTTPRequestHandler
   - No changes needed to do_GET/do_POST — the mixin methods are auto-dispatched via path matching

VERIFY: curl -X POST localhost:3100/api/events -d '{"project":"Test","type":"task","source":"manual","title":"Test event"}' → 200 + {ok:true,id:...}

## T2: Build Storage Interface
**Agent**: 2
**File**: `storage_interface.py` (NEW)
**Depends on**: nothing

1. **Abstract base class** `StorageInterface(ABC)`:
   - `get(collection: str, **filters) -> list` 
   - `put(collection: str, item: dict) -> str`
   - `update(collection: str, item_id: str, updates: dict) -> bool`
   - `delete(collection: str, item_id: str) -> bool`

2. **JsonStorage implementation**:
   - Reads/writes `data/ops.json` via json.load/dump
   - Thread-safe with a lock
   - Implements all 4 methods
   - `put` auto-generates id if missing
   - `update` finds by id field
   - `get` supports kwargs as field:value filters

3. **No existing code changes** — the interface just exists for now

VERIFY: python3 -c "from storage_interface import JsonStorage; s=JsonStorage(); s.put('test',{'name':'x'}); assert len(s.get('test'))==1; s.delete('test',s.get('test')[0]['id']); print('OK')"

## T3: Fix Voice Pipeline
**Agent**: 3
**File**: `factory/factory_ai_mixin.py` (EDIT)
**Depends on**: T1 (event bus exists)

1. **Restore handle_voice_command**: Read the original implementation from git history:
   ```
   git show 2de6b4b:factory_server.py | grep -A 80 "def handle_voice_command"
   ```
   The current version is truncated — it builds the system prompt but never calls OpenRouter. Restore the missing: AI call → parse response → return JSON.

2. **Add event creation**: After AI returns the parsed action, POST to event bus:
   - If action involves creating a task/risk/issue → create canonical event
   - Use the event schema: type=task|risk, source=voice, project from context

3. **Graceful fallback**: If AI call fails, return {"action":"none","spoken":"Sorry, I couldn't process that."}

VERIFY: curl -X POST localhost:3100/api/voice/command -d '{"text":"create a task to check HVAC","context":{"project":"Test"}}' → valid JSON response

## T4: Wire Photo Pipeline + Live Dashboard + Architecture Doc
**Agent**: 4
**Files**: `telegram_bot.py` (EDIT), `factory_server.py` (EDIT), `docs/PROBOT-OS-ARCHITECTURE.md` (NEW)
**Depends on**: T1 (event bus), T3 (voice pipeline)

### 4a. Wire Photo Pipeline
In `telegram_bot.py`'s `handle_photo` function:
- After AI returns the photo description, call `bot_photo_intel.process_construction_photo()`
- Pass: photo_description, caption_text, project, photo_url, reported_by
- The function already creates an issue via ops_add — now also create a canonical event

### 4b. Live Dashboard Endpoint
In `factory_server.py`:
- Add `GET /api/dashboard?project=X` endpoint
- Query all relevant ops collections for the project
- Return computed view: risk_score, open_items, money_at_risk, recent_events
- No more static HTML generation — the client (exec.html) calls this endpoint

### 4c. Architecture Document
Create `docs/PROBOT-OS-ARCHITECTURE.md`:
- Event schema (canonical JSON example)
- Project Brain model (how entities relate)
- Storage interface (abstract + JSON implementation)
- AI pipeline diagram
- Permissions model (RBAC tiers)
- Integration layer (Telegram, Google Meet placeholder, Web Portal)
- Roadmap: Phase 1 (Green Touch pilot), Phase 2 (metrics), Phase 3 (multi-tenant)

VERIFY: All files compile, architecture doc is complete markdown

## T5: Parent — Verify, Test, Deploy
**Agent**: Me
**Depends on**: T1, T2, T3, T4 complete

1. Compile check all files
2. Run full test suite (31 existing + any new)
3. Rebuild code-review-graph
4. Git add, commit, push
5. Restart factory + bot
6. Smoke test: curl health, event CRUD, voice command, photo pipeline
