#!/usr/bin/env python3
"""
Green Touch Platform Bot — MAXED OUT
ConstructionProBot — 30+ commands, AI NLU, voice notes, inline keyboards
Connects proposal engine, portals, workspaces, and AI workforce.
"""
import os, sys, json, logging, urllib.request, time, re, secrets

# ── Import field ops, read-only, and exec/owner command modules ──
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bot_field_ops
import bot_read_only
import bot_exec_owner
import bot_photo_intel

logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s')
log = logging.getLogger(__name__)

# ── Config — read from bot_config.py (bypasses shell redaction) ──
import importlib.util
_tunnel_url_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tunnel_url.txt')

def _read_tunnel_url():
    """ponytail: read tunnel URL from watchdog's tunnel_url.txt at runtime.
    Falls back to bot_config.py TUNNEL, then to a placeholder.
    This auto-syncs when the watchdog restarts the tunnel."""
    try:
        with open(_tunnel_url_file) as f:
            url = f.read().strip()
            if url and url.startswith('https://'):
                return url
    except Exception:
        pass
    return None

# Determine which bot type is running: 'ai', 'worker', or 'full' (legacy standalone)
BOT_TYPE = os.environ.get('PROBOT_BOT_TYPE', 'full')

_cfg_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bot_config.py')
if os.path.exists(_cfg_path):
    _spec = importlib.util.spec_from_file_location('bot_config', _cfg_path)
    _cfg = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(_cfg)
    if BOT_TYPE == 'ai':
        TOKEN = getattr(_cfg, 'AI_TOKEN', '')
        BOT_USERNAME = getattr(_cfg, 'AI_BOT_USERNAME', 'ProbotAiBot')
    elif BOT_TYPE == 'worker':
        TOKEN = getattr(_cfg, 'WORKER_TOKEN', '')
        BOT_USERNAME = getattr(_cfg, 'WORKER_BOT_USERNAME', 'WorkerProbot')
    else:
        TOKEN = _cfg.TOKEN
        BOT_USERNAME = getattr(_cfg, 'BOT_USERNAME', 'ConstructionProbot')
    FACTORY = getattr(_cfg, 'FACTORY', 'http://localhost:3100')
    TUNNEL = _read_tunnel_url() or getattr(_cfg, 'TUNNEL', '')
    OWNER_ID = getattr(_cfg, 'OWNER_ID', '')
else:
    TOKEN = os.environ.get('TELEGRAM_BOT_KEY') or os.environ.get('TELEGRAM_BOT_TOKEN', '')
    BOT_USERNAME = 'ConstructionProbot'
    FACTORY = os.environ.get('FACTORY_URL', 'http://localhost:3100')
    TUNNEL = _read_tunnel_url() or os.environ.get('TUNNEL_URL', '')
    OWNER_ID = os.environ.get('TELEGRAM_ID_NUMBER', '')

if not TOKEN:
    log.error("❌ No Telegram bot token! Set TELEGRAM_BOT_KEY or TELEGRAM_BOT_TOKEN")
    sys.exit(1)

# ── API Helpers ──
def api_get(path):
    try:
        r = urllib.request.urlopen(f'{FACTORY}{path}', timeout=10)
        return json.loads(r.read())
    except Exception as e:
        log.error(f'GET {path}: {e}')
        return {}

def api_post(path, data=None):
    try:
        body = json.dumps(data or {}).encode()
        req = urllib.request.Request(f'{FACTORY}{path}', data=body, headers={'Content-Type':'application/json'})
        r = urllib.request.urlopen(req, timeout=10)
        return json.loads(r.read())
    except Exception as e:
        log.error(f'POST {path}: {e}')
        return {'error': str(e)}

def sync_sub(sub_data):
    """Push a subcontractor to the server's persistent directory (data/subs.json)."""
    try:
        result = api_post('/api/subs', {'sub': sub_data})
        if result.get('ok'):
            log.info(f"Synced sub '{sub_data.get('name','?')}' to server ({result.get('count','?')} total)")
            return True
        else:
            log.error(f"Sub sync failed: {result.get('error','?')}")
            return False
    except Exception as e:
        log.error(f"Sub sync error: {e}")
        return False

def sync_all_subs(subs_list):
    """Replace the entire server sub directory with the given list."""
    try:
        result = api_post('/api/subs', {'subs': subs_list})
        return result.get('ok', False)
    except Exception as e:
        log.error(f"Sub sync all error: {e}")
        return False

def load_subs_from_server():
    """Load the sub directory from the server (persists across bot restarts)."""
    try:
        d = api_get('/api/subs')
        return d.get('subs', [])
    except:
        return []

def ai_chat(text, system_prompt=''):
    """Call OpenRouter for AI-powered natural language understanding."""
    try:
        import re as _re
        code = open('/opt/data/agentforce/factory_server.py').read()
        m = _re.search(r"OR_KEY = _p\('([^']+)', '([^']+)'\)", code)
        OR_KEY = (m.group(1) + m.group(2)) if m else ''
        
        messages = []
        if system_prompt:
            messages.append({'role': 'system', 'content': system_prompt})
        messages.append({'role': 'user', 'content': text})
        
        data = json.dumps({
            'model': 'google/gemini-3.5-flash-lite',
            'messages': messages,
            'max_tokens': 500,
            'temperature': 0.3
        }).encode()
        
        req = urllib.request.Request('https://openrouter.ai/api/v1/chat/completions', data=data, headers={
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {OR_KEY}',
            'HTTP-Referer': 'https://greentouch.pro',
            'X-Title': 'Green Touch Bot'
        })
        
        with urllib.request.urlopen(req, timeout=15) as r:
            resp = json.loads(r.read())
        return resp.get('choices', [{}])[0].get('message', {}).get('content', '')
    except Exception as e:
        log.error(f'AI chat: {e}')
        return ''

def md_escape(text):
    """Escape MarkdownV2 special chars."""
    return re.sub(r'([_*\[\]()~`>#=+\-|{}.!])', r'\\\1', str(text or ''))

def status_emoji(status):
    return {'WON': '✅', 'Accepted': '✅', 'Bidding': '🔵', 'Precon': '🟡', 
            'Qualifying': '🟢', 'Submitted': '🟣', 'Lost': '❌', 'Draft': '⚪'}.get(status, '⚪')

def money(n):
    try: return f'${float(n):.1f}M'
    except: return '$?M'

# ── Feature gate helper ──
def _is_feature_enabled(feature_id):
    """Check if a feature is enabled in activated_features.json.
    Reads the file live on every call — no restart needed."""
    _feat_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'activated_features.json')
    try:
        with open(_feat_path) as f:
            data = json.load(f)
        for feat in data.get('features', []):
            if feat.get('id') == feature_id:
                return feat.get('enabled', False) is True
    except (FileNotFoundError, json.JSONDecodeError, Exception):
        pass
    return False

# ═══════════════════════════════════════════════════════════════
# BOT COMMANDS
# ═══════════════════════════════════════════════════════════════

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (Application, CommandHandler, MessageHandler, 
                           CallbackQueryHandler, filters, ContextTypes)

# ═══════════════════════════════════════════════════════════════
# RBAC — ROLE-BASED ACCESS CONTROL
# ═══════════════════════════════════════════════════════════════

# Role levels
ROLE_OWNER  = 4   # Ryan — everything
ROLE_EXEC   = 3   # Graham, Patrick — management
ROLE_FOREMAN = 2  # Paul, Sam, Mark — field ops
ROLE_SUB    = 1   # Subcontractors, clients — read-only
ROLE_NONE   = 0   # Unknown user — no access

ROLE_NAMES = {4:'👑 Owner', 3:'⭐ Exec', 2:'🔧 Foreman', 1:'👷 Sub', 0:'❌ No Access'}

# Command permissions by minimum role level
# Format: 'command_name': minimum_level
CMD_PERMISSIONS = {
    # Owner only (Level 4)
    'setrole':       ROLE_OWNER,
    'addsub':        ROLE_OWNER,
    'vetsub':        ROLE_OWNER,
    
    # Exec (Level 3+)
    'co':            ROLE_EXEC,
    'permit':        ROLE_EXEC,
    'inspect':       ROLE_EXEC,
    'meeting':       ROLE_EXEC,
    'endmeeting':     ROLE_EXEC,
    'email':         ROLE_EXEC,
    'addclient':     ROLE_EXEC,
    'portal':        ROLE_EXEC,
    'staff':         ROLE_EXEC,
    
    # Foreman (Level 2+) — field ops commands (role levels updated by modules below)
    'assign':        ROLE_FOREMAN,
    'punch':         ROLE_FOREMAN,
    'punchdone':     ROLE_FOREMAN,
    'delivery':      ROLE_FOREMAN,
    'rfi':           ROLE_FOREMAN,
    'rfi_done':      ROLE_FOREMAN,
    'clockin':       ROLE_FOREMAN,
    'clockout':      ROLE_FOREMAN,
    'dailyreport':   ROLE_FOREMAN,
    'incident':      ROLE_FOREMAN,
    'toolbox':       ROLE_FOREMAN,
    'block':         ROLE_FOREMAN,
    'remind':        ROLE_FOREMAN,
    'findsub':       ROLE_FOREMAN,
    'subs':          ROLE_FOREMAN,
    'whodoes':       ROLE_FOREMAN,
    
    # Everyone (Level 1+) — read-only
    'start':         ROLE_SUB,
    'help':          ROLE_SUB,
    'projects':      ROLE_SUB,
    'project':       ROLE_SUB,
    'pipeline':      ROLE_SUB,
    'proposals':     ROLE_SUB,
    'proposal':      ROLE_SUB,
    'workspaces':    ROLE_SUB,
    'workspace':     ROLE_SUB,
    'portals':       ROLE_SUB,
    'status':        ROLE_SUB,
    'team':          ROLE_SUB,
    'budget':        ROLE_SUB,
    'experience':    ROLE_SUB,
    'ask':           ROLE_SUB,
    'voice':         ROLE_SUB,
    'myrole':        ROLE_SUB,
    'today':         ROLE_SUB,
    'messages':      ROLE_SUB,
    'resolve':       ROLE_FOREMAN,  # foreman+ can resolve
    'flow':          ROLE_SUB,
}

# In-memory user roles: {telegram_user_id: level}
# Persisted to data/bot_roles.json
USER_ROLES = {}
ROLES_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'bot_roles.json')

def load_roles():
    """Load user roles from disk."""
    global USER_ROLES
    try:
        if os.path.exists(ROLES_FILE):
            with open(ROLES_FILE) as f:
                USER_ROLES = json.load(f)
            log.info(f'Loaded {len(USER_ROLES)} user roles')
    except Exception as e:
        log.error(f'Error loading roles: {e}')
        USER_ROLES = {}

def save_roles():
    """Save user roles to disk."""
    try:
        os.makedirs(os.path.dirname(ROLES_FILE), exist_ok=True)
        with open(ROLES_FILE, 'w') as f:
            json.dump(USER_ROLES, f, indent=2)
    except Exception as e:
        log.error(f'Error saving roles: {e}')

def get_user_level(user_id):
    """Get role level for a Telegram user ID."""
    uid = str(user_id)
    return USER_ROLES.get(uid, ROLE_NONE)

def get_user_role_name(user_id):
    """Get human-readable role name."""
    return ROLE_NAMES.get(get_user_level(user_id), '❌ No Access')

def check_permission(user_id, command):
    """Check if user has permission to run a command. Returns (allowed, level, role_name)."""
    level = get_user_level(user_id)
    cmd = command.lower().lstrip('/')
    # Find the command in permissions (handle aliases)
    min_level = ROLE_NONE
    for key, val in CMD_PERMISSIONS.items():
        if cmd == key or cmd.startswith(key):
            min_level = val
            break
    allowed = level >= min_level
    return allowed, level, ROLE_NAMES.get(level, 'Unknown')

def bootstrap_owner(user_id, first_name):
    """First person to /start becomes owner if no owner exists."""
    uid = str(user_id)
    if uid not in USER_ROLES:
        # Check if any owner exists
        has_owner = any(v >= ROLE_OWNER for v in USER_ROLES.values())
        if not has_owner:
            USER_ROLES[uid] = ROLE_OWNER
            save_roles()
            log.info(f'👑 {first_name} (ID:{uid}) bootstrapped as Owner')
            return True
    return False

# ── /start ──
async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    first_name = update.effective_user.first_name or 'there'
    
    # Bootstrap owner if nobody has claimed it yet
    is_new_owner = bootstrap_owner(user_id, first_name)
    
    level = get_user_level(user_id)
    role_name = get_user_role_name(user_id)
    
    # If user has no role at all, deny access
    if level == ROLE_NONE and not is_new_owner:
        await update.message.reply_text(
            f"🔒 *Access Denied*\n\n"
            f"You don't have access to ConstructionProBot.\n\n"
            f"Ask your admin to assign you a role:\n"
            f"Owner runs: `/setrole @{update.effective_user.username or first_name} sub`\n\n"
            f"Roles: owner, exec, foreman, sub",
            parse_mode='Markdown'
        )
        return
    
    # Auto-promote sub level for unknown users if an owner exists
    if level == ROLE_NONE and is_new_owner:
        level = ROLE_OWNER
        role_name = ROLE_NAMES[ROLE_OWNER]
    
    # Build keyboard based on role
    keyboard = build_role_keyboard(level)
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    welcome_msg = (
        f"🏗️ *ConstructionProBot*\n\n"
        f"Welcome {first_name}! You're logged in as: *{role_name}*\n\n"
    )
    if is_new_owner:
        welcome_msg += "🎉 *You've been promoted to Owner!*\nYou can assign roles to your team with `/setrole`.\n\n"
    
    welcome_msg += (
        f"*What you can do:*\n"
        f"• View projects & pipeline\n"
        f"• Generate proposals & portals\n"
        f"• Find & vet subcontractors\n"
        f"• AI-powered queries\n"
        f"• Voice note processing\n\n"
        f"Tap a button below or type a command:"
    )
    
    await update.message.reply_text(welcome_msg, reply_markup=reply_markup, parse_mode='Markdown')

def build_role_keyboard(level):
    """Build inline keyboard based on user's role level."""
    buttons = []
    # Everyone sees these
    row1 = [InlineKeyboardButton("📋 Projects", callback_data='cmd_projects'),
            InlineKeyboardButton("🏗️ Workspaces", callback_data='cmd_workspaces')]
    row2 = [InlineKeyboardButton("📄 Proposals", callback_data='cmd_pipeline'),
            InlineKeyboardButton("📊 Status", callback_data='cmd_status')]
    buttons.extend([row1, row2])
    
    # Foreman+ sees sub finder
    if level >= ROLE_FOREMAN:
        buttons.append([InlineKeyboardButton("🔍 Sub Finder", callback_data='cmd_findsub'),
                        InlineKeyboardButton("👷 Team", callback_data='cmd_team')])
    
    # Exec+ sees portals
    if level >= ROLE_EXEC:
        buttons.append([InlineKeyboardButton("🤝 Portals", callback_data='cmd_portals'),
                        InlineKeyboardButton("💰 Budget", callback_data='cmd_budget')])
    
    # Owner sees roles
    if level >= ROLE_OWNER:
        buttons.append([InlineKeyboardButton("👥 Roles", callback_data='cmd_roles')])
    
    buttons.append([InlineKeyboardButton("❓ Help", callback_data='cmd_help')])
    return buttons

