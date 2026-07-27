#!/usr/bin/env python3
"""
bot_exec_owner.py — EXEC / OWNER / Info-Help command modules for
Green Touch Builders ConstructionProBot.

Provides:
  - EXEC commands (Level 3+):  change orders, meetings/huddles, contacts,
    email stub, permits, inspections, submittals, leads, liens, plan revisions.
  - OWNER commands (Level 4):  removesub.
  - Info/Help commands (Level 1+): guide, tutorial, cheatsheet, workflow,
    dash, relationships, os menu, sub search.

Designed to be imported by telegram_bot.py.  All command handlers are
module-level async def cmd_xxx(update, context) functions.
"""

import os, re, json

from bot_helpers import FACTORY, log, today, now, md_escape, api_get, api_post, ops_get, ops_add, ops_update, ops_delete, ai_chat, ROLE_OWNER, ROLE_EXEC, ROLE_FOREMAN, ROLE_SUB, ROLE_NONE, ROLE_NAMES

# Telegram imports
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

# ════════════════════════════════════════════════════════════════
# EXEC COMMANDS  (Level 3+)
# ════════════════════════════════════════════════════════════════

async def cmd_addco(update, context):
    """/addco [project] [desc] [$amount] [who] — Create change order."""
    args = context.args
    if len(args) < 4:
        await update.message.reply_text(
            "Usage: `/addco \\[project\\] \\[description\\] \\[$amount\\] \\[who\\]`",
            parse_mode='Markdown'
        )
        return

    project = args[0]
    who = args[-1]
    amount = next((a for a in args if a.startswith('$')), '')
    # description = everything between project and the $amount / who
    desc_tokens = []
    for a in args[1:-1]:
        if a == amount:
            continue
        desc_tokens.append(a)
    desc = ' '.join(desc_tokens) or '—'

    item = {
        'project': project,
        'description': desc,
        'amount': amount,
        'who': who,
        'status': 'pending',
        'date': today()
    }
    res = ops_add('cos', item)
    if res.get('ok'):
        co_id = res.get('id', '?')
        await update.message.reply_text(
            f"📋 Change Order created\n"
            f"ID: `{co_id}`\n"
            f"Project: {md_escape(project)}\n"
            f"Desc: {md_escape(desc)}\n"
            f"Amount: {md_escape(amount)}\n"
            f"Who: {md_escape(who)}\n"
            f"Status: `pending`",
            parse_mode='Markdown'
        )
    else:
        await update.message.reply_text("❌ Failed to create change order.", parse_mode='Markdown')


async def cmd_co(update, context):
    """/co [id] approve|reject — Approve or reject a change order."""
    args = context.args
    if len(args) < 2:
        await update.message.reply_text(
            "Usage: `/co \\[id\\] approve|reject`", parse_mode='Markdown'
        )
        return
    co_id, action = args[0], args[1].lower()
    if action not in ('approve', 'reject'):
        await update.message.reply_text("Action must be `approve` or `reject`.", parse_mode='Markdown')
        return
    new_status = 'approved' if action == 'approve' else 'rejected'
    res = ops_update('cos', co_id, {'status': new_status, 'decided_at': now()})
    if res.get('ok'):
        await update.message.reply_text(
            f"✅ Change order `{co_id}` marked **{new_status}**.",
            parse_mode='Markdown'
        )
    else:
        await update.message.reply_text(f"❌ Change order `{co_id}` not found.", parse_mode='Markdown')


async def cmd_huddle(update, context):
    """/huddle [topic] [minutes] — Start a huddle."""
    args = context.args
    if not args:
        await update.message.reply_text("Usage: `/huddle \\[topic\\] \\[minutes\\]`", parse_mode='Markdown')
        return
    minutes = ''
    topic_tokens = []
    for a in args:
        if a.isdigit():
            minutes = a
        else:
            topic_tokens.append(a)
    topic = ' '.join(topic_tokens) or 'Quick sync'
    item = {
        'type': 'huddle',
        'topic': topic,
        'minutes': minutes,
        'start_time': now(),
        'status': 'active',
        'date': today()
    }
    res = ops_add('meetings', item)
    h_id = res.get('id', '?') if res.get('ok') else '?'
    await update.message.reply_text(
        f"🤝 Huddle started\n"
        f"Topic: {md_escape(topic)}\n"
        f"Duration: {md_escape(minutes or 'open')} min\n"
        f"ID: `{h_id}`\n"
        f"Use /endhuddle when done.",
        parse_mode='Markdown'
    )


