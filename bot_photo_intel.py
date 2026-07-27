"""
bot_photo_intel.py — Photo Intelligence Pipeline for ConstructionProBot.

Enhances the existing photo handler with automatic issue detection from
AI vision analysis and provides a /assign command to route issues.

Designed to be imported by telegram_bot.py — follows the same pattern
as bot_field_ops.py and bot_exec_owner.py.
"""

import re

from bot_helpers import (
    FACTORY, log, now, md_escape,
    ops_add, ops_update,
    ROLE_FOREMAN, ROLE_EXEC, ROLE_OWNER, ROLE_NONE, ROLE_NAMES,
)

from telegram import Update
from telegram.ext import ContextTypes

# Populated by the parent (telegram_bot.py) before commands are dispatched.
USER_ROLES: dict = {}


def check_perm(update: Update, min_level: int = ROLE_FOREMAN):
    """Return (allowed: bool, level: int, role_name: str)."""
    uid = str(update.effective_user.id) if update.effective_user else '0'
    level = USER_ROLES.get(uid, ROLE_NONE)
    return (level >= min_level), level, ROLE_NAMES.get(level, '❌ No Access')


# ─────────────────────────────────────────────────────────────────
# ISSUE-TYPE DETECTION
# ─────────────────────────────────────────────────────────────────

def detect_issue_type(description: str, caption: str = '') -> str:
    """Auto-detect an issue classification from AI description + user caption.

    Returns one of: 'water_damage', 'structural', 'safety', 'defect',
    or 'site_photo' (default catch-all).
    """
    combined = (description + ' ' + caption).lower()
    # Order matters — check water_damage before structural so phrases like
    # "cracked pipe leaking" still classify as water_damage.
    if any(w in combined for w in [
        'water damage', 'water damaged', 'mold', 'mildew', 'leak',
        'leaking', 'flood', 'moisture', 'damp', 'wet stain', 'efflorescence',
    ]):
        return 'water_damage'
    if any(w in combined for w in [
        'crack', 'cracked', 'structural', 'foundation', 'beam', 'column',
        'settling', 'settlement', 'spalling', 'rebar', 'shear',
    ]):
        return 'structural'
    if any(w in combined for w in [
        'safety', 'hazard', 'violation', 'unsafe', 'osha', 'fall protection',
        'guardrail', 'trip hazard', 'electrical hazard', 'confined space',
        'no ppe', 'hard hat', 'harness',
    ]):
        return 'safety'
    if any(w in combined for w in [
        'defect', 'wrong material', 'incorrect', 'faulty', 'improper',
        'poor quality', 'substandard', 'not to spec', 'dimensional',
        'misaligned',
    ]):
        return 'defect'
    return 'site_photo'


def extract_location(description: str, caption: str = '') -> str:
    """Heuristic location extraction from the AI description + caption."""
    combined = description + ' ' + caption
    patterns = [
        # Suite/unit/room/floor numbers — "in suite 200", "room 5", "floor 3"
        r'(suite\s*\d+\s*[,\w]*)',
        # Concrete room / area references
        r'(?:at|in|near|by|on)\s+(?:the\s+)?'
        r'([\w\s-]+?(?:kitchen|bathroom|bedroom|living\s*room|hallway|'
        r'entrance|foyer|roof|basement|garage|attic|lobby|stairwell|'
        r'elevator|floor\s*\d+|level\s*\d+|room\s*\d+|unit\s*\d+|suite\s*\w*\d*|'
        r'mechanical\s*room|electrical\s*room|crawl\s*space|penthouse))',
        # Explicit "Location: ..." prefix
        r'[Ll]ocation[:\s]+([\w\s,-]+?)(?:\.|$|\n)',
        # Parenthesised location e.g. "(basement hallway)"
        r'\(([\w\s,-]{3,60}?)\)',
    ]
    for pat in patterns:
        m = re.search(pat, combined)
        if m:
            loc = m.group(1).strip().strip(',').strip()
            if len(loc) > 2:
                return loc
    return 'Site (location TBD)'


