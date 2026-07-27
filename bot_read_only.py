#!/usr/bin/env python3
"""
Green Touch Builders — ConstructionProBot
bot_read_only.py — Read-only list commands (EVERYONE / Sub+ level)

20 read-only commands that fetch ops data via the factory server and render
formatted Markdown replies. Every command is `async def cmd_xxx(update, context)`
at module level, suitable for registration with python-telegram-bot v22.

All dynamic text is escaped with md_escape() before being placed in Markdown
messages. Replies are kept under 4096 chars. Lists are capped at 10 items with
a '... and N more' footer when truncated.

Server API:
  GET  /api/ops?collection=<coll>&project=<proj>   -> {collection, items, count}
  POST /api/ops  body {collection, item}          -> {ok, id, count}        (add)
  POST /api/ops  body {collection, id, updates}    -> {ok, item}            (update)
"""
from bot_helpers import FACTORY, log, today, now, md_escape, ops_get, ops_add, ops_update

from typing import Optional, Dict, List, Any

from telegram import Update
from telegram.ext import ContextTypes

# Ops collections (canonical names used by the server)
OPS_COLLECTIONS = [
    'tasks', 'punch', 'rfis', 'cos', 'deliveries', 'crew', 'incidents',
    'toolbox', 'dailyreports', 'blocks', 'permits', 'inspections',
    'submittals', 'liens', 'planrevs', 'meetings', 'contacts', 'photos',
    'reminders', 'opportunities',
]

# Max items shown inline before truncating
MAX_SHOW = 10

# Telegram message size limit (leave headroom)
MAX_MSG = 4000


# ═══════════════════════════════════════════════════════════════
# Argument & formatting helpers
# ═══════════════════════════════════════════════════════════════
def _arg(update) -> str:
    """Return the first command argument (lowercased) or '' if none."""
    args = (update.message.text or '').split(maxsplit=1)
    return args[1].strip().lower() if len(args) > 1 else ''


def _arg_raw(update) -> str:
    """Return the raw text after the command (preserving case), or ''."""
    args = (update.message.text or '').split(maxsplit=1)
    return args[1].strip() if len(args) > 1 else ''


def _filter_project(items: list, project: str) -> list:
    """Filter items whose 'project' field matches the given project (case-insensitive)."""
    if not project:
        return items
    pl = project.lower()
    return [i for i in items if str(i.get('project', '')).lower() == pl]


def _truncate(items: list, lines: list):
    """Append a '... and N more' footer if items exceed MAX_SHOW."""
    more = len(items) - MAX_SHOW
    if more > 0:
        lines.append(f'\n_... and {more} more_')


def _reply(update, text: str):
    """Send a Markdown reply, truncated to MAX_MSG chars if needed."""
    if len(text) > MAX_MSG:
        text = text[:MAX_MSG - 20] + '\n\n_…truncated_'
    return update.message.reply_text(text, parse_mode='Markdown')


def _empty(update, what: str, create_cmd: str):
    """Reply with a helpful 'no items found' message."""
    return update.message.reply_text(
        f'_No {md_escape(what)} found. Use {create_cmd} to create one._',
        parse_mode='Markdown',
    )


# ═══════════════════════════════════════════════════════════════
# Read-only list commands (EVERYONE / Sub+ level)
# ═══════════════════════════════════════════════════════════════