async def cmd_endhuddle(update, context):
    """/endhuddle — End active huddle with AI capture."""
    meetings = ops_get('meetings')
    active = [m for m in meetings if m.get('type') == 'huddle' and m.get('status') == 'active']
    if not active:
        await update.message.reply_text("No active huddle found.", parse_mode='Markdown')
        return
    m = active[-1]
    meeting_id = m.get('id', '')
    topic = m.get('topic', '')

    # Mark meeting as ended
    ops_update('meetings', meeting_id, {'end_time': now(), 'status': 'ended'})

    # ── AI Meeting Capture ──
    await update.message.reply_text("🧠 Analyzing huddle...", parse_mode='Markdown')

    system_prompt = (
        "You are a construction meeting analyst. Extract from the huddle notes:\n"
        "DECISIONS: list each decision made\n"
        "TASKS: for each task include who is responsible, what they need to do, and when\n"
        "RISKS: any risks or blockers mentioned\n"
        "DEADLINES: any dates or deadlines mentioned\n"
        "Format as JSON with keys: decisions (list), tasks (list of {owner, task, due}), "
        "risks (list), deadlines (list of {what, when})"
    )

    ai_response = ai_chat(f"Huddle topic: {topic}", system_prompt)

    # Parse AI response — extract JSON safely
    decisions, tasks, risks, deadlines = [], [], [], []
    if ai_response:
        try:
            json_match = re.search(r'\{[\s\S]*\}', ai_response)
            if json_match:
                data = json.loads(json_match.group(0))
                decisions = data.get('decisions', [])
                tasks = data.get('tasks', [])
                risks = data.get('risks', [])
                deadlines = data.get('deadlines', [])
        except (json.JSONDecodeError, Exception) as e:
            log.error(f"Failed to parse AI huddle response: {e}")

    # Save extracted tasks
    for task in tasks:
        if isinstance(task, dict):
            ops_add('tasks', {
                'project': topic,
                'description': task.get('task', task.get('description', str(task))),
                'owner': task.get('owner', 'unassigned'),
                'status': 'todo',
                'due': task.get('due', ''),
                'source': f'huddle:{meeting_id}',
                'date': today()
            })

    # Save extracted risks
    for risk in risks:
        risk_desc = risk if isinstance(risk, str) else str(risk)
        ops_add('risks', {
            'project': topic,
            'description': risk_desc,
            'severity': 'medium',
            'source': f'huddle:{meeting_id}',
            'date': today()
        })

    # Save raw AI analysis as note on the meeting
    if ai_response:
        ops_update('meetings', meeting_id, {'note': ai_response})

    # Build formatted summary
    summary_parts = ["✅ Huddle captured:"]
    if decisions:
        summary_parts.append(f"📋 {len(decisions)} decision{'s' if len(decisions) != 1 else ''}")
    if tasks:
        summary_parts.append(f"✅ {len(tasks)} task{'s' if len(tasks) != 1 else ''} assigned")
    if risks:
        summary_parts.append(f"⚠️ {len(risks)} risk{'s' if len(risks) != 1 else ''}")
    if deadlines:
        summary_parts.append(f"📅 {len(deadlines)} deadline{'s' if len(deadlines) != 1 else ''}")
    if not any([decisions, tasks, risks, deadlines]):
        summary_parts.append("\n_(No structured items extracted — raw analysis saved as note)_")

    await update.message.reply_text('\n'.join(summary_parts), parse_mode='Markdown')


async def cmd_addcontact(update, context):
    """/addcontact [name] [email] [role] — Add to contact directory."""
    args = context.args
    if len(args) < 3:
        await update.message.reply_text(
            "Usage: `/addcontact \\[name\\] \\[email\\] \\[role\\]`", parse_mode='Markdown'
        )
        return
    name, email = args[0], args[1]
    role = ' '.join(args[2:])
    item = {'name': name, 'email': email, 'role': role, 'date': today()}
    res = ops_add('contacts', item)
    if res.get('ok'):
        await update.message.reply_text(
            f"📇 Contact added: {md_escape(name)} ({md_escape(email)}) — {md_escape(role)}",
            parse_mode='Markdown'
        )
    else:
        await update.message.reply_text("❌ Failed to add contact.", parse_mode='Markdown')


async def cmd_removecontact(update, context):
    """/removecontact [name] — Remove from contacts."""
    args = context.args
    if not args:
        await update.message.reply_text("Usage: `/removecontact \\[name\\]`", parse_mode='Markdown')
        return
    name = ' '.join(args)
    contacts = ops_get('contacts')
    match = next((c for c in contacts if c.get('name', '').lower() == name.lower()), None)
    if not match:
        await update.message.reply_text(f"Contact `{name}` not found.", parse_mode='Markdown')
        return
    ops_delete('contacts', match.get('id', ''))
    await update.message.reply_text(f"🗑 Contact removed: {md_escape(name)}", parse_mode='Markdown')


async def cmd_email(update, context):
    """/email [name] [subject] -- [body] — Log email request (stub)."""
    raw = ' '.join(context.args)
    if '--' not in raw:
        await update.message.reply_text(
            "Usage: `/email \\[name\\] \\[subject\\] \\-\\- \\[body\\]`", parse_mode='Markdown'
        )
        return
    left, body = raw.split('--', 1)
    left_tokens = left.strip().split()
    if len(left_tokens) < 2:
        await update.message.reply_text("Need name and subject before `--`.", parse_mode='Markdown')
        return
    name = left_tokens[0]
    subject = ' '.join(left_tokens[1:])
    body = body.strip()
    # Log it
    ops_add('reminders', {
        'type': 'email',
        'name': name,
        'subject': subject,
        'body': body,
        'date': today(),
        'status': 'queued'
    })
    await update.message.reply_text(
        f"📧 Email queued for {md_escape(name)}: {md_escape(subject)}\n"
        f"_Email sending coming soon._",
        parse_mode='Markdown'
    )


