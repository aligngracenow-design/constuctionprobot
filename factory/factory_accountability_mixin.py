"""AccountabilityMixin — task assignment, due dates, timelines, dashboards."""
import os, json, time, sys
import urllib.request

# ── Telegram bot token (same pattern as factory_core.py / factory_server.py) ──
_DIR = os.path.dirname(os.path.abspath(__file__))
_PARENT = os.path.dirname(_DIR)
sys.path.insert(0, _PARENT)
try:
    from bot_config import TOKEN as _BOT_TOKEN
except ImportError:
    _BOT_TOKEN = ''

# ── Person → Telegram chat_id (fallback: empty → DM skipped) ──
_TEAM_CHAT_IDS = {
    'graham': '', 'paul': '', 'ryan': '', 'sam': '', 'mark': '',
}

# ── Email keyword → collection + default person ──
_KEYWORD_COLLECTION_MAP = [
    (r'rfi|request +for +information', 'rfis', 'graham'),
    (r'change +order|\bco\b.*\$\d|\bchangeorder', 'cos', 'paul'),
    (r'approved|approval', 'submittals', 'graham'),
    (r'urgent|emergency|asap', 'incidents', 'paul'),
    (r'punch|punch.?list|punch.?item', 'punch', 'ryan'),
    (r'po\b|purchase +order', 'cos', 'paul'),
    (r'incident|safety|accident|injury', 'incidents', 'paul'),
    (r'invoice|payment|billing', 'cos', 'paul'),
    (r'schedule|deadline|delay', 'reminders', 'graham'),
    (r'submittal|shop +drawing', 'submittals', 'graham'),
]

_DONE_STATUSES = {'closed', 'done', 'completed', 'resolved', 'cancelled'}


