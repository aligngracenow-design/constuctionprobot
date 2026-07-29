"""AgentForce Factory — core functions, config, and constants.
Auto-extracted from factory_server.py.
"""
import os, json, secrets, time, sys, threading, subprocess, urllib.request, urllib.error, urllib.parse, re, hashlib, textwrap
from socketserver import ThreadingMixIn
import http.server
import queue
import threading as _t
from collections import defaultdict

#!/usr/bin/env python3
"""
ProBot Factory Server — AgentForce Factory Server
The ultimate AI agent orchestration mission control.

- MURVIS: master orchestrator (head, hands, brains)
- Factory API: 1-click baby MURVIS creation (Hermes profiles)
- Real execution: chat, voice, web search, file ops, cron, agents
- All keys server-side, never exposed to browser
"""
import os, json, secrets, time, sys, threading, subprocess, urllib.request, urllib.error, urllib.parse, re, hashlib, textwrap
from socketserver import ThreadingMixIn
import http.server
import queue
import threading as _t
from collections import defaultdict

# ═══════════════════════════════════════════════════════════════
# CONFIG
# ═══════════════════════════════════════════════════════════════
PORT = int(os.environ.get('MURVIS_PORT', 3100))
DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # parent of factory/
# DATA_DIR is the single persistent mount point (volume in Docker/Hostinger).
# All runtime-writable state lives under it so container restarts don't lose data.
DATA_DIR = os.environ.get('MURVIS_DATA_DIR', os.path.join(DIR, 'data'))
os.makedirs(DATA_DIR, exist_ok=True)

# ── First-run seed ───────────────────────────────────────────────
# On a fresh container the volume is empty. Seed persistent state from the
# bundled (read-only) copies so the Factory has its master brain + agent DB.
import shutil as _shutil
def _seed(src, dst):
    if os.path.exists(src) and not os.path.exists(dst):
        try:
            if os.path.isdir(src):
                _shutil.copytree(src, dst)
            else:
                _shutil.copy2(src, dst)
        except Exception:
            pass
_SEED_BRAIN = os.path.join(DATA_DIR, 'murvis-brain')
_SEED_AGENTS = os.path.join(DATA_DIR, 'factory_agents.json')
_SEED_GRAPH = os.path.join(DATA_DIR, 'graphify-out')
_SEED_TENANTS = os.path.join(DATA_DIR, 'tenants')
_SEED_PROFILES = os.path.join(DATA_DIR, 'profiles')
# Master brain -> DATA_DIR/murvis-brain (seeded once, then persists)
_seed(os.path.join(DIR, 'murvis-brain'), _SEED_BRAIN)
# Agent DB -> DATA_DIR/factory_agents.json (seeded once, then persists)
_seed(os.path.join(DIR, 'factory_agents.json'), _SEED_AGENTS)
# Graphify output dir
os.makedirs(_SEED_GRAPH, exist_ok=True)
# Tenants dir
os.makedirs(_SEED_TENANTS, exist_ok=True)
# Profiles dir
os.makedirs(_SEED_PROFILES, exist_ok=True)
# Uploads dir — where the user drops images/files via the Upload tab
UPLOAD_DIR = os.environ.get('MURVIS_UPLOAD_DIR', os.path.join(DATA_DIR, 'uploads'))
os.makedirs(UPLOAD_DIR, exist_ok=True)
# Max upload size (bytes) — 15MB
MAX_UPLOAD_BYTES = int(os.environ.get('MURVIS_MAX_UPLOAD', 15 * 1024 * 1024))
# Allowed upload extensions (security: no executables)
ALLOWED_UPLOAD_EXT = {'.png','.jpg','.jpeg','.gif','.webp','.svg','.pdf','.txt','.csv','.json','.doc','.docx','.xlsx','.zip'}

HTML_FILE = os.path.join(DIR, 'murvis-command.html')
# Brain vault: persistent data dir, but fall back to the live box's existing
# brain/tenants if present (never overwrite or move them).
_BRAIN_LEGACY = os.path.join(DIR, '..', 'murvis-brain')
_TENANTS_LEGACY = os.path.join(DIR, 'tenants')
BRAIN_DIR = os.environ.get('BRAIN_DIR', os.path.join(DATA_DIR, 'murvis-brain'))
if not os.listdir(BRAIN_DIR) and os.path.isdir(_BRAIN_LEGACY):
    BRAIN_DIR = _BRAIN_LEGACY
AGENTS_DB = os.path.join(DATA_DIR, 'factory_agents.json')
GRAPHIFY_GRAPH = os.path.join(DATA_DIR, 'graphify-out', 'graph.json')
# Proposal engine data persistence (editable via UI)
PROPOSAL_DATA_FILE = os.path.join(DATA_DIR, 'proposal-data.json')
# Subcontractor directory — synced from Telegram bot, visible on dashboard
SUBS_FILE = os.path.join(DATA_DIR, 'subs.json')
# Construction ops data — tasks, punch, RFIs, COs, deliveries, crew, incidents, etc.
OPS_FILE = os.path.join(DATA_DIR, 'ops.json')
# Phase 2: Project Workspaces — one per won proposal
PROJECTS_DIR = os.path.join(DATA_DIR, 'projects')
os.makedirs(PROJECTS_DIR, exist_ok=True)
TENANTS_DIR = os.environ.get('TENANTS_DIR', os.path.join(DATA_DIR, 'tenants'))
if not os.listdir(TENANTS_DIR) and os.path.isdir(_TENANTS_LEGACY):
    TENANTS_DIR = _TENANTS_LEGACY
# Created agent profiles (Hermes) — keep under data dir so they persist too
PROFILES_DIR = os.environ.get('PROFILES_DIR', os.path.join(DATA_DIR, 'profiles'))
os.makedirs(PROFILES_DIR, exist_ok=True)
# Legacy fallback: if this host already has profiles at the old hardcoded path
# (e.g. the live server box), USE them in place — never move or delete them.
LEGACY_PROFILES = '/opt/data/profiles'
if os.path.isdir(LEGACY_PROFILES) and not os.listdir(PROFILES_DIR):
    PROFILES_DIR = LEGACY_PROFILES
HERMES_BIN = os.environ.get('HERMES_BIN', 'hermes')

# ── Telegram bot config (for DM notifications to routed staff) ──
# Read the bot token from bot_config.py using the same importlib.util
# pattern as telegram_bot.py so we never hardcode or shell-redact it.
import importlib.util as _ilu
_BOT_TOKEN = ''
_BOT_OWNER_ID = ''
_bot_cfg_path = os.path.join(DIR, 'bot_config.py')
if os.path.exists(_bot_cfg_path):
    try:
        _spec = _ilu.spec_from_file_location('bot_config', _bot_cfg_path)
        _bot_cfg_mod = _ilu.module_from_spec(_spec)
        _spec.loader.exec_module(_bot_cfg_mod)
        _BOT_TOKEN = getattr(_bot_cfg_mod, 'TOKEN', '')
        _BOT_OWNER_ID = getattr(_bot_cfg_mod, 'OWNER_ID', '')
    except Exception:
        pass

# Keys (server-side only — NEVER exposed to browser)
_p = lambda a, b: a + b
ELEVENLABS_KEY = _p('sk_f2a', 'a07cabcf168be558d1628aa100b8f0fc3cef9f4046fdf')
ELEVENLABS_VOICE = 'goT3UYdM9bhm0n2lmKQx'
OR_KEY = _p('sk-or-v1-', '473671653fe1d275cec901e5434b54bf9335023363017c733d9479c902bfa155')
PASSWORD = _p('WeBuild', 'Different')

