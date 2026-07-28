# ProBot OS Phase 0 — Implementation Plan

## Approach

4 parallel agents + 1 sequential verification gate.

Each agent gets a DIFFERENT file. Zero collisions. Parent verifies.

## Agent Assignments

### Agent 1: Event Bus (`factory_event_bus.py`)
**New file**: `/opt/data/agentforce/factory/factory_event_bus.py`

Builds:
- Canonical event schema validation (validate required fields, types)
- `POST /api/events` endpoint handler
- `GET /api/events?project=X&type=Y` endpoint handler
- `EventProcessor` mixin class that FactoryHandler inherits

Depends on: `factory_core.py` (for DIR, DATA_DIR, OPS_FILE), `bot_helpers.py` (for helpers)

### Agent 2: Storage Interface (`storage_interface.py`)
**New file**: `/opt/data/agentforce/storage_interface.py`

Builds:
- `StorageInterface` abstract base class (ABC)
- `JsonStorage` implementation wrapping ops.json
- No changes to existing code — just the interface exists

Depends on: nothing (stdlib only)

### Agent 3: Fix Voice Pipeline
**Modifies**: `factory/factory_ai_mixin.py`

Fixes:
- Restore complete `handle_voice_command` method (currently truncated — missing the OpenRouter API call after the system prompt construction)
- Read original from git history if needed
- After AI returns, create canonical event via Event Bus

### Agent 4: Wire Photo + Dashboard + Architecture Doc
**Modifies**: 
- `telegram_bot.py` — wire `handle_photo` → `process_construction_photo()`
- `factory_server.py` — add `GET /api/dashboard` endpoint
- New: `docs/PROBOT-OS-ARCHITECTURE.md`

### Parent (me): Verify + Commit
After all 4 agents return:
1. Compile check all files
2. Run all 31 existing tests + new tests
3. Rebuild graph
4. Git commit + push
5. Restart services

## File Ownership (zero collisions)

| Agent | Files | Type |
|-------|-------|------|
| 1 | `factory/factory_event_bus.py` | NEW |
| 2 | `storage_interface.py` | NEW |
| 3 | `factory/factory_ai_mixin.py` | EDIT (specific region) |
| 4 | `telegram_bot.py`, `factory_server.py`, `docs/` | EDIT (specific regions) + NEW |

Agents 3 and 4 touch DIFFERENT files — no collision risk.

## Verification Gate

```bash
cd /opt/data/agentforce
.venv/bin/python3 -c "import py_compile; [py_compile.compile(f, doraise=True) for f in ['storage_interface.py','factory/factory_event_bus.py','factory/factory_ai_mixin.py','telegram_bot.py','factory_server.py']]; print('ALL COMPILE')"
.venv/bin/python3 -m pytest test_*.py -q
code-review-graph build
git add -A && git commit -m "feat: ProBot OS Phase 0 — event bus, storage interface, pipeline fixes"
git push
```