async def cmd_permit(update, context):
    """/permit [project] [type] [jurisdiction] [date] [fee] — Log permit."""
    args = context.args
    if len(args) < 4:
        await update.message.reply_text(
            "Usage: `/permit \\[project\\] \\[type\\] \\[jurisdiction\\] \\[date\\] \\[fee\\]`",
            parse_mode='Markdown'
        )
        return
    project, ptype, jurisdiction, pdate = args[0], args[1], args[2], args[3]
    fee = args[4] if len(args) > 4 else ''
    item = {
        'project': project,
        'type': ptype,
        'jurisdiction': jurisdiction,
        'date': pdate,
        'fee': fee,
        'status': 'filed',
        'filed_at': now()
    }
    res = ops_add('permits', item)
    pid = res.get('id', '?') if res.get('ok') else '?'
    await update.message.reply_text(
        f"🏗 Permit filed\n"
        f"ID: `{pid}`\n"
        f"Project: {md_escape(project)} | Type: {md_escape(ptype)}\n"
        f"Jurisdiction: {md_escape(jurisdiction)} | Date: {md_escape(pdate)} | Fee: {md_escape(fee)}\n"
        f"Status: `filed`",
        parse_mode='Markdown'
    )


async def cmd_inspect(update, context):
    """/inspect — Schedule inspection OR record result.

    /inspect [project] [type] [date] [inspector]          → schedule
    /inspect [id] pass|fail [notes]                        → record result
    """
    args = context.args
    if not args:
        await update.message.reply_text(
            "Usage:\n"
            "`/inspect \\[project\\] \\[type\\] \\[date\\] \\[inspector\\]` to schedule\n"
            "`/inspect \\[id\\] pass|fail \\[notes\\]` to record result",
            parse_mode='Markdown'
        )
        return

    # Result mode: second arg is pass|fail
    if len(args) >= 2 and args[1].lower() in ('pass', 'fail'):
        insp_id = args[0]
        result = args[1].lower()
        notes = ' '.join(args[2:]) if len(args) > 2 else ''
        res = ops_update('inspections', insp_id, {'result': result, 'notes': notes, 'recorded_at': now()})
        if res.get('ok'):
            await update.message.reply_text(
                f"✅ Inspection `{insp_id}` result: **{result}**\n"
                f"Notes: {md_escape(notes) if notes else '—'}",
                parse_mode='Markdown'
            )
        else:
            await update.message.reply_text(f"❌ Inspection `{insp_id}` not found.", parse_mode='Markdown')
        return

    # Schedule mode
    if len(args) < 4:
        await update.message.reply_text(
            "Usage: `/inspect \\[project\\] \\[type\\] \\[date\\] \\[inspector\\]`", parse_mode='Markdown'
        )
        return
    project, itype, idate, inspector = args[0], args[1], args[2], args[3]
    item = {
        'project': project,
        'type': itype,
        'date': idate,
        'inspector': inspector,
        'result': 'pending',
        'scheduled_at': now()
    }
    res = ops_add('inspections', item)
    iid = res.get('id', '?') if res.get('ok') else '?'
    await update.message.reply_text(
        f"🔍 Inspection scheduled\n"
        f"ID: `{iid}`\n"
        f"Project: {md_escape(project)} | Type: {md_escape(itype)}\n"
        f"Date: {md_escape(idate)} | Inspector: {md_escape(inspector)}\n"
        f"Result: `pending`",
        parse_mode='Markdown'
    )


async def cmd_submittal(update, context):
    """/submittal — File submittal or update status.

    /submittal [project] [desc] [date]                     → file
    /submittal [id] approved|reject                        → update status
    """
    args = context.args
    if not args:
        await update.message.reply_text(
            "Usage:\n"
            "`/submittal \\[project\\] \\[desc\\] \\[date\\]` to file\n"
            "`/submittal \\[id\\] approved|reject` to update",
            parse_mode='Markdown'
        )
        return

    # Update mode
    if len(args) >= 2 and args[1].lower() in ('approved', 'reject', 'rejected'):
        sub_id = args[0]
        new_status = 'approved' if args[1].lower() == 'approved' else 'rejected'
        res = ops_update('submittals', sub_id, {'status': new_status, 'decided_at': now()})
        if res.get('ok'):
            await update.message.reply_text(
                f"✅ Submittal `{sub_id}` → **{new_status}**", parse_mode='Markdown'
            )
        else:
            await update.message.reply_text(f"❌ Submittal `{sub_id}` not found.", parse_mode='Markdown')
        return

    # File mode
    if len(args) < 3:
        await update.message.reply_text(
            "Usage: `/submittal \\[project\\] \\[desc\\] \\[date\\]`", parse_mode='Markdown'
        )
        return
    project = args[0]
    sdate = args[-1]
    desc = ' '.join(args[1:-1]) or '—'
    item = {
        'project': project,
        'description': desc,
        'date': sdate,
        'status': 'submitted',
        'submitted_at': now()
    }
    res = ops_add('submittals', item)
    sid = res.get('id', '?') if res.get('ok') else '?'
    await update.message.reply_text(
        f"📄 Submittal filed\n"
        f"ID: `{sid}`\n"
        f"Project: {md_escape(project)} | Desc: {md_escape(desc)}\n"
        f"Date: {md_escape(sdate)} | Status: `submitted`",
        parse_mode='Markdown'
    )


