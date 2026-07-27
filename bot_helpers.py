#!/usr/bin/env python3
"""
bot_helpers.py — Shared helpers, constants, and API utilities for ConstructionProBot.

Provides common functions (today, now, md_escape, api_get, api_post, ops_get,
ops_add, ops_update, ops_delete, ai_chat) plus role constants and logging
so that bot modules can import them instead of duplicating.
"""

import os
import json
import urllib.request
import re
import time
import logging

# ── Logging ──
logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s')
log = logging.getLogger(__name__)

# ── Factory server base URL ──
FACTORY = os.environ.get('FACTORY_URL', 'http://localhost:3100')

# ── Role constants (mirror telegram_bot.py RBAC) ──
ROLE_OWNER   = 4   # Ryan — everything
ROLE_EXEC    = 3   # Graham, Patrick — management
ROLE_FOREMAN = 2   # Paul, Sam, Mark — field ops
ROLE_SUB     = 1   # Subcontractors, clients — read-only
ROLE_NONE    = 0   # Unknown user — no access

ROLE_NAMES = {4: '👑 Owner', 3: '⭐ Exec', 2: '🔧 Foreman', 1: '👷 Sub', 0: '❌ No Access'}


def today():
    """Return current date YYYY-MM-DD."""
    return time.strftime('%Y-%m-%d')


def now():
    """Return current timestamp YYYY-MM-DD HH:MM."""
    return time.strftime('%Y-%m-%d %H:%M')


def md_escape(text):
    """Escape Markdown special chars for safe display."""
    return re.sub(r'([_*\[\]()~`>#=+\-|{}.!])', r'\\\1', str(text or ''))


def api_get(path):
    """GET from factory server. Returns parsed JSON dict or {} on error."""
    try:
        r = urllib.request.urlopen(f'{FACTORY}{path}', timeout=10)
        return json.loads(r.read())
    except Exception as e:
        log.error(f'GET {path}: {e}')
        return {}


def api_post(path, data=None):
    """POST JSON to factory server. Returns parsed JSON dict or {error:...}."""
    try:
        body = json.dumps(data or {}).encode()
        req = urllib.request.Request(
            f'{FACTORY}{path}', data=body, headers={'Content-Type': 'application/json'}
        )
        r = urllib.request.urlopen(req, timeout=10)
        return json.loads(r.read())
    except Exception as e:
        log.error(f'POST {path}: {e}')
        return {'error': str(e)}


def ops_get(collection, project=None):
    """Fetch items from an ops collection. Returns list."""
    q = f'?collection={collection}'
    if project:
        q += f'&project={project}'
    d = api_get(f'/api/ops{q}')
    return d.get('items', [])


def ops_add(collection, item):
    """Add an item to an ops collection. Returns result dict."""
    return api_post('/api/ops', {'collection': collection, 'item': item})


def ops_update(collection, item_id, updates):
    """Update an item by id. Returns result dict."""
    return api_post('/api/ops', {'collection': collection, 'id': item_id, 'updates': updates})


def ops_delete(collection, item_id):
    """Delete an item by id. Returns result dict."""
    return api_post('/api/ops', {'collection': collection, 'id': item_id, 'action': 'delete'})


def ai_chat(text, system_prompt=''):
    """Call OpenRouter (google/gemini-3.5-flash-lite) for AI analysis.

    Reads OR_KEY from factory_server.py source via regex so we don't
    hardcode secrets.
    """
    try:
        code = open('/opt/data/agentforce/factory_server.py').read()
        m = re.search(r"OR_KEY = _p\('([^']+)', '([^']+)'\)", code)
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

        req = urllib.request.Request(
            'https://openrouter.ai/api/v1/chat/completions',
            data=data,
            headers={
                'Content-Type': 'application/json',
                'Authorization': f'Bearer {OR_KEY}',
                'HTTP-Referer': 'https://greentouch.pro',
                'X-Title': 'Green Touch Bot'
            }
        )
        with urllib.request.urlopen(req, timeout=20) as r:
            resp = json.loads(r.read())
        return resp.get('choices', [{}])[0].get('message', {}).get('content', '')
    except Exception as e:
        log.error(f'AI chat: {e}')
        return ''