# Spec 007: Accountability Layer
## The Missing Piece That Makes ProBot a Real Product

### Problem
ProBot has tasks, punch items, RFIs, events, and issues stored in ops.json. But:
- Nobody gets assigned to anything (assigned_to = always empty)
- No due dates exist
- No status history (who closed what when?)
- No notifications (when Paul finishes a task, Graham doesn't know)
- Email pipeline classifies emails but doesn't route them to people
- CEO Brief shows counts, not per-person accountability

Without this layer, ProBot is "a nice interface to BuilderTrend." With it, ProBot REPLACES BuilderTrend for day-to-day task management.

### Architecture
```
                    ┌──────────────────┐
                    │  Accountability  │
                    │     Engine       │
                    └────────┬─────────┘
           ┌─────────────────┼──────────────────┐
           │                 │                  │
    ┌──────▼──────┐  ┌──────▼──────┐  ┌────────▼───────┐
    │ Assignment  │  │   Timeline  │  │  Notifications │
    │   Router    │  │   Tracker   │  │    Engine      │
    └──────┬──────┘  └──────┬──────┘  └────────┬───────┘
           │                │                  │
    ┌──────▼──────┐  ┌──────▼──────┐  ┌────────▼───────┐
    │  Ops JSON   │  │ Timeline DB │  │ Telegram DMs   │
    │ (assigned,  │  │ (audit log) │  │ + CEO Brief    │
    │  due_date)  │  │             │  │ updates        │
    └─────────────┘  └─────────────┘  └────────────────┘
```

### Deliverables

**File 1: `factory/factory_accountability_mixin.py`** (~350 lines)
- Mixin added to FactoryHandler with:
  - `assign_task(item_id, collection, person)` — assigns person to item, notifies them via Telegram
  - `set_due_date(item_id, collection, due_date)` — sets deadline
  - `update_status(item_id, collection, new_status, changed_by)` — transitions status, logs in timeline
  - `get_timeline(item_id, collection)` — returns full audit trail
  - `get_my_tasks(person)` — returns all items assigned to a person
  - `get_overdue_items()` — all items past due_date
  - `get_accountability_dashboard()` — per-person workload summary
  - `route_email_to_task(email_subject, email_body)` — classifies and assigns
- Timeline stored in `ops.json` as `{collection}_timeline` arrays: `[{item_id, timestamp, action, changed_by, field, old_value, new_value}]`
- Items get new fields: `assigned_to`, `due_date`, `status_history`, `notified_at`

**File 2: `factory_server.py` modifications** (~200 lines added)
- 6 new API endpoints:
  - POST `/api/tasks/assign` — assign a task
  - POST `/api/tasks/due` — set due date
  - POST `/api/tasks/status` — update status
  - GET `/api/tasks/timeline/{item_id}?collection=punch` — audit trail
  - GET `/api/tasks/my/{person}` — my tasks
  - GET `/api/tasks/overdue` — overdue items
  - GET `/api/dashboard/accountability` — per-person workload
- Wire mixin into FactoryHandler MRO
- Update `/api/stats` to include overdue count
- Update `/api/dashboard/live` to include accountability data

**File 3: `frontend/src/pages/AccountabilityDashboard.tsx`** (~300 lines)
- New React page showing per-person workload
- Cards: "My Tasks" (assigned to me), "Overdue" (red), "Team Workload" (everyone)
- Task detail modal with timeline, due date picker, status changer, assignee dropdown
- Integrated into App.tsx as "Accountability" page on hero + nav

### Non-Goals
- NOT replacing BuilderTrend's full PM suite
- NOT building Gantt charts or resource leveling
- NOT building email composition (reply-to-email)
- NOT multi-tenant RLS for timeline (single-tenant first)

### Success Criteria
- [ ] Task created via Telegram `/punch` → auto-assigned if name given, shows in "My Tasks"
- [ ] Overdue items appear red in CEO Brief and Accountability Dashboard
- [ ] Status change logs to timeline with who+when
- [ ] Email pipeline routes emails to the right person
- [ ] `/api/dashboard/accountability` returns per-person workload JSON
- [ ] Accountability Dashboard page renders with real data