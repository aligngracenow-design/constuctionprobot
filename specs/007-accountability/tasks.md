# Tasks 007: Accountability Layer

## Agent A: `factory/factory_accountability_mixin.py`

**File to create:** `/opt/data/agentforce/factory/factory_accountability_mixin.py`

Build a Python mixin class `AccountabilityMixin` with these methods. Use ONLY `json`, `time`, `os` (stdlib). The mixin expects `self._ops_load()` and `self._ops_save()` to exist (from factory_core.py).

**Methods to implement:**

1. `_log_timeline(self, collection, item_id, action, changed_by, old_value=None, new_value=None)` — appends to `{collection}_timeline` in ops.json
2. `assign_task(self, item_id, collection, person)` — finds item in collection, sets `assigned_to`, logs timeline, optionally notifies via Telegram (call `self._telegram_notify(person, message)`)
3. `set_due_date(self, item_id, collection, due_date)` — sets `due_date` on item, logs timeline
4. `update_status(self, item_id, collection, new_status, changed_by)` — transitions `status`, logs timeline with old→new values
5. `get_timeline(self, item_id, collection)` — returns timeline array for an item
6. `get_my_tasks(self, person)` — scans ALL ops collections for items where `assigned_to == person`, returns grouped by collection
7. `get_overdue_items(self)` — all items with `due_date < today` and `status not in ('closed','done','completed')`
8. `get_accountability_dashboard(self)` — per-person counts: total assigned, open, overdue, completed
9. `route_email_to_task(self, subject, body, project)` — classifies email (reuse keywords from email_pipeline.py: rfi, change order, punch, urgent), creates task in correct collection, assigns to default project PM
10. `_telegram_notify(self, person, message)` — sends Telegram DM using bot token (already available as `_BOT_TOKEN` in factory_server.py — import at top of mixin)

**Pattern to follow:** Existing mixins in `factory/` directory. Simple class with methods, no `__init__`, expects `self._ops_load()` and `self._ops_save()`. Use the exact same `send_json` pattern from factory_server.py.

**CLI test block at bottom:**
```python
if __name__ == '__main__':
    # Quick unit test
    import json
    print("AccountabilityMixin loaded successfully")
    print("Methods:", [m for m in dir(AccountabilityMixin) if not m.startswith('_')])
```

## Agent B: `factory_server.py` patches

**File to patch:** `/opt/data/agentforce/factory_server.py`

**Patches to apply (in order):**

1. **Import the mixin** — after existing mixin imports (~line 30):
   `from factory.factory_accountability_mixin import AccountabilityMixin`

2. **Add mixin to class MRO** — the FactoryHandler class currently inherits from mixins. Add `AccountabilityMixin` to the inheritance chain.

3. **Add 7 GET routes** in `do_GET` (~line 1325, before the fallthrough):
   - `/api/tasks/timeline/{item_id}` → `self.handle_task_timeline()`
   - `/api/tasks/my/{person}` → `self.handle_my_tasks()`
   - `/api/tasks/overdue` → `self.handle_overdue_tasks()`
   - `/api/dashboard/accountability` → `self.handle_accountability_dashboard()`

4. **Add 3 POST routes** in `do_POST` (~line 2895, after integration sync):
   - `/api/tasks/assign` → `self.handle_task_assign()`
   - `/api/tasks/due` → `self.handle_task_due()`
   - `/api/tasks/status` → `self.handle_task_status()`

5. **Add handler methods** (near other task handlers, ~line 3860+):
   ```python
   def handle_task_assign(self):
       body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
       result = self.assign_task(body['item_id'], body['collection'], body['person'])
       self.send_json(result)
   
   def handle_task_due(self):
       body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
       result = self.set_due_date(body['item_id'], body['collection'], body['due_date'])
       self.send_json(result)
   
   def handle_task_status(self):
       body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
       result = self.update_status(body['item_id'], body['collection'], body['status'], body.get('changed_by', 'system'))
       self.send_json(result)
   
   def handle_task_timeline(self):
       item_id = self.path.split('/')[-1]
       qs = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
       collection = qs.get('collection', ['events'])[0]
       self.send_json(self.get_timeline(item_id, collection))
   
   def handle_my_tasks(self):
       person = self.path.split('/')[-1]
       self.send_json(self.get_my_tasks(person))
   
   def handle_overdue_tasks(self):
       self.send_json(self.get_overdue_items())
   
   def handle_accountability_dashboard(self):
       self.send_json(self.get_accountability_dashboard())
   ```

6. **Update `/api/stats`** — add `tasks_overdue` count to the response

7. **Update `/api/dashboard/live`** — add `accountability` section to the response (call `get_accountability_dashboard()`)

**IMPORTANT:** Use `patch` tool with `mode='replace'` to apply changes. Be precise — match existing code patterns exactly. The FactoryHandler class definition is around line 1090 — look for `class FactoryHandler(` to add the mixin.

## Agent C: `frontend/src/pages/AccountabilityDashboard.tsx` + App.tsx patches

**File to create:** `/opt/data/agentforce/frontend/src/pages/AccountabilityDashboard.tsx`

A React + shadcn/ui page showing:

**Sections:**
1. **My Tasks** — filterable by person. Cards with: title, project, due date (red if overdue), status badge, collection type
2. **Overdue** — all overdue items across the team, red-tinted cards
3. **Team Workload** — per-person stats: total, open, overdue, completed. Progress bars.

**Components to use (already imported in other pages):**
- `Card, CardContent, CardHeader, CardTitle, CardDescription` from `@/components/ui/card`
- `Badge` from `@/components/ui/badge`
- `Button` from `@/components/ui/button`
- `Progress` from `@/components/ui/progress`
- `ArrowLeft, User, Clock, AlertTriangle, CheckCircle2` from `lucide-react`

**Props:** `{ onBack: () => void }`

**API calls on mount:**
- `fetch('/api/dashboard/accountability')` → team workload data
- `fetch('/api/tasks/overdue')` → overdue items

**Person selector:** dropdown or buttons for "Graham", "Paul", "Ryan", "Sam", "Mark" (hardcoded team list, with "All" option). Clicking a person fetches `/api/tasks/my/{person}`.

**Task detail modal:** clicking a task card opens a modal showing:
- Full title, project, status, assigned_to, due_date
- Status changer buttons (Open → In Progress → Done)
- Timeline (fetched from `/api/tasks/timeline/{item_id}?collection={collection}`)
- Due date picker

**Patches to App.tsx:**
1. Import the new page: `import AccountabilityDashboard from "./pages/AccountabilityDashboard";`
2. Add icon import: add `ShieldCheck` to lucide-react imports
3. Add routing: `{page === "accountability" && <AccountabilityDashboard onBack={() => setPage("hero")} />}`
4. Add hero button: after the 4 existing buttons, add a 5th for Accountability
5. Update HeroPage props type to include `onAccountability`