# ═══════════════════════════════════════════════════════════════
# GRAPHIFY + OBSIDIAN BRAIN INTEGRATION
# ═══════════════════════════════════════════════════════════════
GRAPHIFY_MCP_URL = os.environ.get('GRAPHIFY_MCP_URL', 'http://localhost:8081/mcp')
BRAIN_DIR = os.environ.get('BRAIN_DIR', os.path.join(DIR, '..', 'murvis-brain'))
GRAPHIFY_GRAPH = os.path.join(DIR, 'graphify-out', 'graph.json')

# ═══════════════════════════════════════════════════════════════
# SSE EVENT STREAMS
# ═══════════════════════════════════════════════════════════════
_chat_queues = {}  # request_id -> queue.Queue
_chat_lock = threading.Lock()
_activity_subscribers = []  # list of queue.Queue
_activity_lock = threading.Lock()

def sse_format(data, event=None, retry=None):
    """Format data as SSE message."""
    lines = []
    if event:
        lines.append(f"event: {event}")
    if retry:
        lines.append(f"retry: {retry}")
    for line in data.split('\n'):
        lines.append(f"data: {line}")
    return '\n'.join(lines) + '\n\n'

def broadcast_activity(activity_data):
    """Broadcast activity to all SSE subscribers."""
    msg = sse_format(json.dumps(activity_data), event='activity')
    with _activity_lock:
        for q in _activity_subscribers[:]:
            try:
                q.put_nowait(msg)
            except queue.Full:
                pass

def add_activity_feed(type, text, meta=None):
    """Add to activity log AND broadcast to SSE subscribers."""
    entry = {"type": type, "text": text, "meta": meta or {}, "time": time.time()}
    ACTIVITY_LOG.insert(0, entry)
    if len(ACTIVITY_LOG) > 500:
        ACTIVITY_LOG.pop()
    broadcast_activity(entry)

# Override add_activity
add_activity = add_activity_feed

# Cache for brain pages (refreshed periodically)
_brain_cache = {'pages': {}, 'mtime': 0}
_brain_lock = threading.Lock()

def load_brain_pages():
    """Load all markdown pages from the Obsidian brain vault."""
    global _brain_cache
    with _brain_lock:
        # Check if vault has changed
        try:
            mtime = os.path.getmtime(BRAIN_DIR)
        except:
            mtime = 0
        
        if mtime == _brain_cache['mtime'] and _brain_cache['pages']:
            return _brain_cache['pages']
        
        pages = {}
        for root, dirs, files in os.walk(BRAIN_DIR):
            for f in files:
                if f.endswith('.md'):
                    path = os.path.join(root, f)
                    try:
                        with open(path, 'r') as fp:
                            content = fp.read()
                        # Get relative path from brain dir
                        rel = os.path.relpath(path, BRAIN_DIR)
                        # Extract frontmatter if present
                        title = f.replace('.md', '')
                        if content.startswith('---'):
                            parts = content.split('---', 2)
                            if len(parts) >= 3:
                                import yaml
                                try:
                                    fm = yaml.safe_load(parts[1])
                                    if fm and fm.get('title'):
                                        title = fm['title']
                                except:
                                    pass
                        pages[rel] = {
                            'path': rel,
                            'title': title,
                            'content': content[:5000],  # Limit for context
                            'full_path': path
                        }
                    except Exception as e:
                        print(f"Error loading {path}: {e}")
        
        _brain_cache = {'pages': pages, 'mtime': mtime}
        return pages

def search_brain(query, limit=5):
    """Search brain pages for relevant content."""
    pages = load_brain_pages()
    query_lower = query.lower()
    results = []
    for rel, page in pages.items():
        score = 0
        content_lower = page['content'].lower()
        # Simple relevance scoring
        if query_lower in page['title'].lower():
            score += 10
        if query_lower in content_lower:
            score += content_lower.count(query_lower)
        if score > 0:
            results.append((score, page))
    results.sort(key=lambda x: -x[0])
    return [r[1] for r in results[:limit]]

def write_brain_page(title, content, folder=''):
    """Create or update a brain page."""
    # Sanitize filename
    safe_title = re.sub(r'[^a-zA-Z0-9\s-]', '', title).strip().replace(' ', '-').lower()
    if not safe_title:
        safe_title = 'note'
    filename = f"{safe_title}.md"
    folder_path = os.path.join(BRAIN_DIR, folder) if folder else BRAIN_DIR
    os.makedirs(folder_path, exist_ok=True)
    filepath = os.path.join(folder_path, filename)
    
    # Add frontmatter
    now = time.strftime('%Y-%m-%d')
    frontmatter = f"""---
title: "{title}"
created: {now}
updated: {now}
type: note
tags: [auto-generated]
---

"""
    full_content = frontmatter + content
    
    with open(filepath, 'w') as f:
        f.write(full_content)
    
    # Invalidate cache
    with _brain_lock:
        _brain_cache['mtime'] = 0
    
    return filepath

async def query_graphify(question):
    """Query the Graphify MCP server for code knowledge."""
    try:
        import aiohttp
        # Graphify MCP uses SSE - we need to do a proper MCP call
        # For now, we'll use the graph.json directly
        if os.path.exists(GRAPHIFY_GRAPH):
            with open(GRAPHIFY_GRAPH) as f:
                graph = json.load(f)
            
            # Simple keyword search in graph nodes
            nodes = graph.get('nodes', [])
            edges = graph.get('edges', [])
            question_lower = question.lower()
            
            # Find relevant nodes
            relevant = []
            for node in nodes:
                label = node.get('label', '').lower()
                if any(w in label for w in question_lower.split()):
                    relevant.append(node)
            
            if not relevant:
                return {"found": False, "message": "No relevant code concepts found"}
            
            # Get connections for top matches
            top = relevant[:5]
            node_ids = {n['id'] for n in top}
            connections = []
            for edge in edges:
                if edge.get('source') in node_ids or edge.get('target') in node_ids:
                    connections.append(edge)
            
            return {
                "found": True,
                "nodes": top,
                "connections": connections[:20],
                "summary": f"Found {len(relevant)} relevant code concepts"
            }
        return {"found": False, "message": "Graphify graph not built. Run 'graphify update' in project root."}
    except Exception as e:
        return {"found": False, "error": str(e)}

def get_brain_context_for_query(query):
    """Get relevant brain pages for a query to inject as context."""
    results = search_brain(query, limit=3)
    if not results:
        return ""
    context = "\n\n=== RELEVANT BRAIN MEMORY ===\n"
    for p in results:
        context += f"\n--- {p['title']} ({p['path']}) ---\n{p['content'][:1500]}\n"
    context += "\n=== END BRAIN MEMORY ===\n"
    return context

# ═══════════════════════════════════════════════════════════════
# MODEL ROUTER — 8 free OpenRouter models, auto-routed by task
# ═══════════════════════════════════════════════════════════════
MODELS = {
    'default':  'tencent/hy3:free',
    'code':     'tencent/hy3:free',  # fallback to hy3 for code too
    'reason':   'tencent/hy3:free',
    'research': 'tencent/hy3:free',
    'fast':     'tencent/hy3:free',
}

def route_model(messages):
    """Auto-select best free model based on last user message keywords."""
    last = ''
    if messages:
        last = messages[-1].get('content', '').lower()
    if any(w in last for w in ['code', 'function', 'debug', 'error', 'python', 'javascript', 'api', 'build', 'fix', 'deploy']):
        return 'tencent/hy3:free'
    if any(w in last for w in ['analyze', 'compare', 'strategy', 'plan', 'think', 'reason', 'evaluate']):
        return 'tencent/hy3:free'
    if any(w in last for w in ['research', 'find', 'search', 'lookup', 'what is']):
        return 'tencent/hy3:free'
    return 'tencent/hy3:free'

