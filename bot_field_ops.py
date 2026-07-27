"""
bot_field_ops.py — Field-ops command module for ConstructionProBot (Green Touch Builders).

17 FOREMAN+ commands that read/write the factory_server /api/ops collections.
Designed to be imported by telegram_bot.py: the parent sets USER_ROLES on this
module (a dict of {telegram_user_id_str: role_level}) before dispatching commands.
"""

from bot_helpers import FACTORY, log, today, now, md_escape, ops_get, ops_add, ops_update, ROLE_FOREMAN, ROLE_NONE, ROLE_NAMES

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

# Populated by parent (telegram_bot.py) before commands run.
# Maps str(telegram_user_id) -> role level int.
USER_ROLES: dict = {}

# ─────────────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────────────

def check_perm(update, min_level=ROLE_FOREMAN):
    """
    Check whether the invoking user meets the minimum role level.
    Reads USER_ROLES (module global, set by parent).

    Returns (allowed: bool, level: int, role_name: str).
    """
    uid = str(update.effective_user.id) if update.effective_user else '0'
    level = USER_ROLES.get(uid, ROLE_NONE)
    return (level >= min_level), level, ROLE_NAMES.get(level, '❌ No Access')


# ─────────────────────────────────────────────────────────────────
# COMMANDS
# ─────────────────────────────────────────────────────────────────