async def cmd_meeting(update, context):
    """/meeting [project] [topic] — Start meeting."""
    args = context.args
    if len(args) < 2:
        await update.message.reply_text(
            "Usage: `/meeting \\[project\\] \\[topic\\]`", parse_mode='Markdown'
        )
        return
    project = args[0]
    topic = ' '.join(args[1:])
    item = {
        'type': 'meeting',
        'project': project,
        'topic': topic,
        'start_time': now(),
        'status': 'active',
        'date': today()
    }
    res = ops_add('meetings', item)
    mid = res.get('id', '?') if res.get('ok') else '?'
    await update.message.reply_text(
        f"🗓 Meeting started\n"
        f"ID: `{mid}`\n"
        f"Project: {md_escape(project)} | Topic: {md_escape(topic)}\n"
        f"Use /endmeeting when done.",
        parse_mode='Markdown'
    )


async def cmd_endmeeting(update, context):
    """/endmeeting — End active meeting."""
    meetings = ops_get('meetings')
    active = [m for m in meetings if m.get('type') == 'meeting' and m.get('status') == 'active']
    if not active:
        await update.message.reply_text("No active meeting found.", parse_mode='Markdown')
        return
    m = active[-1]
    ops_update('meetings', m.get('id', ''), {'end_time': now(), 'status': 'ended'})
    await update.message.reply_text(
        f"✅ Meeting ended: {md_escape(m.get('topic', ''))}\n"
        f"Started: {md_escape(m.get('start_time', ''))} → Ended: {now()}",
        parse_mode='Markdown'
    )


async def cmd_qualify(update, context):
    """/qualify [name] — Score a lead against 6 factors using AI."""
    args = context.args
    if not args:
        await update.message.reply_text("Usage: `/qualify \\[name or description\\]`", parse_mode='Markdown')
        return
    lead = ' '.join(args)
    await update.message.reply_text(f"🔍 Qualifying lead: {md_escape(lead)}...", parse_mode='Markdown')

    system_prompt = (
        "You are a construction lead qualification expert. Score the given lead against "
        "6 factors: budget, timeline, decision_maker, plans_ready, funding, fit. "
        "Each factor scored 0-100. Return a total score 0-100 and a letter grade "
        "(A: 90+, B: 80-89, C: 70-79, D: 60-69, F: <60). "
        "Format your response as:\n"
        "SCORE: <number>/100\n"
        "GRADE: <letter>\n"
        "FACTORS:\n"
        "budget: <score> - <one line>\n"
        "timeline: <score> - <one line>\n"
        "decision_maker: <score> - <one line>\n"
        "plans_ready: <score> - <one line>\n"
        "funding: <score> - <one line>\n"
        "fit: <score> - <one line>\n"
        "SUMMARY: <2 sentence recommendation>"
    )
    result = ai_chat(f"Lead to qualify: {lead}", system_prompt)
    if not result:
        await update.message.reply_text("❌ AI qualification failed. Try again later.", parse_mode='Markdown')
        return
    # Save
    score_match = re.search(r'SCORE:\s*(\d+)', result)
    grade_match = re.search(r'GRADE:\s*([A-F])', result)
    score = int(score_match.group(1)) if score_match else 0
    grade = grade_match.group(1) if grade_match else '?'
    ops_add('opportunities', {
        'name': lead,
        'score': score,
        'grade': grade,
        'analysis': result,
        'date': today(),
        'status': 'qualified'
    })
    await update.message.reply_text(
        f"📊 Lead Qualification: {md_escape(lead)}\n\n"
        f"{md_escape(result)}\n\n"
        f"_Saved to opportunities._",
        parse_mode='Markdown'
    )


async def cmd_opportunity(update, context):
    """/opportunity [desc] — Log new lead."""
    args = context.args
    if not args:
        await update.message.reply_text("Usage: `/opportunity \\[description\\]`", parse_mode='Markdown')
        return
    desc = ' '.join(args)
    item = {'description': desc, 'date': today(), 'status': 'new'}
    res = ops_add('opportunities', item)
    oid = res.get('id', '?') if res.get('ok') else '?'
    await update.message.reply_text(
        f"🟢 New opportunity logged\n"
        f"ID: `{oid}`\n"
        f"Desc: {md_escape(desc)}\n"
        f"Status: `new`",
        parse_mode='Markdown'
    )


async def cmd_lien(update, context):
    """/lien — Log lien release or mark signed.

    /lien [project] [sub] [amount] [draw]     → log
    /lien [id] signed                          → mark signed
    """
    args = context.args
    if not args:
        await update.message.reply_text(
            "Usage:\n"
            "`/lien \\[project\\] \\[sub\\] \\[$amount\\] \\[draw\\]` to log\n"
            "`/lien \\[id\\] signed` to mark signed",
            parse_mode='Markdown'
        )
        return

    # Sign mode
    if len(args) >= 2 and args[1].lower() == 'signed':
        lien_id = args[0]
        res = ops_update('liens', lien_id, {'status': 'signed', 'signed_at': now()})
        if res.get('ok'):
            await update.message.reply_text(
                f"✅ Lien `{lien_id}` marked **signed**.", parse_mode='Markdown'
            )
        else:
            await update.message.reply_text(f"❌ Lien `{lien_id}` not found.", parse_mode='Markdown')
        return

    # Log mode
    if len(args) < 4:
        await update.message.reply_text(
            "Usage: `/lien \\[project\\] \\[sub\\] \\[$amount\\] \\[draw\\]`", parse_mode='Markdown'
        )
        return
    project, sub, amount, draw = args[0], args[1], args[2], args[3]
    item = {
        'project': project,
        'sub': sub,
        'amount': amount,
        'draw': draw,
        'status': 'pending',
        'date': today()
    }
    res = ops_add('liens', item)
    lid = res.get('id', '?') if res.get('ok') else '?'
    await update.message.reply_text(
        f"⚖️ Lien release logged\n"
        f"ID: `{lid}`\n"
        f"Project: {md_escape(project)} | Sub: {md_escape(sub)}\n"
        f"Amount: {md_escape(amount)} | Draw: {md_escape(draw)}\n"
        f"Status: `pending`",
        parse_mode='Markdown'
    )