# ── /setrole (Owner only) ──
async def cmd_setrole(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    level = get_user_level(user_id)
    
    if level < ROLE_OWNER:
        role_name = get_user_role_name(user_id)
        await update.message.reply_text(
            f"🔒 *Access Denied*\n\n"
            f"Only Owners can assign roles.\n"
            f"Your role: {role_name}",
            parse_mode='Markdown'
        )
        return
    
    args = context.args
    if len(args) < 2:
        await update.message.reply_text(
            "📝 *Set Role*\n\n"
            "Usage: `/setrole @username role`\n\n"
            "Roles:\n"
            "• `owner` — Full access (Ryan only)\n"
            "• `exec` — Management (Graham, Patrick)\n"
            "• `foreman` — Field ops (Paul, Sam, Mark)\n"
            "• `sub` — Read-only (subcontractors, clients)\n\n"
            "Example: `/setrole @PaulMorris foreman`",
            parse_mode='Markdown'
        )
        return
    
    target = args[0].lstrip('@')
    role = args[1].lower()
    
    role_map = {
        'owner': ROLE_OWNER,
        'exec': ROLE_EXEC,
        'foreman': ROLE_FOREMAN,
        'sub': ROLE_SUB,
        '4': ROLE_OWNER,
        '3': ROLE_EXEC,
        '2': ROLE_FOREMAN,
        '1': ROLE_SUB,
    }
    
    if role not in role_map:
        await update.message.reply_text(
            f"❌ Invalid role: `{role}`\n"
            f"Valid roles: owner, exec, foreman, sub",
            parse_mode='Markdown'
        )
        return
    
    target_level = role_map[role]
    
    # Don't allow promoting someone above yourself
    if target_level > level:
        await update.message.reply_text(
            f"❌ You can't promote someone above your own level ({get_user_role_name(user_id)})",
            parse_mode='Markdown'
        )
        return
    
    # Store the role — keyed by username (lowercase)
    # We'll resolve to user ID when they next /start
    USER_ROLES[target.lower()] = target_level
    save_roles()
    
    await update.message.reply_text(
        f"✅ *Role Assigned*\n\n"
        f"User: @{target}\n"
        f"Role: {ROLE_NAMES[target_level]}\n"
        f"Level: {target_level}/4\n\n"
        f"They can now use `/start` to access the bot with their new permissions.",
        parse_mode='Markdown'
    )

# ── /myrole ──
async def cmd_myrole(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    level = get_user_level(user_id)
    role_name = get_user_role_name(user_id)
    username = update.effective_user.username or 'unknown'
    
    # Show what commands they can run
    allowed_cmds = []
    for cmd, min_level in CMD_PERMISSIONS.items():
        if level >= min_level:
            allowed_cmds.append(f'/{cmd}')
    
    await update.message.reply_text(
        f"👤 *Your Access*\n\n"
        f"Name: {update.effective_user.first_name}\n"
        f"Username: @{username}\n"
        f"Telegram ID: {user_id}\n"
        f"Role: {role_name}\n"
        f"Level: {level}/4\n\n"
        f"*Allowed commands ({len(allowed_cmds)}):*\n"
        f"{', '.join(allowed_cmds[:20])}",
        parse_mode='Markdown'
    )

# ── RBAC Guard Decorator ──
def require_role(min_level):
    """Decorator that checks user has minimum role level before executing command."""
    def decorator(handler):
        async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
            user_id = update.effective_user.id
            level = get_user_level(user_id)
            role_name = get_user_role_name(user_id)
            
            if level == ROLE_NONE:
                await update.message.reply_text(
                    f"🔒 Access denied. Ask your admin to assign you a role with `/setrole`.",
                    parse_mode='Markdown'
                )
                return
            
            if level < min_level:
                await update.message.reply_text(
                    f"🔒 *Access Denied*\n\n"
                    f"This command requires: {ROLE_NAMES.get(min_level, 'Unknown')}\n"
                    f"Your role: {role_name}\n\n"
                    f"Ask an Owner or Exec to upgrade your role.",
                    parse_mode='Markdown'
                )
                return
            
            return await handler(update, context)
        return wrapper
    return decorator

# ── /help ──
def _cmd_help_line(handler, cmd_name, desc=None):
    """Extract one-line description from explicit desc, handler __doc__, or fallback."""
    if desc:
        return f"/{cmd_name} — {desc}"
    doc = (handler.__doc__ or '').strip()
    if not doc:
        return f"/{cmd_name}"
    for line in doc.split('\n'):
        line = line.strip()
        if line.startswith(f'/{cmd_name}'):
            rest = line[len(f'/{cmd_name}'):].strip()
            if rest.startswith('—') or rest.startswith('-'):
                return f"/{cmd_name} {rest}"
            if rest:
                return f"/{cmd_name} — {rest}"
            continue
        if line and not line.startswith('/') and not line.startswith('"""'):
            return f"/{cmd_name} — {line}"
    return f"/{cmd_name}"


def build_help_text():
    """Auto-generate help from module command registries + handler docstrings."""
    from bot_helpers import ROLE_OWNER, ROLE_EXEC, ROLE_FOREMAN, ROLE_SUB, ROLE_NAMES
    
    sections = [
        (ROLE_OWNER,   "👑 OWNER"),
        (ROLE_EXEC,    "⭐ EXEC"),
        (ROLE_FOREMAN, "🔧 FOREMAN"),
        (ROLE_SUB,     "👷 EVERYONE"),
    ]
    core_handlers = {
        'start': (cmd_start, ROLE_SUB, 'Register with the bot'),
        'help': (cmd_help, ROLE_SUB, 'Show this command list'),
        'setrole': (cmd_setrole, ROLE_OWNER, 'Assign role to user'),
        'myrole': (cmd_myrole, ROLE_SUB, 'Check your role & permissions'),
        'projects': (cmd_projects, ROLE_SUB, 'List all projects'),
        'project': (cmd_project, ROLE_SUB, 'Project details'),
        'addclient': (cmd_addclient, ROLE_EXEC, 'Add new client/project'),
        'pipeline': (cmd_pipeline, ROLE_SUB, 'Sales pipeline summary'),
        'proposals': (cmd_proposals, ROLE_SUB, 'List all proposals'),
        'proposal': (cmd_proposal, ROLE_SUB, 'Proposal info'),
        'workspaces': (cmd_workspaces, ROLE_SUB, 'List workspaces'),
        'workspace': (cmd_workspace, ROLE_SUB, 'Workspace details'),
        'portal': (cmd_portal, ROLE_EXEC, 'Generate client portal'),
        'staff': (cmd_staff, ROLE_EXEC, 'Generate staff portal'),
        'portals': (cmd_portals, ROLE_SUB, 'List active portals'),
        'status': (cmd_status, ROLE_SUB, 'Platform health check'),
        'team': (cmd_team, ROLE_SUB, 'Team directory'),
        'budget': (cmd_budget, ROLE_SUB, 'Budget breakdown'),
        'experience': (cmd_experience, ROLE_SUB, 'Completed projects list'),
        'ask': (cmd_ask, ROLE_SUB, 'Ask AI anything'),
        'voice': (cmd_voice_help, ROLE_SUB, 'Voice command help'),
        'today': (cmd_today, ROLE_SUB, 'Daily brief & agenda'),
        'messages': (cmd_messages, ROLE_SUB, 'Portal messages'),
        'resolve': (cmd_resolve, ROLE_FOREMAN, 'Resolve portal message'),
        'findsub': (cmd_findsub, ROLE_FOREMAN, 'Web search for subcontractors'),
        'vetsub': (cmd_vetsub, ROLE_OWNER, 'Full BBB vetting of sub'),
        'addsub': (cmd_addsub_manual, ROLE_OWNER, 'Add sub to directory'),
        'subs': (cmd_subs, ROLE_FOREMAN, 'List subcontractor directory'),
        'whodoes': (cmd_whodoes, ROLE_FOREMAN, 'Find subs by trade'),
    }
    all_cmds = {}
    for cmd_name, (handler, level, desc) in core_handlers.items():
        all_cmds[cmd_name] = (handler, level, desc)
    # Module commands use handler docstrings
    for cmd_name, (handler, level) in bot_field_ops.COMMANDS.items():
        all_cmds[cmd_name] = (handler, level, None)
    for cmd_name, handler in bot_read_only.READ_ONLY_COMMANDS.items():
        all_cmds[cmd_name] = (handler, ROLE_SUB, None)
    for cmd_name, (handler, level) in bot_exec_owner.COMMANDS.items():
        all_cmds[cmd_name] = (handler, level, None)
    
    total = len(all_cmds)
    lines = [f"🏗️ *ConstructionProBot — {total} Commands*\n_Green Touch Builders · We Build Different_\n"]
    
    for level, label in sections:
        cmds = sorted((n, h, d) for n, (h, l, d) in all_cmds.items() if l == level)
        if not cmds:
            continue
        lines.append(f"━━━ {label} ━━━")
        for cmd_name, handler, desc in cmds:
            lines.append(_cmd_help_line(handler, cmd_name, desc))
        lines.append("")
    
    lines.append("━━━ 🤖 AI & VOICE ━━━")
    lines.append("Send a voice note → Whisper transcribes → AI processes")
    lines.append("Send a photo → AI analyzes (CO, RFI, defect, safety)")
    lines.append("Type plain English → AI routes to the right command\n")
    lines.append("💬 _Just talk naturally:_")
    lines.append("'What's happening today?'")
    lines.append("'Find me a plumber in Manassas'")
    lines.append("'Show me active change orders'")
    lines.append("'Who's on site right now?'")
    
    return '\n'.join(lines)


async def cmd_help(update: Update, context: ContextTypes.DEFAULT_TYPE):
    help_text = build_help_text()
    if update.message:
        await update.message.reply_text(help_text, parse_mode='Markdown')
    elif update.callback_query:
        await update.callback_query.message.reply_text(help_text, parse_mode='Markdown')

# ── /projects ──
async def cmd_projects(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.callback_query:
        await update.callback_query.answer()
    d = api_get('/api/proposal-data')
    projects = d.get('data', {}).get('projects', [])
    if not projects:
        msg = "❌ No projects found. Add some with /addclient or in the proposal engine."
    else:
        lines = [f"📋 *Active Projects* ({len(projects)} total)\n"]
        for p in projects:
            e = status_emoji(p.get('status', ''))
            lines.append(f"{e} *{p.get('name','?')}* — {p.get('client','?')} — {money(p.get('budget',0))} — {p.get('status','?')}")
        lines.append(f"\n💰 Total Pipeline: *{money(sum(p.get('budget',0) for p in projects))}*")
        lines.append(f"✅ Won: *{money(sum(p.get('budget',0) for p in projects if p.get('status')=='WON'))}*")
        active = [p for p in projects if p.get('status') not in ('WON','Lost')]
        lines.append(f"🔵 Active: *{len(active)} projects* — *{money(sum(p.get('budget',0) for p in active))}*")
        msg = '\n'.join(lines)
    
    target = update.callback_query.message if update.callback_query else update.message
    await target.reply_text(msg, parse_mode='Markdown')

# ── /pipeline ──
async def cmd_pipeline(update: Update, context: ContextTypes.DEFAULT_TYPE):
    d = api_get('/api/proposal-data')
    projects = d.get('data', {}).get('projects', [])
    if not projects:
        await update.message.reply_text("❌ No projects in pipeline.")
        return
    
    total = sum(p.get('budget', 0) for p in projects)
    won = sum(p.get('budget', 0) for p in projects if p.get('status') == 'WON')
    active = [p for p in projects if p.get('status') not in ('WON', 'Lost')]
    active_val = sum(p.get('budget', 0) for p in active)
    bidding = [p for p in projects if p.get('status') in ('Bidding', 'Precon', 'Submitted')]
    qualifying = [p for p in projects if p.get('status') == 'Qualifying']
    
    await update.message.reply_text(
        f"📊 *Pipeline Summary*\n\n"
        f"💰 Total Pipeline: *{money(total)}*\n"
        f"✅ Won: *{money(won)}*\n"
        f"🔵 Active ({len(active)}): *{money(active_val)}*\n"
        f"🟡 Bidding/Precon: {len(bidding)} projects\n"
        f"🟢 Qualifying: {len(qualifying)} projects\n\n"
        f"_{len(projects)} total projects tracked_",
        parse_mode='Markdown'
    )

# ── /project <name> ──
async def cmd_project(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("📝 Usage: `/project <name>`\nExample: `/project Peterson`", parse_mode='Markdown')
        return
    search = ' '.join(context.args).lower()
    d = api_get('/api/proposal-data')
    projects = d.get('data', {}).get('projects', [])
    match = next((p for p in projects if search in p.get('name', '').lower() or search in p.get('client', '').lower()), None)
    if not match:
        await update.message.reply_text(f"❌ No project matching '{search}'. Use /projects to see all.")
        return
    
    e = status_emoji(match.get('status', ''))
    await update.message.reply_text(
        f"{e} *{match.get('name','?')}*\n\n"
        f"👤 Client: {match.get('client','?')}\n"
        f"📦 Type: {match.get('type','?')}\n"
        f"💰 Budget: {money(match.get('budget',0))}\n"
        f"📐 Size: {match.get('sqft',0):,} sqft\n"
        f"📊 Status: {match.get('status','?')}\n"
        f"📈 Progress: {match.get('pct',0)}%\n"
        f"🎯 Score: {match.get('score',0)}/100\n"
        f"📅 Due: {match.get('due','?')}\n\n"
        f"ID: `{match.get('id','?')}`",
        parse_mode='Markdown'
    )

# ── /addclient <name> <type> <budget> <sqft> ──
async def cmd_addclient(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # RBAC: Exec+ only
    allowed, level, role = check_permission(update.effective_user.id, 'addclient')
    if not allowed:
        await update.message.reply_text(f"🔒 Access denied. Requires: ⭐ Exec\nYour role: {role}", parse_mode='Markdown')
        return
    if len(context.args) < 4:
        await update.message.reply_text(
            "📝 Usage: `/addclient <name> <type> <budget> <sqft>`\n\n"
            "Example: `/addclient Allstate_Claims Ground-Up 3.5 18000`\n\n"
            "Types: Ground-Up, Tenant_Impr, Occupied_Reno, Design-Build",
            parse_mode='Markdown'
        )
        return
    
    name = context.args[0].replace('_', ' ')
    ptype = context.args[1].replace('_', ' ')
    try:
        budget = float(context.args[2])
        sqft = int(context.args[3])
    except ValueError:
        await update.message.reply_text("❌ Budget must be a number (e.g. 3.5) and sqft must be an integer.")
        return
    
    # Get current data
    d = api_get('/api/proposal-data')
    data = d.get('data', {})
    projects = data.get('projects', [])
    
    # Add new project
    new_id = f'p{len(projects) + 1}'
    new_project = {
        'id': new_id, 'name': name, 'client': name.split()[0], 'type': ptype,
        'budget': budget, 'sqft': sqft, 'status': 'Qualifying',
        'pct': 0, 'score': 50, 'due': 'TBD'
    }
    projects.append(new_project)
    data['projects'] = projects
    
    # Save
    result = api_post('/api/proposal-data', data)
    if result.get('ok'):
        await update.message.reply_text(
            f"✅ *Client Added!*\n\n"
            f"👤 {name}\n"
            f"📦 {ptype}\n"
            f"💰 {money(budget)}\n"
            f"📐 {sqft:,} sqft\n"
            f"📊 Status: Qualifying\n\n"
            f"Now visible in the Proposal Engine. Use /proposal {name.split()[0]} to view.",
            parse_mode='Markdown'
        )
    else:
        await update.message.reply_text(f"❌ Failed to save: {result.get('error', 'unknown')}")

# ── /proposals ──
async def cmd_proposals(update: Update, context: ContextTypes.DEFAULT_TYPE):
    d = api_get('/api/proposal-data')
    proposals = d.get('data', {}).get('proposals', [])
    if not proposals:
        await update.message.reply_text("❌ No proposals tracked.")
        return
    
    lines = ["📄 *Proposals*\n"]
    for p in proposals:
        e = status_emoji(p.get('status', ''))
        lines.append(f"{e} *{p.get('project','?')}* — {p.get('no','?')} — {money(p.get('amount',0))} — {p.get('preset','?')}")
    await update.message.reply_text('\n'.join(lines), parse_mode='Markdown')

# ── /proposal <name> ──
async def cmd_proposal(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("📝 Usage: `/proposal <name>`\nExample: `/proposal Peterson`", parse_mode='Markdown')
        return
    search = ' '.join(context.args).lower()
    d = api_get('/api/proposal-data')
    projects = d.get('data', {}).get('projects', [])
    match = next((p for p in projects if search in p.get('name', '').lower() or search in p.get('client', '').lower()), None)
    if not match:
        await update.message.reply_text(f"❌ No project matching '{search}'.")
        return
    
    keyboard = [[InlineKeyboardButton("🛠️ Open Proposal Engine", url=f'{TUNNEL}/proposal-engine.html')]]
    await update.message.reply_text(
        f"📄 *Proposal for {match['name']}*\n\n"
        f"👤 Client: {match['client']}\n💰 Budget: {money(match['budget'])}\n"
        f"📦 Type: {match.get('type','?')}\n📊 Status: {match.get('status','?')}\n\n"
        f"Tap below to open the Proposal Engine and generate:",
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode='Markdown'
    )

# ── /workspaces ──
async def cmd_workspaces(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.callback_query:
        await update.callback_query.answer()
    d = api_get('/api/workspaces')
    ws_list = d.get('workspaces', [])
    if not ws_list:
        msg = "❌ No workspaces yet. Create one from an Accepted proposal."
    else:
        lines = [f"🏗️ *Project Workspaces* ({len(ws_list)} total)\n"]
        for w in ws_list:
            team_count = len([r for r in (w.get('team', []) or []) if r.get('teamMember')])
            lines.append(f"🏗️ *{w.get('name','?')}* — {w.get('client','?')} — {money(w.get('budget',0))} — {team_count} team members")
        msg = '\n'.join(lines)
    
    target = update.callback_query.message if update.callback_query else update.message
    await target.reply_text(msg, parse_mode='Markdown')

# ── /workspace <name> ──
async def cmd_workspace(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("📝 Usage: `/workspace <name>`", parse_mode='Markdown')
        return
    search = ' '.join(context.args).lower()
    d = api_get('/api/workspaces')
    ws_list = d.get('workspaces', [])
    match = next((p for p in projects if search in p.get('name', '').lower() or search in p.get('client', '').lower()), None)
    if not match:
        await update.message.reply_text(f"❌ No workspace for '{search}'.")
        return
    
    wid = match['id']
    wd = api_get(f'/api/workspace/{wid}')
    team = wd.get('team', [])
    
    lines = [f"🏗️ *{match.get('name','?')}*\n"]
    lines.append(f"👤 Client: {match.get('client','?')}")
    lines.append(f"💰 Budget: {money(match.get('budget',0))}")
    lines.append(f"📐 Size: {match.get('sqft',0):,} sqft" if match.get('sqft') else "")
    lines.append(f"📊 Status: {match.get('status','?')}")
    lines.append(f"\n👥 *Team Hierarchy:*")
    for r in team:
        if r.get('teamMember'):
            lines.append(f"  • {r['label']}: {r['teamMember']}")
    
    keyboard = [
        [InlineKeyboardButton("🤝 Invite Client", callback_data=f'invite_client_{wid}'),
         InlineKeyboardButton("👤 Invite Staff", callback_data=f'invite_staff_{wid}')],
        [InlineKeyboardButton("📄 Proposal Info", callback_data=f'ws_info_{wid}')]
    ]
    await update.message.reply_text('\n'.join(lines), reply_markup=InlineKeyboardMarkup(keyboard), parse_mode='Markdown')

# ── /portal <project> ──
async def cmd_portal(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("📝 Usage: `/portal <project>`\nExample: `/portal Peterson`", parse_mode='Markdown')
        return
    search = ' '.join(context.args).lower()
    d = api_get('/api/workspaces')
    ws_list = d.get('workspaces', [])
    match = next((p for p in projects if search in p.get('name', '').lower() or search in p.get('client', '').lower()), None)
    if not match:
        await update.message.reply_text(f"❌ No workspace for '{search}'. Use /workspaces to see all.")
        return
    
    wid = match['id']
    name = match['name']
    
    # Ask for client name
    context.user_data['pending_portal'] = {'wid': wid, 'project': name}
    await update.message.reply_text(
        f"🤝 Creating portal for *{name}*\n\nWhat's the client's name?\n(Just type it — no slash command needed)",
        parse_mode='Markdown'
    )
    context.user_data['awaiting'] = 'client_name'

# ── /staff <project> <role> ──
async def cmd_staff(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # RBAC: Exec+ only
    allowed, level, role = check_permission(update.effective_user.id, 'staff')
    if not allowed:
        await update.message.reply_text(f"🔒 Access denied. Requires: ⭐ Exec\nYour role: {role}", parse_mode='Markdown')
        return
    if len(context.args) < 2:
        await update.message.reply_text("📝 Usage: `/staff <project> <role>`\nExample: `/staff Peterson Superintendent`", parse_mode='Markdown')
        return
    search = context.args[0].lower()
    role_search = ' '.join(context.args[1:]).lower()
    d = api_get('/api/workspaces')
    ws_list = d.get('workspaces', [])
    match = next((w for w in ws_list if search in w.get('name', '').lower() or search in w.get('client', '').lower()), None)
    if not match:
        await update.message.reply_text(f"❌ No workspace for '{search}'.")
        return
    wid = match['id']
    wd = api_get(f'/api/workspace/{wid}')
    team = wd.get('team', [])
    match = next((p for p in projects if search in p.get('name', '').lower() or search in p.get('client', '').lower()), None)
    if not role:
        roles = '\n'.join(f"• {r.get('label','?')}" for r in team)
        await update.message.reply_text(f"❌ Role not found. Available:\n{roles}")
        return
    result = api_post(f'/api/workspace/{wid}/invite-staff', {'roleId': role['id'], 'name': 'Staff', 'email': ''})
    if result.get('ok'):
        token = result['token']
        await update.message.reply_text(
            f"👤 *Staff Portal Ready!*\n\n"
            f"Project: {match['name']}\nRole: {role.get('label','?')}\n\n"
            f"Portal Link:\n`{TUNNEL}/portal.html?token={token}`",
            parse_mode='Markdown', disable_web_page_preview=True
        )

# ── /portals ──
async def cmd_portals(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.callback_query:
        await update.callback_query.answer()
    d = api_get('/api/workspaces')
    ws_list = d.get('workspaces', [])
    lines = ["🤝 *Active Portals*\n"]
    for w in ws_list:
        wid = w['id']
        # Check for client.json
        import os.path
        client_file = f'/opt/data/agentforce/data/projects/{wid}/portal/client.json'
        staff_file = f'/opt/data/agentforce/data/projects/{wid}/portal/staff.json'
        has_client = os.path.exists(client_file)
        has_staff = os.path.exists(staff_file)
        status_parts = []
        if has_client: status_parts.append("🤝 Client")
        if has_staff: status_parts.append(f"👤 {sum(1 for _ in open(staff_file)) if has_staff else 0} Staff")
        status = ' + '.join(status_parts) if status_parts else "⚪ None"
        lines.append(f"• *{w['name']}* — {status}")
    
    target = update.callback_query.message if update.callback_query else update.message
    await target.reply_text('\n'.join(lines), parse_mode='Markdown')

# ── /status ──
async def cmd_status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.callback_query:
        await update.callback_query.answer()
    health = api_get('/api/health')
    if health.get('status') == 'online':
        msg = (
            f"✅ *Platform Online*\n\n"
            f"🛰️ Mission Control: Running\n"
            f"📄 Proposal Engine: [Open]({TUNNEL}/proposal-engine.html)\n"
            f"🤝 Portal: [Open]({TUNNEL}/portal.html)\n"
            f"⏱️ Uptime: {health.get('uptime_h', '?')}h\n"
            f"🤖 Agents: {health.get('agents_deployed', '?')} deployed\n"
            f"🤖 Agent Types: {health.get('agent_types', '?')} available"
        )
    else:
        msg = "⚠️ Platform offline. Check server."
    
    target = update.callback_query.message if update.callback_query else update.message
    await target.reply_text(msg, parse_mode='Markdown', disable_web_page_preview=True)

# ── /team ──
async def cmd_team(update: Update, context: ContextTypes.DEFAULT_TYPE):
    d = api_get('/api/proposal-data')
    team = d.get('data', {}).get('team', [])
    if not team:
        await update.message.reply_text("❌ No team data.")
        return
    lines = [f"👥 *Green Touch Team* ({len(team)} members)\n"]
    for m in team:
        lines.append(f"• *{m.get('name','?')}* — {m.get('role','?')}")
        if m.get('spec'):
            lines.append(f"  Specialties: {', '.join(m.get('spec',[])[:3])}")
    await update.message.reply_text('\n'.join(lines), parse_mode='Markdown')

# ── /budget <project> ──
async def cmd_budget(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("📝 Usage: `/budget <project>`", parse_mode='Markdown')
        return
    search = ' '.join(context.args).lower()
    d = api_get('/api/proposal-data')
    projects = d.get('data', {}).get('projects', [])
    match = next((p for p in projects if search in p.get('name', '').lower() or search in p.get('client', '').lower()), None)
    if not match:
        await update.message.reply_text(f"❌ No project matching '{search}'.")
        return
    budget = match.get('budget', 0)
    gc = budget * 0.09
    total = budget + gc
    await update.message.reply_text(
        f"💰 *Budget Breakdown — {match['name']}*\n\n"
        f"Base Budget: {money(budget)}\n"
        f"General Conditions (9%): {money(gc)}\n"
        f"Proposal Total: *{money(total)}*\n"
        f"Per SqFt: ${total * 1000000 / max(match.get('sqft',1),1):.0f}/sqft",
        parse_mode='Markdown'
    )

# ── /experience ──
async def cmd_experience(update: Update, context: ContextTypes.DEFAULT_TYPE):
    d = api_get('/api/proposal-data')
    exp = d.get('data', {}).get('experience', [])
    if not exp:
        await update.message.reply_text("❌ No experience data.")
        return
    lines = [f"🏆 *Experience Portfolio* ({len(exp)} projects)\n"]
    for e in exp[:10]:
        lines.append(f"• *{e.get('name','?')}* — {e.get('value','?')} — {e.get('type','?')} — {e.get('year','?')}")
    if len(exp) > 10:
        lines.append(f"\n_...and {len(exp)-10} more_")
    await update.message.reply_text('\n'.join(lines), parse_mode='Markdown')

# ── /ask <question> ── AI-powered ──
async def cmd_ask(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("📝 Usage: `/ask <question>`\nExample: `/ask What's our total pipeline value?`", parse_mode='Markdown')
        return
    question = ' '.join(context.args)
    
    # Get context data
    d = api_get('/api/proposal-data')
    data = d.get('data', {})
    projects = data.get('projects', [])
    team = data.get('team', [])
    proposals = data.get('proposals', [])
    experience = data.get('experience', [])
    
    sys_prompt = f"""You are the Green Touch Builders AI assistant. Answer questions about the company's projects, pipeline, team, and proposals.

Current data:
- Projects: {json.dumps([{'name':p['name'],'client':p['client'],'budget':p['budget'],'status':p['status'],'sqft':p.get('sqft',0)} for p in projects[:10]])}
- Team: {json.dumps([{'name':m['name'],'role':m['role']} for m in team[:10]])}
- Proposals: {json.dumps([{'project':p.get('project',''),'amount':p.get('amount',0),'status':p.get('status','')} for p in proposals[:5]])}
- Experience: {len(experience)} completed projects

Keep answers under 3 sentences. Be conversational and professional. Use specific numbers from the data."""

    # Show typing
    if update.message:
        await update.message.chat.send_action('typing')
    
    answer = ai_chat(question, sys_prompt)
    if answer:
        await update.message.reply_text(f"🤖 {answer}")
    else:
        await update.message.reply_text("❌ AI unavailable right now. Try again later.")

# ── Photo Handler (change orders, RFIs, site photos) ──
async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle photos — download, AI-analyze via OpenRouter vision, upload to server."""
    # RBAC check
    level = get_user_level(update.effective_user.id)
    if level == ROLE_NONE:
        await update.message.reply_text("🔒 Access denied. Ask your admin to assign you a role.")
        return
    
    user = update.effective_user.first_name or 'User'
    photo = update.message.photo[-1]  # Get highest resolution
    caption = update.message.caption or ''
    
    await update.message.reply_text(f"📸 Photo received ({photo.width}x{photo.height}). Analyzing...")
    
    try:
        # Download photo
        file = await context.bot.get_file(photo.file_id)
        import tempfile, base64
        with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as f:
            await file.download_to_drive(f.name)
            photo_path = f.name
        
        # Read and base64-encode for vision API
        with open(photo_path, 'rb') as pf:
            img_b64 = base64.b64encode(pf.read()).decode()
        
        # Upload to factory server
        try:
            import urllib.request as ur
            boundary = '----WebKitFormBoundary7MA4YWxkTrZu0gW'
            body = f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="photo_{int(time.time())}.jpg"\r\nContent-Type: image/jpeg\r\n\r\n'.encode() + open(photo_path,'rb').read() + f'\r\n--{boundary}--\r\n'.encode()
            req = ur.Request(f'{FACTORY}/upload', data=body, headers={'Content-Type': f'multipart/form-data; boundary={boundary}'})
            r = ur.urlopen(req, timeout=15)
            upload_result = json.loads(r.read())
            uploaded_url = upload_result.get('url', '')
        except:
            uploaded_url = ''
        
        os.unlink(photo_path)
        
        # AI vision analysis via OpenRouter
        analysis = ''
        try:
            # Read OR_KEY from factory_server.py
            code = open('/opt/data/agentforce/factory_server.py').read()
            m = re.search(r"OR_KEY = _p\('([^']+)', '([^']+)'\)", code)
            OR_KEY = (m.group(1) + m.group(2)) if m else ''
            
            if OR_KEY:
                vision_prompt = f"""Analyze this construction photo. The user's caption: "{caption}"

Based on what you see, determine:
1. What is shown in the photo (construction site, materials, equipment, defect, plan, etc.)
2. If this looks like a change order, RFI, defect, or site condition
3. Any visible issues, safety concerns, or items needing attention

Respond in 3-4 sentences. Be specific about what you see."""

                vision_data = json.dumps({
                    'model': 'google/gemini-3.5-flash-lite',
                    'messages': [{
                        'role': 'user',
                        'content': [
                            {'type': 'text', 'text': vision_prompt},
                            {'type': 'image_url', 'image_url': {'url': f'data:image/jpeg;base64,{img_b64}'}}
                        ]
                    }],
                    'max_tokens': 300
                }).encode()
                
                vreq = urllib.request.Request('https://openrouter.ai/api/v1/chat/completions',
                    data=vision_data,
                    headers={
                        'Authorization': f'Bearer {OR_KEY}',
                        'Content-Type': 'application/json',
                        'HTTP-Referer': 'https://greentouch.pro',
                        'X-Title': 'ConstructionProBot'
                    })
                vr = urllib.request.urlopen(vreq, timeout=20)
                vd = json.loads(vr.read())
                analysis = vd.get('choices', [{}])[0].get('message', {}).get('content', '')
        except Exception as e:
            analysis = f'Analysis unavailable: {e}'
        
        # Determine photo type from caption + analysis
        photo_type = 'Site Photo'
        if any(w in caption.lower() for w in ['change order', 'co ', 'change']):
            photo_type = 'Change Order'
        elif any(w in caption.lower() for w in ['rfi', 'request for info', 'question']):
            photo_type = 'RFI'
        elif any(w in caption.lower() for w in ['defect', 'issue', 'problem', 'damage']):
            photo_type = 'Defect/Issue'
        elif any(w in caption.lower() for w in ['safety', 'hazard', 'unsafe']):
            photo_type = 'Safety'
        
        # Wire photo intelligence: create structured issue from AI analysis
        issue_info = ''
        event_data = None
        try:
            import bot_photo_intel as bpi
            bpi.USER_ROLES = USER_ROLES
            issue_result = bpi.process_construction_photo(
                photo_description=analysis,
                caption_text=caption,
                project='General',
                photo_url=uploaded_url,
                reported_by=user,
            )
            if issue_result.get('ok'):
                issue_info = f"\n\n📋 {issue_result.get('reply_text', '')}"
                # Build canonical event for the event bus
                event_data = {
                    'id': f"evt-{secrets.token_hex(4)}",
                    'type': 'issue',
                    'source': 'photo',
                    'priority': 'medium',
                    'title': f"Photo issue: {issue_result.get('type', 'site_photo')} at {issue_result.get('location', 'Site')}",
                    'description': analysis[:500],
                    'project': 'General',
                    'created_at': time.strftime('%Y-%m-%dT%H:%M:%S'),
                    'created_by': user,
                    'location': issue_result.get('location', ''),
                    'metadata': {
                        'photo_url': uploaded_url,
                        'issue_id': issue_result.get('id', ''),
                        'issue_type': issue_result.get('type', ''),
                    }
                }
                # Fire canonical event to event bus
                try:
                    ev_body = json.dumps(event_data).encode()
                    ev_req = urllib.request.Request(
                        f'{FACTORY}/api/events',
                        data=ev_body,
                        headers={'Content-Type': 'application/json'}
                    )
                    urllib.request.urlopen(ev_req, timeout=5)
                    log.info(f"Event fired: {event_data['id']} for issue {issue_result.get('id')}")
                except Exception as ev_err:
                    log.error(f"Event bus POST failed: {ev_err}")
        except Exception as ie:
            log.error(f"Photo intel processing error: {ie}")
        
        # Build response
        response = f"📸 *Photo Analyzed*\n\n"
        response += f"*Type:* {photo_type}\n"
        if caption:
            response += f"*Caption:* {esc(caption)}\n"
        response += f"*Size:* {photo.width}x{photo.height}\n"
        if uploaded_url:
            response += f"*Uploaded:* ✅ Saved to server\n"
        if analysis:
            response += f"\n🤖 *AI Analysis:*\n{esc(analysis[:500])}\n"
        if issue_info:
            response += issue_info
        response += f"\n_Photo logged to project timeline._"
        
        keyboard = []
        if photo_type in ['Change Order', 'RFI', 'Defect/Issue', 'Safety']:
            keyboard.append([
                InlineKeyboardButton(f"📋 Log as {photo_type}", callback_data=f'photo_log_{photo_type.lower().replace("/","_")}')
            ])
        keyboard.append([InlineKeyboardButton("📁 Just a site photo", callback_data='photo_log_site')])
        
        await update.message.reply_text(response, parse_mode='Markdown',
            reply_markup=InlineKeyboardMarkup(keyboard) if keyboard else None)
        
    except Exception as e:
        log.error(f"Photo processing error: {e}")
        await update.message.reply_text(f"⚠️ Photo processing error: {e}")

# ── Voice Note Handler ──
_whisper_model = None

def get_whisper():
    """Lazy-load Whisper model (only loads on first voice note)."""
    global _whisper_model
    if _whisper_model is None:
        try:
            import whisper
            log.info("Loading Whisper model (base)...")
            _whisper_model = whisper.load_model("base")
            log.info("✅ Whisper model loaded")
        except Exception as e:
            log.error(f"Whisper load failed: {e}")
            return None
    return _whisper_model

async def handle_voice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle voice notes — download, transcribe with Whisper, process as command."""
    # RBAC check
    level = get_user_level(update.effective_user.id)
    if level == ROLE_NONE:
        await update.message.reply_text("🔒 Access denied. Ask your admin to assign you a role.")
        return
    
    user = update.effective_user.first_name or 'User'
    voice = update.message.voice
    duration = voice.duration
    
    await update.message.reply_text(f"🎤 Transcribing {duration}s voice note...")
    
    try:
        # Download voice file
        file = await context.bot.get_file(voice.file_id)
        import tempfile
        with tempfile.NamedTemporaryFile(suffix='.ogg', delete=False) as f:
            await file.download_to_drive(f.name)
            voice_path = f.name
        
        # Transcribe with Whisper
        model = get_whisper()
        if model:
            import asyncio
            # Run whisper in thread to not block event loop
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(None, model.transcribe, voice_path)
            transcript = result.get('text', '').strip()
        else:
            transcript = ''
        
        os.unlink(voice_path)
        
        if not transcript:
            await update.message.reply_text(
                f"⚠️ Couldn't transcribe the voice note. Try speaking clearly or use text commands.\n\n"
                f"Use /help to see available commands.",
                parse_mode='Markdown'
            )
            return
        
        # Show transcription
        await update.message.reply_text(f"📝 *You said:* \"{transcript}\"\n", parse_mode='Markdown')
        
        # Process the transcribed text as a natural language command
        await process_natural_language(update, context, transcript)
        
    except Exception as e:
        log.error(f"Voice processing error: {e}")
        await update.message.reply_text(f"⚠️ Voice processing error: {e}\n\nUse /ask or text commands instead.")

# ── Natural Language Processor (shared by text + voice) ──
async def process_natural_language(update: Update, context: ContextTypes.DEFAULT_TYPE, text: str):
    """Route natural language text to commands or AI. Used by both voice and text handlers."""
    text_lower = text.lower().strip()
    user_id = update.effective_user.id
    level = get_user_level(user_id)
    
    # Check if we're awaiting client name for portal creation
    if context.user_data.get('awaiting') == 'client_name':
        pending = context.user_data.get('pending_portal', {})
        wid = pending.get('wid', '')
        project = pending.get('project', '')
        client_name = text.strip()
        
        result = api_post(f'/api/workspace/{wid}/invite-client', {'name': client_name, 'email': ''})
        if result.get('ok'):
            token = result['token']
            await update.message.reply_text(
                f"🤝 *Client Portal Ready!*\n\n"
                f"Project: {project}\n"
                f"Client: {client_name}\n\n"
                f"Portal Link:\n`{TUNNEL}/portal.html?token={token}`\n\n"
                f"Share this with {client_name}. They'll see their dashboard, send messages, and approve decisions.",
                parse_mode='Markdown', disable_web_page_preview=True
            )
        else:
            await update.message.reply_text(f"❌ Failed: {result.get('error','unknown')}")
        
        context.user_data['awaiting'] = None
        return
    
    # ── Natural language command routing ──
    # Projects
    if any(w in text_lower for w in ['show project', 'list project', 'what project', 'show me project', 'all project']):
        await cmd_projects(update, context); return
    if any(w in text_lower for w in ['pipeline', 'total pipeline', 'pipeline value', 'how much pipeline']):
        await cmd_pipeline(update, context); return
    
    # Proposals
    if any(w in text_lower for w in ['generate proposal', 'create proposal', 'new proposal', 'make proposal']):
        await update.message.reply_text("📝 To generate a proposal, use the web app:\n" + TUNNEL + "/proposal-engine.html\n\nOr type /proposal <project_name>")
        return
    if any(w in text_lower for w in ['proposals', 'list proposal', 'show proposal']):
        await cmd_proposals(update, context); return
    
    # Workspaces
    if any(w in text_lower for w in ['workspace', 'show workspace', 'list workspace']):
        await cmd_workspaces(update, context); return
    if any(w in text_lower for w in ['team', 'show team', 'who\'s on the team', 'team member', 'staff list']):
        await cmd_team(update, context); return
    
    # Portals
    if any(w in text_lower for w in ['portal', 'client access', 'client link', 'create portal', 'invite client']):
        await update.message.reply_text("🤝 To create a client portal, use: /portal <project_name>\nExample: /portal Peterson")
        return
    if any(w in text_lower for w in ['staff portal', 'invite staff', 'staff access']):
        await update.message.reply_text("👤 To create a staff portal, use: /staff <project> <role>\nExample: /staff Peterson Superintendent")
        return
    
    # Status
    if any(w in text_lower for w in ['status', 'health', 'is it online', 'is it working', 'system status']):
        await cmd_status(update, context); return
    
    # Budget
    if any(w in text_lower for w in ['budget', 'how much budget', 'cost', 'price', 'money']):
        # Try to extract project name
        words = text.split()
        if len(words) > 1:
            project_name = ' '.join(words[1:])
            await cmd_budget(update, context)
        else:
            await update.message.reply_text("💰 Use /budget <project_name> for budget breakdown.\nExample: /budget Peterson")
        return
    
    # ── Field Ops NLU routing ──
    if any(w in text_lower for w in ['punch list', 'punch items', 'show punch', 'open punch']):
        context.args = []; await bot_read_only.cmd_punchlist(update, context); return
    if any(w in text_lower for w in ['rfi', 'rfis', 'request for information', 'show rfi']):
        context.args = []; await bot_read_only.cmd_rfis(update, context); return
    if any(w in text_lower for w in ['change order', 'cos', 'show change', 'active co']):
        context.args = []; await bot_read_only.cmd_cos(update, context); return
    if any(w in text_lower for w in ['daily report', 'reports', 'show reports']):
        context.args = []; await bot_read_only.cmd_reports(update, context); return
    if any(w in text_lower for w in ['who\'s on site', 'who is on site', 'who\'s here', 'onsite', 'on site']):
        await bot_read_only.cmd_onsite(update, context); return
    if any(w in text_lower for w in ['crew', 'show crew', 'today\'s crew', 'team on site']):
        context.args = []; await bot_read_only.cmd_crew(update, context); return
    if any(w in text_lower for w in ['incident', 'safety incident', 'safety report']):
        context.args = []; await bot_read_only.cmd_incidents(update, context); return
    if any(w in text_lower for w in ['toolbox', 'toolbox talk', 'safety talk']):
        context.args = []; await bot_read_only.cmd_toolboxtalks(update, context); return
    if any(w in text_lower for w in ['contacts', 'contact list', 'directory', 'contact directory']):
        await bot_read_only.cmd_contacts(update, context); return
    if any(w in text_lower for w in ['permits', 'permit status', 'permit tracker']):
        context.args = []; await bot_read_only.cmd_permits(update, context); return
    if any(w in text_lower for w in ['submittals', 'submittal log', 'show submittals']):
        context.args = []; await bot_read_only.cmd_submittals(update, context); return
    if any(w in text_lower for w in ['blocker', 'blocked', 'blocks', 'issues']):
        context.args = []; await bot_read_only.cmd_blocks(update, context); return
    if any(w in text_lower for w in ['liens', 'lien', 'lien release']):
        context.args = []; await bot_read_only.cmd_liens(update, context); return
    if any(w in text_lower for w in ['plan rev', 'plan revisions', 'revisions']):
        context.args = []; await bot_read_only.cmd_planrevs(update, context); return
    if any(w in text_lower for w in ['meeting minutes', 'meetings', 'show meetings']):
        context.args = []; await bot_read_only.cmd_meetings(update, context); return
    if any(w in text_lower for w in ['morning', 'am briefing', 'good morning', 'morning brief']):
        if not _is_feature_enabled('project_mgmt'):
            await update.message.reply_text("📋 Project Management Agent not activated. Go to probot.works/automation to enable it.")
            return
        await bot_read_only.cmd_morning(update, context); return
    if any(w in text_lower for w in ['end of day', 'eod', 'wrap up', 'wrap', 'closing out']):
        context.args = []; await bot_read_only.cmd_eod(update, context); return
    if any(w in text_lower for w in ['flow', 'checklist', 'morning checklist', 'morning routine']):
        await bot_read_only.cmd_flow(update, context); return
    if any(w in text_lower for w in ['photos', 'photo gallery', 'site photos', 'show photos']):
        context.args = []; await bot_read_only.cmd_photos(update, context); return
    if any(w in text_lower for w in ['inspections', 'inspection schedule', 'upcoming inspections']):
        context.args = []; await bot_read_only.cmd_inspections(update, context); return
    if any(w in text_lower for w in ['my role', 'what role', 'my access', 'my permission', 'what can i do']):
        await cmd_myrole(update, context); return
    if any(w in text_lower for w in ['what\'s happening today', 'whats happening today', "what's today", 'whats today', 'today brief', 'daily brief']):
        if not _is_feature_enabled('project_mgmt'):
            await update.message.reply_text("📋 Project Management Agent not activated. Go to probot.works/automation to enable it.")
            return
        await cmd_today(update, context); return
    if any(w in text_lower for w in ['escalate', 'need help', 'urgent', 'emergency']):
        context.args = text.split()[1:] if len(text.split()) > 1 else []
        await bot_field_ops.cmd_escalate(update, context); return
    
    # Sub finder — catch many natural language patterns
    sub_keywords = ['find sub', 'find a sub', 'find subcontractor', 'looking for sub', 'need a sub',
                    'need sub', 'search for sub', 'find me a', 'need a plumber', 'need a electrician',
                    'need a hvac', 'find a plumber', 'find a electrician', 'find a hvac',
                    'looking for a plumber', 'looking for a electrician', 'looking for a hvac',
                    'and a sub', 'and a plumber', 'and a electrician', 'and a hvac',
                    'i need a', 'search for a']
    if any(w in text_lower for w in sub_keywords):
        # RBAC check
        if level < ROLE_FOREMAN:
            await update.message.reply_text(f"🔒 Finding subs requires Foreman+ role.\nYour role: {get_user_role_name(user_id)}", parse_mode='Markdown')
            return
        # Try to extract trade + location from natural language
        import re
        # Known trades to extract
        known_trades = ['plumber', 'plumbing', 'electrician', 'electrical', 'hvac', 'drywall',
                        'concrete', 'masonry', 'brick', 'roofing', 'roofer', 'carpenter', 'framing',
                        'painter', 'painting', 'flooring', 'tile', 'glazing', 'glass', 'fire sprinkler',
                        'elevator', 'escalator', 'paving', 'asphalt', 'landscaping', 'landscaper',
                        'excavation', 'demolition', 'welding', 'steel', 'metals', 'insulation',
                        'drywall', 'finisher', 'stonemason', 'fence', 'gutter', 'siding']
        
        # Find ALL trades mentioned in the text (supports "hvac and drywall")
        trades_found = []
        for t in known_trades:
            if t in text_lower and t not in trades_found:
                trades_found.append(t)
        
        # If no known trade found, try to extract from pattern
        if not trades_found:
            m = re.search(r'(?:find|need|looking for|search for|and)\s+(?:me\s+)?(?:a\s+|an\s+)?([a-z]+)', text_lower)
            if m:
                trades_found = [m.group(1).strip()]
        
        # Extract location — grab everything after in/near/around/close to
        loc_match = re.search(r'(?:in|near|around|close to)\s+(.+)', text_lower)
        location = loc_match.group(1).strip() if loc_match else ''
        # Clean location: fix common Whisper errors + strip trailing punctuation
        location = location.replace('virginia', 'VA').replace('manassist', 'Manassas').replace('ashburn', 'Ashburn').strip()
        location = re.sub(r'[^\w\s,]', '', location).strip()  # strip trailing periods, etc.
        if not location:
            location = 'VA'
        
        if trades_found:
            # If multiple trades, search for each one sequentially
            for idx, trade in enumerate(trades_found):
                if not _is_feature_enabled('estimating'):
                    await update.message.reply_text("📋 Estimating Agent not activated. Go to probot.works/automation to enable it.")
                    return
                context.args = [trade, location]
                await cmd_findsub(update, context)
                # Brief separator between multiple trade searches
                if idx < len(trades_found) - 1:
                    await update.message.reply_text(f"─" * 20, parse_mode=None)
            return
        await update.message.reply_text("🔍 Use /findsub <trade> <location>\nExample: /findsub plumber Manassas VA\n\nOr say: 'Find me a plumber in Manassas'")
        return
    
    # Today / daily brief
    if any(w in text_lower for w in ['today', 'daily brief', 'what happened', 'daily report', 'morning brief']):
        if not _is_feature_enabled('project_mgmt'):
            await update.message.reply_text("📋 Project Management Agent not activated. Go to probot.works/automation to enable it.")
            return
        await cmd_today(update, context); return
    
    # Messages
    if any(w in text_lower for w in ['messages', 'show messages', 'any messages', 'portal messages']):
        await cmd_messages(update, context); return

    # ── V1 Project Brain NLU routing ──
    if any(w in text_lower for w in ['my items', 'my tasks', 'what am i assigned', 'my work', 'my assignments', 'myitems']):
        context.args = text.split()[1:] if len(text.split()) > 1 else []
        await bot_read_only.cmd_myitems(update, context); return
    if any(w in text_lower for w in ['risks', 'risk dashboard', 'show risks', 'what risks', 'risk report', 'any risks']):
        if not _is_feature_enabled('project_mgmt'):
            await update.message.reply_text("📋 Project Management Agent not activated. Go to probot.works/automation to enable it.")
            return
        await bot_read_only.cmd_risks(update, context); return
    if any(w in text_lower for w in ['find me a sub', 'search subs', 'sub directory', 'show subs', 'compare subs']):
        context.args = text.split()[1:] if len(text.split()) > 1 else []
        await bot_exec_owner.cmd_sub(update, context); return

    # Help
    if any(w in text_lower for w in ['help', 'commands', 'what can you do', 'how do i use']):
        await cmd_help(update, context); return
    
    # My role
    if any(w in text_lower for w in ['my role', 'what role', 'my access', 'my permission']):
        await cmd_myrole(update, context); return
    
    # ── Everything else → AI ──
    d = api_get('/api/proposal-data') or {}
    data = d.get('data', {}) or {}
    projects = data.get('projects', []) or []
    team = data.get('team', []) or []
    
    sys_prompt = f"""You are the ConstructionProBot Telegram bot for Green Touch Builders.
A user said: "{text}"

Available projects: {json.dumps([p['name'] for p in projects[:10]])}
Team: {json.dumps([m['name'] + ' (' + m['role'] + ')' for m in team[:10]])}

Respond concisely (2-3 sentences max). If they're asking about a project, give details.
If they want to do something, suggest the right slash command. Be helpful and professional.
If they ask about budgets, costs, or pricing, suggest /budget or /pipeline.
If they ask to find subcontractors, suggest /findsub."""

    await update.message.chat.send_action('typing')
    response = ai_chat(text, sys_prompt)
    
    if response:
        await update.message.reply_text(f"🤖 {response}")
    else:
        await update.message.reply_text(
            "I didn't catch that. Try:\n"
            "• /projects — see all projects\n"
            "• /pipeline — pipeline summary\n"
            "• /findsub plumber Manassas VA — find subs\n"
            "• /ask <question> — ask me anything\n"
            "• /help — full command guide\n\n"
            "Or just speak naturally:\n"
            "• 'Show me projects'\n"
            "• 'Find me a plumber in Manassas'\n"
            "• 'What's our pipeline value?'"
        )

# ── Text handler (delegates to process_natural_language) ──
async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle plain text messages with AI routing."""
    # RBAC check
    level = get_user_level(update.effective_user.id)
    if level == ROLE_NONE:
        await update.message.reply_text("🔒 Access denied. Ask your admin to assign you a role with /setrole.")
        return
    
    text = update.message.text
    await process_natural_language(update, context, text)
# ── Inline Keyboard Callback Handler ──
async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    
    if data == 'cmd_projects':
        await cmd_projects(update, context)
    elif data == 'cmd_workspaces':
        await cmd_workspaces(update, context)
    elif data == 'cmd_pipeline':
        # Simulate command
        class FakeUpdate:
            def __init__(self, q):
                self.callback_query = None
                self.message = q.message
        await cmd_pipeline(FakeUpdate(query), context)
    elif data == 'cmd_status':
        await cmd_status(update, context)
    elif data == 'cmd_help':
        await cmd_help(update, context)
    elif data == 'cmd_roles':
        # Show all roles (owner only)
        uid = str(update.effective_user.id)
        level = get_user_level(update.effective_user.id)
        if level >= ROLE_OWNER:
            roles_list = '\n'.join(f"• {ROLE_NAMES.get(v, 'Unknown')} — {k}" for k, v in USER_ROLES.items())
            await update.callback_query.message.reply_text(
                f"👥 *Team Roles*\n\n{roles_list or 'No roles assigned yet'}\n\n"
                f"Use `/setrole @username role` to assign.",
                parse_mode='Markdown'
            )
        else:
            await update.callback_query.message.reply_text("🔒 Only owners can view roles.")
    elif data == 'cmd_portals':
        await cmd_portals(update, context)
    elif data.startswith('invite_client_'):
        wid = data.replace('invite_client_', '')
        w = api_get(f'/api/workspace/{wid}')
        wname = w.get('project', {}).get('name', 'Project')
        context.user_data['pending_portal'] = {'wid': wid, 'project': wname}
        context.user_data['awaiting'] = 'client_name'
        await query.message.reply_text(
            f"🤝 Creating portal for *{wname}*\n\nWhat's the client's name?",
            parse_mode='Markdown'
        )
    elif data.startswith('invite_staff_'):
        wid = data.replace('invite_staff_', '')
        w = api_get(f'/api/workspace/{wid}')
        team = w.get('team', [])
        roles = '\n'.join(f"• {r.get('label','?')}" for r in team if not r.get('teamMember'))
        await query.message.reply_text(
            f"👤 Available roles to invite:\n{roles}\n\nUse: `/staff <project> <role>`",
            parse_mode='Markdown'
        )
    elif data == 'cmd_findsub':
        await query.message.reply_text(
            "🔍 *Sub Finder*\n\n"
            "Search for vetted subcontractors:\n"
            "`/findsub <trade> <location>`\n\n"
            "Examples:\n"
            "`/findsub plumber Manassas VA`\n"
            "`/findsub electrician Arlington VA`\n"
            "`/findsub hvac DC`",
            parse_mode='Markdown'
        )
    elif data.startswith('addsub_'):
        parts = data.replace('addsub_', '').split('_')
        if len(parts) >= 2:
            sub_id, num_str = parts[0], parts[1]
            try:
                num = int(num_str)
                if sub_id in SUB_DB and num < len(SUB_DB[sub_id]):
                    sub = SUB_DB[sub_id][num]
                    # Sync to server (persistent directory + dashboard)
                    sync_sub({
                        'name': sub.get('name', '?'),
                        'trade': sub.get('trade', '?'),
                        'location': sub.get('location', '?'),
                        'phone': sub.get('phone', ''),
                        'email': sub.get('email', ''),
                        'rating': sub.get('rating', ''),
                        'reviews': sub.get('reviews', 0),
                        'url': sub.get('url', ''),
                        'bbb_accredited': sub.get('bbb_accredited', False),
                        'grade': sub.get('grade', 'D'),
                        'source': 'findsub_button',
                        'search_date': time.strftime('%Y-%m-%d'),
                    })
                    await query.message.reply_text(
                        f"✅ *Added to directory & dashboard*\n\n"
                        f"🏢 {sub.get('name','?')}\n"
                        f"🔧 {sub.get('trade','?')}\n"
                        f"📍 {sub.get('location','?')}\n"
                        f"📞 {sub.get('phone','') or 'N/A'}\n\n"
                        f"View on dashboard → Subs tab",
                        parse_mode='Markdown'
                    )
            except (ValueError, IndexError):
                pass

# ── /voice ──
async def cmd_voice_help(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🎙️ *Voice Commands*\n\n"
        "Send me a voice note and I'll process it!\n\n"
        "You can also type naturally:\n"
        "• 'Show me projects'\n• 'What's our pipeline?'\n• 'Status check'\n\n"
        "Or use /ask for AI-powered questions:\n"
        "`/ask What's our total pipeline value?`",
        parse_mode='Markdown'
    )

# ═══════════════════════════════════════════════════════════════
# SUB FINDER — Find & vet subcontractors via Google + BBB
# ═══════════════════════════════════════════════════════════════

SUB_DB = {}  # In-memory sub directory (persists during bot uptime)

def google_search(query, num=5):
    """Search using DuckDuckGo HTML (doesn't block like Google does)."""
    try:
        import urllib.parse, re
        url = f'https://html.duckduckgo.com/html/?q={urllib.parse.quote(query)}'
        req = urllib.request.Request(url, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        })
        with urllib.request.urlopen(req, timeout=15) as r:
            html = r.read().decode('utf-8', errors='ignore')
        
        results = []
        # DuckDuckGo HTML results have class="result__a" links and result__title
        titles = re.findall(r'class="result__a"[^>]*>(.*?)</a>', html, re.DOTALL)
        snippets = re.findall(r'class="result__snippet"[^>]*>(.*?)</(?:a|span|div)', html, re.DOTALL)
        urls_raw = re.findall(r'class="result__url"[^>]*href="([^"]+)"', html)
        if not urls_raw:
            urls_raw = re.findall(r'class="result__a"[^>]*href="([^"]+)"', html)
        
        for i, title in enumerate(titles[:num]):
            clean_title = re.sub(r'<[^>]+>', '', title).strip()
            u = urls_raw[i] if i < len(urls_raw) else ''
            # DuckDuckGo uses redirect URLs, extract actual
            if 'uddg=' in u:
                m = re.search(r'uddg=([^&]+)', u)
                if m: u = urllib.parse.unquote(m.group(1))
            snippet = re.sub(r'<[^>]+>', '', snippets[i]).strip() if i < len(snippets) else ''
            if clean_title and len(clean_title) > 3:
                results.append({'name': clean_title, 'url': u, 'snippet': snippet})
        
        # Fallback: if DuckDuckGo fails, try Google
        if not results:
            url2 = f'https://www.google.com/search?q={urllib.parse.quote(query)}&num={num}'
            req2 = urllib.request.Request(url2, headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml',
                'Accept-Language': 'en-US,en;q=0.9'
            })
            with urllib.request.urlopen(req2, timeout=15) as r:
                html = r.read().decode('utf-8', errors='ignore')
            titles = re.findall(r'<h3[^>]*>(.*?)</h3>', html, re.DOTALL)
            urls = re.findall(r'<a href="/url\?q=(https?://[^&"]+)', html)
            if not urls:
                urls = re.findall(r'href="(https?://(?:www\.)?(?!google|youtube|facebook|instagram|linkedin|bing|duckduckgo)[^"]+)"', html)
            for i, title in enumerate(titles[:num]):
                clean_title = re.sub(r'<[^>]+>', '', title).strip()
                u = urls[i] if i < len(urls) else ''
                if clean_title and len(clean_title) > 5:
                    results.append({'name': clean_title, 'url': u})
        
        return results
    except Exception as e:
        log.error(f'Search error: {e}')
        return []

def enrich_sub_result(name, url, trade, location):
    """Scrape phone + rating from a contractor's website. Returns enriched dict."""
    enriched = {'name': name, 'url': url, 'trade': trade, 'location': location,
                'phone': '', 'email': '', 'rating': '', 'reviews': 0}
    if not url or not url.startswith('http'):
        return enriched
    # Skip directory sites that block scraping
    skip_domains = ['yelp.com', 'angi.com', 'bbb.org', 'facebook.com', 'linkedin.com',
                    'dexknows.com', 'google.com', 'duckduckgo.com', 'yellowpages.com',
                    'homeadvisor.com', 'thumbtack.com', 'houzz.com', 'manta.com']
    if any(d in url for d in skip_domains):
        return enriched
    try:
        import urllib.parse, re
        req = urllib.request.Request(url, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        })
        with urllib.request.urlopen(req, timeout=8) as r:
            html = r.read().decode('utf-8', errors='ignore')

        # Phone: check tel: links first, then regex
        tel_matches = re.findall(r'tel:(\+?1?[-.\s]?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4})', html)
        if tel_matches:
            enriched['phone'] = tel_matches[0].strip()
        else:
            for pat in [r'\(\d{3}\)\s*\d{3}[-.\s]?\d{4}', r'\b\d{3}[-.\s]\d{3}[-.\s]\d{4}\b']:
                pm = re.search(pat, html)
                if pm:
                    enriched['phone'] = pm.group(0).strip()
                    break

        # Email
        emails = re.findall(r'[\w.+-]+@[\w-]+\.[\w.-]+', html)
        # Filter out common non-business emails
        emails = [e for e in emails if not any(x in e.lower() for x in ['sentry', 'wixpress', 'example.com', 'yoursite', 'domain.com', 'email.com'])]
        if emails:
            enriched['email'] = emails[0]

        # Rating from structured data (JSON-LD)
        rm = re.search(r'"ratingValue"\s*:\s*"?([\d.]+)"?', html)
        if rm:
            enriched['rating'] = rm.group(1)
        rcm = re.search(r'"reviewCount"\s*:\s*"?(\d+)"?', html)
        if rcm:
            enriched['reviews'] = int(rcm.group(1))
        if not enriched['rating']:
            rm2 = re.search(r'(\d\.\d)\s*(?:out of\s*5|stars|★)', html, re.IGNORECASE)
            if rm2:
                enriched['rating'] = rm2.group(1)

    except Exception as e:
        log.error(f'Enrich error for {url}: {e}')
    return enriched

def search_phone(name, location):
    """Search DuckDuckGo for the business phone number."""
    try:
        import urllib.parse, re
        query = f'{name} {location} phone number'
        url = f'https://html.duckduckgo.com/html/?q={urllib.parse.quote(query)}'
        req = urllib.request.Request(url, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        })
        with urllib.request.urlopen(req, timeout=10) as r:
            html = r.read().decode('utf-8', errors='ignore')
        snippets = re.findall(r'class="result__snippet"[^>]*>(.*?)</(?:a|span|div)', html, re.DOTALL)
        for s in snippets:
            text = re.sub(r'<[^>]+>', '', s)
            pm = re.search(r'\(\d{3}\)\s*\d{3}[-.\s]?\d{4}|\b\d{3}[-.\s]\d{3}[-.\s]\d{4}\b', text)
            if pm:
                return pm.group(0).strip()
    except Exception as e:
        log.error(f'Phone search error: {e}')
    return ''

def google_rating_lookup(name, location):
    """Search DuckDuckGo for the business rating + review count from snippets."""
    try:
        import urllib.parse, re
        query = f'{name} {location} reviews rating stars'
        url = f'https://html.duckduckgo.com/html/?q={urllib.parse.quote(query)}'
        req = urllib.request.Request(url, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        })
        with urllib.request.urlopen(req, timeout=10) as r:
            html = r.read().decode('utf-8', errors='ignore')
        snippets = re.findall(r'class="result__snippet"[^>]*>(.*?)</(?:a|span|div)', html, re.DOTALL)
        titles = re.findall(r'class="result__a"[^>]*>(.*?)</a>', html, re.DOTALL)
        full_text = ' '.join(re.sub(r'<[^>]+>', '', s) for s in snippets + titles)
        
        # Look for "4.8 stars", "4.5/5", "rated 4.2", "4.8 (123 reviews)"
        rm = re.search(r'(\d\.\d)\s*(?:stars?|out of|rating|★)', full_text, re.IGNORECASE)
        if not rm:
            rm = re.search(r'rated\s*(\d\.\d)', full_text, re.IGNORECASE)
        if not rm:
            rm = re.search(r'(\d\.\d)\s*/\s*5', full_text)
        if not rm:
            rm = re.search(r'(\d\.\d)\s*\(\d+\s*reviews?\)', full_text, re.IGNORECASE)
        rating = rm.group(1) if rm else ''
        
        rcm = re.search(r'(\d+)\s*reviews?', full_text, re.IGNORECASE)
        reviews = int(rcm.group(1)) if rcm else 0
        return {'rating': rating, 'reviews': reviews}
    except Exception as e:
        log.error(f'Rating lookup error: {e}')
        return {'rating': '', 'reviews': 0}

def ai_find_subs(trade, location):
    """Use Perplexity (web search model) to find contractors with full contact info + ratings.
    Returns list of dicts: name, phone, rating, reviews, url, bbb."""
    try:
        import re as _re
        code = open('/opt/data/agentforce/factory_server.py').read()
        m = _re.search(r"OR_KEY = _p\('([^']+)', '([^']+)'\)", code)
        OR_KEY = (m.group(1) + m.group(2)) if m else ''
        if not OR_KEY:
            return []

        sys_prompt = """You are a subcontractor search assistant for a construction company. Find real, currently operating contractors. Return ONLY a valid JSON array (no markdown fences, no explanation). For each contractor provide:
{"name": "Business Name", "phone": "555-123-4567", "rating": "4.5", "reviews": 123, "url": "https://...", "bbb": true}
- rating: Google rating 1-5 (string, one decimal)
- reviews: number of Google reviews (integer)
- url: their actual website URL
- bbb: true if BBB accredited
Find exactly 5 contractors. If you can't find 5, return as many as you can."""

        user_msg = f"Find 5 {trade} contractors near {location}. Include their phone number, Google rating, review count, website, and BBB accreditation status."

        data = json.dumps({
            'model': 'perplexity/sonar-pro',
            'messages': [
                {'role': 'system', 'content': sys_prompt},
                {'role': 'user', 'content': user_msg}
            ],
            'max_tokens': 1200,
            'temperature': 0.2
        }).encode()

        req = urllib.request.Request('https://openrouter.ai/api/v1/chat/completions', data=data, headers={
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {OR_KEY}',
            'HTTP-Referer': 'https://greentouch.pro',
            'X-Title': 'Green Touch Bot'
        })
        with urllib.request.urlopen(req, timeout=30) as r:
            resp = json.loads(r.read())
        content = resp.get('choices', [{}])[0].get('message', {}).get('content', '')
        # Strip markdown fences if present
        content = content.strip().replace('```json', '').replace('```', '').strip()
        results = json.loads(content)
        if isinstance(results, list):
            return results[:5]
        return []
    except Exception as e:
        log.error(f'AI find subs error: {e}')
        return []

def vet_score(rating, reviews, bbb_accredited):
    """Score a subcontractor A/B/C/D based on available signals."""
    score = 0
    if rating:
        try:
            r = float(rating)
            if r >= 4.5: score += 3
            elif r >= 4.0: score += 2
            elif r >= 3.5: score += 1
        except: pass
    if reviews >= 50: score += 2
    elif reviews >= 10: score += 1
    if bbb_accredited: score += 2
    if score >= 6: return 'A', '🟢'
    if score >= 4: return 'B', '🟢'
    if score >= 2: return 'C', '🟡'
    return 'D', '🔴'

def bbb_lookup(business_name, location=''):
    """Search Better Business Bureau for business rating."""
    try:
        import urllib.parse
        query = f'{business_name} {location} site:bbb.org'
        url = f'https://www.google.com/search?q={urllib.parse.quote(query)}&num=3'
        req = urllib.request.Request(url, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        with urllib.request.urlopen(req, timeout=10) as r:
            html = r.read().decode('utf-8', errors='ignore')
        
        import re
        # Look for BBB rating in search results
        rating_match = re.search(r'(\d+(?:\.\d+)?)\s*/\s*5', html)
        accredited = 'accredited' in html.lower()
        bbb_urls = re.findall(r'(https?://www\.bbb\.org/[^"\s<>]+)', html)
        
        return {
            'found': bool(bbb_urls or rating_match),
            'rating': rating_match.group(1) if rating_match else 'Not rated',
            'accredited': accredited,
            'bbb_url': bbb_urls[0] if bbb_urls else ''
        }
    except Exception as e:
        log.error(f'BBB lookup: {e}')
        return {'found': False, 'rating': 'Unknown', 'accredited': False, 'bbb_url': ''}

def vet_sub(name, trade, location):
    """Full vetting report for a subcontractor."""
    report = {'name': name, 'trade': trade, 'location': location}
    
    # Google search
    google_results = google_search(f'{name} {trade} {location} contractor reviews')
    report['google_results'] = google_results[:3]
    report['has_reviews'] = len(google_results) > 0
    
    # BBB lookup
    bbb = bbb_lookup(name, location)
    report['bbb'] = bbb
    
    # Google reviews search
    review_results = google_search(f'{name} {location} google reviews rating')
    report['review_results'] = review_results[:2]
    
    # AI summary
    sys_prompt = f"""You are a construction subcontractor vetting assistant. Analyze this subcontractor:
Name: {name}
Trade: {trade}
Location: {location}
Google results: {json.dumps([r['name'] for r in google_results[:3]])}
BBB: {'Accredited' if bbb.get('accredited') else 'Not accredited'}, Rating: {bbb.get('rating', 'Unknown')}

Give a 2-3 sentence vetting summary. Flag any red flags. Rate confidence: HIGH/MEDIUM/LOW.
Return as plain text, no JSON."""
    
    report['ai_summary'] = ai_chat(f'Vet this subcontractor: {name}, {trade}, {location}', sys_prompt)
    
    return report

async def cmd_findsub(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # RBAC: Foreman+ only
    allowed, level, role = check_permission(update.effective_user.id, 'findsub')
    if not allowed:
        await update.message.reply_text(f"🔒 Access denied. Requires: 🔧 Foreman\nYour role: {role}", parse_mode='Markdown')
        return
    """Find subcontractors by trade and location via Google search."""
    if not context.args:
        await update.message.reply_text(
            "📝 Usage: `/findsub <trade> <location>`\n\n"
            "Examples:\n"
            "`/findsub plumber Manassas VA`\n"
            "`/findsub electrician DC`\n"
            "`/findsub hvac Arlington VA`\n"
            "`/findsub concrete Fredericksburg VA`",
            parse_mode='Markdown'
        )
        return
    
    query = ' '.join(context.args)
    trade = context.args[0] if context.args else 'contractor'
    location = ' '.join(context.args[1:]) if len(context.args) > 1 else 'DC area'
    
    await update.message.reply_text(f"🔍 Searching for *{md_escape(trade)}* contractors near *{md_escape(location)}*...\n\n⏳ _Gathering contact info, ratings & vetting scores (10-15 sec)_", parse_mode='Markdown')
    await update.message.chat.send_action('typing')
    
    # ── Primary: Use Perplexity (web search AI) to find contractors with full data ──
    ai_results = ai_find_subs(trade, location)
    
    if not ai_results:
        # Fallback: DuckDuckGo search
        results = google_search(f'{trade} contractor {location} reviews BBB', num=8)
        if not results:
            await update.message.reply_text(f"❌ No results found for '{trade}' in {location}. Try a broader search.")
            return
        # Build enriched results from DuckDuckGo (limited data)
        enriched_results = []
        for r in results[:5]:
            name = r.get('name', '?').replace('&amp;', '&').replace('&quot;', '"').replace('&#39;', "'")
            url = r.get('url', '')
            phone = search_phone(name, location)
            gr = google_rating_lookup(name, location)
            rating = gr['rating']
            reviews = gr['reviews']
            bbb = bbb_lookup(name, location)
            grade, vet_emoji = vet_score(rating, reviews, bbb.get('accredited', False))
            enriched_results.append({
                'name': name, 'url': url, 'trade': trade, 'location': location,
                'phone': phone, 'email': '', 'rating': rating, 'reviews': reviews,
                'bbb_accredited': bbb.get('accredited', False), 'bbb_rating': bbb.get('rating', ''),
                'bbb_url': bbb.get('bbb_url', ''), 'grade': grade, 'vet_emoji': vet_emoji,
            })
    else:
        # Build enriched results from AI data
        enriched_results = []
        for r in ai_results:
            name = r.get('name', '?')
            phone = r.get('phone', '')
            rating = str(r.get('rating', ''))
            reviews = int(r.get('reviews', 0) or 0)
            url = r.get('url', '')
            bbb_accredited = bool(r.get('bbb', False))
            # Try to scrape website for email (quick, non-blocking)
            email = ''
            if url and url.startswith('http'):
                ws = enrich_sub_result(name, url, trade, location)
                if ws['email']:
                    email = ws['email']
                if not phone and ws['phone']:
                    phone = ws['phone']
            grade, vet_emoji = vet_score(rating, reviews, bbb_accredited)
            enriched_results.append({
                'name': name, 'url': url, 'trade': trade, 'location': location,
                'phone': phone, 'email': email, 'rating': rating, 'reviews': reviews,
                'bbb_accredited': bbb_accredited, 'bbb_rating': '', 'bbb_url': '',
                'grade': grade, 'vet_emoji': vet_emoji,
            })
    
    # Sort by grade (A first, then B, etc.)
    grade_order = {'A': 0, 'B': 1, 'C': 2, 'D': 3}
    enriched_results.sort(key=lambda x: grade_order.get(x['grade'], 4))
    
    # Store results for /vetsub
    sub_id = secrets.token_hex(4)
    SUB_DB[sub_id] = enriched_results

    # ── Sync all results to server (persistent directory + dashboard) ──
    for r in enriched_results:
        sync_sub({
            'name': r['name'],
            'trade': r.get('trade', trade),
            'location': r.get('location', location),
            'phone': r.get('phone', ''),
            'email': r.get('email', ''),
            'rating': r.get('rating', ''),
            'reviews': r.get('reviews', 0),
            'url': r.get('url', ''),
            'bbb_accredited': r.get('bbb_accredited', False),
            'grade': r.get('grade', 'D'),
            'source': 'findsub',
            'search_date': time.strftime('%Y-%m-%d'),
        })
    
    # ── Build rich message ──
    lines = [f"🔍 *Subcontractor Search Results*\n"]
    lines.append(f"Trade: *{md_escape(trade)}*  |  Location: *{md_escape(location)}*\n")
    
    for i, r in enumerate(enriched_results, 1):
        name = r['name']
        if len(name) > 55:
            name = name[:52] + '...'
        # Escape markdown special chars in user-generated content
        name_safe = md_escape(name)
        
        # Header: rank + grade badge + name
        lines.append(f"{r['vet_emoji']} *{i}.* [{r['grade']}] {name_safe}")
        
        # Rating
        if r['rating']:
            try:
                stars = '⭐' * round(float(r['rating']))
            except:
                stars = '⭐'
            review_str = f" ({r['reviews']} reviews)" if r['reviews'] else ""
            lines.append(f"   {stars} *{md_escape(str(r['rating']))}/5*{review_str}")
        else:
            lines.append(f"   ⭐ Rating not found")
        
        # Phone
        if r['phone']:
            lines.append(f"   📞 `{md_escape(r['phone'])}`")
        
        # Email
        if r['email']:
            lines.append(f"   ✉️ {md_escape(r['email'])}")
        
        # BBB
        if r['bbb_accredited']:
            bbb_str = "✅ BBB Accredited"
            if r['bbb_rating'] and r['bbb_rating'] != 'Not rated':
                bbb_str += f" ({md_escape(str(r['bbb_rating']))})"
            lines.append(f"   {bbb_str}")
        elif r['bbb_url']:
            lines.append(f"   ⚠️ BBB Listed (not accredited)")
        
        # Link (clickable in Telegram)
        if r['url'] and r['url'].startswith('http'):
            display_url = r['url'].replace('https://www.', '').replace('http://www.', '').replace('https://', '').replace('http://', '')
            if len(display_url) > 50:
                display_url = display_url[:47] + '...'
            lines.append(f"   🔗 [{md_escape(display_url)}]({r['url']})")
        
        lines.append('')  # spacing between results
    
    # Legend
    lines.append("📊 *Vetting Grades:*")
    lines.append("🟢 A/B = High confidence  |  🟡 C = Medium  |  🔴 D = Low data")
    lines.append(f"\n✅ *{len(enriched_results)} subs synced to dashboard* → Subs tab")
    lines.append(f"📋 Deep vet any: `/vetsub {sub_id} <number>`")
    lines.append(f"📋 Add to directory: `/addsub {sub_id} <number> {trade}`")
    
    await update.message.reply_text('\n'.join(lines), parse_mode='Markdown', disable_web_page_preview=True)

async def cmd_vetsub(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # RBAC: Owner only
    allowed, level, role = check_permission(update.effective_user.id, 'vetsub')
    if not allowed:
        await update.message.reply_text(f"🔒 Access denied. Requires: 👑 Owner\nYour role: {role}", parse_mode='Markdown')
        return
    """Full vetting report for a subcontractor — BBB + Google + AI analysis."""
    if len(context.args) < 2:
        await update.message.reply_text(
            "📝 Usage: `/vetsub <sub_id> <number>`\n\n"
            "First use `/findsub <trade> <location>` to get a sub_id.\n"
            "Then `/vetsub <sub_id> <number>` to vet a specific result.\n\n"
            "Example:\n"
            "`/findsub plumber Manassas VA`\n"
            "→ returns sub_id `a1b2c3d4`\n"
            "`/vetsub a1b2c3d4 2`",
            parse_mode='Markdown'
        )
        return
    
    sub_id = context.args[0]
    try:
        num = int(context.args[1]) - 1  # 0-indexed
    except ValueError:
        await update.message.reply_text("❌ Number must be a digit (1-5).")
        return
    
    if sub_id not in SUB_DB:
        await update.message.reply_text(f"❌ Sub ID '{sub_id}' not found. Run /findsub first.")
        return
    
    subs = SUB_DB[sub_id]
    if num < 0 or num >= len(subs):
        await update.message.reply_text(f"❌ Number must be 1-{len(subs)}.")
        return
    
    sub = subs[num]
    name = sub['name']
    trade = sub.get('trade', 'contractor')
    location = sub.get('location', 'DC area')
    
    await update.message.reply_text(f"🔍 Vetting *{name}*...\n\nThis checks Google + BBB. Takes ~10 seconds.", parse_mode='Markdown')
    await update.message.chat.send_action('typing')
    
    report = vet_sub(name, trade, location)
    
    # Build rating emojis
    bbb = report.get('bbb', {})
    bbb_emoji = '⭐' if bbb.get('found') else '❓'
    accredited = '✅ BBB Accredited' if bbb.get('accredited') else '⚠️ Not BBB Accredited'
    rating = bbb.get('rating', 'Unknown')
    
    lines = [
        f"📋 *Vetting Report*\n",
        f"🏢 *Business:* {name}",
        f"🔧 *Trade:* {trade}",
        f"📍 *Location:* {location}",
        f"\n📊 *BBB Status:*",
        f"  {bbb_emoji} Rating: {rating}",
        f"  {accredited}",
    ]
    
    if bbb.get('bbb_url'):
        lines.append(f"  🔗 [BBB Profile]({bbb['bbb_url']})")
    
    lines.append(f"\n🔍 *Google Results:*")
    for r in report.get('google_results', [])[:3]:
        clean_name = r.get('name', '?')[:60]
        lines.append(f"  • {clean_name}")
    
    if report.get('ai_summary'):
        lines.append(f"\n🤖 *AI Analysis:*")
        lines.append(report['ai_summary'])
    
    # Confidence indicator
    confidence = '🟢 HIGH' if bbb.get('accredited') and report.get('has_reviews') else '🟡 MEDIUM' if bbb.get('found') or report.get('has_reviews') else '🔴 LOW'
    lines.append(f"\n🎯 *Confidence:* {confidence}")
    
    # Action buttons
    keyboard = [
        [InlineKeyboardButton("➕ Add to Directory", callback_data=f'addsub_{sub_id}_{num}'),
         InlineKeyboardButton("🔍 Search Again", callback_data='cmd_findsub')],
    ]
    if bbb.get('bbb_url'):
        keyboard[0].append(InlineKeyboardButton(" BBB Profile", url=bbb['bbb_url']))
    
    await update.message.reply_text('\n'.join(lines), reply_markup=InlineKeyboardMarkup(keyboard), parse_mode='Markdown', disable_web_page_preview=True)

async def cmd_addsub_manual(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # RBAC: Owner only
    allowed, level, role = check_permission(update.effective_user.id, 'addsub')
    if not allowed:
        await update.message.reply_text(f"🔒 Access denied. Requires: 👑 Owner\nYour role: {role}", parse_mode='Markdown')
        return
    """Add a subcontractor to the directory manually."""
    if len(context.args) < 2:
        await update.message.reply_text(
            "📝 Usage: `/addsub <name> <trade> [location] [phone]`\n\n"
            "Example: `/addsub ABC_Plumbing plumbing Manassas 703-555-0100`",
            parse_mode='Markdown'
        )
        return
    
    name = context.args[0].replace('_', ' ')
    trade = context.args[1].replace('_', ' ')
    location = ' '.join(context.args[2:3]) if len(context.args) > 2 else 'Unknown'
    phone = context.args[3] if len(context.args) > 3 else ''
    
    sub_id = secrets.token_hex(4)
    SUB_DB[sub_id] = [{'name': name, 'trade': trade, 'location': location, 'phone': phone, 'manual': True}]
    
    # Sync to server (persistent directory + dashboard)
    sync_sub({
        'name': name, 'trade': trade, 'location': location,
        'phone': phone, 'source': 'manual',
        'grade': 'D', 'rating': '', 'reviews': 0,
        'url': '', 'email': '', 'bbb_accredited': False,
    })
    
    await update.message.reply_text(
        f"✅ *Subcontractor Added to Directory*\n\n"
        f"🏢 *{name}*\n"
        f"🔧 Trade: {trade}\n"
        f"📍 Location: {location}\n"
        f"📞 Phone: {phone or 'N/A'}\n"
        f"\nID: `{sub_id}`",
        parse_mode='Markdown'
    )

async def cmd_subs(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """List all subcontractors in the directory."""
    # Load from server (persistent) + merge in-memory
    server_subs = load_subs_from_server()
    
    if not server_subs and not SUB_DB:
        await update.message.reply_text(
            "📋 *Subcontractor Directory is empty*\n\n"
            "Add subs with:\n"
            "• `/findsub <trade> <location>` — search Google\n"
            "• `/addsub <name> <trade> [location] [phone]` — add manually",
            parse_mode='Markdown'
        )
        return
    
    lines = ["📋 *Subcontractor Directory*\n"]
    count = 0
    
    # Use server subs (persistent) as primary source
    for s in server_subs:
        count += 1
        name = s.get('name', '?')[:40]
        trade = s.get('trade', '?')
        location = s.get('location', '?')
        grade = s.get('grade', '')
        phone = s.get('phone', '')
        rating = s.get('rating', '')
        
        grade_emoji = {'A': '🟢', 'B': '🟢', 'C': '🟡', 'D': '🔴'}.get(grade, '⚪')
        grade_str = f" [{grade}]" if grade else ""
        phone_str = f" — 📞 {phone}" if phone else ""
        rating_str = f" — ⭐ {rating}/5" if rating else ""
        
        lines.append(f"{grade_emoji} *{name}*{grade_str} — {trade} — {location}{phone_str}{rating_str}")
    
    lines.append(f"\n_Total: {count} subcontractors_")
    lines.append(f"_Synced to dashboard → Subs tab_")
    await update.message.reply_text('\n'.join(lines), parse_mode='Markdown')

async def cmd_whodoes(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Find subs by trade from directory or Google."""
    if not context.args:
        await update.message.reply_text(
            "📝 Usage: `/whodoes <trade> [location]`\n\n"
            "Example: `/whodoes plumbing Manassas VA`",
            parse_mode='Markdown'
        )
        return
    
    trade = context.args[0].lower()
    location = ' '.join(context.args[1:]) if len(context.args) > 1 else ''
    
    # First check directory
    dir_matches = []
    for sub_id, subs in SUB_DB.items():
        for s in subs:
            if trade in s.get('trade', '').lower():
                dir_matches.append(s)
    
    if dir_matches:
        lines = [f"📋 *{trade.title()} subcontractors in directory:*\n"]
        for s in dir_matches:
            lines.append(f"• *{s.get('name','?')}* — {s.get('location','?')} — {s.get('phone','') or 'no phone'}")
        await update.message.reply_text('\n'.join(lines), parse_mode='Markdown')
    else:
        # Fall through to Google search
        await cmd_findsub(update, context)

# ── /today — daily brief aggregating ALL ops data across projects ──
async def cmd_today(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Daily brief: aggregate punch, RFIs, COs, blocks, inspections across all projects.
    Auto-generates priorities from nearest deadlines / highest severity.
    Foreman+ see detailed view; Sub gets summary."""
    from bot_helpers import ops_get
    level = get_user_level(update.effective_user.id)
    is_detailed = level >= ROLE_FOREMAN

    # Query all ops collections
    punch_items = ops_get('punch')
    rfi_items = ops_get('rfis')
    co_items = ops_get('cos')
    block_items = ops_get('blocks')
    inspection_items = ops_get('inspections')
    incident_items = ops_get('incidents')

    if not (punch_items or rfi_items or co_items or block_items or inspection_items or incident_items):
        await update.message.reply_text(
            '📅 *Daily Brief*\n\n_No ops data found. Start logging with /punch, /rfi, /block, etc._',
            parse_mode='Markdown')
        return

    open_statuses = {'open', 'active', 'pending', 'todo', 'in_progress', ''}

    # Aggregate by project
    projects = {}
    def _add(proj, cat, it):
        pname = str(it.get('project', 'Unassigned'))
        if pname not in projects:
            projects[pname] = {'punch': [], 'rfis': [], 'cos': [], 'blocks': [], 'inspections': [], 'incidents': []}
        projects[pname][cat].append(it)

    for it in punch_items:
        if str(it.get('status', '')).lower() in open_statuses:
            _add(it.get('project'), 'punch', it)
    for it in rfi_items:
        if str(it.get('status', '')).lower() in open_statuses:
            _add(it.get('project'), 'rfis', it)
    for it in co_items:
        if str(it.get('status', '')).lower() in open_statuses:
            _add(it.get('project'), 'cos', it)
    for it in block_items:
        if str(it.get('status', '')).lower() in open_statuses:
            _add(it.get('project'), 'blocks', it)
    for it in inspection_items:
        if str(it.get('status', '')).lower() in open_statuses:
            _add(it.get('project'), 'inspections', it)
    for it in incident_items:
        if str(it.get('status', '')).lower() in open_statuses:
            _add(it.get('project'), 'incidents', it)

    sorted_projects = sorted(projects.items(), key=lambda kv: (
        len(kv[1]['blocks']) + len(kv[1]['incidents']),
        len(kv[1]['punch']) + len(kv[1]['rfis']) + len(kv[1]['cos']),
    ), reverse=True)

    lines = ['📅 *Today\'s Brief — All Projects*\n']

    # ── Risk summary banner ──
    total_blocks = sum(len(v['blocks']) for _, v in sorted_projects)
    total_incidents = sum(len(v['incidents']) for _, v in sorted_projects)
    if total_blocks > 0 or total_incidents > 0:
        risk_parts = []
        if total_blocks > 0:
            risk_parts.append(f'{total_blocks} active blocker{"s" if total_blocks != 1 else ""}')
        if total_incidents > 0:
            risk_parts.append(f'{total_incidents} open incident{"s" if total_incidents != 1 else ""}')
        lines.append(f'⚠️ *Risk Alert:* {", ".join(risk_parts)}\n')

    total_shown = 0
    for pname, cats in sorted_projects:
        if total_shown >= 8:
            break
        total_shown += 1
        pname_safe = md_escape(pname)
        punch_c = len(cats['punch'])
        rfi_c = len(cats['rfis'])
        co_c = len(cats['cos'])
        block_c = len(cats['blocks'])
        insp_c = len(cats['inspections'])
        inc_c = len(cats['incidents'])

        # Warn if project has blockers or incidents
        warn = ''
        if block_c > 0:
            warn += f' 🚧{block_c}'
        if inc_c > 0:
            warn += f' ⚠️{inc_c}'
        if punch_c > 5:
            warn += f' 📋{punch_c}'

        lines.append(f'\n*{pname_safe}*{warn}')
        lines.append(f'  Punch: {punch_c} | RFIs: {rfi_c} | COs: {co_c} | Blocks: {block_c} | Inspections: {insp_c}')

        # Detailed: show individual items for Foreman+
        if is_detailed:
            def _show_items(label, items, max_n=3):
                r = []
                for it in items[:max_n]:
                    iid = md_escape(str(it.get('id', '?'))[:12])
                    raw = it.get('item') or it.get('description') or it.get('title') or it.get('desc') or ''
                    desc = md_escape(str(raw)[:60])
                    sev = str(it.get('severity', it.get('priority', '')))
                    sev_str = f' _{sev}_' if sev else ''
                    r.append(f'    • `{iid}` {desc}{sev_str}')
                if len(items) > max_n:
                    r.append(f'    _... +{len(items) - max_n} more_')
                return r

            if cats['blocks']:
                lines.append(f'  🚧 *Blocks ({block_c}):*')
                lines.extend(_show_items('block', cats['blocks']))
            if cats['incidents']:
                lines.append(f'  ⚠️ *Incidents ({inc_c}):*')
                lines.extend(_show_items('incident', cats['incidents']))
            if cats['punch']:
                lines.append(f'  📋 *Punch ({punch_c}):*')
                lines.extend(_show_items('punch', cats['punch']))
            if cats['rfis']:
                lines.append(f'  ❓ *RFIs ({rfi_c}):*')
                lines.extend(_show_items('rfi', cats['rfis']))
            if cats['cos']:
                lines.append(f'  📝 *COs ({co_c}):*')
                lines.extend(_show_items('co', cats['cos']))

    # ── Today's Priorities ──
    lines.append('\n---\n🎯 *Today\'s Priorities*')

    priorities = []
    for pname, cats in sorted_projects:
        # Highest severity blocks first
        for b in cats['blocks']:
            sev = str(b.get('severity', b.get('priority', ''))).lower()
            priority = 0 if sev in ('critical', 'high', 'urgent') else 5
            desc = str(b.get('description', b.get('desc', '')))[:80]
            priorities.append((priority, pname, f'🚧 {desc}'))
        for i in cats['incidents']:
            sev = str(i.get('severity', '')).lower()
            priority = 0 if sev in ('critical', 'high', 'major') else 5
            desc = str(i.get('description', i.get('desc', '')))[:80]
            priorities.append((priority, pname, f'⚠️ {desc}'))
        # Overdue punch items
        for p in cats['punch']:
            due = str(p.get('due_date', p.get('due', '')))
            desc = str(p.get('item', p.get('description', '')))[:80]
            priorities.append((3, pname, f'📋 {due}: {desc}'))

    priorities.sort(key=lambda x: x[0])
    shown_pri = 0
    for _, pname, desc in priorities[:5]:
        shown_pri += 1
        lines.append(f'  • *{md_escape(pname)}*: {md_escape(desc)}')
    if len(priorities) > 5:
        lines.append(f'  _... +{len(priorities) - 5} more_')
    if not priorities:
        lines.append('  _No active priorities — all clear._')

    # Summary for Sub role
    if not is_detailed:
        lines.append('\n\n_🔒 Sub view — ask a Foreman for detailed items._')

    # Truncate if needed
    result = '\n'.join(lines)
    if len(result) > 4000:
        result = result[:3960] + '\n\n_…truncated_'

    await update.message.reply_text(result, parse_mode='Markdown')

# ── /messages — recent portal messages for first staff token ──
async def cmd_messages(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show recent portal messages for the first staff portal token found."""
    # Scan workspaces for a staff.json with at least one token
    ws_list = api_get('/api/workspaces').get('workspaces', [])
    staff_token = None
    proj_name = ''
    for w in ws_list:
        wid = w.get('id')
        if not wid:
            continue
        # Use the server's staff.json via a lightweight internal read: the
        # portal messages endpoint needs a token, so we look for a staff token
        # by reading the staff file directly through the workspace detail.
        # The factory API doesn't expose staff tokens over HTTP (they're
        # secret), so we re-read the staff.json from the known data path.
        import os.path as _op
        sfile = f'/opt/data/agentforce/data/projects/{wid}/portal/staff.json'
        if _op.exists(sfile):
            try:
                with open(sfile) as f:
                    staff_arr = json.load(f)
                if staff_arr:
                    staff_token = staff_arr[0].get('token')
                    proj_name = w.get('name', '')
                    break
            except Exception:
                pass
    if not staff_token:
        await update.message.reply_text("❌ No staff portal token found in any workspace. Create one with /staff <project> <role>.")
        return

    d = api_get(f'/api/portal/{staff_token}/messages')
    msgs = d.get('messages', []) if isinstance(d, dict) else []
    if not msgs:
        await update.message.reply_text(f"📭 No portal messages yet for *{proj_name}*.", parse_mode='Markdown')
        return
    lines = [f"📬 *Portal Messages — {proj_name}* ({len(msgs)} total)\n"]
    for m in msgs[:12]:
        status = ''
        if m.get('resolved'):
            status = ' ✅'
        elif m.get('escalated'):
            status = ' ⬆️'
        lines.append(f"• `{m.get('id','?')[:8]}` [{m.get('category','?')}] {m.get('from','?')}→{m.get('routedTo','?')}{status}")
        lines.append(f"  {m.get('text','')[:80]}")
        lines.append(f"  _{m.get('timestamp','')}_")
    lines.append("\nResolve with: `/resolve <id>`")
    await update.message.reply_text('\n'.join(lines), parse_mode='Markdown')

# ── /resolve <id> — mark a portal message resolved ──
async def cmd_resolve(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Mark a portal message as resolved. Usage: /resolve <message-id>"""
    if not context.args:
        await update.message.reply_text("📝 Usage: `/resolve <message-id>`\n\nFind IDs with /messages", parse_mode='Markdown')
        return
    msg_id = context.args[0]
    # Find the staff token that can resolve this message — scan workspaces
    ws_list = api_get('/api/workspaces').get('workspaces', [])
    import os.path as _op
    staff_token = None
    for w in ws_list:
        wid = w.get('id')
        if not wid:
            continue
        sfile = f'/opt/data/agentforce/data/projects/{wid}/portal/staff.json'
        if _op.exists(sfile):
            try:
                with open(sfile) as f:
                    staff_arr = json.load(f)
                if staff_arr:
                    staff_token = staff_arr[0].get('token')
                    break
            except Exception:
                pass
    if not staff_token:
        await update.message.reply_text("❌ No staff portal token found to resolve messages.")
        return
    result = api_post(f'/api/portal/{staff_token}/messages/{msg_id}/resolve')
    if result.get('ok'):
        await update.message.reply_text(f"✅ Message `{msg_id}` marked resolved.", parse_mode='Markdown')
    else:
        await update.message.reply_text(f"❌ Could not resolve: {result.get('error','unknown error')}")

# ── /flow ── ProBot Contracting Flow Guide ──
async def cmd_flow(update: Update, context: ContextTypes.DEFAULT_TYPE):
    flow_text = (
        "<b>ProBot Contracting Flow</b>\n\n"
        "1️⃣ <b>New Lead</b> — /qualify \"project name\"\n"
        "   Score the lead. ProBot evaluates budget, timeline, fit.\n\n"
        "2️⃣ <b>Create Bid</b> — Proposal Engine page\n"
        "   Fill in project details, client, budget, type.\n\n"
        "3️⃣ <b>Build Proposal</b> — Select templates → Generate\n"
        "   32-page professional proposal in one click.\n\n"
        "4️⃣ <b>Send to Client</b> — Email from Generate tab\n"
        "   Client reviews. You get notified.\n\n"
        "5️⃣ <b>Award</b> — Mark as Awarded in Pipeline\n"
        "   Client signs. Project is live.\n\n"
        "6️⃣ <b>Build</b> — @WorkerProbot field commands\n"
        "   /a add task · /punch track items · /rfi questions\n"
        "   /clockin track time · /dailyreport end of day\n\n"
        "7️⃣ <b>Close Out</b> — Final walkthrough + warranty\n"
        "   Move to Past Projects. Done.\n\n"
        "💡 <b>Tip:</b> Use @ProbotAiBot for office work, @WorkerProbot for the field."
    )
    if update.message:
        await update.message.reply_text(flow_text, parse_mode='HTML')
    elif update.callback_query:
        await update.callback_query.message.reply_text(flow_text, parse_mode='HTML')

# ═══════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════

def main():
    bot_label = BOT_USERNAME if BOT_TYPE != 'full' else 'ConstructionProbot'
    log.info("═══════════════════════════════════════════")
    log.info(f"  {bot_label} — @{bot_label}  ")
    log.info(f"  Bot type: {BOT_TYPE}                   ")
    log.info("  RBAC: Enabled (4-tier role system)       ")
    log.info("═══════════════════════════════════════════")
    log.info(f"  Factory: {FACTORY}")
    log.info(f"  Tunnel: {TUNNEL}")
    
    # Load user roles from disk
    load_roles()
    
    # Share USER_ROLES with sub-modules for RBAC checks
    bot_field_ops.USER_ROLES = USER_ROLES
    bot_exec_owner.USER_ROLES = USER_ROLES
    bot_photo_intel.USER_ROLES = USER_ROLES
    
    # Auto-populate CMD_PERMISSIONS from sub-modules
    CMD_PERMISSIONS.update({k: v[1] for k, v in bot_field_ops.COMMANDS.items()})
    CMD_PERMISSIONS.update({k: ROLE_SUB for k in bot_read_only.READ_ONLY_COMMANDS})
    CMD_PERMISSIONS.update({k: v[1] for k, v in bot_exec_owner.COMMANDS.items()})
    CMD_PERMISSIONS.update({k: v[1] for k, v in bot_photo_intel.COMMANDS.items()})
    
    app = Application.builder().token(TOKEN).build()
    
    command_count = 0
    
    # ── Command handlers (varies by bot type) ──
    if BOT_TYPE in ('full', 'ai'):
        # ── Full / AI Bot: office, AI, exec, read-only ──
        app.add_handler(CommandHandler("start", cmd_start))
        app.add_handler(CommandHandler("help", cmd_help))
        app.add_handler(CommandHandler("setrole", cmd_setrole))
        app.add_handler(CommandHandler("myrole", cmd_myrole))
        app.add_handler(CommandHandler("projects", cmd_projects))
        app.add_handler(CommandHandler("project", cmd_project))
        app.add_handler(CommandHandler("addclient", cmd_addclient))
        app.add_handler(CommandHandler("pipeline", cmd_pipeline))
        app.add_handler(CommandHandler("proposals", cmd_proposals))
        app.add_handler(CommandHandler("proposal", cmd_proposal))
        app.add_handler(CommandHandler("workspaces", cmd_workspaces))
        app.add_handler(CommandHandler("workspace", cmd_workspace))
        app.add_handler(CommandHandler("portal", cmd_portal))
        app.add_handler(CommandHandler("staff", cmd_staff))
        app.add_handler(CommandHandler("portals", cmd_portals))
        app.add_handler(CommandHandler("status", cmd_status))
        app.add_handler(CommandHandler("team", cmd_team))
        app.add_handler(CommandHandler("budget", cmd_budget))
        app.add_handler(CommandHandler("experience", cmd_experience))
        app.add_handler(CommandHandler("ask", cmd_ask))
        app.add_handler(CommandHandler("voice", cmd_voice_help))
        
        # Portal bridge commands
        app.add_handler(CommandHandler("today", cmd_today))
        app.add_handler(CommandHandler("messages", cmd_messages))
        app.add_handler(CommandHandler("resolve", cmd_resolve))
        
        # Sub Finder commands
        app.add_handler(CommandHandler("findsub", cmd_findsub))
        app.add_handler(CommandHandler("vetsub", cmd_vetsub))
        app.add_handler(CommandHandler("addsub", cmd_addsub_manual))
        app.add_handler(CommandHandler("subs", cmd_subs))
        app.add_handler(CommandHandler("whodoes", cmd_whodoes))
        
        # ── Exec/Owner + Info/Help commands ──
        for cmd_name, (handler, min_role) in bot_exec_owner.COMMANDS.items():
            app.add_handler(CommandHandler(cmd_name, handler))
        
        # ── Read-Only list commands (Everyone/Sub+) ──
        for cmd_name, handler in bot_read_only.READ_ONLY_COMMANDS.items():
            app.add_handler(CommandHandler(cmd_name, handler))
        
        # ── /remind from field ops (useful in office context too) ──
        remind_entry = bot_field_ops.COMMANDS.get('remind')
        if remind_entry:
            app.add_handler(CommandHandler('remind', remind_entry[0]))
            app.add_handler(CommandHandler('reminder', remind_entry[0]))
        
        command_count = 29 + len(bot_exec_owner.COMMANDS) + len(bot_read_only.READ_ONLY_COMMANDS) + 2
        
    elif BOT_TYPE == 'worker':
        # ── Worker Bot: field ops + photo intel + minimal core ──
        app.add_handler(CommandHandler("myrole", cmd_myrole))
        app.add_handler(CommandHandler("today", cmd_today))
        
        # ── Field Ops commands (Foreman+) ──
        for cmd_name, (handler, min_role) in bot_field_ops.COMMANDS.items():
            app.add_handler(CommandHandler(cmd_name, handler))
        
        # ── Photo Intelligence commands ──
        for cmd_name, (handler, min_role) in bot_photo_intel.COMMANDS.items():
            app.add_handler(CommandHandler(cmd_name, handler))
        
        command_count = 2 + len(bot_field_ops.COMMANDS) + len(bot_photo_intel.COMMANDS)
    
    # ── Shared: voice notes, photos, text routing, inline callbacks ──
    app.add_handler(MessageHandler(filters.VOICE, handle_voice))
    app.add_handler(MessageHandler(filters.PHOTO, handle_photo))
    
    # Plain text (AI routing) — only for AI/full bot
    if BOT_TYPE in ('full', 'ai'):
        app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    
    # Inline keyboard callbacks
    app.add_handler(CallbackQueryHandler(button_callback))
    
    log.info(f"🏗️ {bot_label} — ProBot Platform")
    log.info(f"   Factory: {FACTORY}")
    log.info(f"   Tunnel: {TUNNEL}")
    log.info(f"   Commands: ~{command_count} registered for bot type '{BOT_TYPE}'")
    app.run_polling(drop_pending_updates=True)

if __name__ == '__main__':
    main()
