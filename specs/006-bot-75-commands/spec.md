# Spec: 75-Command Construction Telegram Bot

## Goal
Add the 46 missing field-ops commands to `telegram_bot.py` to reach 75+ commands, matching the @GreenTouchProBot spec.

## Architecture
- **Server:** `factory_server.py` already has `/api/ops` GET/POST endpoints (just added)
- **Bot:** `telegram_bot.py` (2,327 lines, 29 commands) needs 46 new commands
- **Data:** `data/ops.json` with collections: tasks, punch, rfis, cos, deliveries, crew, incidents, toolbox, dailyreports, blocks, permits, inspections, submittals, liens, planrevs, meetings, contacts, photos, reminders, opportunities

## File Split (3 agents, 3 files — zero collisions)

### Agent 1: `bot_field_ops.py` (FOREMAN+ commands)
Write-only commands that CREATE/UPDATE ops data:
- `/a` (assign task), `/done` (complete task)
- `/punch` (log punch item), `/punchdone` (close punch)
- `/rfi` (create RFI), `/rfi_done` (close RFI)
- `/delivery` (log delivery), `/deliveries` (delivery log)
- `/clockin`, `/clockout` (crew time tracking)
- `/incident` (safety incident), `/toolbox` (toolbox talk)
- `/dailyreport` (auto daily report)
- `/block` (flag blocker), `/escalate` (escalate to leadership)
- `/clear` (reset conversation)
- `/remind` (set reminder)

### Agent 2: `bot_read_only.py` (EVERYONE read-only list commands)
- `/punchlist`, `/rfis`, `/cos` (change orders)
- `/reports` (daily reports), `/photos` (photo gallery)
- `/inspections`, `/onsite` (who's clocked in), `/crew`
- `/incidents`, `/toolboxtalks`
- `/contacts` (contact directory), `/permits`, `/submittals`
- `/blocks` (blocker log), `/liens`, `/planrevs`
- `/meetings` (meeting minutes)
- `/morning` (AM briefing), `/eod` (end of day)
- `/flow` (10-step morning checklist)
- `/roles` (all team roles)

### Agent 3: `bot_exec_owner.py` (EXEC/OWNER commands + info/help)
**Exec commands:**
- `/addco` (create change order), `/co` (approve/reject CO)
- `/huddle` (start voice huddle), `/endhuddle`
- `/addcontact`, `/removecontact`
- `/email` (send via SMTP — stub for now, log it)
- `/permit` (log permit), `/inspect` (schedule/record inspection)
- `/submittal` (file submittal), `/submittal` approve/reject
- `/meeting` (start meeting), `/endmeeting`
- `/qualify` (score lead), `/opportunity` (log lead)
- `/lien` (log lien release), `/planrev` (log plan revision)

**Owner commands:**
- `/removesub` (remove sub)

**Info/Help commands:**
- `/guide`, `/tutorial`, `/cheatsheet`, `/workflow`
- `/dash` (dashboard link), `/relationships`
- `/os` (platform menu), `/sub` (search/compare/remove subs)

## Integration (done by parent agent after swarm returns)
1. Add `from bot_field_ops import *` etc. at top of telegram_bot.py
2. Register all new CommandHandlers in `main()`
3. Update CMD_PERMISSIONS dict
4. Update `/help` with new commands
5. Add NLU routing for new keywords

## API Pattern (all agents use this)
```python
import urllib.request, json, os, re, time, secrets, logging

FACTORY = os.environ.get('FACTORY_URL', 'http://localhost:3100')

def ops_get(collection, project=None):
    """Fetch a collection from the server."""
    url = f'{FACTORY}/api/ops?collection={collection}'
    if project:
        url += f'&project={project}'
    try:
        r = urllib.request.urlopen(url, timeout=10)
        d = json.loads(r.read())
        return d.get('items', [])
    except Exception as e:
        log.error(f'ops_get {collection}: {e}')
        return []

def ops_add(collection, item):
    """Add an item to a collection."""
    try:
        body = json.dumps({'collection': collection, 'item': item}).encode()
        req = urllib.request.Request(f'{FACTORY}/api/ops', data=body,
            headers={'Content-Type': 'application/json'})
        r = urllib.request.urlopen(req, timeout=10)
        return json.loads(r.read())
    except Exception as e:
        log.error(f'ops_add {collection}: {e}')
        return {'error': str(e)}

def ops_update(collection, item_id, updates):
    """Update an item by ID."""
    try:
        body = json.dumps({'collection': collection, 'id': item_id, 'updates': updates}).encode()
        req = urllib.request.Request(f'{FACTORY}/api/ops', data=body,
            headers={'Content-Type': 'application/json'})
        r = urllib.request.urlopen(req, timeout=10)
        return json.loads(r.read())
    except Exception as e:
        log.error(f'ops_update {collection}: {e}')
        return {'error': str(e)}

def md_escape(text):
    return re.sub(r'([_\[\]()~`>#=+\-|{}.!])', r'\\\1', str(text or ''))

def today():
    return time.strftime('%Y-%m-%d')

def now():
    return time.strftime('%Y-%m-%d %H:%M')
```

## RBAC Pattern (all agents use this)
```python
# Import from parent bot — passed via context or reimplemented
ROLE_OWNER = 4; ROLE_EXEC = 3; ROLE_FOREMAN = 2; ROLE_SUB = 1; ROLE_NONE = 0

def check_perm(user_id, cmd, CMD_PERMS, USER_ROLES):
    cmd = cmd.lower().lstrip('/')
    min_level = CMD_PERMS.get(cmd, ROLE_NONE)
    level = USER_ROLES.get(str(user_id), ROLE_NONE)
    return level >= min_level, level
```

## Constraints
- Each file is standalone Python — imports `from telegram import Update` etc.
- Each command is an `async def cmd_xxx(update, context):` function
- Use `md_escape()` on all dynamic text in Markdown messages
- Parse `context.args` for command arguments
- Show user-friendly error messages, never crash
- Keep messages concise — Telegram 4096 char limit
- All functions at module level (no classes) — parent will `from X import *`
- Each file starts with the shared API helpers (FACTORY, ops_get, ops_add, ops_update, md_escape, etc.)