# ── 1. /punchlist [project] ──
async def cmd_punchlist(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """List open punch items. Group by project if no project arg."""
    project = _arg(update)
    items = ops_get('punch', project if project else None)
    if not items:
        return await _empty(update, 'punch items', '/punch')
    lines = ['📋 *Punch List*\n']
    if project:
        for it in items[:MAX_SHOW]:
            iid = md_escape(it.get('id', '?'))
            desc = md_escape(it.get('item', it.get('description', '')))
            st = md_escape(it.get('status', '?'))
            lines.append(f'• `{iid}` — {desc} _{st}_')
        _truncate(items, lines)
    else:
        # Group by project
        groups = {}
        for it in items:
            proj = it.get('project', 'Unassigned')
            groups.setdefault(proj, []).append(it)
        shown = 0
        for proj, group in groups.items():
            if shown >= MAX_SHOW:
                break
            lines.append(f'\n*{md_escape(proj)}*')
            for it in group:
                if shown >= MAX_SHOW:
                    break
                iid = md_escape(it.get('id', '?'))
                desc = md_escape(it.get('item', it.get('description', '')))
                st = md_escape(it.get('status', '?'))
                lines.append(f'• `{iid}` — {desc} _{st}_')
                shown += 1
        more = len(items) - shown
        if more > 0:
            lines.append(f'\n_... and {more} more_')
    await _reply(update, '\n'.join(lines))


# ── 2. /rfis [project] ──
async def cmd_rfis(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """List RFIs. Show ID, title, status, project."""
    project = _arg(update)
    items = ops_get('rfis', project if project else None)
    if not items:
        return await _empty(update, 'RFIs', '/rfi')
    lines = ['❓ *RFIs*\n']
    for it in items[:MAX_SHOW]:
        iid = md_escape(it.get('id', '?'))
        title = md_escape(it.get('title', it.get('subject', '')))
        st = md_escape(it.get('status', '?'))
        proj = md_escape(it.get('project', '?'))
        lines.append(f'• `{iid}` {title} — _{st}_ ({proj})')
    _truncate(items, lines)
    await _reply(update, '\n'.join(lines))


# ── 3. /cos [project] ──
async def cmd_cos(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """List change orders. Show ID, description, amount, status."""
    project = _arg(update)
    items = ops_get('cos', project if project else None)
    if not items:
        return await _empty(update, 'change orders', '/co')
    lines = ['📝 *Change Orders*\n']
    for it in items[:MAX_SHOW]:
        iid = md_escape(it.get('id', '?'))
        desc = md_escape(it.get('description', it.get('desc', '')))
        amt = md_escape(it.get('amount', '?'))
        st = md_escape(it.get('status', '?'))
        lines.append(f'• `{iid}` {desc} — ${amt} _{st}_')
    _truncate(items, lines)
    await _reply(update, '\n'.join(lines))


# ── 4. /reports [project] ──
async def cmd_reports(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """List daily reports. Show date, author, notes preview."""
    project = _arg(update)
    items = ops_get('dailyreports', project if project else None)
    if not items:
        return await _empty(update, 'daily reports', '/dailyreport')
    lines = ['📊 *Daily Reports*\n']
    for it in items[:MAX_SHOW]:
        date = md_escape(it.get('date', '?'))
        author = md_escape(it.get('author', it.get('user', '?')))
        notes = md_escape(str(it.get('notes', it.get('report', '')))[:80])
        lines.append(f'• {date} by {author}\n  {notes}{"…" if len(str(it.get("notes", it.get("report", "")))) > 80 else ""}')
    _truncate(items, lines)
    await _reply(update, '\n'.join(lines))


# ── 5. /photos [project] ──
async def cmd_photos(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """List photos. Show caption, type, date."""
    project = _arg(update)
    items = ops_get('photos', project if project else None)
    if not items:
        return await _empty(update, 'photos', '/photo')
    lines = ['📷 *Photos*\n']
    for it in items[:MAX_SHOW]:
        cap = md_escape(it.get('caption', it.get('title', '')))
        ptype = md_escape(it.get('type', '?'))
        date = md_escape(it.get('date', '?'))
        lines.append(f'• {cap} ({ptype}) — {date}')
    _truncate(items, lines)
    await _reply(update, '\n'.join(lines))


# ── 6. /inspections [project] ──
async def cmd_inspections(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """List inspections. Show type, date, inspector, result."""
    project = _arg(update)
    items = ops_get('inspections', project if project else None)
    if not items:
        return await _empty(update, 'inspections', '/inspection')
    lines = ['🔍 *Inspections*\n']
    for it in items[:MAX_SHOW]:
        itype = md_escape(it.get('type', '?'))
        date = md_escape(it.get('date', '?'))
        inspector = md_escape(it.get('inspector', '?'))
        result = md_escape(it.get('result', it.get('status', '?')))
        lines.append(f'• {itype} — {date} by {inspector} _{result}_')
    _truncate(items, lines)
    await _reply(update, '\n'.join(lines))


# ── 7. /onsite ──
async def cmd_onsite(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Who's clocked in right now. Filter crew for status:'active'."""
    items = ops_get('crew')
    active = [i for i in items if str(i.get('status', '')).lower() == 'active']
    if not active:
        return await _empty(update, 'crew on site', '/clockin')
    lines = [f'👷 *On Site Now* ({len(active)} active)\n']
    for it in active[:MAX_SHOW]:
        name = md_escape(it.get('name', '?'))
        trade = md_escape(it.get('trade', '?'))
        proj = md_escape(it.get('project', '?'))
        cin = md_escape(it.get('clock_in', it.get('clockin', it.get('time', '?'))))
        lines.append(f'• {name} ({trade}) — {proj} in {cin}')
    _truncate(active, lines)
    await _reply(update, '\n'.join(lines))


# ── 8. /crew [project] ──
async def cmd_crew(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Today's crew report. Show all crew members with clock in/out times."""
    project = _arg(update)
    items = ops_get('crew', project if project else None)
    if not items:
        return await _empty(update, 'crew members', '/clockin')
    today_str = today()
    # Filter to today's entries when a clock_in date is present
    todays = []
    for it in items:
        ci = str(it.get('clock_in', it.get('clockin', it.get('date', ''))))
        if ci.startswith(today_str) or not ci:
            todays.append(it)
    if not todays:
        todays = items
    lines = [f'👷 *Crew Report — {today_str}*\n']
    for it in todays[:MAX_SHOW]:
        name = md_escape(it.get('name', '?'))
        trade = md_escape(it.get('trade', ''))
        ci = md_escape(it.get('clock_in', it.get('clockin', '?')))
        co = md_escape(it.get('clock_out', it.get('clockout', '—')))
        lines.append(f'• {name} ({trade}) in {ci} / out {co}')
    _truncate(todays, lines)
    await _reply(update, '\n'.join(lines))


# ── 9. /incidents [project] ──
async def cmd_incidents(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Safety incident log. Show date, description, severity."""
    project = _arg(update)
    items = ops_get('incidents', project if project else None)
    if not items:
        return await _empty(update, 'incidents', '/incident')
    lines = ['⚠️ *Safety Incidents*\n']
    for it in items[:MAX_SHOW]:
        date = md_escape(it.get('date', '?'))
        desc = md_escape(it.get('description', it.get('desc', '')))
        sev = md_escape(it.get('severity', '?'))
        lines.append(f'• {date} — {desc} _{sev}_')
    _truncate(items, lines)
    await _reply(update, '\n'.join(lines))


# ── 10. /toolboxtalks [project] ──
async def cmd_toolboxtalks(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Toolbox talk history. Show date, topic, project."""
    project = _arg(update)
    items = ops_get('toolbox', project if project else None)
    if not items:
        return await _empty(update, 'toolbox talks', '/toolbox')
    lines = ['🧰 *Toolbox Talks*\n']
    for it in items[:MAX_SHOW]:
        date = md_escape(it.get('date', '?'))
        topic = md_escape(it.get('topic', it.get('title', '')))
        proj = md_escape(it.get('project', '?'))
        lines.append(f'• {date} — {topic} ({proj})')
    _truncate(items, lines)
    await _reply(update, '\n'.join(lines))


# ── 11. /contacts ──
async def cmd_contacts(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Contact directory. Show name, email, role. Read from 'contacts' collection."""
    items = ops_get('contacts')
    if not items:
        return await _empty(update, 'contacts', '/contact')
    lines = ['📇 *Contact Directory*\n']
    for it in items[:MAX_SHOW]:
        name = md_escape(it.get('name', '?'))
        email = md_escape(it.get('email', '?'))
        role = md_escape(it.get('role', '?'))
        lines.append(f'• {name} — {email} ({role})')
    _truncate(items, lines)
    await _reply(update, '\n'.join(lines))


# ── 12. /permits [project] ──
async def cmd_permits(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Permit tracker. Show type, jurisdiction, date, fee, status."""
    project = _arg(update)
    items = ops_get('permits', project if project else None)
    if not items:
        return await _empty(update, 'permits', '/permit')
    lines = ['🏛️ *Permits*\n']
    for it in items[:MAX_SHOW]:
        ptype = md_escape(it.get('type', '?'))
        juris = md_escape(it.get('jurisdiction', it.get('city', '?')))
        date = md_escape(it.get('date', '?'))
        fee = md_escape(it.get('fee', '?'))
        st = md_escape(it.get('status', '?'))
        lines.append(f'• {ptype} ({juris}) — {date} ${fee} _{st}_')
    _truncate(items, lines)
    await _reply(update, '\n'.join(lines))


# ── 13. /submittals [project] ──
async def cmd_submittals(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Submittal log. Show description, date, status."""
    project = _arg(update)
    items = ops_get('submittals', project if project else None)
    if not items:
        return await _empty(update, 'submittals', '/submittal')
    lines = ['📦 *Submittals*\n']
    for it in items[:MAX_SHOW]:
        desc = md_escape(it.get('description', it.get('desc', '')))
        date = md_escape(it.get('date', '?'))
        st = md_escape(it.get('status', '?'))
        lines.append(f'• {desc} — {date} _{st}_')
    _truncate(items, lines)
    await _reply(update, '\n'.join(lines))


# ── 14. /blocks [project] ──
async def cmd_blocks(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Blocker/issue log. Show description, status, project."""
    project = _arg(update)
    items = ops_get('blocks', project if project else None)
    if not items:
        return await _empty(update, 'blockers', '/block')
    lines = ['🚧 *Blockers / Issues*\n']
    for it in items[:MAX_SHOW]:
        desc = md_escape(it.get('description', it.get('desc', '')))
        st = md_escape(it.get('status', '?'))
        proj = md_escape(it.get('project', '?'))
        lines.append(f'• {desc} _{st}_ ({proj})')
    _truncate(items, lines)
    await _reply(update, '\n'.join(lines))


# ── 15. /liens [project] ──
async def cmd_liens(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Lien releases. Show sub, amount, draw, status."""
    project = _arg(update)
    items = ops_get('liens', project if project else None)
    if not items:
        return await _empty(update, 'lien releases', '/lien')
    lines = ['⚖️ *Lien Releases*\n']
    for it in items[:MAX_SHOW]:
        sub = md_escape(it.get('sub', it.get('subcontractor', '?')))
        amt = md_escape(it.get('amount', '?'))
        draw = md_escape(it.get('draw', '?'))
        st = md_escape(it.get('status', '?'))
        lines.append(f'• {sub} — ${amt} draw {draw} _{st}_')
    _truncate(items, lines)
    await _reply(update, '\n'.join(lines))


# ── 16. /planrevs [project] ──
async def cmd_planrevs(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Plan revisions. Show description, rev number, date."""
    project = _arg(update)
    items = ops_get('planrevs', project if project else None)
    if not items:
        return await _empty(update, 'plan revisions', '/planrev')
    lines = ['📐 *Plan Revisions*\n']
    for it in items[:MAX_SHOW]:
        desc = md_escape(it.get('description', it.get('desc', '')))
        rev = md_escape(it.get('rev', it.get('revision', '?')))
        date = md_escape(it.get('date', '?'))
        lines.append(f'• {desc} — rev {rev} ({date})')
    _truncate(items, lines)
    await _reply(update, '\n'.join(lines))


# ── 17. /meetings [project] ──
async def cmd_meetings(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Meeting minutes. Show topic, date, project."""
    project = _arg(update)
    items = ops_get('meetings', project if project else None)
    if not items:
        return await _empty(update, 'meetings', '/meeting')
    lines = ['📅 *Meetings*\n']
    for it in items[:MAX_SHOW]:
        topic = md_escape(it.get('topic', it.get('title', '')))
        date = md_escape(it.get('date', '?'))
        proj = md_escape(it.get('project', '?'))
        lines.append(f'• {topic} — {date} ({proj})')
    _truncate(items, lines)
    await _reply(update, '\n'.join(lines))


# ── 18. /morning ──
async def cmd_morning(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """AM briefing. Show today's tasks, crew on site, open blockers, open incidents."""
    today_str = today()
    tasks = ops_get('tasks')
    todays_tasks = [t for t in tasks if str(t.get('due_date', t.get('date', ''))).startswith(today_str)]
    crew = ops_get('crew')
    active_crew = [c for c in crew if str(c.get('status', '')).lower() == 'active']
    blockers = ops_get('blocks')
    open_blocks = [b for b in blockers if str(b.get('status', '')).lower() in ('open', 'active', 'pending')]
    incidents = ops_get('incidents')
    open_inc = [i for i in incidents if str(i.get('status', '')).lower() in ('open', 'active', 'pending')]

    if not (todays_tasks or active_crew or open_blocks or open_inc):
        return await update.message.reply_text(
            '_No briefings yet — start with /flow for morning checklist._',
            parse_mode='Markdown',
        )

    lines = [f'🌅 *AM Briefing — {today_str}*\n']

    lines.append(f'*Today\'s Tasks* ({len(todays_tasks)})')
    if todays_tasks:
        for t in todays_tasks[:MAX_SHOW]:
            title = md_escape(t.get('title', t.get('task', t.get('description', ''))))
            st = md_escape(t.get('status', '?'))
            lines.append(f'• {title} _{st}_')
        _truncate(todays_tasks, lines)
    else:
        lines.append('_None scheduled._')
    lines.append('')

    lines.append(f'*Crew On Site* ({len(active_crew)})')
    if active_crew:
        for c in active_crew[:MAX_SHOW]:
            name = md_escape(c.get('name', '?'))
            trade = md_escape(c.get('trade', ''))
            lines.append(f'• {name} ({trade})')
        _truncate(active_crew, lines)
    else:
        lines.append('_Nobody clocked in yet._')
    lines.append('')

    lines.append(f'*Open Blockers* ({len(open_blocks)})')
    if open_blocks:
        for b in open_blocks[:MAX_SHOW]:
            desc = md_escape(b.get('description', b.get('desc', '')))
            lines.append(f'• {desc}')
        _truncate(open_blocks, lines)
    else:
        lines.append('_None — all clear._')
    lines.append('')

    lines.append(f'*Open Incidents* ({len(open_inc)})')
    if open_inc:
        for i in open_inc[:MAX_SHOW]:
            desc = md_escape(i.get('description', i.get('desc', '')))
            sev = md_escape(i.get('severity', '?'))
            lines.append(f'• {desc} _{sev}_')
        _truncate(open_inc, lines)
    else:
        lines.append('_None — safe site._')

    await _reply(update, '\n'.join(lines))


# ── 19. /eod [notes] ──
async def cmd_eod(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """End of day summary.

    If notes are provided, auto-save a daily report. Then show:
    crew clocked in (remind to /clockout), open tasks, open blockers.
    """
    notes = _arg_raw(update)
    today_str = today()

    if notes:
        report = {
            'date': today_str,
            'author': update.effective_user.first_name or 'unknown',
            'notes': notes,
            'type': 'eod',
        }
        ops_add('dailyreports', report)
        saved_line = '✅ _Daily report saved._\n\n'
    else:
        saved_line = ''

    crew = ops_get('crew')
    active_crew = [c for c in crew if str(c.get('status', '')).lower() == 'active']
    tasks = ops_get('tasks')
    open_tasks = [t for t in tasks if str(t.get('status', '')).lower() in ('open', 'pending', 'todo', '')]
    blockers = ops_get('blocks')
    open_blocks = [b for b in blockers if str(b.get('status', '')).lower() in ('open', 'active', 'pending')]

    lines = [f'{saved_line}🌇 *End of Day — {today_str}*\n']

    lines.append(f'*Crew Still Clocked In* ({len(active_crew)})')
    if active_crew:
        for c in active_crew[:MAX_SHOW]:
            name = md_escape(c.get('name', '?'))
            trade = md_escape(c.get('trade', ''))
            lines.append(f'• {name} ({trade})')
        lines.append('_Reminder: use /clockout to clock out._')
        _truncate(active_crew, lines)
    else:
        lines.append('_All crew clocked out._')
    lines.append('')

    lines.append(f'*Open Tasks* ({len(open_tasks)})')
    if open_tasks:
        for t in open_tasks[:MAX_SHOW]:
            title = md_escape(t.get('title', t.get('task', t.get('description', ''))))
            lines.append(f'• {title}')
        _truncate(open_tasks, lines)
    else:
        lines.append('_None._')
    lines.append('')

    lines.append(f'*Open Blockers* ({len(open_blocks)})')
    if open_blocks:
        for b in open_blocks[:MAX_SHOW]:
            desc = md_escape(b.get('description', b.get('desc', '')))
            lines.append(f'• {desc}')
        _truncate(open_blocks, lines)
    else:
        lines.append('_None._')

    await _reply(update, '\n'.join(lines))


# ── 20. /flow ──
async def cmd_flow(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """10-step morning checklist routine."""
    steps = [
        ('Clock in', '/clockin'),
        ('Check schedule', '/today'),
        ('Review punch list', '/punchlist'),
        ('Check RFIs', '/rfis'),
        ('Review change orders', '/cos'),
        ('Toolbox talk', '/toolbox'),
        ('Safety check', '/incidents'),
        ('Daily report', '/dailyreport'),
        ('Photos', '/photos'),
        ('Set reminders', '/remind'),
    ]
    lines = ['🏁 *Morning Flow — 10-Step Checklist*\n']
    for i, (label, cmd) in enumerate(steps, 1):
        lines.append(f'{i}. {label} ({cmd})')
    lines.append('\n_Run through these each morning to stay on track._')
    await _reply(update, '\n'.join(lines))


# ── 21. /roles ──
async def cmd_roles(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show all team roles and their permission level."""
    roles = [
        ('Owner', 4, 'Full access. Manage team roles, view everything, generate proposals, create portals, budget, find subs.'),
        ('Exec', 3, 'Executive access. Portals, budgets, sub finder, team management, all project views.'),
        ('Foreman', 2, 'Field access. Sub finder, team, daily ops, crew, reports, all read-only views.'),
        ('Sub', 1, 'Standard access. All read-only views (lists, reports, punch, RFIs, etc.).'),
        ('None', 0, 'No access. Must be assigned a role by an Owner.'),
    ]
    lines = ['👥 *Team Roles & Permissions*\n']
    for name, level, desc in roles:
        lines.append(f'*{md_escape(name)}* (level {level})')
        lines.append(f'  {md_escape(desc)}\n')
    lines.append('Owners can assign roles with `/setrole`.')
    await _reply(update, '\n'.join(lines))


# ── 22. /myitems [name] ──
async def cmd_myitems(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show items assigned to a person across all projects. Accountability engine.
    Usage: /myitems [name] — if no name, uses your Telegram display name."""
    owner = _arg_raw(update)
    if not owner:
        eu = update.effective_user
        owner = eu.full_name if eu else 'unknown'

    all_tasks = ops_get('tasks')
    all_punch = ops_get('punch')
    all_rfis = ops_get('rfis')
    all_reminders = ops_get('reminders')

    def _matches_owner(it):
        ol = owner.lower()
        for field in ('owner', 'who', 'assigned_to', 'assignee', 'assigned'):
            val = str(it.get(field, '')).lower()
            if val and ol in val:
                return True
        return False

    results = []
    for t in all_tasks:
        if _matches_owner(t):
            results.append(('Task', t))
    for p in all_punch:
        if _matches_owner(p):
            results.append(('Punch', p))
    for r in all_rfis:
        if _matches_owner(r):
            results.append(('RFI', r))
    for r in all_reminders:
        if _matches_owner(r):
            results.append(('Reminder', r))

    if not results:
        await update.message.reply_text(
            f'_No items found for {md_escape(owner)}. Assign tasks with /a or /assign._',
            parse_mode='Markdown')
        return

    groups = {}
    for label, it in results:
        proj = it.get('project', 'Unassigned')
        groups.setdefault(proj, []).append((label, it))

    owner_safe = md_escape(owner)
    total = len(results)
    lines = [f'*Items for {owner_safe}* ({total} total)\n']

    shown = 0
    for proj, items in groups.items():
        if shown >= MAX_SHOW:
            break
        lines.append(f'\n*{md_escape(proj)}*')
        for label, it in items:
            if shown >= MAX_SHOW:
                break
            st = md_escape(it.get('status', '?'))
            due = it.get('due_date', it.get('due', ''))
            due_str = f' -- due {md_escape(due)}' if due else ''
            raw = it.get('item') or it.get('title') or it.get('description') or it.get('desc') or ''
            desc_str = md_escape(str(raw)[:50])
            iid = md_escape(it.get('id', '?'))
            lines.append(f'  * {label} `{iid}` {desc_str} _{st}_{due_str}')
            shown += 1
    more = len(results) - shown
    if more > 0:
        lines.append(f'\n_... and {more} more_')

    await _reply(update, '\n'.join(lines))


# ── 23. /risks ──
async def cmd_risks(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Risk dashboard — active blocks, open incidents, overdue items.
    Shows where money and risk are from Telegram."""
    blocks = ops_get('blocks')
    incidents = ops_get('incidents')
    punch = ops_get('punch')
    rfis = ops_get('rfis')
    today_str = today()

    active_blocks = [b for b in blocks
                     if str(b.get('status', '')).lower() in ('open', 'active', 'pending', '')]
    active_incidents = [i for i in incidents
                        if str(i.get('status', '')).lower() in ('open', 'active', 'pending', '')]
    overdue_punch = []
    for p in punch:
        st = str(p.get('status', '')).lower()
        due = str(p.get('due_date', p.get('due', '')))
        if st in ('open', 'active', 'pending', 'todo', 'in_progress', '') and due and due < today_str:
            overdue_punch.append(p)
    overdue_rfis = []
    for r in rfis:
        st = str(r.get('status', '')).lower()
        due = str(r.get('due_date', r.get('due', '')))
        if st in ('open', 'active', 'pending', '') and due and due < today_str:
            overdue_rfis.append(r)

    risks = []
    for b in active_blocks:
        sev = str(b.get('severity', b.get('priority', ''))).lower()
        emoji = '!!' if sev in ('critical', 'high', 'urgent') else '!'
        desc = str(b.get('description', b.get('desc', '')))[:80]
        proj = b.get('project', 'Unassigned')
        st = b.get('status', 'open')
        risks.append((emoji, proj, desc, st))

    for i in active_incidents:
        sev = str(i.get('severity', '')).lower()
        if sev in ('critical', 'high', 'major'):
            emoji = '!!'
        elif sev in ('medium', 'moderate'):
            emoji = '!'
        else:
            emoji = 'o'
        desc = str(i.get('description', i.get('desc', '')))[:80]
        proj = i.get('project', 'Unassigned')
        st = i.get('status', 'open')
        risks.append((emoji, proj, desc, st))

    for p in overdue_punch:
        due = str(p.get('due_date', p.get('due', '')))
        desc = str(p.get('item', p.get('description', '')))[:70]
        proj = p.get('project', 'Unassigned')
        risks.append(('!', proj, f'Overdue {due}: {desc}', p.get('status', 'open')))

    for r in overdue_rfis:
        due = str(r.get('due_date', r.get('due', '')))
        raw = r.get('title') or r.get('subject') or r.get('description') or ''
        desc = str(raw)[:70]
        proj = r.get('project', 'Unassigned')
        risks.append(('!', proj, f'Overdue {due}: {desc}', r.get('status', 'open')))

    risks.sort(key=lambda x: (0 if x[0] == '!!' else 1, x[1]))

    if not risks:
        await update.message.reply_text(
            f'_No active risks found. All projects clear._',
            parse_mode='Markdown')
        return

    groups = {}
    for emoji, proj, desc, st in risks:
        groups.setdefault(proj, []).append((emoji, desc, st))

    high_count = sum(1 for r in risks if r[0] == '!!')
    s1 = '' if high_count == 1 else 's'
    lines = [f'*Risk Dashboard -- {today_str}*\n']
    if high_count:
        lines.append(f'*{high_count} critical risk{s1}*\n')
    else:
        lines.append(f'*{len(risks)} risks identified*\n')

    shown = 0
    for proj, items in groups.items():
        if shown >= MAX_SHOW:
            break
        lines.append(f'\n*{md_escape(proj)}*')
        for emoji, desc, st in items:
            if shown >= MAX_SHOW:
                break
            lines.append(f'  {emoji} {md_escape(desc[:80])} -- _{md_escape(st)}_')
            shown += 1
    more = sum(len(v) for v in groups.values()) - shown
    if more > 0:
        lines.append(f'\n_... and {more} more_')

    await _reply(update, '\n'.join(lines))


# ═══════════════════════════════════════════════════════════════
# Command registry — handy for importing into the main bot
# ═══════════════════════════════════════════════════════════════
READ_ONLY_COMMANDS = {
    'punchlist': cmd_punchlist,
    'rfis': cmd_rfis,
    'cos': cmd_cos,
    'reports': cmd_reports,
    'photos': cmd_photos,
    'inspections': cmd_inspections,
    'onsite': cmd_onsite,
    'crew': cmd_crew,
    'incidents': cmd_incidents,
    'toolboxtalks': cmd_toolboxtalks,
    'contacts': cmd_contacts,
    'permits': cmd_permits,
    'submittals': cmd_submittals,
    'blocks': cmd_blocks,
    'liens': cmd_liens,
    'planrevs': cmd_planrevs,
    'meetings': cmd_meetings,
    'morning': cmd_morning,
    'eod': cmd_eod,
    'flow': cmd_flow,
    'roles': cmd_roles,
    'myitems': cmd_myitems,
    'risks': cmd_risks,
}


if __name__ == '__main__':
    # Smoke test: print the command registry without starting the bot.
    print(f'bot_read_only.py — {len(READ_ONLY_COMMANDS)} read-only commands')
    for name, fn in READ_ONLY_COMMANDS.items():
        print(f'  /{name:<14} -> {fn.__name__}')