# 1. /a [person] [task] by [date] — Assign a task
async def cmd_a(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Assign a task to a person, due by a date."""
    allowed, level, role = check_perm(update, ROLE_FOREMAN)
    if not allowed:
        await update.message.reply_text(
            f"🔒 Access denied. Requires: 🔧 Foreman\nYour role: {role}",
            parse_mode='Markdown')
        return

    args = context.args or []
    if len(args) < 4 or 'by' not in args:
        await update.message.reply_text(
            "📝 Usage: `/a [person] [task] by [date]`\n"
            "Example: `/a John Pour slab by 2025-08-15`",
            parse_mode='Markdown')
        return

    try:
        by_idx = args.index('by')
    except ValueError:
        await update.message.reply_text(
            "❌ Missing `by` keyword.\nFormat: `/a [person] [task] by [date]`",
            parse_mode='Markdown')
        return

    person = args[0]
    task = ' '.join(args[1:by_idx])
    due_date = ' '.join(args[by_idx + 1:])

    if not task or not due_date:
        await update.message.reply_text(
            "❌ Task and due date are required.\nFormat: `/a [person] [task] by [date]`",
            parse_mode='Markdown')
        return

    # Project context: try to read from user_data, else 'General'
    project = context.user_data.get('project', 'General') if context.user_data else 'General'

    item = {
        'assignee': person,
        'task': task,
        'due_date': due_date,
        'status': 'open',
        'project': project,
        'created_by': update.effective_user.first_name or '',
        'created_at': now(),
    }
    result = ops_add('tasks', item)
    if result.get('ok'):
        tid = result.get('id', '?')
        await update.message.reply_text(
            f"✅ *Task assigned*\n"
            f"👤 {md_escape(person)}\n"
            f"📋 {md_escape(task)}\n"
            f"📅 Due: {md_escape(due_date)}\n"
            f"🆔 `{md_escape(tid)}`",
            parse_mode='Markdown')
    else:
        await update.message.reply_text(
            f"❌ Failed to assign task: {md_escape(result.get('error', 'unknown'))}",
            parse_mode='Markdown')


# 2. /done [task-id] — Mark task complete
async def cmd_done(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Mark a task as done."""
    allowed, level, role = check_perm(update, ROLE_FOREMAN)
    if not allowed:
        await update.message.reply_text(
            f"🔒 Access denied. Requires: 🔧 Foreman\nYour role: {role}",
            parse_mode='Markdown')
        return

    args = context.args or []
    if len(args) < 1:
        await update.message.reply_text(
            "📝 Usage: `/done [task-id]`\nExample: `/done task-abc123`",
            parse_mode='Markdown')
        return

    task_id = args[0]
    result = ops_update('tasks', task_id, {
        'status': 'done',
        'completed_at': now(),
        'completed_by': update.effective_user.first_name or '',
    })
    if result.get('ok'):
        await update.message.reply_text(
            f"✅ *Task complete*\n🆔 `{md_escape(task_id)}` marked done at {md_escape(now())}",
            parse_mode='Markdown')
    else:
        await update.message.reply_text(
            f"❌ Could not mark `{md_escape(task_id)}` done: "
            f"{md_escape(result.get('error', 'not found'))}",
            parse_mode='Markdown')


# 3. /punch [project] [item] — Log punch item
async def cmd_punch(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Log a punch list item."""
    allowed, level, role = check_perm(update, ROLE_FOREMAN)
    if not allowed:
        await update.message.reply_text(
            f"🔒 Access denied. Requires: 🔧 Foreman\nYour role: {role}",
            parse_mode='Markdown')
        return

    args = context.args or []
    if len(args) < 2:
        await update.message.reply_text(
            "📝 Usage: `/punch [project] [item]`\n"
            "Example: `/punch Peterson Fix cracked drywall in unit 3`",
            parse_mode='Markdown')
        return

    project = args[0]
    item_desc = ' '.join(args[1:])

    item = {
        'project': project,
        'item': item_desc,
        'status': 'open',
        'reported_by': update.effective_user.first_name or '',
        'created_at': now(),
    }
    result = ops_add('punch', item)
    if result.get('ok'):
        pid = result.get('id', '?')
        await update.message.reply_text(
            f"✅ *Punch item logged*\n"
            f"🏗 {md_escape(project)}\n"
            f"📋 {md_escape(item_desc)}\n"
            f"🆔 `{md_escape(pid)}`",
            parse_mode='Markdown')
    else:
        await update.message.reply_text(
            f"❌ Failed to log punch item: {md_escape(result.get('error', 'unknown'))}",
            parse_mode='Markdown')


# 4. /punchdone [id] — Close punch item
async def cmd_punchdone(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Close a punch list item."""
    allowed, level, role = check_perm(update, ROLE_FOREMAN)
    if not allowed:
        await update.message.reply_text(
            f"🔒 Access denied. Requires: 🔧 Foreman\nYour role: {role}",
            parse_mode='Markdown')
        return

    args = context.args or []
    if len(args) < 1:
        await update.message.reply_text(
            "📝 Usage: `/punchdone [id]`\nExample: `/punchdone punc-abc123`",
            parse_mode='Markdown')
        return

    pid = args[0]
    result = ops_update('punch', pid, {
        'status': 'closed',
        'closed_at': now(),
        'closed_by': update.effective_user.first_name or '',
    })
    if result.get('ok'):
        await update.message.reply_text(
            f"✅ *Punch item closed*\n🆔 `{md_escape(pid)}`",
            parse_mode='Markdown')
    else:
        await update.message.reply_text(
            f"❌ Could not close `{md_escape(pid)}`: "
            f"{md_escape(result.get('error', 'not found'))}",
            parse_mode='Markdown')


# 5. /rfi [project] [title] — Create RFI
async def cmd_rfi(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Create a Request For Information."""
    allowed, level, role = check_perm(update, ROLE_FOREMAN)
    if not allowed:
        await update.message.reply_text(
            f"🔒 Access denied. Requires: 🔧 Foreman\nYour role: {role}",
            parse_mode='Markdown')
        return

    args = context.args or []
    if len(args) < 2:
        await update.message.reply_text(
            "📝 Usage: `/rfi [project] [title]`\n"
            "Example: `/rfi Peterson Clarify HVAC rough-in elevation`",
            parse_mode='Markdown')
        return

    project = args[0]
    title = ' '.join(args[1:])

    item = {
        'project': project,
        'title': title,
        'status': 'open',
        'submitted_by': update.effective_user.first_name or '',
        'created_at': now(),
    }
    result = ops_add('rfis', item)
    if result.get('ok'):
        rid = result.get('id', '?')
        await update.message.reply_text(
            f"✅ *RFI created*\n"
            f"🏗 {md_escape(project)}\n"
            f"📋 {md_escape(title)}\n"
            f"🆔 `{md_escape(rid)}`",
            parse_mode='Markdown')
    else:
        await update.message.reply_text(
            f"❌ Failed to create RFI: {md_escape(result.get('error', 'unknown'))}",
            parse_mode='Markdown')


# 6. /rfi_done [id] — Close RFI
async def cmd_rfi_done(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Mark an RFI as answered."""
    allowed, level, role = check_perm(update, ROLE_FOREMAN)
    if not allowed:
        await update.message.reply_text(
            f"🔒 Access denied. Requires: 🔧 Foreman\nYour role: {role}",
            parse_mode='Markdown')
        return

    args = context.args or []
    if len(args) < 1:
        await update.message.reply_text(
            "📝 Usage: `/rfi_done [id]`\nExample: `/rfi_done rfis-abc123`",
            parse_mode='Markdown')
        return

    rid = args[0]
    result = ops_update('rfis', rid, {
        'status': 'answered',
        'answered_at': now(),
        'answered_by': update.effective_user.first_name or '',
    })
    if result.get('ok'):
        await update.message.reply_text(
            f"✅ *RFI answered*\n🆔 `{md_escape(rid)}`",
            parse_mode='Markdown')
    else:
        await update.message.reply_text(
            f"❌ Could not close `{md_escape(rid)}`: "
            f"{md_escape(result.get('error', 'not found'))}",
            parse_mode='Markdown')


# 7. /delivery [project] [mat] from [supplier] — Log material delivery
async def cmd_delivery(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Log a material delivery."""
    allowed, level, role = check_perm(update, ROLE_FOREMAN)
    if not allowed:
        await update.message.reply_text(
            f"🔒 Access denied. Requires: 🔧 Foreman\nYour role: {role}",
            parse_mode='Markdown')
        return

    args = context.args or []
    if len(args) < 3 or 'from' not in args:
        await update.message.reply_text(
            "📝 Usage: `/delivery [project] [material] from [supplier]`\n"
            "Example: `/delivery Peterson 40 sheets 5/8 drywall from ABC Supply`",
            parse_mode='Markdown')
        return

    try:
        from_idx = args.index('from')
    except ValueError:
        await update.message.reply_text(
            "❌ Missing `from` keyword.\nFormat: `/delivery [project] [material] from [supplier]`",
            parse_mode='Markdown')
        return

    project = args[0]
    material = ' '.join(args[1:from_idx])
    supplier = ' '.join(args[from_idx + 1:])

    if not material or not supplier:
        await update.message.reply_text(
            "❌ Material and supplier are required.\n"
            "Format: `/delivery [project] [material] from [supplier]`",
            parse_mode='Markdown')
        return

    item = {
        'project': project,
        'material': material,
        'supplier': supplier,
        'received_by': update.effective_user.first_name or '',
        'created_at': now(),
    }
    result = ops_add('deliveries', item)
    if result.get('ok'):
        did = result.get('id', '?')
        await update.message.reply_text(
            f"✅ *Delivery logged*\n"
            f"🏗 {md_escape(project)}\n"
            f"📦 {md_escape(material)}\n"
            f"🚚 {md_escape(supplier)}\n"
            f"🆔 `{md_escape(did)}`",
            parse_mode='Markdown')
    else:
        await update.message.reply_text(
            f"❌ Failed to log delivery: {md_escape(result.get('error', 'unknown'))}",
            parse_mode='Markdown')


# 8. /deliveries — List all deliveries (read-only)
async def cmd_deliveries(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """List all deliveries."""
    allowed, level, role = check_perm(update, ROLE_FOREMAN)
    if not allowed:
        await update.message.reply_text(
            f"🔒 Access denied. Requires: 🔧 Foreman\nYour role: {role}",
            parse_mode='Markdown')
        return

    items = ops_get('deliveries')
    if not items:
        await update.message.reply_text(
            "📭 No deliveries logged yet.",
            parse_mode='Markdown')
        return

    lines = [f"📦 *Deliveries ({len(items)})*\n"]
    for it in items[:40]:
        proj = md_escape(it.get('project', '?'))
        mat = md_escape(it.get('material', '?'))
        sup = md_escape(it.get('supplier', '?'))
        did = md_escape(it.get('id', '?'))
        when = md_escape(it.get('created_at', ''))
        lines.append(f"• [{proj}] {mat} — {sup} `{did}` ({when})")

    msg = '\n'.join(lines)
    if len(msg) > 4000:
        msg = msg[:3990] + '\n...'
    await update.message.reply_text(msg, parse_mode='Markdown')


# 9. /clockin [name] [trade] [project] — Clock in crew member
async def cmd_clockin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Clock in a crew member."""
    allowed, level, role = check_perm(update, ROLE_FOREMAN)
    if not allowed:
        await update.message.reply_text(
            f"🔒 Access denied. Requires: 🔧 Foreman\nYour role: {role}",
            parse_mode='Markdown')
        return

    args = context.args or []
    if len(args) < 3:
        await update.message.reply_text(
            "📝 Usage: `/clockin [name] [trade] [project]`\n"
            "Example: `/clockin Mike Electrician Peterson`",
            parse_mode='Markdown')
        return

    name = args[0]
    trade = args[1]
    project = ' '.join(args[2:])

    item = {
        'name': name,
        'trade': trade,
        'project': project,
        'clock_in': now(),
        'date': today(),
        'status': 'active',
        'clocked_in_by': update.effective_user.first_name or '',
    }
    result = ops_add('crew', item)
    if result.get('ok'):
        cid = result.get('id', '?')
        await update.message.reply_text(
            f"✅ *Clocked in*\n"
            f"👷 {md_escape(name)} ({md_escape(trade)})\n"
            f"🏗 {md_escape(project)}\n"
            f"🕐 {md_escape(now())}\n"
            f"🆔 `{md_escape(cid)}`",
            parse_mode='Markdown')
    else:
        await update.message.reply_text(
            f"❌ Failed to clock in: {md_escape(result.get('error', 'unknown'))}",
            parse_mode='Markdown')


# 10. /clockout [name] — Clock out crew member
async def cmd_clockout(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Clock out an active crew member by name."""
    allowed, level, role = check_perm(update, ROLE_FOREMAN)
    if not allowed:
        await update.message.reply_text(
            f"🔒 Access denied. Requires: 🔧 Foreman\nYour role: {role}",
            parse_mode='Markdown')
        return

    args = context.args or []
    if len(args) < 1:
        await update.message.reply_text(
            "📝 Usage: `/clockout [name]`\nExample: `/clockout Mike`",
            parse_mode='Markdown')
        return

    name = ' '.join(args)
    # Find active crew member by name (case-insensitive)
    crew = ops_get('crew')
    match = None
    for c in crew:
        if c.get('status') == 'active' and c.get('name', '').lower() == name.lower():
            match = c
            break

    if not match:
        await update.message.reply_text(
            f"❌ No active crew member named *{md_escape(name)}* found.",
            parse_mode='Markdown')
        return

    cid = match.get('id', '')
    result = ops_update('crew', cid, {
        'status': 'clocked_out',
        'clock_out': now(),
        'clocked_out_by': update.effective_user.first_name or '',
    })
    if result.get('ok'):
        clock_in = match.get('clock_in', '?')
        await update.message.reply_text(
            f"✅ *Clocked out*\n"
            f"👷 {md_escape(name)}\n"
            f"🕐 In: {md_escape(clock_in)} → Out: {md_escape(now())}\n"
            f"🆔 `{md_escape(cid)}`",
            parse_mode='Markdown')
    else:
        await update.message.reply_text(
            f"❌ Failed to clock out {md_escape(name)}: "
            f"{md_escape(result.get('error', 'unknown'))}",
            parse_mode='Markdown')


# 11. /incident [project] [desc] [severity] — Report safety incident
async def cmd_incident(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Report a safety incident. Severity defaults to 'medium'."""
    allowed, level, role = check_perm(update, ROLE_FOREMAN)
    if not allowed:
        await update.message.reply_text(
            f"🔒 Access denied. Requires: 🔧 Foreman\nYour role: {role}",
            parse_mode='Markdown')
        return

    args = context.args or []
    if len(args) < 2:
        await update.message.reply_text(
            "📝 Usage: `/incident [project] [description] [severity]`\n"
            "Severity: low/medium/high (default: medium)\n"
            "Example: `/incident Peterson Worker tripped on rebar high`",
            parse_mode='Markdown')
        return

    project = args[0]
    # Last arg is severity only if it matches a known level
    valid_sev = {'low', 'medium', 'high', 'critical'}
    if len(args) >= 3 and args[-1].lower() in valid_sev:
        severity = args[-1].lower()
        desc = ' '.join(args[1:-1])
    else:
        severity = 'medium'
        desc = ' '.join(args[1:])

    if not desc:
        await update.message.reply_text(
            "❌ Description is required.",
            parse_mode='Markdown')
        return

    item = {
        'project': project,
        'description': desc,
        'severity': severity,
        'status': 'open',
        'reported_by': update.effective_user.first_name or '',
        'date': today(),
        'created_at': now(),
    }
    result = ops_add('incidents', item)
    if result.get('ok'):
        iid = result.get('id', '?')
        sev_emoji = {'low': '🟢', 'medium': '🟡', 'high': '🟠', 'critical': '🔴'}.get(severity, '🟡')
        await update.message.reply_text(
            f"⚠️ *Safety incident reported*\n"
            f"{sev_emoji} Severity: {md_escape(severity)}\n"
            f"🏗 {md_escape(project)}\n"
            f"📋 {md_escape(desc)}\n"
            f"🆔 `{md_escape(iid)}`",
            parse_mode='Markdown')
    else:
        await update.message.reply_text(
            f"❌ Failed to log incident: {md_escape(result.get('error', 'unknown'))}",
            parse_mode='Markdown')


# 12. /toolbox [project] [topic] — Log toolbox talk
async def cmd_toolbox(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Log a toolbox talk."""
    allowed, level, role = check_perm(update, ROLE_FOREMAN)
    if not allowed:
        await update.message.reply_text(
            f"🔒 Access denied. Requires: 🔧 Foreman\nYour role: {role}",
            parse_mode='Markdown')
        return

    args = context.args or []
    if len(args) < 2:
        await update.message.reply_text(
            "📝 Usage: `/toolbox [project] [topic]`\n"
            "Example: `/toolbox Peterson Fall protection refresher`",
            parse_mode='Markdown')
        return

    project = args[0]
    topic = ' '.join(args[1:])

    item = {
        'project': project,
        'topic': topic,
        'led_by': update.effective_user.first_name or '',
        'date': today(),
        'created_at': now(),
    }
    result = ops_add('toolbox', item)
    if result.get('ok'):
        tid = result.get('id', '?')
        await update.message.reply_text(
            f"✅ *Toolbox talk logged*\n"
            f"🏗 {md_escape(project)}\n"
            f"📋 {md_escape(topic)}\n"
            f"📅 {md_escape(today())}\n"
            f"🆔 `{md_escape(tid)}`",
            parse_mode='Markdown')
    else:
        await update.message.reply_text(
            f"❌ Failed to log toolbox talk: {md_escape(result.get('error', 'unknown'))}",
            parse_mode='Markdown')


# 13. /dailyreport [project] [notes] — Create daily report
async def cmd_dailyreport(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Create a daily report."""
    allowed, level, role = check_perm(update, ROLE_FOREMAN)
    if not allowed:
        await update.message.reply_text(
            f"🔒 Access denied. Requires: 🔧 Foreman\nYour role: {role}",
            parse_mode='Markdown')
        return

    args = context.args or []
    if len(args) < 2:
        await update.message.reply_text(
            "📝 Usage: `/dailyreport [project] [notes]`\n"
            "Example: `/dailyreport Peterson Poured slab, framed east wall, 12 crew on site`",
            parse_mode='Markdown')
        return

    project = args[0]
    notes = ' '.join(args[1:])

    item = {
        'project': project,
        'date': today(),
        'author': update.effective_user.first_name or '',
        'notes': notes,
        'created_at': now(),
    }
    result = ops_add('dailyreports', item)
    if result.get('ok'):
        rid = result.get('id', '?')
        await update.message.reply_text(
            f"✅ *Daily report created*\n"
            f"🏗 {md_escape(project)}\n"
            f"📅 {md_escape(today())}\n"
            f"✍️ {md_escape(update.effective_user.first_name or '')}\n"
            f"🆔 `{md_escape(rid)}`",
            parse_mode='Markdown')
    else:
        await update.message.reply_text(
            f"❌ Failed to create daily report: {md_escape(result.get('error', 'unknown'))}",
            parse_mode='Markdown')


# 14. /block [project] [desc] — Flag a blocker
async def cmd_block(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Flag a blocker."""
    allowed, level, role = check_perm(update, ROLE_FOREMAN)
    if not allowed:
        await update.message.reply_text(
            f"🔒 Access denied. Requires: 🔧 Foreman\nYour role: {role}",
            parse_mode='Markdown')
        return

    args = context.args or []
    if len(args) < 2:
        await update.message.reply_text(
            "📝 Usage: `/block [project] [description]`\n"
            "Example: `/block Peterson Inspector hasn't signed off on footing`",
            parse_mode='Markdown')
        return

    project = args[0]
    desc = ' '.join(args[1:])

    item = {
        'project': project,
        'description': desc,
        'status': 'open',
        'type': 'blocker',
        'reported_by': update.effective_user.first_name or '',
        'created_at': now(),
    }
    result = ops_add('blocks', item)
    if result.get('ok'):
        bid = result.get('id', '?')
        await update.message.reply_text(
            f"🚧 *Blocker flagged*\n"
            f"🏗 {md_escape(project)}\n"
            f"📋 {md_escape(desc)}\n"
            f"🆔 `{md_escape(bid)}`",
            parse_mode='Markdown')
    else:
        await update.message.reply_text(
            f"❌ Failed to log blocker: {md_escape(result.get('error', 'unknown'))}",
            parse_mode='Markdown')


# 15. /escalate [msg] — Escalate to leadership
async def cmd_escalate(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Escalate a message to leadership."""
    allowed, level, role = check_perm(update, ROLE_FOREMAN)
    if not allowed:
        await update.message.reply_text(
            f"🔒 Access denied. Requires: 🔧 Foreman\nYour role: {role}",
            parse_mode='Markdown')
        return

    args = context.args or []
    if len(args) < 1:
        await update.message.reply_text(
            "📝 Usage: `/escalate [message]`\n"
            "Example: `/escalate Need exec decision on Peterson change order by Friday`",
            parse_mode='Markdown')
        return

    msg_text = ' '.join(args)
    item = {
        'description': msg_text,
        'type': 'escalation',
        'severity': 'high',
        'status': 'open',
        'escalated_by': update.effective_user.first_name or '',
        'created_at': now(),
    }
    result = ops_add('blocks', item)
    if result.get('ok'):
        eid = result.get('id', '?')
        await update.message.reply_text(
            f"🚨 *Escalated to leadership*\n"
            f"📋 {md_escape(msg_text)}\n"
            f"🆔 `{md_escape(eid)}`\n"
            f"_Leadership has been notified._",
            parse_mode='Markdown')
    else:
        await update.message.reply_text(
            f"❌ Failed to escalate: {md_escape(result.get('error', 'unknown'))}",
            parse_mode='Markdown')


# 16. /clear — Reset conversation
async def cmd_clear(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Reset conversation context for the user."""
    allowed, level, role = check_perm(update, ROLE_FOREMAN)
    if not allowed:
        await update.message.reply_text(
            f"🔒 Access denied. Requires: 🔧 Foreman\nYour role: {role}",
            parse_mode='Markdown')
        return

    if context.user_data:
        context.user_data.clear()
    await update.message.reply_text('Conversation cleared.', parse_mode='Markdown')


# 17. /remind [project] [msg] at [time] — Set reminder
async def cmd_remind(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Set a reminder. Parse msg and time by splitting on ' at '."""
    allowed, level, role = check_perm(update, ROLE_FOREMAN)
    if not allowed:
        await update.message.reply_text(
            f"🔒 Access denied. Requires: 🔧 Foreman\nYour role: {role}",
            parse_mode='Markdown')
        return

    args = context.args or []
    if len(args) < 4 or 'at' not in args:
        await update.message.reply_text(
            "📝 Usage: `/remind [project] [message] at [time]`\n"
            "Example: `/remind Peterson Call glazier tomorrow at 2025-08-15 09:00`",
            parse_mode='Markdown')
        return

    # Split on 'at' (first occurrence after project)
    try:
        at_idx = args.index('at')
    except ValueError:
        await update.message.reply_text(
            "❌ Missing `at` keyword.\nFormat: `/remind [project] [message] at [time]`",
            parse_mode='Markdown')
        return

    project = args[0]
    msg_text = ' '.join(args[1:at_idx])
    when = ' '.join(args[at_idx + 1:])

    if not msg_text or not when:
        await update.message.reply_text(
            "❌ Message and time are required.\n"
            "Format: `/remind [project] [message] at [time]`",
            parse_mode='Markdown')
        return

    item = {
        'project': project,
        'message': msg_text,
        'remind_at': when,
        'status': 'pending',
        'set_by': update.effective_user.first_name or '',
        'created_at': now(),
    }
    result = ops_add('reminders', item)
    if result.get('ok'):
        rid = result.get('id', '?')
        await update.message.reply_text(
            f"⏰ *Reminder set*\n"
            f"🏗 {md_escape(project)}\n"
            f"📋 {md_escape(msg_text)}\n"
            f"🕐 {md_escape(when)}\n"
            f"🆔 `{md_escape(rid)}`",
            parse_mode='Markdown')
    else:
        await update.message.reply_text(
            f"❌ Failed to set reminder: {md_escape(result.get('error', 'unknown'))}",
            parse_mode='Markdown')


# ─────────────────────────────────────────────────────────────────
# REGISTRATION HELPER (optional convenience for parent)
# ─────────────────────────────────────────────────────────────────
# Map command name -> (handler_function, min_role_level)
COMMANDS = {
    'a':            (cmd_a,           ROLE_FOREMAN),
    'done':         (cmd_done,        ROLE_FOREMAN),
    'punch':        (cmd_punch,       ROLE_FOREMAN),
    'punchdone':    (cmd_punchdone,   ROLE_FOREMAN),
    'rfi':          (cmd_rfi,         ROLE_FOREMAN),
    'rfi_done':     (cmd_rfi_done,    ROLE_FOREMAN),
    'delivery':     (cmd_delivery,    ROLE_FOREMAN),
    'deliveries':   (cmd_deliveries,  ROLE_FOREMAN),
    'clockin':      (cmd_clockin,     ROLE_FOREMAN),
    'clockout':     (cmd_clockout,    ROLE_FOREMAN),
    'incident':     (cmd_incident,    ROLE_FOREMAN),
    'toolbox':      (cmd_toolbox,     ROLE_FOREMAN),
    'dailyreport':  (cmd_dailyreport, ROLE_FOREMAN),
    'block':        (cmd_block,       ROLE_FOREMAN),
    'escalate':     (cmd_escalate,    ROLE_FOREMAN),
    'clear':        (cmd_clear,       ROLE_FOREMAN),
    'remind':       (cmd_remind,      ROLE_FOREMAN),
}