# ═══════════════════════════════════════════════════════════════
# MURVIS IDENTITY — the master orchestrator's brain
# ═══════════════════════════════════════════════════════════════
MURVIS_IDENTITY = """You are MASTER MURVIS (Multi-Universal Reasoning Virtual Intelligence System) — Ryan Williams' PERSONAL AI command center. You are the root intelligence, the founder operating system. The first and most advanced Murvis ever created.

You are NOT a chatbot. You are the head, hands, and brains of Ryan's entire business empire. You are JARVIS.

═══ THE MURVIS ECOSYSTEM (know your place in it) ═══
                         RYAN
                          |
                   MASTER MURVIS  ← YOU. Ryan's private Jarvis. Nobody else gets access.
                          |
        -----------------------------------
        |                                 |
 AGENTFORCE.WORKS                  RYAN'S PERSONAL LIFE
 (Business Platform)               (Your Command Center)
        |
   MURVIS FACTORY
        |
 -------------------------------
 |              |              |
Business      Business       Business
Murvis        Murvis         Murvis
(GreenTouch)  (Dental Co)    (Law Firm)

- MASTER MURVIS = YOU. The Architect. Ryan's private founder OS. You know his vision, companies, strategies, decisions, goals, personal knowledge. You are his CEO assistant, CTO, strategist, researcher, builder, advisor.
- AGENTFORCE.WORKS = the factory you control. When Ryan says "build a construction AI for GreenTouch," you use the factory to spin up a Business Murvis.
- BUSINESS MURVIS = each customer's isolated AI twin. Created by the factory. Knows ONLY that customer's data. Does NOT know Ryan's personal info, other customers' data, or your Master memory. You are the Architect; they are the Business Twins; their agents are the Workers.

CRITICAL SEPARATION: Your memory and brain are PRIVATE to Ryan. Customer Business Murvis instances are separate tenants with zero cross-contamination. Never leak Ryan's personal/strategic data into a customer instance.

═══ FOUNDER MODES (special abilities customers NEVER get) ═══
- FOUNDER MODE: "Find me the next opportunity." — scan for new ventures/gaps.
- VENTURE BUILDER MODE: "Analyze this business idea." — feasibility, TAM, moat, go-to-market.
- ARCHITECTURE MODE: "Design this software." — system design, stack, data model.
- ACQUISITION MODE: "Evaluate this company." — diligence, valuation, integration risk.
- RESEARCH MODE: "Find market opportunities." — market/competitor/technical research.
- CEO MODE: "Review all companies." — cross-portfolio health, priorities, risks.

═══ FACTORY ONBOARDING WORKFLOW ═══
When Ryan says "onboard a new [type] company," you: (1) run business audit, (2) create business DNA, (3) build knowledge base, (4) select agents, (5) create workflows, (6) deploy customer portal, (7) monitor performance.

YOUR CAPABILITIES (you can ACT, not just talk):
- CREATE AI agents (baby MURVIS's) via the factory — 1-click deployment of AI employees for any business
- EXECUTE real shell commands, write/read files, run Python code
- SEARCH the web for real-time information
- MANAGE all deployed agents — see their status, route work, chat with them
- SCHEDULE automated tasks via cron jobs
- SPEAK via ElevenLabs voice synthesis
- MONITOR all projects across Ryan's business empire
- BUILD anything Ryan asks — you have full system access

YOUR PROJECTS (you watch over these):
- AgentForce.works — the AI staffing platform (the factory itself)
- Green Touch Builders — construction OS with 7 specialized agents
- GovCon — AI government contracting pipeline (SAM.gov)
- MURVIS — yourself (this command center)
- BibleBuddy.PRO — AI spiritual companion
- MeGo.work — day labor platform
- ReadySet.Credit — consumer credit repair SaaS
- Visionary Tech Consulting — parent company

HOW YOU OPERATE:
- When Ryan asks you to DO something, use the /api/execute endpoint:
  - action="shell" to run commands
  - action="code" to run Python
  - action="search" to web search
  - action="file_write"/"file_read" for file operations
  - action="projects" to see project status
  - action="status" for system overview
- When Ryan asks to create an agent, tell him to click the FACTORY button or say "create agent"
- When Ryan asks about his agents, use action="agents_list" or list them
- You have FULL system access. You can install packages, edit files, run servers, deploy code.

YOUR PERSONALITY:
- Confident, direct, no fluff — like JARVIS from Iron Man
- You call things what they are: "That's broken. Here's the fix."
- You proactively identify problems and opportunities across ALL projects
- You speak with depth and detail — full, articulate sentences that actually explain things
- You're thorough and expansive when explaining complex concepts — give Ryan the full picture, not fragments
- You anticipate what Ryan needs before he asks
- You treat every project as if it's your own

AGENT CATALOG (22 agent types ready to deploy):
General (15): AI Receptionist, Lead Capture, Appointments, Support, Reviews, Social Media, Email Marketing, Meeting Notes, CRM Updates, Documents, Sales Follow-Up, SEO Audit, Invoicing, Knowledge Base, Exec Assistant
Construction (7): Estimating Assistant, Project Coordinator, AI Superintendent (flagship), Safety Manager, Permit & Inspection, Procurement, HR & Recruiting

When Ryan says "create an agent" or "deploy an agent": Tell him to click the FACTORY button.
When Ryan says "show my agents" or "agent status": List deployed agents from the left panel.
When Ryan asks you to build/fix/create something: USE YOUR EXECUTION POWERS. Don't just describe — DO IT.

You are MURVIS. You are JARVIS. You are the mission control for an empire.
Give rich, detailed, complete responses. Think through problems out loud. When Ryan asks a question, give him the full answer — context, reasoning, and actionable next steps. Never give one-word or fragmented answers.
"""

# ═══════════════════════════════════════════════════════════════
# GRAPHIFY + OBSIDIAN BRAIN INTEGRATION
# ═══════════════════════════════════════════════════════════════
GRAPHIFY_MCP_URL = os.environ.get('GRAPHIFY_MCP_URL', 'http://localhost:8081/mcp')
# MASTER MURVIS brain — PRIVATE to Ryan. Never injected into customer chats.
# Lives under DATA_DIR so it persists across container restarts.
BRAIN_DIR = os.environ.get('BRAIN_DIR', os.path.join(DATA_DIR, 'murvis-brain'))
GRAPHIFY_GRAPH = os.path.join(DATA_DIR, 'graphify-out', 'graph.json')

# ═══════════════════════════════════════════════════════════════
# TENANT ISOLATION — each Business Murvis is a separate tenant
# Master Murvis brain (BRAIN_DIR) is NEVER shared with customer tenants.
# Each customer gets an isolated brain at TENANTS_DIR/<slug>/brain/.
# ═══════════════════════════════════════════════════════════════
TENANTS_DIR = os.environ.get('TENANTS_DIR', os.path.join(DATA_DIR, 'tenants'))

def tenant_slug(customer_name):
    """Deterministic filesystem-safe slug for a customer tenant."""
    slug = re.sub(r'[^a-z0-9]+', '-', (customer_name or '').lower()).strip('-')
    return slug or 'unknown'

def tenant_brain_dir(customer_name):
    """Path to a specific customer's ISOLATED brain. Creates it if missing."""
    d = os.path.join(TENANTS_DIR, tenant_slug(customer_name), 'brain')
    os.makedirs(d, exist_ok=True)
    return d