class AccountabilityMixin:
    """Mixin for FactoryHandler — task assignment, timelines, dashboards."""

    # ── helpers ───────────────────────────────────────────────────────

    def _find_item(self, ops, collection, item_id):
        """Return (index, item) or (None, None)."""
        items = ops.get(collection, [])
        for i, it in enumerate(items):
            if it.get('id') == item_id:
                return i, it
        return None, None

    # ── 1. Timeline logger ────────────────────────────────────────────

    def _log_timeline(self, collection, item_id, action, changed_by,
                      old_value='', new_value=''):
        ops = self._ops_load()
        tl_key = f'{collection}_timeline'
        if tl_key not in ops:
            ops[tl_key] = []
        ops[tl_key].append({
            'item_id': item_id,
            'timestamp': time.strftime('%Y-%m-%d %H:%M'),
            'action': action,
            'changed_by': changed_by,
            'old_value': old_value,
            'new_value': new_value,
        })
        self._ops_save(ops)

    # ── 2. Assign task ────────────────────────────────────────────────

    def assign_task(self, item_id, collection, person):
        ops = self._ops_load()
        idx, item = self._find_item(ops, collection, item_id)
        if item is None:
            return {'ok': False, 'error': f'Item {item_id} not found in {collection}'}
        ops[collection][idx]['assigned_to'] = person
        ops[collection][idx]['assigned_at'] = time.strftime('%Y-%m-%d %H:%M')
        self._ops_save(ops)
        self._log_timeline(collection, item_id, 'assigned', 'system',
                           '', person)
        # Try Telegram DM
        title = item.get('title') or item.get('item') or item.get('description', 'task')
        self._telegram_notify(person,
            f'📋 New task assigned: {title}\nProject: {item.get("project", "N/A")}')
        return {'ok': True, 'item': ops[collection][idx]}

    # ── 3. Set due date ───────────────────────────────────────────────

    def set_due_date(self, item_id, collection, due_date):
        ops = self._ops_load()
        idx, item = self._find_item(ops, collection, item_id)
        if item is None:
            return {'ok': False, 'error': f'Item {item_id} not found in {collection}'}
        old_due = item.get('due_date', '')
        ops[collection][idx]['due_date'] = due_date
        self._ops_save(ops)
        self._log_timeline(collection, item_id, 'due_date', 'system',
                           old_due, due_date)
        return {'ok': True, 'item': ops[collection][idx]}

    # ── 4. Update status ──────────────────────────────────────────────

    def update_status(self, item_id, collection, new_status, changed_by='system'):
        ops = self._ops_load()
        idx, item = self._find_item(ops, collection, item_id)
        if item is None:
            return {'ok': False, 'error': f'Item {item_id} not found in {collection}'}
        old_status = item.get('status', '')
        ops[collection][idx]['status'] = new_status
        if new_status.lower() in _DONE_STATUSES:
            ops[collection][idx]['completed_at'] = time.strftime('%Y-%m-%d %H:%M')
        self._ops_save(ops)
        self._log_timeline(collection, item_id, 'status', changed_by,
                           old_status, new_status)
        return {'ok': True, 'item': ops[collection][idx]}

    # ── 5. Get timeline ───────────────────────────────────────────────

    def get_timeline(self, item_id, collection):
        ops = self._ops_load()
        tl_key = f'{collection}_timeline'
        entries = ops.get(tl_key, [])
        return [e for e in entries if e.get('item_id') == item_id]

    # ── 6. Get my tasks ───────────────────────────────────────────────

    def get_my_tasks(self, person):
        ops = self._ops_load()
        result = {}
        # Only iterate known collections — skip timeline and system keys
        skip_keys = {'subs', 'blueprints', 'test_pytest_ops', 'test', 'test_btl'}
        for coll, items in ops.items():
            if coll.endswith('_timeline') or coll in skip_keys:
                continue
            if not isinstance(items, list):
                continue
            matches = [i for i in items
                       if isinstance(i, dict) and i.get('assigned_to', '').lower() == person.lower()]
            if matches:
                result[coll] = matches
        return result

    # ── 7. Get overdue items ──────────────────────────────────────────

    def get_overdue_items(self):
        today = time.strftime('%Y-%m-%d')
        ops = self._ops_load()
        overdue = []
        for coll, items in ops.items():
            if coll.endswith('_timeline') or not isinstance(items, list):
                continue
            for item in items:
                if not isinstance(item, dict):
                    continue
                due = item.get('due_date', '')
                status = (item.get('status', '') or '').lower()
                if due and due < today and status not in _DONE_STATUSES:
                    item['_collection'] = coll
                    overdue.append(item)
        return sorted(overdue, key=lambda x: x.get('due_date', ''))

    # ── 8. Accountability dashboard ───────────────────────────────────

    def get_accountability_dashboard(self):
        today = time.strftime('%Y-%m-%d')
        ops = self._ops_load()
        people = {}  # name → {total, open, overdue, completed}
        for coll, items in ops.items():
            if coll.endswith('_timeline') or not isinstance(items, list):
                continue
            for item in items:
                if not isinstance(item, dict):
                    continue
                assigned = (item.get('assigned_to') or '').strip()
                if not assigned:
                    continue
                name = assigned.lower()
                if name not in people:
                    people[name] = {'name': assigned, 'total': 0, 'open': 0,
                                    'overdue': 0, 'completed': 0}
                p = people[name]
                p['total'] += 1
                status = (item.get('status') or '').lower()
                if status in _DONE_STATUSES:
                    p['completed'] += 1
                else:
                    p['open'] += 1
                    due = item.get('due_date', '')
                    if due and due < today:
                        p['overdue'] += 1
        return {'people': sorted(people.values(), key=lambda x: x['total'], reverse=True)}

    # ── 9. Route email to task ────────────────────────────────────────

    def route_email_to_task(self, subject, body, project=''):
        import re
        text = f'{subject} {body}'.lower()

        # Classify: find best keyword match
        collection = 'events'
        default_person = 'graham'
        for pattern, coll, person in _KEYWORD_COLLECTION_MAP:
            if re.search(pattern, text, re.IGNORECASE):
                collection = coll
                default_person = person
                break

        # Create item
        ops = self._ops_load()
        if collection not in ops:
            ops[collection] = []
        item_id = f'{collection[:4]}-{int(time.time())}'
        item = {
            'id': item_id,
            'title': subject[:200],
            'description': body[:500],
            'project': project or 'Unknown',
            'status': 'open',
            'source': 'email',
            'assigned_to': default_person,
            'assigned_at': time.strftime('%Y-%m-%d %H:%M'),
            'created_at': time.strftime('%Y-%m-%d %H:%M'),
        }
        ops[collection].append(item)
        self._ops_save(ops)
        self._log_timeline(collection, item_id, 'created', 'email-pipeline',
                           '', item_id)
        self._log_timeline(collection, item_id, 'assigned', 'email-pipeline',
                           '', default_person)
        self._telegram_notify(default_person,
            f'📧 Email routed to task: {subject[:100]}\nProject: {project or "N/A"}')
        return item

    # ── 10. Telegram notification ─────────────────────────────────────

    def _telegram_notify(self, person, message):
        if not _BOT_TOKEN:
            return False
        chat_id = _TEAM_CHAT_IDS.get(person.lower(), '')
        if not chat_id:
            return False
        try:
            url = f'https://api.telegram.org/bot{_BOT_TOKEN}/sendMessage'
            payload = json.dumps({
                'chat_id': chat_id,
                'text': message,
                'parse_mode': 'HTML',
            }).encode()
            req = urllib.request.Request(url, data=payload,
                headers={'Content-Type': 'application/json'})
            with urllib.request.urlopen(req, timeout=10) as resp:
                return resp.status == 200
        except Exception:
            return False


# ── CLI test block ─────────────────────────────────────────────────────
if __name__ == '__main__':
    print('AccountabilityMixin loaded successfully')
    methods = [m for m in dir(AccountabilityMixin) if not m.startswith('_')]
    print(f'Public methods: {methods}')
    print(f'Public method count: {len(methods)}')