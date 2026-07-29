# Plan 007: Accountability Layer
## Dispatch Table — 3 Agents, 3 Files, Zero Collisions

| Agent | File | Lines | Responsibility |
|---|---|---|---|
| A | `factory/factory_accountability_mixin.py` | ~350 | Assignment router, timeline tracker, status engine, email routing |
| B | `factory_server.py` (patches) | ~200 | 7 new API endpoints, wire mixin, update existing endpoints |
| C | `frontend/src/pages/AccountabilityDashboard.tsx` + App.tsx patches | ~300 | React page: My Tasks, Overdue, Team Workload, Task detail modal |

### Data Contract
```
ops.json collections (UPDATED — new fields on every item):
  {
    "id": "task-abc",
    "title": "Fix drywall",
    "assigned_to": "Paul",        // NEW
    "due_date": "2026-08-01",     // NEW
    "status": "open",             // EXISTING, but now enforced
    "priority": "high",
    "project": "Peterson",
    "created_at": "2026-07-28 14:00",
    "created_by": "Graham",       // NEW
    "notified_at": null           // NEW
  }

ops.json NEW collections:
  "task_timeline": [{item_id, timestamp, action, changed_by, old_value, new_value}]
  "punch_timeline": [...]
  "rfi_timeline": [...]
  etc.

API Contracts:
  POST /api/tasks/assign    body: {collection, item_id, person}
    → {ok: true, item: {...}, notified: true}
  
  POST /api/tasks/due       body: {collection, item_id, due_date}
    → {ok: true, item: {...}}
  
  POST /api/tasks/status    body: {collection, item_id, status, changed_by}
    → {ok: true, item: {...}, timeline_entry: {...}}
  
  GET /api/tasks/timeline/{item_id}?collection=punch
    → {item_id, collection, timeline: [{timestamp, action, changed_by, ...}]}
  
  GET /api/tasks/my/{person}
    → {person, tasks: [...], count: N, overdue: N}
  
  GET /api/tasks/overdue
    → {overdue: [...], count: N}
  
  GET /api/dashboard/accountability
    → {people: [{name, total, open, overdue, completed}], overdue_total: N}
```

### Verification Gate
1. All 7 endpoints return 200 with valid JSON
2. `POST /api/tasks/assign` → item has `assigned_to` set
3. `POST /api/tasks/status` → timeline entry created
4. `GET /api/tasks/overdue` → items with past due_date appear
5. `GET /api/dashboard/accountability` → per-person counts correct
6. React page renders with 3 sections (My Tasks, Overdue, Team Workload)
7. Server restart → all endpoints still work