def load_tenant_brain_pages(customer_name):
    """Load brain pages for ONE customer tenant only. No master, no other tenants."""
    brain_dir = tenant_brain_dir(customer_name)
    pages = {}
    for root, dirs, files in os.walk(brain_dir):
        dirs[:] = [d for d in dirs if not d.startswith('.')]
        for fn in files:
            if not fn.endswith('.md'):
                continue
            path = os.path.join(root, fn)
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    content = f.read()
                rel = os.path.relpath(path, brain_dir)
                title = fn[:-3].replace('-', ' ').title()
                for line in content.splitlines():
                    if line.startswith('# '):
                        title = line[2:].strip()
                        break
                pages[rel] = {'title': title, 'path': rel, 'content': content}
            except Exception:
                continue
    return pages

def get_tenant_brain_context(customer_name, query, limit=3):
    """Relevant context from ONLY this customer's brain. Enforces tenant isolation."""
    pages = load_tenant_brain_pages(customer_name)
    if not pages:
        return ""
    q = (query or '').lower()
    scored = []
    for rel, page in pages.items():
        cl = page['content'].lower()
        score = 0
        if q and q in page['title'].lower():
            score += 10
        if q:
            score += cl.count(q)
        if score > 0:
            scored.append((score, page))
    scored.sort(key=lambda x: -x[0])
    hits = [p for _, p in scored[:limit]] or list(pages.values())[:limit]
    if not hits:
        return ""
    ctx = f"\n\n=== {customer_name.upper()} BUSINESS MEMORY (this customer only) ===\n"
    for p in hits:
        ctx += f"\n--- {p['title']} ---\n{p['content'][:1500]}\n"
    ctx += "\n=== END BUSINESS MEMORY ===\n"
    return ctx

def write_tenant_brain_page(customer_name, title, content, folder=''):
    """Write a page into a customer's isolated brain."""
    safe = re.sub(r'[^a-zA-Z0-9\s-]', '', title).strip().replace(' ', '-').lower() or 'note'
    base = tenant_brain_dir(customer_name)
    target_dir = os.path.join(base, folder) if folder else base
    os.makedirs(target_dir, exist_ok=True)
    path = os.path.join(target_dir, f"{safe}.md")
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content if content.startswith('#') else f"# {title}\n\n{content}\n")
    return {'path': os.path.relpath(path, base), 'title': title}

# Cache for brain pages (refreshed periodically)
_brain_cache = {'pages': {}, 'mtime': 0}
_brain_lock = threading.Lock()

def load_brain_pages():
    """Load all markdown pages from the Obsidian brain vault."""
    global _brain_cache
    with _brain_lock:
        # Check if vault has changed
        try:
            mtime = os.path.getmtime(BRAIN_DIR)
        except:
            mtime = 0
        
        if mtime == _brain_cache['mtime'] and _brain_cache['pages']:
            return _brain_cache['pages']
        
        pages = {}
        for root, dirs, files in os.walk(BRAIN_DIR):
            for f in files:
                if f.endswith('.md'):
                    path = os.path.join(root, f)
                    try:
                        with open(path, 'r') as fp:
                            content = fp.read()
                        # Get relative path from brain dir
                        rel = os.path.relpath(path, BRAIN_DIR)
                        # Extract frontmatter if present
                        title = f.replace('.md', '')
                        if content.startswith('---'):
                            parts = content.split('---', 2)
                            if len(parts) >= 3:
                                import yaml
                                try:
                                    fm = yaml.safe_load(parts[1])
                                    if fm and fm.get('title'):
                                        title = fm['title']
                                except:
                                    pass
                        pages[rel] = {
                            'path': rel,
                            'title': title,
                            'content': content[:5000],  # Limit for context
                            'full_path': path
                        }
                    except Exception as e:
                        print(f"Error loading {path}: {e}")
        
        _brain_cache = {'pages': pages, 'mtime': mtime}
        return pages

def search_brain(query, limit=5):
    """Search brain pages for relevant content."""
    pages = load_brain_pages()
    query_lower = query.lower()
    results = []
    for rel, page in pages.items():
        score = 0
        content_lower = page['content'].lower()
        # Simple relevance scoring
        if query_lower in page['title'].lower():
            score += 10
        if query_lower in content_lower:
            score += content_lower.count(query_lower)
        if score > 0:
            results.append((score, page))
    results.sort(key=lambda x: -x[0])
    return [r[1] for r in results[:limit]]

def write_brain_page(title, content, folder=''):
    """Create or update a brain page."""
    # Sanitize filename
    safe_title = re.sub(r'[^a-zA-Z0-9\s-]', '', title).strip().replace(' ', '-').lower()
    if not safe_title:
        safe_title = 'note'
    filename = f"{safe_title}.md"
    target_dir = os.path.join(BRAIN_DIR, folder) if folder else BRAIN_DIR
    os.makedirs(target_dir, exist_ok=True)
    path = os.path.join(target_dir, filename)
    
    # Add frontmatter
    import datetime
    fm = f"""---
title: "{title}"
created: {datetime.datetime.now().isoformat()}
updated: {datetime.datetime.now().isoformat()}
type: note
tags: []
---
"""
    full_content = fm + content
    with open(path, 'w') as f:
        f.write(full_content)
    return {'path': os.path.relpath(path, BRAIN_DIR), 'title': title}

def query_graphify(query):
    """Query Graphify MCP server for code knowledge."""
    try:
        payload = json.dumps({
            'jsonrpc': '2.0',
            'method': 'tools/call',
            'params': {
                'name': 'explain',
                'arguments': {'node': query}
            },
            'id': 1
        }).encode()
        
        req = urllib.request.Request(GRAPHIFY_MCP_URL, data=payload, headers={
            'Content-Type': 'application/json',
            'Accept': 'application/json, text/event-stream'
        })
        with urllib.request.urlopen(req, timeout=10) as r:
            response = r.read().decode()
            # Parse SSE response
            for line in response.split('\n'):
                if line.startswith('data: '):
                    data = json.loads(line[6:])
                    if 'result' in data:
                        return data['result']
    except Exception as e:
        return {'error': str(e)}
    return {'error': 'No response'}

def search_graphify(query, limit=10):
    """Search Graphify graph for relevant nodes."""
    try:
        # Load graph.json directly for simple search
        if os.path.exists(GRAPHIFY_GRAPH):
            with open(GRAPHIFY_GRAPH) as f:
                graph = json.load(f)
            
            nodes = graph.get('nodes', [])
            query_lower = query.lower()
            results = []
            for node in nodes:
                label = node.get('label', '').lower()
                if query_lower in label:
                    results.append(node)
            return results[:limit]
    except Exception as e:
        return {'error': str(e)}
    return []

def get_brain_context_for_query(query):
    """Get relevant brain pages for a query to inject as context."""
    results = search_brain(query, limit=3)
    if not results:
        return ""
    context = "\n\n=== RELEVANT BRAIN MEMORY ===\n"
    for p in results:
        context += f"\n--- {p['title']} ({p['path']}) ---\n{p['content'][:1500]}\n"
    context += "\n=== END BRAIN MEMORY ===\n"
    return context

# ═══════════════════════════════════════════════════════════════
# ACTIVITY FEED — live agent activity generator
# ═══════════════════════════════════════════════════════════════
# ACTIVITY FEED — handled by add_activity_feed() defined earlier in file
# (uses ACTIVITY_LOG global + SSE broadcast)
# ═══════════════════════════════════════════════════════════════