async def cmd_planrev(update, context):
    """/planrev [project] [desc] [rev#] — Log plan revision."""
    args = context.args
    if len(args) < 3:
        await update.message.reply_text(
            "Usage: `/planrev \\[project\\] \\[desc\\] \\[rev#\\]`", parse_mode='Markdown'
        )
        return
    project = args[0]
    rev = args[-1]
    desc = ' '.join(args[1:-1]) or '—'
    item = {
        'project': project,
        'description': desc,
        'rev': rev,
        'date': today()
    }
    res = ops_add('planrevs', item)
    rid = res.get('id', '?') if res.get('ok') else '?'
    await update.message.reply_text(
        f"📐 Plan revision logged\n"
        f"ID: `{rid}`\n"
        f"Project: {md_escape(project)} | Rev: {md_escape(rev)}\n"
        f"Desc: {md_escape(desc)}",
        parse_mode='Markdown'
    )


# ════════════════════════════════════════════════════════════════
# OWNER COMMANDS  (Level 4)
# ════════════════════════════════════════════════════════════════

async def cmd_removesub(update, context):
    """/removesub [company] — Remove subcontractor from directory."""
    args = context.args
    if not args:
        await update.message.reply_text("Usage: `/removesub \\[company\\]`", parse_mode='Markdown')
        return
    company = ' '.join(args)
    res = api_post('/api/subs/delete', {'name': company})
    if res.get('ok') or res.get('remaining') is not None:
        remaining = res.get('remaining', '?')
        await update.message.reply_text(
            f"🗑 Subcontractor removed: {md_escape(company)}\n"
            f"Remaining subs: {md_escape(remaining)}",
            parse_mode='Markdown'
        )
    else:
        err = res.get('error', 'unknown error')
        await update.message.reply_text(
            f"❌ Failed to remove sub: {md_escape(err)}", parse_mode='Markdown'
        )


# ════════════════════════════════════════════════════════════════
# INFO / HELP COMMANDS  (Level 1+)
# ════════════════════════════════════════════════════════════════

async def cmd_guide(update, context):
    """/guide — Comprehensive user manual grouped by category and role."""
    guide_text = (
        "*Green Touch Builders — ConstructionProBot Guide*\n"
        "=============================================\n\n"

        "*👑 OWNER (Level 4)*\n"
        "`/removesub [company]` — Remove subcontractor\n\n"

        "*⭐ EXEC (Level 3+)*\n"
        "_Change Orders:_\n"
        "`/addco [project] [desc] [$amount] [who]` — Create CO\n"
        "`/co [id] approve|reject` — Approve/reject CO\n\n"
        "_Meetings & Huddles:_\n"
        "`/huddle [topic] [minutes]` — Start huddle\n"
        "`/endhuddle` — End active huddle\n"
        "`/meeting [project] [topic]` — Start meeting\n"
        "`/endmeeting` — End active meeting\n\n"
        "_Contacts & Email:_\n"
        "`/addcontact [name] [email] [role]` — Add contact\n"
        "`/removecontact [name]` — Remove contact\n"
        "`/email [name] [subject] -- [body]` — Queue email\n\n"
        "_Permits & Inspections:_\n"
        "`/permit [project] [type] [jurisdiction] [date] [fee]` — File permit\n"
        "`/inspect [project] [type] [date] [inspector]` — Schedule inspection\n"
        "`/inspect [id] pass|fail [notes]` — Record inspection result\n\n"
        "_Submittals & Plans:_\n"
        "`/submittal [project] [desc] [date]` — File submittal\n"
        "`/submittal [id] approved|reject` — Update submittal\n"
        "`/planrev [project] [desc] [rev#]` — Log plan revision\n\n"
        "_Leads & Opportunities:_\n"
        "`/qualify [name]` — AI-score a lead\n"
        "`/opportunity [desc]` — Log new lead\n\n"
        "_Liens:_\n"
        "`/lien [project] [sub] [amount] [draw]` — Log lien release\n"
        "`/lien [id] signed` — Mark lien signed\n\n"

        "*🔧 FOREMAN (Level 2+)*\n"
        "`/punch [project] [item]` — Add punch list item\n"
        "`/punchdone [id]` — Complete punch item\n"
        "`/rfi [project] [question]` — Submit RFI\n"
        "`/rfi_done [id]` — Close RFI\n"
        "`/delivery [project] [what] [when]` — Log delivery\n"
        "`/dailyreport [project]` — File daily report\n"
        "`/incident [project] [desc]` — Log incident\n"
        "`/toolbox [topic]` — Record toolbox talk\n"
        "`/block [task] [duration]` — Time-block a task\n"
        "`/remind [time] [msg]` — Set reminder\n"
        "`/findsub [trade]` — Find subs by trade\n"
        "`/subs` — List all subs\n\n"

        "*👷 SUB / CLIENT (Level 1+)*\n"
        "`/start` — Register\n"
        "`/myrole` — Check your role\n"
        "`/today` — Today's agenda\n"
        "`/help` — Quick help\n"
        "`/projects` — List projects\n"
        "`/project [name]` — Project details\n"
        "`/pipeline` — Sales pipeline\n"
        "`/status` — Platform status\n"
        "`/team` — Team directory\n"
        "`/ask [question]` — Ask AI\n\n"

        "*📋 INFO (Level 1+)*\n"
        "`/guide` — This manual\n"
        "`/tutorial` — 3-min onboarding\n"
        "`/cheatsheet` — Quick reference\n"
        "`/workflow [type]` — Operational recipes\n"
        "`/dash` — Web dashboard link\n"
        "`/relationships` — Client relationship map\n"
        "`/os` — GreenTouch OS menu\n"
        "`/sub [search]` — Search subcontractors\n"
    )
    await update.message.reply_text(guide_text, parse_mode='Markdown')