# ─────────────────────────────────────────────────────────────────
# CORE: process_construction_photo()
# ─────────────────────────────────────────────────────────────────

def process_construction_photo(
    photo_description: str,
    caption_text: str = '',
    *,
    project: str = 'General',
    photo_url: str = '',
    reported_by: str = 'Unknown',
) -> dict:
    """Take AI photo analysis + user caption and create a structured issue.

    Parameters
    ----------
    photo_description : str
        AI vision analysis text (the output from the Gemini vision call).
    caption_text : str
        The optional user caption on the Telegram photo message.
    project : str
        Project context (default ``'General'``).
    photo_url : str
        Stored path or URL of the photo on the factory server.
    reported_by : str
        Display name of the user who submitted the photo.

    Returns
    -------
    dict
        Keys: ``id``, ``type``, ``location``, ``reply_text``, ``ok``.
    """
    # 1. Auto-detect issue type from AI description + caption
    issue_type = detect_issue_type(photo_description, caption_text)

    # 2. Extract location
    location = extract_location(photo_description, caption_text)

    # 3. Create structured issue via the factory ops API
    result = ops_add('issues', {
        'project': project,
        'type': issue_type,
        'description': photo_description,
        'location': location,
        'photo_url': photo_url,
        'reported_by': reported_by,
        'timestamp': now(),
        'status': 'open',
        'responsible': '',   # can be assigned later via /assign
    })

    issue_id = result.get('id', 'unknown')

    # 4. Build the reply text (matches the spec exactly)
    reply_text = (
        f"📸 Issue #{issue_id} created: {issue_type} at {location}\n"
        f"Project: {project}\n"
        f"Reported by: {reported_by}\n"
        f"Use /assign {issue_id} [name] to assign"
    )

    return {
        'id': issue_id,
        'type': issue_type,
        'location': location,
        'reply_text': reply_text,
        'ok': result.get('ok', False),
    }


# ─────────────────────────────────────────────────────────────────
# /assign [issue_id] [name]  —  update responsible field
# ─────────────────────────────────────────────────────────────────

async def cmd_assign(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Assign an issue to a responsible person.

    Usage: ``/assign <issue_id> <name>``

    Requires 🔧 Foreman role or above.
    """
    allowed, level, role = check_perm(update, ROLE_FOREMAN)
    if not allowed:
        await update.message.reply_text(
            f"🔒 Access denied. Requires: 🔧 Foreman\nYour role: {role}",
            parse_mode='Markdown')
        return

    args = context.args or []
    if len(args) < 2:
        await update.message.reply_text(
            "📝 Usage: `/assign [issue_id] [name]`\n"
            "Example: `/assign issu-a1b2c3 John Smith`",
            parse_mode='Markdown')
        return

    issue_id = args[0]
    name = ' '.join(args[1:])

    result = ops_update('issues', issue_id, {'responsible': name})

    if result.get('ok'):
        await update.message.reply_text(
            f"✅ Issue #{md_escape(issue_id)} assigned to *{md_escape(name)}*",
            parse_mode='Markdown')
        log.info(f"/assign {issue_id} → {name}")
    else:
        await update.message.reply_text(
            f"❌ Failed to assign issue #{md_escape(issue_id)}: "
            f"{md_escape(result.get('error', 'unknown'))}",
            parse_mode='Markdown')


# ─────────────────────────────────────────────────────────────────
# Module command registry  (imported by telegram_bot.py)
# ─────────────────────────────────────────────────────────────────

COMMANDS = {
    'assign': (cmd_assign, ROLE_FOREMAN),
}


if __name__ == '__main__':
    print(f"bot_photo_intel.py — {len(COMMANDS)} commands registered")
    for name, (fn, level) in sorted(COMMANDS.items()):
        print(f"  /{name:16s} level={level} ({ROLE_NAMES.get(level, '?')})")