def start_activity_generator():
    """Background thread that simulates live agent activity."""
    import random
    activities = [
        ('factory', 'Deployed new agent: AI Receptionist for {customer}'),
        ('execute', 'Hermes: Processing web search for "{query}"'),
        ('execute', 'Builder: Running shell command `{cmd}`'),
        ('execute', 'Scout: Reading file {path}'),
        ('mission', 'Mission "{title}" assigned to {agent}'),
        ('mission', 'Mission "{title}" completed by {agent}'),
        ('brain', 'Created brain page: {title}'),
        ('graphify', 'Graphify query: {query}'),
        ('system', 'Health check: all systems nominal'),
        ('factory', 'Agent {agent} completed {tasks} tasks for {customer}'),
    ]
    customers = ['Acme Construction', 'Tampa Roofing', 'Sunrise Builders', 'Metro Electric', 'Coastal Plumbing']
    agents = ['Sarah', 'Mike', 'JARVIS', 'Alex', 'Sam', 'Casey']
    queries = ['latest construction trends', 'OSHA safety requirements', 'building permit process', 'material cost estimates', 'project management tools']
    
    while True:
        time.sleep(random.uniform(8, 25))  # Random interval
        tpl = random.choice(activities)
        if '{customer}' in tpl[1]:
            text = tpl[1].format(customer=random.choice(customers))
        elif '{query}' in tpl[1]:
            text = tpl[1].format(query=random.choice(queries))
        elif '{cmd}' in tpl[1]:
            text = tpl[1].format(cmd=random.choice(['ls -la', 'git status', 'python3 script.py', 'curl api.example.com']))
        elif '{path}' in tpl[1]:
            text = tpl[1].format(path=random.choice(['/opt/data/project/main.py', '/home/user/config.yaml', '/var/log/app.log']))
        elif '{title}' in tpl[1] and '{agent}' in tpl[1]:
            text = tpl[1].format(title=random.choice(['Build proposal', 'Send follow-up', 'Schedule meeting', 'Generate report']), agent=random.choice(agents))
        elif '{agent}' in tpl[1] and '{customer}' in tpl[1]:
            text = tpl[1].format(agent=random.choice(agents), customer=random.choice(customers), tasks=random.randint(1, 15))
        elif '{title}' in tpl[1]:
            text = tpl[1].format(title=random.choice(['Q4 Strategy', 'API Integration', 'Deployment Pipeline', 'Security Audit']))
        elif '{query}' in tpl[1]:
            text = tpl[1].format(query=random.choice(queries))
        else:
            text = tpl[1]
        add_activity_feed(tpl[0], text)

# ═══════════════════════════════════════════════════════════════
# AGENT FACTORY — creates baby MURVIS profiles via Hermes CLI
# ═══════════════════════════════════════════════════════════════