async def cmd_tutorial(update, context):
    """/tutorial — 3-minute onboarding."""
    steps = (
        "*🚀 Green Touch Bot — 3-Minute Onboarding*\n\n"
        "1️⃣ `/start` — Register with the bot\n"
        "2️⃣ `/myrole` — Check your access level\n"
        "3️⃣ `/today` — See today's agenda & tasks\n"
        "4️⃣ `/help` — Quick command reference\n"
        "5️⃣ `/flow` — Understand the project workflow\n"
        "6️⃣ Try `/punch` or `/rfi` to log field items\n"
        "7️⃣ `/guide` — Full command manual\n\n"
        "_You're ready to build!_ 🏗"
    )
    await update.message.reply_text(steps, parse_mode='Markdown')


async def cmd_cheatsheet(update, context):
    """/cheatsheet — Printable quick reference table."""
    sheet = (
        "*📋 ConstructionProBot Cheat Sheet*\n\n"
        "```\n"
        "CMD                              ROLE   DESC\n"
        "──────────────────────────────────────────────\n"
        "/start                           Sub    Register\n"
        "/myrole                          Sub    Check role\n"
        "/today                           Sub    Today's agenda\n"
        "/help                            Sub    Quick help\n"
        "/projects                        Sub    List projects\n"
        "/project [name]                  Sub    Project info\n"
        "/pipeline                        Sub    Sales pipeline\n"
        "/status                          Sub    Platform status\n"
        "/team                            Sub    Team directory\n"
        "/ask [q]                         Sub    Ask AI\n"
        "/punch [proj] [item]             Frm    Add punch item\n"
        "/punchdone [id]                  Frm    Done punch item\n"
        "/rfi [proj] [q]                  Frm    Submit RFI\n"
        "/rfi_done [id]                   Frm    Close RFI\n"
        "/delivery [proj] [what] [when]   Frm    Log delivery\n"
        "/dailyreport [proj]              Frm    Daily report\n"
        "/incident [proj] [desc]          Frm    Log incident\n"
        "/findsub [trade]                 Frm    Find subs\n"
        "/subs                            Frm    List subs\n"
        "/addco [proj] [d] [$] [who]      Exec   Create CO\n"
        "/co [id] approve|reject          Exec   Approve CO\n"
        "/huddle [topic] [min]            Exec   Start huddle\n"
        "/endhuddle                       Exec   End huddle\n"
        "/meeting [proj] [topic]          Exec   Start meeting\n"
        "/endmeeting                      Exec   End meeting\n"
        "/addcontact [name] [email] [r]   Exec   Add contact\n"
        "/removecontact [name]            Exec   Remove contact\n"
        "/email [name] [subj] -- [body]   Exec   Queue email\n"
        "/permit [p] [t] [j] [d] [fee]    Exec   File permit\n"
        "/inspect [p] [t] [d] [insp]      Exec   Schedule insp\n"
        "/inspect [id] pass|fail [notes]  Exec   Record result\n"
        "/submittal [p] [desc] [date]     Exec   File submittal\n"
        "/submittal [id] approved|reject  Exec   Update submittal\n"
        "/planrev [proj] [desc] [rev#]    Exec   Log plan rev\n"
        "/qualify [name]                  Exec   AI-score lead\n"
        "/opportunity [desc]              Exec   Log lead\n"
        "/lien [p] [sub] [$] [draw]       Exec   Log lien\n"
        "/lien [id] signed                Exec   Mark signed\n"
        "/removesub [company]             Owner  Remove sub\n"
        "/guide                           All    User manual\n"
        "/tutorial                        All    Onboarding\n"
        "/cheatsheet                      All    This sheet\n"
        "/workflow [type]                 All    Recipes\n"
        "/dash                            All    Dashboard link\n"
        "/relationships                   All    Relationship map\n"
        "/os                              All    OS menu\n"
        "/sub [search]                    All    Search subs\n"
        "```\n"
    )
    await update.message.reply_text(sheet, parse_mode='Markdown')


