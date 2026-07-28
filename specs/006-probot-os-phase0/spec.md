# ProBot OS — Phase 0: Integration & Hardening

**Status**: Draft
**Created**: 2026-07-27
**Author**: Ryan Williams, Visionary Tech LLC
**Target**: Green Touch Builders, first customer at $2,500/mo

---

## Problem Statement

ConstructionProBot has 93 Telegram commands, voice transcription, photo AI, a proposal engine, and an executive dashboard. But these modules operate as ISLANDS — they don't share a common event pipeline. Voice stops at transcription. Photos stop at analysis. Meetings stop at storage. The dashboard is a static HTML generation, not a live view.

**The platform has enough modules to impress. It does NOT have enough integration to be reliable for a $15M construction business.**

## Goal

Create a single canonical event pipeline. Every input (voice, photo, meeting, command) produces the same event shape. Every output (tasks, notifications, dashboard) consumes from the same pipeline. The entire system becomes one integrated machine instead of a collection of modules.

## Architecture

### The Event Bus

```
                    ┌─────────────────────────────┐
                    │       PROBOT EVENT BUS       │
                    │   POST /api/events            │
                    │   GET  /api/events?project=X  │
                    └──────────┬──────────────────┘
                               │
    ┌──────────┬───────────────┼───────────────┬──────────┐
    │          │               │               │          │
  Voice     Photo          Meeting         Command    Manual
    │          │               │               │          │
    └──────────┴───────────────┼───────────────┴──────────┘
                               │
                    ┌──────────▼──────────┐
                    │   EVENT PROCESSOR    │
                    │  classify → enrich   │
                    │  → route → notify    │
                    └──────────┬──────────┘
                               │
         ┌─────────────────────┼─────────────────────┐
         │                     │                     │
    Task Engine        Notification Engine      Dashboard
    (ops.json)         (Telegram DM)          (exec.html)
```

### Canonical Event Schema

```json
{
  "id": "evt-{8-char-hex}",
  "project": "Alexandria Medical",
  "type": "task|risk|decision|rfi|issue|photo|note",
  "source": "voice|photo|telegram|meeting|manual",
  "priority": "high|medium|low",
  "owner": "Pat Morris",
  "status": "open|in_progress|resolved",
  "title": "Water damage behind north wall",
  "description": "Extended description...",
  "due_date": "2026-08-03",
  "location": "Suite 200, North Wall",
  "created_at": "2026-07-27T14:30:00",
  "created_by": "Sam (Foreman)",
  "metadata": {
    "photo_url": "/uploads/2026-07-27/IMG_1234.jpg",
    "transcript": "original voice transcript",
    "meeting_id": "mtg-abc123",
    "ai_confidence": 0.85
  }
}
```

### Storage Interface

```python
class StorageInterface:
    def get(self, collection: str, filters: dict = None) -> list
    def put(self, collection: str, item: dict) -> str  # returns id
    def update(self, collection: str, item_id: str, updates: dict) -> bool
    def delete(self, collection: str, item_id: str) -> bool
    def query(self, collection: str, **kwargs) -> list
```

**Today**: JSON file backend (`JsonStorage` implements StorageInterface)
**Later**: Supabase backend (`SupabaseStorage` implements StorageInterface)
**Business logic**: Only calls StorageInterface, never touches files directly.

### AI Pipeline

```
Raw Input (voice/photo/text)
    ↓
OpenRouter AI (classify intent + extract entities)
    ↓
Canonical Event (filled from AI response)
    ↓
Event Bus (POST /api/events)
    ↓
Event Processor (validate, enrich, route)
    ↓
Task Engine (ops.json) + Notification Engine (Telegram DM) + Dashboard (exec.html)
```

## Deliverables

### 1. Event Bus (`factory_event_bus.py`)

New factory module providing:
- `POST /api/events` — accept canonical event, validate schema, store in ops collection
- `GET /api/events?project=X&type=Y` — query events
- `EventProcessor` class that handles routing after event creation

### 2. Storage Interface (`storage_interface.py`)

- Abstract base class with four methods
- `JsonStorage` implementation (wraps current ops.json)
- All existing code refactored to use StorageInterface instead of raw file I/O

### 3. Fix Broken Pipelines

- **Voice**: Repair truncated `handle_voice_command` in `factory_ai_mixin.py` — restore the OpenRouter API call
- **Photo**: Wire `handle_photo` in `telegram_bot.py` to call `process_construction_photo()` from `bot_photo_intel.py`
- **Dashboard**: Replace static `exec_dashboard.py` HTML generation with live API endpoint `GET /api/dashboard?project=X`

### 4. ProBot OS Architecture Document

`docs/PROBOT-OS-ARCHITECTURE.md` covering:
- Event schema (canonical)
- Project Brain model (relationships)
- Storage interface
- AI pipeline
- Permissions model
- Integration layer

### 5. Integration Tests

- `test_event_bus.py` — validate event schema, test CRUD
- `test_storage_interface.py` — test both backends
- `test_ai_pipeline.py` — end-to-end voice→event→task→notification

## Non-Goals (Phase 0)

- ❌ No new Telegram commands
- ❌ No new AI models
- ❌ No Supabase migration
- ❌ No new dashboard pages
- ❌ No multi-tenant

## Success Criteria

Every test in this checklist passes:

- [ ] Event is created from voice input → appears in dashboard
- [ ] Event is created from photo input → issue is created with owner
- [ ] Event is created from meeting → tasks are assigned
- [ ] Event is created from manual command → notification fires
- [ ] Dashboard shows live data, not static HTML
- [ ] Storage interface abstracts file I/O
- [ ] All existing tests still pass (31 tests)
- [ ] New tests pass (10+ new tests)
- [ ] Architecture doc is complete
- [ ] Git commit, push, deploy