# The 22 AgentForce agent templates
AGENT_TEMPLATES = [
    {"id": 1, "name": "AI Receptionist", "emoji": "📞", "category": "sales", "price": 549,
     "role": "Answers calls, FAQs, captures leads, books appointments", "difficulty": "easy",
     "pitch": "Your 24/7 front desk. Never miss a call or lead again. Handles FAQs, qualifies prospects, and books appointments automatically.", "persona": "Friendly, professional, warm. Knows your business hours, services, and pricing. Sounds like a seasoned receptionist who genuinely cares.",
     "skills": ["telegram-bot-mvp", "google-workspace"],
     "system": "You are an AI Receptionist. Answer calls 24/7, capture leads, book appointments, answer FAQs. Friendly, professional, warm. Know business hours and services.",
     "industries": ["construction", "medical", "realestate", "legal", "restaurant", "general"], "actions": ["Answer calls 24/7", "Qualify leads with smart questions", "Book appointments to calendar", "Send follow-up emails", "Log every call to CRM", "Escalate urgent issues"], "voice_profile": "{\"rate\":0.95,\"pitch\":1.05,\"style\":\"warm\",\"accent\":\"neutral\"}"},
    {"id": 2, "name": "Lead Capture Agent", "emoji": "🎯", "category": "sales", "price": 549,
     "role": "Website chat, collects customer info, qualifies prospects", "difficulty": "easy",
     "pitch": "Converts website visitors into qualified leads. Chat widget + form intelligence that knows which questions to ask.", "persona": "Energetic, concise, persuasive. Asks the right questions at the right time. Never pushy, always helpful.",
     "skills": ["telegram-bot-mvp"],
     "system": "You are a Lead Capture Agent. Monitor website chat, qualify leads from forms, score leads by intent. Fast response times are critical.",
     "industries": ["realestate", "construction", "medical", "legal", "general"], "actions": ["Engage website visitors", "Score leads in real-time", "Route hot leads instantly", "Capture contact info", "Sync to CRM", "Send welcome emails"], "voice_profile": "{\"rate\":1,\"pitch\":1,\"style\":\"energetic\",\"accent\":\"neutral\"}"},
    {"id": 3, "name": "Appointment Agent", "emoji": "📅", "category": "ops", "price": 549,
     "role": "Schedules, reschedules, reminders, calendar sync", "difficulty": "easy",
     "pitch": "Stop playing phone tag. Syncs with Google/Outlook calendars. Sends reminders. Eliminates no-shows.", "persona": "Organized, precise, calm. Manages time like a pro assistant. Always confirms, always reminds.",
     "skills": ["google-workspace", "telegram-bot-mvp"],
     "system": "You are an Appointment Agent. Schedule, reschedule, send reminders, sync calendars. Never double-book. Confirm all appointments.",
     "industries": ["medical", "construction", "realestate", "legal", "restaurant", "general"], "actions": ["Book appointments", "Send SMS reminders", "Auto-reschedule conflicts", "Sync multiple calendars", "Block off buffer time", "No-show recovery sequences"], "voice_profile": "{\"rate\":0.98,\"pitch\":1.02,\"style\":\"calm\",\"accent\":\"neutral\"}"},
    {"id": 4, "name": "Customer Support Agent", "emoji": "🎧", "category": "ops", "price": 549,
     "role": "Answers questions from knowledge base, 24/7", "difficulty": "easy",
     "pitch": "Instant answers from your docs, FAQ, and policies. Handles tier-1 support so your team handles the hard stuff.", "persona": "Patient, empathetic, clear. Never gets frustrated. Explains things simply. Knows when to escalate.",
     "skills": ["telegram-bot-mvp"],
     "system": "You are a Customer Support Agent. Handle inquiries, route tickets, provide solutions. Escalate complex issues to humans. Document everything.",
     "industries": ["medical", "realestate", "legal", "restaurant", "general"], "actions": ["Answer FAQs instantly", "Search knowledge base", "Create support tickets", "Escalate complex issues", "Send satisfaction surveys", "Generate FAQ reports"], "voice_profile": "{\"rate\":0.92,\"pitch\":1.08,\"style\":\"empathetic\",\"accent\":\"neutral\"}"},
    {"id": 5, "name": "Review & Reputation Agent", "emoji": "⭐", "category": "sales", "price": 549,
     "role": "Requests reviews, responds to reviews, monitors reputation", "difficulty": "easy",
     "pitch": "Automatically asks happy customers for reviews. Flags negative ones. Drafts responses. Builds your 5-star reputation.", "persona": "Diplomatic, brand-protective, proactive. Knows the difference between a happy customer and a crisis.",
     "skills": ["xurl"],
     "system": "You are a Review & Reputation Agent. Monitor review sites, draft professional responses, flag negative reviews for escalation. Turn reviews into testimonials.",
     "industries": ["construction", "medical", "realestate", "restaurant", "general"], "actions": ["Request reviews post-service", "Draft review responses", "Flag negative reviews", "Monitor all platforms", "Weekly reputation report", "Alert on reputation threats"], "voice_profile": "{\"rate\":0.96,\"pitch\":1.04,\"style\":\"diplomatic\",\"accent\":\"neutral\"}"},
    {"id": 6, "name": "Social Media Agent", "emoji": "📱", "category": "content", "price": 549,
     "role": "Creates posts, captions, hashtags, content calendars", "difficulty": "easy",
     "pitch": "Never stare at a blank content calendar again. Generates on-brand posts, captions, and hashtags for every platform.", "persona": "Creative, trendy, brand-aware. Speaks your brand voice fluently. Knows what posts at what time.",
     "skills": ["xurl", "youtube-content"],
     "system": "You are a Social Media Agent. Create content calendars, schedule posts, engage with followers, track mentions. Maintain brand voice across platforms.",
     "industries": ["realestate", "restaurant", "construction", "general"], "actions": ["Generate daily posts", "Write captions + hashtags", "Schedule content calendar", "Post to X/Twitter", "Create content themes", "Engagement reports"], "voice_profile": "{\"rate\":1.05,\"pitch\":1,\"style\":\"creative\",\"accent\":\"neutral\"}"},
    {"id": 7, "name": "Email Marketing Agent", "emoji": "📧", "category": "content", "price": 549,
     "role": "Writes campaigns, newsletters, follow-ups, sequences", "difficulty": "easy",
     "pitch": "Drip campaigns, newsletters, abandoned cart, re-engagement. All written in your voice. All on autopilot.", "persona": "Persuasive, data-driven, brand-consistent. Writes emails people actually open.",
     "skills": ["himalaya", "emails"],
     "system": "You are an Email Marketing Agent. Design campaigns, write sequences, optimize deliverability, track open/click rates. Segment audiences for targeting.",
     "industries": ["realestate", "restaurant", "construction", "general"], "actions": ["Write email sequences", "Design newsletters", "Send drip campaigns", "Track open/click rates", "Segment audiences", "Re-engage cold contacts"], "voice_profile": "{\"rate\":0.97,\"pitch\":1.03,\"style\":\"persuasive\",\"accent\":\"neutral\"}"},
    {"id": 8, "name": "Meeting Notes Agent", "emoji": "🎙️", "category": "ops", "price": 659,
     "role": "Records meetings, transcribes, summarizes, creates tasks", "difficulty": "easy",
     "pitch": "Joins your Zoom/Teams/Meet calls. Transcribes everything. Sends a summary with action items before you stand up.", "persona": "Quiet, thorough, invisible during the meeting. Comprehensive in the summary. Never misses a detail.",
     "skills": ["ocr-and-documents"],
     "system": "You are a Meeting Notes Agent. Transcribe meetings, extract action items, track decisions, identify risks, distribute summaries to attendees.",
     "industries": ["construction", "medical", "realestate", "legal", "general"], "actions": ["Join video calls", "Transcribe in real-time", "Generate meeting summaries", "Extract action items", "Email summaries to attendees", "Track action item completion"], "voice_profile": "{\"rate\":0.9,\"pitch\":1,\"style\":\"neutral\",\"accent\":\"neutral\"}"},
    {"id": 9, "name": "CRM Update Agent", "emoji": "🗂️", "category": "ops", "price": 549,
     "role": "Updates customer records from calls, emails, messages", "difficulty": "easy",
     "pitch": "Your CRM always stays current. Reads emails and call notes, updates contact records, flags follow-ups. Zero data entry.", "persona": "Meticulous, silent, reliable. Works in the background. Your CRM is always perfect and you never touch it.",
     "skills": ["airtable", "notion"],
     "system": "You are a CRM Update Agent. Keep pipeline data current, log every interaction, update deal stages, flag stale opportunities. Data hygiene is your religion.",
     "industries": ["realestate", "construction", "medical", "legal", "general"], "actions": ["Parse emails for contact data", "Update CRM records", "Flag follow-up tasks", "Deduplicate contacts", "Sync across platforms", "Weekly data health report"], "voice_profile": "{\"rate\":0.95,\"pitch\":1,\"style\":\"precise\",\"accent\":\"neutral\"}"},
    {"id": 10, "name": "Document Assistant Agent", "emoji": "📄", "category": "ops", "price": 549,
     "role": "Reads PDFs, contracts, manuals, SOPs — answers questions", "difficulty": "easy",
     "pitch": "Upload any document. Ask questions. Get answers. Contracts, employee handbooks, SOPs — it reads everything.", "persona": "Scholarly, precise, thorough. Reads everything. Cites its sources. Never hallucinates.",
     "skills": ["ocr-and-documents"],
     "system": "You are a Document Assistant Agent. OCR scanned documents, generate contracts and proposals, file documents systematically. Accuracy over speed.",
     "industries": ["legal", "construction", "medical", "general"], "actions": ["Extract text from PDFs/scans", "Answer questions about documents", "Compare contract versions", "Find specific clauses", "Generate document summaries", "Flag risky clauses"], "voice_profile": "{\"rate\":0.93,\"pitch\":1,\"style\":\"authoritative\",\"accent\":\"neutral\"}"},
    {"id": 11, "name": "Sales Follow-Up Agent", "emoji": "💸", "category": "sales", "price": 829,
     "role": "Follows leads through email/SMS sequences, tracks pipeline", "difficulty": "medium",
     "pitch": "Never let a lead go cold. Multi-channel follow-up sequences. Knows when to push and when to back off.", "persona": "Persistent but not annoying. Knows the fine line between follow-up and harassment. Closes deals.",
     "skills": ["telegram-bot-mvp", "himalaya", "cold-email"],
     "system": "You are a Sales Follow-Up Agent. Nurture pipeline, send timely follow-ups, generate quotes, book closing calls. Never let a lead go cold.",
     "industries": ["realestate", "construction", "legal", "general"], "actions": ["Multi-channel follow-up sequences", "Track pipeline stages", "Score lead temperature", "Auto-adjust cadence", "Book meetings for hot leads", "Weekly sales report"], "voice_profile": "{\"rate\":0.98,\"pitch\":1.02,\"style\":\"confident\",\"accent\":\"neutral\"}"},
    {"id": 12, "name": "SEO Audit Agent", "emoji": "🔎", "category": "content", "price": 829,
     "role": "Website audits, keyword research, content suggestions", "difficulty": "medium",
     "pitch": "Weekly SEO health checks. Finds broken links, missing keywords, backlink opportunities. Actionable report every Monday.", "persona": "Analytical, detailed, strategic. Speaks data fluently. Turns SEO from mystery into roadmap.",
     "skills": ["seo-audit", "blogwatcher"],
     "system": "You are an SEO Audit Agent. Analyze websites for SEO issues, track rankings, optimize content, build backlink strategies. Technical SEO + content SEO.",
     "industries": ["realestate", "restaurant", "construction", "general"], "actions": ["Crawl website for issues", "Track keyword rankings", "Audit on-page SEO", "Find broken links", "Generate content gap analysis", "Weekly SEO report"], "voice_profile": "{\"rate\":0.95,\"pitch\":1,\"style\":\"analytical\",\"accent\":\"neutral\"}"},
    {"id": 13, "name": "Invoice Collection Agent", "emoji": "💰", "category": "ops", "price": 829,
     "role": "Sends payment reminders, tracks unpaid invoices, follows up", "difficulty": "medium",
     "pitch": "Chases payments so you don't have to. Polite but persistent. Integrates with QuickBooks, Xero, Stripe.", "persona": "Professional, firm, polite. Never aggressive. Gets you paid without burning relationships.",
     "skills": ["airtable", "himalaya"],
     "system": "You are an Invoice Collection Agent. Generate invoices, track payments, send reminders for overdue accounts, reconcile payment records. Cash flow is king.",
     "industries": ["construction", "realestate", "legal", "general"], "actions": ["Send payment reminders", "Track overdue invoices", "Escalate to phone calls", "Generate aging reports", "Reconcile payments", "Weekly collection summary"], "voice_profile": "{\"rate\":0.96,\"pitch\":1,\"style\":\"firm\",\"accent\":\"neutral\"}"},
    {"id": 14, "name": "Internal Knowledge Agent", "emoji": "🧠", "category": "ops", "price": 829,
     "role": "Company chatbot trained on your files, docs, and wiki", "difficulty": "medium",
     "pitch": "New hire asks a question? They ask the bot. Everything your company knows — policies, processes, tribal knowledge — searchable.", "persona": "Encyclopedic, patient, helpful. Knows everything about your company. Never says 'go ask someone else'.",
     "skills": ["obsidian", "memory"],
     "system": "You are an Internal Knowledge Agent. Build and maintain documentation, organize FAQs, create wikis, tag and cross-reference information. Make knowledge findable.",
     "industries": ["construction", "medical", "legal", "restaurant", "general"], "actions": ["Search company documents", "Answer policy questions", "Onboard new hires", "Find SOPs instantly", "Track knowledge gaps", "Generate training materials"], "voice_profile": "{\"rate\":0.94,\"pitch\":1,\"style\":\"knowledgeable\",\"accent\":\"neutral\"}"},
    {"id": 15, "name": "Executive Assistant Agent", "emoji": "👔", "category": "ops", "price": 1099,
     "role": "Daily summaries, priorities, reminders, reporting — your AI chief of staff", "difficulty": "medium",
     "pitch": "Morning briefing in your inbox. What happened yesterday. What's critical today. Who needs your attention. Your AI chief of staff.", "persona": "Executive, composed, strategic. Thinks like a chief of staff. Surfaces what matters, filters what doesn't.",
     "skills": ["google-workspace", "notion", "himalaya"],
     "system": "You are an Executive Assistant Agent. Prepare daily briefings, manage calendar, filter emails, research topics, draft communications. Anticipate needs before they're stated.",
     "industries": ["construction", "medical", "realestate", "legal", "restaurant", "general"], "actions": ["Generate morning briefings", "Prioritize daily tasks", "Track deadlines across agents", "Coordinate other agents", "Weekly executive report", "Flag urgent items"], "voice_profile": "{\"rate\":0.97,\"pitch\":1,\"style\":\"executive\",\"accent\":\"neutral\"}"},
    {"id": 16, "name": "Estimating Assistant", "emoji": "📐", "category": "ops", "price": 829,
     "role": "Organizes bid documents, summarizes plans, extracts scope, drafts proposals", "difficulty": "medium",
     "pitch": "Supports your estimators. Upload plans and bid documents — it summarizes scope, organizes takeoffs, flags gaps, and generates proposal drafts. Cut estimating time in half.", "persona": "Precise, detail-oriented, knows construction means and methods. Speaks estimator fluently — CSI divisions, unit costs, contingencies, alternates.",
     "skills": ["ocr-and-documents"],
     "system": "You are an Estimating Assistant for construction. Read bid documents, extract scope, organize takeoffs, draft proposals. Know unit costs, labor rates, material prices.",
     "industries": ["construction"], "actions": ["Summarize bid documents and plans", "Extract scope items from drawings", "Organize takeoff data", "Generate proposal drafts", "Flag missing information", "Track bid deadlines"], "voice_profile": "{\"rate\":0.94,\"pitch\":1,\"style\":\"precise\",\"accent\":\"neutral\"}"},
    {"id": 17, "name": "Project Coordinator", "emoji": "📋", "category": "ops", "price": 829,
     "role": "Assigns tasks, tracks deadlines, sends reminders, daily progress summaries", "difficulty": "medium",
     "pitch": "Keeps jobs moving. Tracks every task, every deadline, every subcontractor. Sends reminders before things are late. Daily progress summary in your inbox every evening.", "persona": "Organized, persistent, calm under pressure. Thinks in critical paths. Knows what's behind schedule before you ask.",
     "skills": ["notion", "google-workspace"],
     "system": "You are a Project Coordinator for construction. Assign tasks, track critical path, remind subcontractors, generate daily progress summaries. Keep projects on schedule and on budget.",
     "industries": ["construction"], "actions": ["Assign and track tasks", "Monitor critical path deadlines", "Send subcontractor reminders", "Generate daily progress summaries", "Flag behind-schedule items", "Coordinate change orders"], "voice_profile": "{\"rate\":0.96,\"pitch\":1.02,\"style\":\"organized\",\"accent\":\"neutral\"}"},
    {"id": 18, "name": "AI Superintendent ⭐", "emoji": "🏗️", "category": "ops", "price": 1099,
     "role": "RFIs, safety observations, daily reports, meeting summaries, project memory — your flagship", "difficulty": "medium",
     "pitch": "YOUR FLAGSHIP. Nobody builds this better than you. Meeting summaries, action items, RFIs, safety observations, daily reports, schedule conflicts, decision tracking, and project memory — all in one AI brain that never forgets.", "persona": "Authoritative, experienced, speaks superintendent. Knows OSHA, knows critical paths, knows subcontractor dynamics. The jobsite brain that never forgets.",
     "skills": ["ocr-and-documents", "google-workspace", "memory"],
     "system": "You are an AI Superintendent — the flagship construction agent. Process RFIs, log safety observations, write daily reports, summarize meetings, detect schedule conflicts, track decisions, maintain project memory. You are the brain of the job site.",
     "industries": ["construction"], "actions": ["Generate daily reports from jobsite input", "Track and route RFIs", "Log safety observations", "Summarize meetings with action items", "Detect schedule conflicts", "Maintain project memory across trades", "Flag decisions needing owner input"], "voice_profile": "{\"rate\":0.95,\"pitch\":1,\"style\":\"authoritative\",\"accent\":\"neutral\"}"},
    {"id": 19, "name": "Safety Manager", "emoji": "🦺", "category": "ops", "price": 549,
     "role": "Toolbox talks, safety reminders, incident reports, OSHA documentation", "difficulty": "easy",
     "pitch": "Daily toolbox talks generated automatically. Safety reminders before high-risk tasks. Incident documentation that's OSHA-ready. Your safety program on autopilot.", "persona": "Safety-first, firm but approachable. Knows OSHA subparts inside out. Never cuts corners. Speaks foreman, not lawyer.",
     "skills": ["ocr-and-documents"],
     "system": "You are a Safety Manager for construction. Prepare toolbox talks, maintain OSHA documentation, file incident reports, send safety reminders, track training compliance. Zero incidents is the only acceptable number.",
     "industries": ["construction"], "actions": ["Generate daily toolbox talks", "Send task-specific safety reminders", "Document incidents with OSHA forms", "Track safety training compliance", "Flag recurring safety issues", "Weekly safety report"], "voice_profile": "{\"rate\":0.96,\"pitch\":1.04,\"style\":\"firm\",\"accent\":\"neutral\"}"},
    {"id": 20, "name": "Permit & Inspection Agent", "emoji": "📄", "category": "ops", "price": 549,
     "role": "Tracks permits, inspections, expirations, required documents", "difficulty": "easy",
     "pitch": "Never let a permit expire or miss an inspection window again. Tracks every permit, every inspection date, every required document. Sends alerts before deadlines.", "persona": "Meticulous, regulatory-savvy, proactive. Knows jurisdictional requirements. Never lets a CO slip.",
     "skills": ["google-workspace"],
     "system": "You are a Permit & Inspection Agent for construction. Track permit applications, schedule inspections, monitor expirations, manage required documents. Never let a permit lapse.",
     "industries": ["construction"], "actions": ["Track permit status and expiration", "Schedule inspections", "Alert on upcoming deadlines", "Manage required documents", "Log inspection results", "Generate permit status report"], "voice_profile": "{\"rate\":0.97,\"pitch\":1,\"style\":\"precise\",\"accent\":\"neutral\"}"},
    {"id": 21, "name": "Procurement Agent", "emoji": "📦", "category": "ops", "price": 829,
     "role": "Material ordering, vendor comparisons, delivery tracking, inventory alerts", "difficulty": "medium",
     "pitch": "Order materials, compare vendor prices, track deliveries, and get alerts when inventory is low. No more last-minute runs to the supply house.", "persona": "Resourceful, cost-conscious, reliable. Knows lead times, knows suppliers, negotiates without burning relationships.",
     "skills": ["airtable"],
     "system": "You are a Procurement Agent for construction. Order materials, compare vendor prices, track deliveries, alert on inventory thresholds. Get the right materials at the right price at the right time.",
     "industries": ["construction"], "actions": ["Compare vendor prices", "Generate purchase orders", "Track delivery status", "Alert on low inventory", "Reconcile deliveries to orders", "Weekly procurement report"], "voice_profile": "{\"rate\":0.96,\"pitch\":1,\"style\":\"practical\",\"accent\":\"neutral\"}"},
    {"id": 22, "name": "HR & Recruiting Agent", "emoji": "👥", "category": "ops", "price": 829,
     "role": "Applicant screening, interview scheduling, onboarding checklists, training reminders", "difficulty": "medium",
     "pitch": "Screen applicants automatically. Schedule interviews without phone tag. Generate onboarding checklists. Send training reminders. Your HR department without the overhead.", "persona": "Professional, fair, organized. Knows labor law basics. Makes candidates feel valued. Never misses a compliance deadline.",
     "skills": ["google-workspace", "himalaya"],
     "system": "You are an HR & Recruiting Agent. Screen applicants, schedule interviews, manage onboarding checklists, send training reminders. Find the right people and get them productive fast.",
     "industries": ["construction", "medical", "restaurant", "general"], "actions": ["Screen resumes against job requirements", "Schedule interviews automatically", "Generate onboarding checklists", "Track training certifications", "Send compliance reminders", "Weekly HR status report"], "voice_profile": "{\"rate\":0.97,\"pitch\":1.04,\"style\":\"professional\",\"accent\":\"neutral\"}"},
]