async def cmd_workflow(update, context):
    """/workflow [type] — Operational recipes."""
    args = context.args
    wtype = args[0].lower() if args else ''

    workflows = {
        'morning': (
            "*🌅 Morning Routine*\n\n"
            "1. `/today` — Check today's agenda\n"
            "2. Review open RFIs & punch items\n"
            "3. `/huddle Standup 15` — Start morning huddle\n"
            "4. Assign crew tasks for the day\n"
            "5. Check deliveries: `/delivery` log\n"
            "6. `/endhuddle` — Wrap up\n"
            "7. `/dailyreport [project]` — File at end of day"
        ),
        'safety': (
            "*🦺 Safety Workflow*\n\n"
            "1. `/toolbox [topic]` — Record morning toolbox talk\n"
            "2. Identify hazards for the day's tasks\n"
            "3. Ensure PPE compliance\n"
            "4. `/incident [project] [desc]` — Log any incidents immediately\n"
            "5. Report near-misses\n"
            "6. End-of-day safety check\n"
            "7. Weekly: review all incidents"
        ),
        'closeout': (
            "*🏁 Project Closeout Steps*\n\n"
            "1. Complete all punch list items: `/punchdone`\n"
            "2. Close all RFIs: `/rfi_done`\n"
            "3. Final inspections: `/inspect [id] pass`\n"
            "4. Submittals approved: `/submittal [id] approved`\n"
            "5. Lien releases: `/lien [id] signed`\n"
            "6. Final permits verified\n"
            "7. Client walkthrough & sign-off\n"
            "8. Archive project documents"
        ),
        'change-order': (
            "*📋 Change Order Process*\n\n"
            "1. Identify need for change\n"
            "2. `/addco [project] [desc] [$amount] [who]` — Create CO\n"
            "3. Review with client/stakeholder\n"
            "4. `/co [id] approve` or `/co [id] reject`\n"
            "5. If approved, update project budget\n"
            "6. Notify subs/crew of changes\n"
            "7. Track against original scope"
        )
    }

    if wtype in workflows:
        await update.message.reply_text(workflows[wtype], parse_mode='Markdown')
    else:
        await update.message.reply_text(
            "*🔧 Available Workflows*\n\n"
            "`/workflow morning` — Daily morning routine\n"
            "`/workflow safety` — Safety management workflow\n"
            "`/workflow closeout` — Project closeout steps\n"
            "`/workflow change-order` — Change order process\n",
            parse_mode='Markdown'
        )


async def cmd_dash(update, context):
    """/dash — Web dashboard link."""
    tunnel = os.environ.get('TUNNEL_URL', '')
    if not tunnel:
        try:
            with open('/opt/data/agentforce/tunnel_url.txt') as f:
                tunnel = f.read().strip()
        except Exception:
            tunnel = ''
    if not tunnel:
        await update.message.reply_text(
            "⚠️ Dashboard tunnel not available. Set `TUNNEL_URL` env var or create tunnel_url.txt.",
            parse_mode='Markdown'
        )
        return
    url = f"{tunnel.rstrip('/')}/portal.html"
    await update.message.reply_text(
        f"📊 *Green Touch Dashboard*\n\n"
        f"[Open Portal]({url})\n\n"
        f"Access proposals, projects, subs, and more.",
        parse_mode='Markdown'
    )


async def cmd_relationships(update, context):
    """/relationships — Client relationship map."""
    contacts = ops_get('contacts')
    # Try to read proposal-data projects
    projects = []
    try:
        d = api_get('/api/workspaces')
        projects = d.get('workspaces', [])
    except Exception:
        pass

    lines = ["*🕸 Client Relationship Map*\n"]
    if contacts:
        lines.append("*Contacts:*\n")
        for c in contacts[:30]:
            name = c.get('name', '?')
            role = c.get('role', '')
            email = c.get('email', '')
            lines.append(f"• {md_escape(name)} — {md_escape(role)} ({md_escape(email)})")
        lines.append("")

    if projects:
        lines.append("*Projects:*\n")
        for p in projects[:30]:
            name = p.get('name', p.get('project', '?'))
            client = p.get('client', p.get('client_name', ''))
            status = p.get('status', '')
            lines.append(f"• {md_escape(name)} | Client: {md_escape(client)} | {md_escape(status)}")
        lines.append("")

    if not contacts and not projects:
        lines.append("_No contacts or projects found yet._")

    text = '\n'.join(lines)
    if len(text) > 4000:
        text = text[:3990] + '…'
    await update.message.reply_text(text, parse_mode='Markdown')


async def cmd_os(update, context):
    """/os — GreenTouch OS menu of platform capabilities."""
    tunnel = os.environ.get('TUNNEL_URL', '')
    if not tunnel:
        try:
            with open('/opt/data/agentforce/tunnel_url.txt') as f:
                tunnel = f.read().strip()
        except Exception:
            tunnel = ''
    base = tunnel.rstrip('/') if tunnel else FACTORY

    menu = (
        "*🖥 GreenTouch OS — Platform Menu*\n\n"
        f"• [Proposal Engine]({base}/proposals.html) — Create & manage proposals\n"
        f"• [Client Portal]({base}/portal.html) — Client access portal\n"
        f"• [Sub Finder]({base}/subs.html) — Search & vet subcontractors\n"
        f"• [Estimating]({base}/estimating.html) — Cost estimation tools\n"
        f"• [Project Workspaces]({base}/workspaces.html) — Project management\n"
        f"• [Pipeline]({base}/pipeline.html) — Sales pipeline tracker\n"
        f"• [Daily Reports]({base}/reports.html) — Field reports\n"
        f"• [Safety]({base}/safety.html) — Safety & incidents\n\n"
        "_Use bot commands for field operations. Use the portal for documents & proposals._"
    )
    await update.message.reply_text(menu, parse_mode='Markdown')