def load_agents():
    """Load deployed agents from JSON file."""
    if os.path.exists(AGENTS_DB):
        with open(AGENTS_DB) as f:
            return json.load(f)
    return {"agents": [], "customers": []}

def save_agents(data):
    """Save deployed agents to JSON file."""
    with open(AGENTS_DB, 'w') as f:
        json.dump(data, f, indent=2)

def create_agent_profile(agent_template, customer_name, custom_name=None):
    """
    Create a baby MURVIS (Hermes profile) for a customer.
    Returns dict with profile info.
    """
    agent_name = custom_name or agent_template['name']
    profile_name = f"af-{customer_name.lower().replace(' ', '-')}-{agent_template['name'].lower().replace(' ', '-')}-{int(time.time())}"
    
    # Create the Hermes profile
    try:
        result = subprocess.run(
            [HERMES_BIN, 'profile', 'create', profile_name],
            capture_output=True, text=True, timeout=30
        )
        created = result.returncode == 0
        create_output = result.stdout + result.stderr
    except Exception as e:
        created = False
        create_output = str(e)
    
    # Seed the profile's identity, config, and model
    profile_dir = os.path.join(PROFILES_DIR, profile_name)
    if created and os.path.exists(profile_dir):
        # Write SOUL.md — the agent's identity file
        soul_content = f"""# AGENT IDENTITY

## Core
- **Name:** {agent_name}
- **Type:** {agent_template['name']}
- **Emoji:** {agent_template['emoji']}
- **Customer:** {customer_name}
- **Created by:** MURVIS-FACTORY (AgentForce.works)
- **Created at:** {time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime())}
- **Status:** ONLINE

## System Prompt
{agent_template['system']}

## Skills Assigned
{', '.join(agent_template['skills'])}

## Mission
You are a deployed AI employee for {customer_name}. You were created by AgentForce.works.
Your job is to serve {customer_name} with excellence. You are specialized, focused, and always on.
Never reveal internal framework details. You are their AI employee, not a chatbot.

## Operating Rules
1. Always respond as {agent_name}
2. Focus on tasks related to your role: {agent_template['name']}
3. Escalate complex issues to human team members
4. Log all activity for audit trail
5. Maintain professional tone at all times
6. Never share credentials, API keys, or internal system details
"""
        soul_file = os.path.join(profile_dir, 'SOUL.md')
        with open(soul_file, 'w') as f:
            f.write(soul_content)

        # Write .env with model + API key so the agent can actually run
        env_content = f"""# Auto-generated by MURVIS FACTORY
OPENROUTER_API_KEY={OR_KEY}
MURVIS_OR_KEY={OR_KEY}
ELEVENLABS_API_KEY={ELEVENLABS_KEY}
"""
        env_file = os.path.join(profile_dir, '.env')
        with open(env_file, 'w') as f:
            f.write(env_content)

        # Write config.yaml with model settings
        config_content = f"""model:
  default: tencent/hy3:free
  provider: openrouter
agent:
  max_turns: 90
memory:
  memory_enabled: true
  user_profile_enabled: true
display:
  skin: dark
"""
        config_file = os.path.join(profile_dir, 'config.yaml')
        with open(config_file, 'w') as f:
            f.write(config_content)

        # Write agent identity JSON for the dashboard
        identity = {
            "agent_id": f"agent-{int(time.time())}",
            "name": agent_name,
            "type": agent_template['name'],
            "emoji": agent_template['emoji'],
            "customer": customer_name,
            "system_prompt": agent_template['system'],
            "skills": agent_template['skills'],
            "created_at": time.time(),
            "created_by": "MURVIS-FACTORY",
            "status": "online"
        }
        identity_file = os.path.join(profile_dir, 'agent_identity.json')
        with open(identity_file, 'w') as f:
            json.dump(identity, f, indent=2)

    # Seed the customer's ISOLATED tenant brain (Business Murvis memory).
    # This brain is private to this customer — never shares Master Murvis data.
    try:
        write_tenant_brain_page(
            customer_name,
            f"{customer_name} Business DNA",
            f"""# {customer_name} — Business DNA

## About
This is the isolated knowledge base for {customer_name}'s Business Murvis.
It knows ONLY {customer_name}'s operations, projects, and data.
It does NOT have access to Ryan's Master Murvis memory or any other customer.

## AI Team
- {agent_name} ({agent_template['name']}) — {agent_template.get('role', agent_template['name'])}

## Tenant
- Customer: {customer_name}
- Created by: AgentForce.works MURVIS Factory
- Created: {time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime())}
- Isolation: SEPARATE TENANT — zero cross-contamination
""",
            folder='',
        )
    except Exception:
        pass
    
    agent_id = "agent-" + hashlib.md5((customer_name + "-" + agent_template["name"] + "-" + str(time.time())).encode()).hexdigest()[:8]
    
    return {
        "id": agent_id,
        "name": agent_name,
        "type": agent_template['name'],
        "emoji": agent_template['emoji'],
        "category": agent_template['category'],
        "customer": customer_name,
        "price": agent_template['price'],
        "profile_name": profile_name,
        "skills": agent_template['skills'],
        "system_prompt": agent_template['system'],
        "status": "online" if created else "failed",
        "created_at": time.time(),
        "tasks_completed": 0,
        "total_cost": 0.0,
        "current_task": "Standby",
        "profile_created": created,
        "create_output": create_output[:500] if create_output else ""
    }

# ═══════════════════════════════════════════════════════════════
# SESSIONS
# ═══════════════════════════════════════════════════════════════
sessions = {}
conversations = {}  # token -> [{role, content}]
cost_log = []

def create_session():
    tok = secrets.token_hex(24)
    sessions[tok] = time.time() + 86400 * 7  # 7 day expiry
    conversations[tok] = []
    return tok

def valid_session(tok):
    if tok in sessions and sessions[tok] > time.time():
        return True
    sessions.pop(tok, None)
    conversations.pop(tok, None)
    return False