async def cmd_sub(update, context):
    """/sub [search] — Search/compare subs, or remove."""
    args = context.args
    if not args:
        # List all
        d = api_get('/api/subs')
        subs = d.get('subs', [])
        if not subs:
            await update.message.reply_text("No subcontractors found.", parse_mode='Markdown')
            return
        lines = [f"*🔧 Subcontractor Directory ({len(subs)})*\n"]
        for s in subs[:40]:
            name = s.get('name', '?')
            trade = s.get('trade', s.get('category', ''))
            rating = s.get('rating', '')
            lines.append(f"• {md_escape(name)} — {md_escape(trade)} {md_escape(rating)}")
        text = '\n'.join(lines)
        if len(text) > 4000:
            text = text[:3990] + '…'
        await update.message.reply_text(text, parse_mode='Markdown')
        return

    # Remove mode
    if args[0].lower() == 'remove':
        company = ' '.join(args[1:]) if len(args) > 1 else ''
        if not company:
            await update.message.reply_text("Usage: `/sub remove \\[company\\]`", parse_mode='Markdown')
            return
        res = api_post('/api/subs/delete', {'name': company})
        if res.get('ok') or res.get('remaining') is not None:
            await update.message.reply_text(
                f"🗑 Sub removed: {md_escape(company)}\n"
                f"Remaining: {md_escape(res.get('remaining', '?'))}",
                parse_mode='Markdown'
            )
        else:
            await update.message.reply_text(
                f"❌ Failed: {md_escape(res.get('error', 'unknown'))}", parse_mode='Markdown'
            )
        return

    # Search mode
    query = ' '.join(args).lower()
    d = api_get('/api/subs')
    subs = d.get('subs', [])
    matches = []
    for s in subs:
        name = s.get('name', '').lower()
        trade = s.get('trade', s.get('category', '')).lower()
        if query in name or query in trade:
            matches.append(s)

    if not matches:
        await update.message.reply_text(
            f"No subs found matching `{query}`.", parse_mode='Markdown'
        )
        return

    lines = [f"*🔍 Sub Search: {md_escape(query)}* ({len(matches)} found)\n"]
    for s in matches[:30]:
        name = s.get('name', '?')
        trade = s.get('trade', s.get('category', ''))
        rating = s.get('rating', '')
        phone = s.get('phone', '')
        lines.append(f"• {md_escape(name)} — {md_escape(trade)} {md_escape(rating)} {md_escape(phone)}")
    text = '\n'.join(lines)
    if len(text) > 4000:
        text = text[:3990] + '…'
    await update.message.reply_text(text, parse_mode='Markdown')


# ════════════════════════════════════════════════════════════════
# Module export — command registry for easy wiring in telegram_bot.py
# ════════════════════════════════════════════════════════════════

COMMANDS = {
    # EXEC (Level 3+)
    'addco':         (cmd_addco,         ROLE_EXEC),
    'co':            (cmd_co,            ROLE_EXEC),
    'huddle':        (cmd_huddle,        ROLE_EXEC),
    'endhuddle':     (cmd_endhuddle,     ROLE_EXEC),
    'addcontact':    (cmd_addcontact,    ROLE_EXEC),
    'removecontact': (cmd_removecontact, ROLE_EXEC),
    'email':         (cmd_email,         ROLE_EXEC),
    'permit':        (cmd_permit,        ROLE_EXEC),
    'inspect':       (cmd_inspect,       ROLE_EXEC),
    'submittal':     (cmd_submittal,     ROLE_EXEC),
    'meeting':       (cmd_meeting,       ROLE_EXEC),
    'endmeeting':     (cmd_endmeeting,    ROLE_EXEC),
    'qualify':       (cmd_qualify,       ROLE_EXEC),
    'opportunity':   (cmd_opportunity,   ROLE_EXEC),
    'lien':          (cmd_lien,          ROLE_EXEC),
    'planrev':       (cmd_planrev,       ROLE_EXEC),
    # OWNER (Level 4)
    'removesub':     (cmd_removesub,     ROLE_OWNER),
    # Info/Help (Level 1+)
    'guide':         (cmd_guide,         ROLE_SUB),
    'tutorial':      (cmd_tutorial,      ROLE_SUB),
    'cheatsheet':    (cmd_cheatsheet,    ROLE_SUB),
    'workflow':      (cmd_workflow,      ROLE_SUB),
    'dash':          (cmd_dash,          ROLE_SUB),
    'relationships': (cmd_relationships, ROLE_SUB),
    'os':            (cmd_os,            ROLE_SUB),
    'sub':           (cmd_sub,           ROLE_SUB),
}


if __name__ == '__main__':
    print(f"bot_exec_owner.py — {len(COMMANDS)} commands registered")
    for name, (fn, level) in sorted(COMMANDS.items()):
        print(f"  /{name:16s} level={level} ({ROLE_NAMES.get(level, '?')})")
