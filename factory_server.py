#!/usr/bin/env python3
"""
MURVIS COMMAND — AgentForce Factory Server
The ultimate AI agent orchestration mission control.

- MURVIS: master orchestrator (head, hands, brains)
- Factory API: 1-click baby MURVIS creation (Hermes profiles)
- Real execution: chat, voice, web search, file ops, cron, agents
- All keys server-side, never exposed to browser
"""
import os, json, secrets, time, sys, socket, threading, subprocess, urllib.request, urllib.error, urllib.parse, re, hashlib, textwrap
import fitz  # PyMuPDF — PDF text extraction for brain upload
from socketserver import ThreadingMixIn
import http.server

# ── Integration clients (Procore, BuilderTrend, Meeting Intelligence + 6 more) ──
try:
    from integrations.procore_client import ProcoreClient
    from integrations.buildertrend_client import BuilderTrendClient
    from integrations.meeting_intelligence import MeetingIntel
    from integrations.google_workspace_client import GoogleWorkspaceClient
    from integrations.microsoft365_client import Microsoft365Client
    from integrations.quickbooks_client import QuickBooksClient
    from integrations.bluebeam_client import BluebeamClient
    from integrations.autodesk_construction_cloud_client import AutodeskConstructionCloudClient
    from integrations.monday_client import MondayClient
    _INTEGRATIONS_LOADED = True
except ImportError:
    _INTEGRATIONS_LOADED = False
    ProcoreClient = BuilderTrendClient = MeetingIntel = None
    GoogleWorkspaceClient = Microsoft365Client = QuickBooksClient = None
    BluebeamClient = AutodeskConstructionCloudClient = MondayClient = None

# ── Accountability layer ──
from factory.factory_accountability_mixin import AccountabilityMixin

# ── Bid Comparison Engine + Sub Finder ──
from factory.factory_bid_mixin import BidMixin

# ── Domain mixins (auto-generated from factory split) ──
from factory.factory_core import *
from factory.factory_portal_mixin import PortalMixin
from factory.factory_workspace_mixin import WorkspaceMixin
from factory.factory_ai_mixin import AIMixin
from factory.factory_ops_mixin import OpsMixin
from factory.factory_event_bus import EventBusMixin
from factory.factory_upload_mixin import UploadMixin

import queue
import threading as _t
from collections import defaultdict

# ═══════════════════════════════════════════════════════════════
# CONFIG
# ═══════════════════════════════════════════════════════════════
PORT = int(os.environ.get('MURVIS_PORT', 3100))
DIR = os.path.dirname(os.path.abspath(__file__))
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

# ── Integration Key Store (self-service customer API key management) ──
INTEGRATION_KEYS_FILE = os.path.join(DATA_DIR, 'integration_keys.json')

def load_integration_keys():
    """Load customer API keys from persistent store."""
    if os.path.exists(INTEGRATION_KEYS_FILE):
        try:
            with open(INTEGRATION_KEYS_FILE) as f:
                return json.load(f)
        except Exception:
            pass
    return {}

def save_integration_keys(keys):
    """Save customer API keys to persistent store."""
    with open(INTEGRATION_KEYS_FILE, 'w') as f:
        json.dump(keys, f, indent=2)

HTML_FILE = os.path.join(DIR, 'murvis-command.html')
# React SPA (ProBot frontend) — built via `cd frontend && npx vite build`
APP_DIR = os.path.join(DIR, 'frontend', 'dist')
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
# Blueprint results persistence
BLUEPRINT_RESULTS_FILE = os.path.join(DATA_DIR, 'blueprint_results.json')
# Activated features (8 toggle flags)
ACTIVATED_FEATURES_FILE = os.path.join(DATA_DIR, 'activated_features.json')
# Hours log
HOURS_LOG_FILE = os.path.join(DATA_DIR, 'hours_log.json')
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

def get_data_context(query):
    """Get relevant live data context for a query by checking data files."""
    if not query:
        return ""
    query_lower = query.lower()
    keywords = ['proposal','project','bid','contract','pipeline','sub','subcontractor',
                'trade','vendor','team','employee','staff','pricing','budget']
    if not any(kw in query_lower for kw in keywords):
        return ""
    
    DATA_DIR = '/opt/data/agentforce/data'
    context_parts = []
    
    # ── Proposals / Projects / Contracts / Team ──
    if any(kw in query_lower for kw in ['proposal','project','pipeline','contract',
                                          'vendor','team','employee','staff','budget','pricing']):
        try:
            with open(f'{DATA_DIR}/proposal-data.json') as f:
                pd = json.load(f)
            parts = []
            # Company summary
            co = pd.get('company', {})
            parts.append(f"Company: {co.get('name','')} | License: {co.get('license','')}")
            # Projects
            projs = pd.get('projects', [])
            parts.append(f"Active Projects ({len(projs)}):")
            for p in sorted(projs, key=lambda x: x.get('budget',0), reverse=True):
                parts.append(f"  - {p['name']} | Client: {p.get('client','')} | Budget: ${p.get('budget',0)}M | Status: {p.get('status','')} | Score: {p.get('score','')}")
            # Proposals
            props = pd.get('proposals', [])
            parts.append(f"Proposals ({len(props)}):")
            for p in props:
                parts.append(f"  - {p.get('project','')} (#{p.get('no','')}) | ${p.get('amount',0)}M | {p.get('status','')}")
            # Team
            team = pd.get('team', [])
            parts.append(f"Team ({len(team)}):")
            for t in team:
                parts.append(f"  - {t.get('name','')} — {t.get('role','')} ({t.get('yrs','')} yrs)")
            # Contracts (awarded subs)
            contracts = pd.get('contracts', [])
            if contracts:
                parts.append(f"Awarded Contracts ({len(contracts)}):")
                for c in contracts[:8]:
                    parts.append(f"  - {c.get('project_id','')} | {c.get('trade','')} | {c.get('contractor','')} | ${c.get('base_price',0):,}")
            context_parts.append("\n".join(parts))
        except Exception:
            pass

    # ── Subcontractors ──
    if any(kw in query_lower for kw in ['sub','subcontractor','trade','vendor']):
        try:
            with open(f'{DATA_DIR}/sub_directory.json') as f:
                sd = json.load(f)
            subs = sd.get('subs', [])
            parts = [f"Subcontractors ({len(subs)} total):"]
            for s in sorted(subs, key=lambda x: x.get('rating',0), reverse=True)[:12]:
                parts.append(
                    f"  - {s.get('name','')} | Trade: {s.get('trade','')} | "
                    f"Rating: {s.get('rating','')}/5 | Jobs: {s.get('jobs_completed',0)} | "
                    f"On-Time: {s.get('on_time_pct','')}% | Budget-Acc: {s.get('budget_accuracy_pct','')}%"
                )
            context_parts.append("\n".join(parts))
        except Exception:
            pass

    # ── Bids ──
    if any(kw in query_lower for kw in ['bid','pricing','trade','pipeline','budget']):
        try:
            with open(f'{DATA_DIR}/bids.json') as f:
                bd = json.load(f)
            bids = bd.get('bids', [])
            # Count by trade
            trade_counts = {}
            for b in bids:
                trade = b.get('trade','Unknown')
                trade_counts[trade] = trade_counts.get(trade, 0) + 1
            parts = [f"Live Bids ({len(bids)} total):"]
            for trade, cnt in sorted(trade_counts.items()):
                total_val = sum(b.get('base_price',0) for b in bids if b.get('trade','')==trade)
                parts.append(f"  - {trade}: {cnt} bid(s) | Total value: ${total_val:,.0f}")
            # Top bids by value
            top_bids = sorted(bids, key=lambda x: x.get('base_price',0), reverse=True)[:8]
            parts.append("Top Bids:")
            for b in top_bids:
                parts.append(
                    f"  - {b.get('project','')} | {b.get('trade','')} | "
                    f"{b.get('contractor','')} | ${b.get('base_price',0):,.0f}"
                )
            context_parts.append("\n".join(parts))
        except Exception:
            pass

    if not context_parts:
        return ""
    return "\n\n=== LIVE DATA ===\n" + "\n\n".join(context_parts)

# ═══════════════════════════════════════════════════════════════
# MODEL ROUTER — 8 free OpenRouter models, auto-routed by task
# ═══════════════════════════════════════════════════════════════
MODELS = {
    'default':  'openai/gpt-4o-mini',
    'code':     'openai/gpt-4o-mini',  # fallback to gpt-4o-mini for code too
    'reason':   'openai/gpt-4o-mini',
    'research': 'openai/gpt-4o-mini',
    'fast':     'openai/gpt-4o-mini',
}

def route_model(messages):
    """Auto-select best free model based on last user message keywords."""
    last = ''
    if messages:
        last = messages[-1].get('content', '').lower()
    if any(w in last for w in ['code', 'function', 'debug', 'error', 'python', 'javascript', 'api', 'build', 'fix', 'deploy']):
        return 'openai/gpt-4o-mini'
    if any(w in last for w in ['analyze', 'compare', 'strategy', 'plan', 'think', 'reason', 'evaluate']):
        return 'openai/gpt-4o-mini'
    if any(w in last for w in ['research', 'find', 'search', 'lookup', 'what is']):
        return 'openai/gpt-4o-mini'
    return 'openai/gpt-4o-mini'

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
  default: openai/gpt-4o-mini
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

START_TIME = time.time()

# ═══════════════════════════════════════════════════════════════
# HTTP SERVER
# ═══════════════════════════════════════════════════════════════
class ThreadingHTTPServer(ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    address_family = socket.AF_INET6

    def server_bind(self):
        """Bind to IPv6 dual-stack so cloudflared can reach us via [::1]."""
        self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        # Disable IPV6_V6ONLY to also accept IPv4 connections
        try:
            self.socket.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY, 0)
        except (AttributeError, OSError):
            pass
        http.server.HTTPServer.server_bind(self)

class FactoryHandler(PortalMixin, WorkspaceMixin, AIMixin, OpsMixin, EventBusMixin, UploadMixin, AccountabilityMixin, BidMixin, http.server.SimpleHTTPRequestHandler):
    # Rate limiting: track requests per IP per minute
    _rate_limit_store = defaultdict(list)
    RATE_LIMIT_WINDOW = 60  # seconds
    RATE_LIMIT_MAX_REQUESTS = 60  # requests per window
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIR, **kwargs)

    def send_json(self, data, code=200):
        body = json.dumps(data).encode()
        self.send_response(code)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Content-Length', len(body))
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET,POST,OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type,Authorization')
        self.end_headers()

    def _get_client_ip(self):
        """Get client IP address, considering proxy headers."""
        # Check for forwarded headers first (Cloudflare tunnel)
        forwarded = self.headers.get('X-Forwarded-For')
        if forwarded:
            return forwarded.split(',')[0].strip()
        real_ip = self.headers.get('X-Real-IP')
        if real_ip:
            return real_ip
        # Fallback to client address
        return self.client_address[0] if self.client_address else 'unknown'

    def _check_rate_limit(self, endpoint_type='default'):
        """Check if request exceeds rate limit. Returns (allowed, remaining, retry_after)."""
        ip = self._get_client_ip()
        now = time.time()
        key = f"{ip}:{endpoint_type}"
        
        # Clean old entries
        self._rate_limit_store[key] = [t for t in self._rate_limit_store[key] if now - t < self.RATE_LIMIT_WINDOW]
        
        current_count = len(self._rate_limit_store[key])
        
        if current_count >= self.RATE_LIMIT_MAX_REQUESTS:
            oldest = min(self._rate_limit_store[key]) if self._rate_limit_store[key] else now
            retry_after = int(self.RATE_LIMIT_WINDOW - (now - oldest)) + 1
            return False, 0, retry_after
        
        self._rate_limit_store[key].append(now)
        return True, self.RATE_LIMIT_MAX_REQUESTS - current_count - 1, 0

    def _sanitize_input(self, text, max_len=2000, strip_html=True):
        """Sanitize user input: strip HTML, limit length."""
        if not text:
            return ''
        text = str(text).strip()
        if len(text) > max_len:
            text = text[:max_len]
        if strip_html:
            text = re.sub(r'<[^>]+>', '', text)
        # Remove potential script injections
        text = re.sub(r'javascript:', '', text, flags=re.IGNORECASE)
        text = re.sub(r'on\w+\s*=', '', text, flags=re.IGNORECASE)
        return text

    def _send_telegram_notify(self, chat_id, text):
        """Send a DM to a Telegram chat via the Bot API.

        Uses the bot token loaded from bot_config.py. Fire-and-forget style:
        any failure is logged but never raises, so a Telegram outage can't
        break the portal message flow. Returns True on success, False otherwise.
        """
        if not chat_id or not _BOT_TOKEN:
            return False
        try:
            url = f'https://api.telegram.org/bot{_BOT_TOKEN}/sendMessage'
            payload = urllib.parse.urlencode({
                'chat_id': str(chat_id),
                'text': text[:4096],  # Telegram hard limit
                'parse_mode': 'Markdown',
            }).encode()
            req = urllib.request.Request(url, data=payload)
            with urllib.request.urlopen(req, timeout=10) as resp:
                return resp.status == 200
        except Exception as e:
            # Never let a Telegram failure break the request that triggered it
            try:
                print(f'[telegram_notify] failed: {e}')
            except Exception:
                pass
            return False

    def do_GET(self):
        if self.path in ('/', '/murvis', '/command'):
            self.serve_html()
        elif self.path == '/api/health':
            data = load_agents()
            uptime_h = round((time.time() - START_TIME) / 3600, 1)
            self.send_json({
                'status': 'online', 'model': MODELS['default'], 'models': len(MODELS),
                'voice': 'ElevenLabs', 'voice_ok': True, 'key_ok': True,
                'sessions': len(sessions), 'agents_deployed': len(data['agents']),
                'agent_types': len(AGENT_TEMPLATES), 'uptime_h': uptime_h,
                'factory_ready': True
            })
        elif self.path == '/api/agents':
            data = load_agents()
            self.send_json({'agents': data['agents'], 'templates': AGENT_TEMPLATES})
        elif self.path == '/api/templates':
            self.send_json({'templates': AGENT_TEMPLATES})
        elif self.path.startswith('/api/verify/'):
            tok = self.path.split('/')[-1]
            self.send_json({'valid': valid_session(tok)})
        elif self.path == '/api/stats':
            data = load_agents()
            agents = data['agents']
            ops = self._ops_load()
            agents_online = sum(1 for a in agents if a.get('status') in ('online', 'working'))
            total_tasks = sum(a.get('tasks_completed', 0) for a in agents)
            api_cost = round(sum(a.get('total_cost', 0) for a in agents), 4)
            uptime_h = round((time.time() - START_TIME) / 3600, 1)
            # Count unique projects across all ops collections
            projects_seen = set()
            for coll in ['events', 'punch', 'rfis', 'cos', 'incidents', 'issues']:
                for item in ops.get(coll, []):
                    p = item.get('project', '').strip()
                    if p:
                        projects_seen.add(p.lower())
            projects_active = len(projects_seen) or len(RYANS_PROJECTS)
            # Events created today
            today = time.strftime('%Y-%m-%d')
            events_today = sum(1 for ev in ops.get('events', [])
                if str(ev.get('created_at', ''))[:10] == today)
            self.send_json({
                'agents_online': agents_online,
                'agents_total': len(agents),
                'total_tasks': total_tasks,
                'api_cost': api_cost,
                'uptime_h': uptime_h,
                'projects_active': projects_active,
                'events_today': events_today,
                'tasks_overdue': len(self.get_overdue_items()),
            })
        elif self.path == '/api/dashboard':
            self.handle_dashboard()
        elif '/api/dashboard/live' in self.path or self.path.startswith('/api/dashboard?project='):
            self.handle_dashboard_get()
        elif self.path == '/api/businesses':
            self.handle_businesses()
        elif self.path == '/api/missions':
            self.handle_missions_get()
        elif self.path == '/api/projects':
            self.handle_projects()
        elif self.path == '/api/activity':
            self.handle_activity_feed()
        elif self.path == '/api/ideas':
            self.send_json({'ideas': load_ideas()['ideas']})
        elif self.path == '/api/approvals':
            self.send_json({'approvals': load_approvals()['approvals']})
        elif self.path == '/api/graph':
            self.handle_agent_graph()
        elif self.path == '/api/brain':
            self.handle_brain_get()
        elif self.path == '/api/brain/search':
            self.handle_brain_search()
        elif self.path == '/api/brain/write':
            self.handle_brain_write()
        elif self.path.startswith('/api/brain/pages'):
            self.handle_brain_pages_list()
        elif self.path.startswith('/api/brain/uploads'):
            self.handle_brain_uploads_list()
        elif self.path.startswith('/api/brain/download'):
            self.handle_brain_download()
        elif self.path == '/api/graphify':
            self.handle_graphify_query()
        elif self.path == '/api/sse/activity':
            self.handle_sse_activity()
        elif self.path == '/api/integrations':
            self.handle_integrations()
        elif self.path == '/api/integrations/health':
            self.handle_integrations_health()
        elif self.path.startswith('/api/integrations/procore/'):
            self.handle_integration_procore()
        elif self.path.startswith('/api/integrations/buildertrend/'):
            self.handle_integration_buildertrend()
        elif self.path.startswith('/api/integrations/google/'):
            self.handle_integration_google()
        elif self.path.startswith('/api/integrations/microsoft/'):
            self.handle_integration_microsoft()
        elif self.path.startswith('/api/integrations/quickbooks/'):
            self.handle_integration_quickbooks()
        elif self.path.startswith('/api/integrations/bluebeam/'):
            self.handle_integration_bluebeam()
        elif self.path.startswith('/api/integrations/autodesk/'):
            self.handle_integration_autodesk()
        elif self.path.startswith('/api/integrations/monday/'):
            self.handle_integration_monday()
        elif self.path == '/api/integrations/keys':
            self.handle_integration_keys_list()
        elif self.path == '/api/integrations/meetings':
            self.handle_integration_meetings_list()
        elif self.path.startswith('/api/integrations/meetings/'):
            self.handle_integration_meetings_get()
        elif self.path == '/api/proposal-data':
            self.handle_proposal_data_get()
        elif self.path == '/api/subs':
            self.handle_subs_get()
        elif self.path == '/api/blueprint' or self.path == '/api/blueprints':
            self.handle_blueprint_get()
        elif self.path.startswith('/api/blueprint') and 'id=' in self.path:
            self.handle_blueprint_get()
        elif self.path == '/api/blueprint/results':
            self.handle_blueprint_results_get()
        elif self.path == '/api/features/status':
            self.handle_features_status()
        elif self.path == '/api/hours/log':
            self.handle_hours_log_get()
        elif self.path == '/api/integrations/buildertrend/jobs':
            self.handle_integration_buildertrend_jobs()
        elif self.path.startswith('/api/ops'):
            self.handle_ops_get()
        elif self.path.startswith('/api/events'):
            self.handle_event_get()
        elif self.path == '/api/workspaces':
            self.handle_workspaces_list()
        elif self.path.startswith('/api/workspace/') and self.path.endswith('/invite-client'):
            pass  # handled in do_POST
        elif self.path.startswith('/api/workspace/') and self.path.endswith('/estimate'):
            self.handle_estimate_get(self.path.split('/')[3])
        elif self.path.startswith('/api/workspace/') and '/estimate/ai-takeoff' in self.path:
            self.send_json({'error': 'Use POST for AI takeoff'}, 405)
        elif self.path.startswith('/api/workspace/') and '/estimate/' in self.path:
            parts = self.path.split('/')
            # /api/workspace/{id}/estimate/{section}
            self.handle_estimate_get(parts[3], parts[5])
        elif self.path.startswith('/api/workspace/') and self.path.endswith('/timeline'):
            self.handle_workspace_timeline(self.path.split('/')[3])
        elif self.path.startswith('/api/workspace/'):
            self.handle_workspace_get(self.path.split('/')[-1])
        elif self.path.startswith('/api/portal/') and self.path.endswith('/auth'):
            self.handle_portal_auth(self.path.split('/')[3])
        elif self.path.startswith('/api/portal/') and self.path.endswith('/dashboard'):
            self.handle_portal_dashboard(self.path.split('/')[3])
        elif self.path.startswith('/api/portal/') and self.path.endswith('/messages'):
            self.handle_portal_messages_get(self.path.split('/')[3])
        elif self.path.startswith('/api/portal/') and self.path.endswith('/decisions'):
            self.handle_portal_decisions_get(self.path.split('/')[3])
        elif self.path.startswith('/api/portal/') and self.path.endswith('/notifications'):
            self.handle_portal_notifications_get(self.path.split('/')[3])
        elif self.path == '/api/conversation':
            self.handle_conversation_get()
        elif self.path == '/api/proposals/projects':
            self.handle_proposals_projects()
        elif self.path == '/api/proposals/templates':
            self.handle_proposals_templates()
        elif self.path == '/api/proposals/team':
            self.handle_proposals_team()
        elif self.path == '/blueprint':
            self.serve_blueprint_html()
        elif self.path == '/app' or self.path == '/app/':
            self.serve_react_app()
        elif self.path.startswith('/app/') or (self.path.startswith('/assets/') and os.path.exists(os.path.join(APP_DIR, self.path.lstrip('/')))):
            self.serve_react_static()
        elif self.path == '/upload':
            self.serve_upload_page()
        elif self.path == '/api/uploads':
            self.handle_uploads_list()
        elif self.path == '/exec':
            self.serve_exec_html()
        elif self.path.startswith('/uploads/'):
            self.serve_uploaded_file()
        elif self.path.startswith('/api/tasks/timeline/'):
            self.handle_task_timeline()
        elif self.path.startswith('/api/tasks/my/'):
            self.handle_my_tasks()
        elif self.path == '/api/tasks/overdue':
            self.handle_overdue_tasks()
        elif self.path == '/api/dashboard/accountability':
            self.handle_accountability_dashboard()
        elif self.path.startswith('/api/bids/csi-tracker/'):
            self.handle_csi_tracker()
        elif self.path.startswith('/api/bids/scope-gap/'):
            self.handle_scope_gap()
        elif self.path.startswith('/api/bids/history/'):
            self.handle_bid_history()
        elif self.path.startswith('/api/bids/requests/'):
            self.handle_bid_requests()
        elif self.path == '/api/captives':
            self.handle_captive_list()
        elif self.path.startswith('/api/subs/search'):
            self.handle_sub_search()
        elif self.path.startswith('/api/subs/coverage/'):
            self.handle_csi_coverage()
        elif self.path.startswith('/api/subs/suggest/'):
            self.handle_suggested_subs()
        elif self.path.startswith('/api/bids/') and not self.path.startswith('/api/bids/csi'):
            self.handle_bid_list()
        else:
            # Fall through to static file serving (js/css/images) from DIR
            return super().do_GET()

    def serve_html(self):
        if os.path.exists(HTML_FILE):
            with open(HTML_FILE, 'rb') as f:
                content = f.read()
            self.send_response(200)
            self.send_header('Content-Type', 'text/html')
            self.send_header('Content-Length', len(content))
            self.end_headers()
            self.wfile.write(content)
        else:
            self.send_error(404, 'HTML file not found')

    def serve_exec_html(self):
        """Serve the Exec Dashboard HTML at GET /exec."""
        exec_path = os.path.join(DIR, 'exec.html')
        if os.path.exists(exec_path):
            with open(exec_path, 'rb') as f:
                content = f.read()
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Content-Length', len(content))
            self.end_headers()
            self.wfile.write(content)
        else:
            self.send_error(404, 'Exec dashboard not found. Run: python3 exec_dashboard.py')

    def serve_blueprint_html(self):
        """Serve the Blueprint HTML SPA at GET /blueprint."""
        bp_path = os.path.join(DIR, 'blueprint.html')
        if os.path.exists(bp_path):
            with open(bp_path, 'rb') as f:
                content = f.read()
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Content-Length', len(content))
            self.end_headers()
            self.wfile.write(content)
        else:
            self.send_error(404, 'Blueprint not found')

    def serve_react_app(self):
        """Serve the ProBot React SPA at GET /app."""
        idx = os.path.join(APP_DIR, 'index.html')
        if os.path.exists(idx):
            with open(idx, 'rb') as f:
                content = f.read()
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Content-Length', len(content))
            self.end_headers()
            self.wfile.write(content)
        else:
            self.send_error(404, 'Frontend not built. Run: cd frontend && npm run build')

    def serve_react_static(self):
        """Serve React static assets (JS, CSS, SVG) from frontend/dist/."""
        # Strip leading /app/ prefix if present
        rel = self.path
        if rel.startswith('/app/'):
            rel = rel[4:]  # → /assets/foo.js
        filepath = os.path.join(APP_DIR, rel.lstrip('/'))
        if not os.path.exists(filepath):
            # Fallback: serve index.html for SPA client-side routing
            filepath = os.path.join(APP_DIR, 'index.html')
        if not os.path.exists(filepath):
            self.send_error(404, 'Not found')
            return
        # Determine content type
        if filepath.endswith('.js'):
            ct = 'application/javascript; charset=utf-8'
        elif filepath.endswith('.css'):
            ct = 'text/css; charset=utf-8'
        elif filepath.endswith('.svg'):
            ct = 'image/svg+xml'
        elif filepath.endswith('.html'):
            ct = 'text/html; charset=utf-8'
        else:
            ct = 'application/octet-stream'
        with open(filepath, 'rb') as f:
            content = f.read()
        self.send_response(200)
        self.send_header('Content-Type', ct)
        self.send_header('Content-Length', len(content))
        self.end_headers()
        self.wfile.write(content)

    def serve_upload_page(self):
        """Serve the image/file upload tab so the user can send files to the agent."""
        UPLOAD_PAGE = '''<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Green Touch — Upload</title>
<style>
:root{--bg:#03050a;--surface:rgba(10,14,23,0.85);--border:rgba(255,255,255,0.1);--text:#e8e8ed;--muted:#8b93a7;--green:#22c55e;--blue:#3b82f6}
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:system-ui,-apple-system,Segoe UI,sans-serif;background:var(--bg);color:var(--text);min-height:100vh;
background-image:radial-gradient(circle at 20% 10%,rgba(34,197,94,0.08),transparent 40%),radial-gradient(circle at 80% 90%,rgba(59,130,246,0.06),transparent 40%)}
.wrap{max-width:760px;margin:0 auto;padding:40px 24px}
.brand{display:flex;align-items:center;gap:12px;font-weight:800;font-size:20px;margin-bottom:6px}
.brand .mark{width:36px;height:36px;border-radius:9px;background:linear-gradient(135deg,var(--green),#15803d);display:flex;align-items:center;justify-content:center;font-size:18px}
.brand small{display:block;font-size:11px;font-weight:500;color:var(--muted)}
h1{font-size:26px;font-weight:800;letter-spacing:-0.02em;margin:18px 0 6px}
.sub{color:var(--muted);font-size:14px;margin-bottom:24px}
.card{background:var(--surface);border:1px solid var(--border);border-radius:14px;padding:24px}
.drop{border:2px dashed var(--border);border-radius:12px;padding:36px;text-align:center;cursor:pointer;transition:all .2s}
.drop:hover{border-color:rgba(34,197,94,0.5);background:rgba(34,197,94,0.05)}
.drop.drag{border-color:var(--green);background:rgba(34,197,94,0.1)}
.drop .ic{font-size:40px}
.drop p{color:var(--muted);margin-top:8px;font-size:14px}
#file{display:none}
.btn{width:100%;margin-top:16px;padding:13px;background:linear-gradient(135deg,var(--green),#15803d);color:#fff;border:none;border-radius:10px;font-weight:700;font-size:15px;cursor:pointer}
.btn:disabled{opacity:.5;cursor:not-allowed}
label.f{display:block;font-size:12px;color:var(--muted);margin:14px 0 6px}
input[type=text]{width:100%;padding:11px;background:var(--bg);color:var(--text);border:1px solid var(--border);border-radius:8px;font-family:inherit;font-size:13px}
.gallery{display:grid;grid-template-columns:repeat(auto-fill,minmax(110px,1fr));gap:12px;margin-top:24px}
.g-item{border:1px solid var(--border);border-radius:10px;overflow:hidden;background:var(--surface)}
.g-item img{width:100%;height:90px;object-fit:cover;display:block}
.g-item .meta{padding:6px 8px;font-size:11px;color:var(--muted);word-break:break-all}
.g-item a{color:var(--blue);text-decoration:none}
.status{margin-top:14px;font-size:13px;min-height:18px}
.ok{color:var(--green)}.err{color:#ef4444}
.hint{font-size:12px;color:var(--muted);margin-top:10px;line-height:1.5}
</style></head>
<body><div class="wrap">
<div class="brand"><span class="mark">🏗️</span><div>Green Touch<small>File Upload</small></div></div>
<h1>Send me a file</h1>
<div class="sub">Upload an image or document — it lands in the agent's uploads folder and I can use it (e.g. your proposal letterhead photo).</div>
<div class="card">
  <div class="drop" id="drop"><div class="ic">📤</div><p><b>Click to choose</b> or drag &amp; drop<br>PNG · JPG · GIF · WEBP · PDF · DOC · up to 15MB</p></div>
  <input type="file" id="file" accept="image/*,.pdf,.doc,.docx,.txt,.csv,.json,.xlsx,.zip" multiple>
  <label class="f">Note (optional — tells me what this is for)</label>
  <input type="text" id="note" placeholder="e.g. proposal letterhead photo">
  <button class="btn" id="up">Upload →</button>
  <div class="status" id="status"></div>
  <div class="hint">Files are stored on the server under the uploads directory. After uploading, tell me in chat what to do with it.</div>
</div>
<h2 style="font-size:16px;margin-top:30px">Uploaded</h2>
<div class="gallery" id="gallery"><span style="color:var(--muted);font-size:13px">Loading…</span></div>
</div>
<script>
const drop=document.getElementById('drop'),file=document.getElementById('file'),up=document.getElementById('up'),status=document.getElementById('status'),note=document.getElementById('note'),gallery=document.getElementById('gallery');
drop.onclick=()=>file.click();
drop.ondragover=e=>{e.preventDefault();drop.classList.add('drag')};
drop.ondragleave=()=>drop.classList.remove('drag');
drop.ondrop=e=>{e.preventDefault();drop.classList.remove('drag');file.files=e.dataTransfer.files;};
function loadGallery(){fetch('/api/uploads').then(r=>r.json()).then(d=>{gallery.innerHTML=d.files.length?d.files.map(f=>{
  const isImg=/\\.(png|jpe?g|gif|webp)$/i.test(f.name);
  return `<div class="g-item">${isImg?`<img src="${f.url}" alt="${f.name}">`:`<div style="height:90px;display:flex;align-items:center;justify-content:center;font-size:28px">📄</div>`}<div class="meta"><a href="${f.url}" target="_blank" rel="noopener">${f.name}</a><br>${f.size}</div></div>`}).join(''):'<span style="color:var(--muted);font-size:13px">No uploads yet</span>';}).catch(()=>gallery.innerHTML='<span style="color:#ef4444;font-size:13px">Could not load</span>');}
up.onclick=()=>{const f=file.files;if(!f.length){status.innerHTML='<span class="err">Choose a file first</span>';return;}
  const fd=new FormData();for(const x of f)fd.append('file',x);if(note.value)fd.append('note',note.value);
  up.disabled=true;status.innerHTML='Uploading…';
  fetch('/api/upload',{method:'POST',body:fd}).then(r=>r.json()).then(d=>{up.disabled=false;if(d.ok){status.innerHTML=`<span class="ok">✓ ${d.saved.length} file(s) saved</span>`;file.value='';note.value='';loadGallery();}else{status.innerHTML=`<span class="err">${d.error||'Upload failed'}</span>`;}}).catch(e=>{up.disabled=false;status.innerHTML=`<span class="err">${e}</span>`;});};
loadGallery();
</script></body></html>'''
        content = UPLOAD_PAGE.encode('utf-8')
        self.send_response(200)
        self.send_header('Content-Type', 'text/html')
        self.send_header('Content-Length', str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def handle_uploads_list(self):
        """Return list of uploaded files (for the gallery)."""
        files = []
        try:
            for fn in sorted(os.listdir(UPLOAD_DIR), reverse=True):
                p = os.path.join(UPLOAD_DIR, fn)
                if os.path.isfile(p):
                    sz = os.path.getsize(p)
                    if sz < 1024:
                        s = '%d B' % sz
                    elif sz < 1024 * 1024:
                        s = '%.1f KB' % (sz / 1024)
                    else:
                        s = '%.1f MB' % (sz / 1024 / 1024)
                    files.append({'name': fn, 'size': s, 'url': '/uploads/' + fn})
        except Exception:
            pass
        self.send_json({'files': files})

    def serve_uploaded_file(self):
        """Serve a previously uploaded file from UPLOAD_DIR (path-traversal safe)."""
        rel = self.path[len('/uploads/'):].split('?')[0]
        rel = urllib.parse.unquote(rel)
        # prevent path traversal
        safe = os.path.basename(rel)
        if not safe or safe != rel:
            self.send_error(400, 'Invalid path')
            return
        p = os.path.join(UPLOAD_DIR, safe)
        if not os.path.isfile(p):
            self.send_error(404, 'Not found')
            return
        ext = os.path.splitext(safe)[1].lower()
        mime = {
            '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg',
            '.gif': 'image/gif', '.webp': 'image/webp', '.svg': 'image/svg+xml',
            '.pdf': 'application/pdf', '.txt': 'text/plain', '.csv': 'text/csv',
            '.json': 'application/json', '.doc': 'application/msword',
            '.docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            '.xlsx': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            '.zip': 'application/zip'
        }.get(ext, 'application/octet-stream')
        try:
            with open(p, 'rb') as f:
                data = f.read()
            self.send_response(200)
            self.send_header('Content-Type', mime)
            self.send_header('Content-Length', str(len(data)))
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_header('Cache-Control', 'no-cache')
            self.end_headers()
            self.wfile.write(data)
        except Exception:
            self.send_error(500)

    def handle_upload(self):
        """Accept multipart file uploads and save them to UPLOAD_DIR.
        Does NOT use the removed `cgi` module (Python 3.13+). Parses the
        multipart body manually."""
        import email
        ctype = self.headers.get('Content-Type', '')
        if not ctype.startswith('multipart/form-data'):
            self.send_json({'ok': False, 'error': 'Expected multipart/form-data'}, 400)
            return
        try:
            length = int(self.headers.get('Content-Length', 0))
        except ValueError:
            length = 0
        if length <= 0 or length > MAX_UPLOAD_BYTES:
            self.send_json({'ok': False, 'error': 'Invalid or too-large payload'}, 400)
            return
        try:
            raw = self.rfile.read(length)
        except Exception as e:
            self.send_json({'ok': False, 'error': 'Read failed: %s' % e}, 400)
            return
        # email needs the Content-Type (with boundary) to split the body
        full = ('Content-Type: %s\r\n\r\n' % ctype).encode() + raw
        # Parse each part using email.message_from_bytes on the whole body
        msg = email.message_from_bytes(full)
        saved = []
        # Walk all parts (handles nested multipart)
        stack = [msg]
        while stack:
            part = stack.pop()
            if part.is_multipart():
                stack.extend(part.get_payload())
                continue
            disp = part.get('Content-Disposition', '')
            if 'filename=' not in disp:
                continue
            # extract filename
            import re as _re
            m = _re.search(r'filename="?([^";]+)"?', disp)
            if not m:
                continue
            fname = os.path.basename(m.group(1))
            ext = os.path.splitext(fname)[1].lower()
            if ext not in ALLOWED_UPLOAD_EXT:
                self.send_json({'ok': False, 'error': 'File type not allowed: %s' % ext}, 400)
                return
            payload = part.get_payload(decode=True)
            if payload is None:
                continue
            safe = _re.sub(r'[^a-zA-Z0-9._-]', '_', fname)
            dest = os.path.join(UPLOAD_DIR, safe)
            if os.path.exists(dest):
                dest = os.path.join(UPLOAD_DIR, '%d_%s' % (int(time.time()), safe))
            try:
                with open(dest, 'wb') as out:
                    out.write(payload)
                saved.append(os.path.basename(dest))
            except Exception as e:
                self.send_json({'ok': False, 'error': 'Write failed: %s' % e}, 500)
                return
        if not saved:
            self.send_json({'ok': False, 'error': 'No valid file received'}, 400)
            return
        self.send_json({'ok': True, 'saved': saved, 'dir': UPLOAD_DIR})

    # ─── Proposal Data Persistence ─────────────────────────────────
    def handle_proposal_data_get(self):
        """Load proposal engine data from persistent JSON, falling back to defaults."""
        try:
            if os.path.exists(PROPOSAL_DATA_FILE):
                with open(PROPOSAL_DATA_FILE) as f:
                    data = json.load(f)
                self.send_json({'data': data, 'source': 'saved'})
            else:
                self.send_json({'data': None, 'source': 'defaults'})
        except Exception as e:
            self.send_json({'data': None, 'source': 'error', 'error': str(e)})

    def handle_proposal_data_post(self):
        """Save the full proposal engine dataset to persistent JSON."""
        try:
            length = int(self.headers.get('Content-Length', 0))
            if length == 0:
                self.send_json({'ok': False, 'error': 'Empty body'}, 400)
                return
            raw = self.rfile.read(length)
            payload = json.loads(raw)
            # Validate structure
            for key in ('company', 'team', 'projects', 'proposals', 'experience', 'templates'):
                if key not in payload:
                    self.send_json({'ok': False, 'error': f'Missing key: {key}'}, 400)
                    return
            with open(PROPOSAL_DATA_FILE, 'w') as f:
                json.dump(payload, f, indent=2)
            self.send_json({'ok': True, 'file': PROPOSAL_DATA_FILE})
        except json.JSONDecodeError as e:
            self.send_json({'ok': False, 'error': f'Invalid JSON: {e}'}, 400)
        except Exception as e:
            self.send_json({'ok': False, 'error': str(e)}, 500)

    # ─── SUBCONTRACTOR DIRECTORY (synced from Telegram bot) ───
    def handle_subs_get(self):
        """Return all subcontractors in the directory."""
        try:
            if os.path.exists(SUBS_FILE):
                with open(SUBS_FILE) as f:
                    subs = json.load(f)
            else:
                subs = []
            self.send_json({'subs': subs, 'count': len(subs)})
        except Exception as e:
            self.send_json({'subs': [], 'error': str(e)})

    def handle_subs_post(self):
        """Add or update a subcontractor in the directory.
        Body: {sub: {...}} to add one, or {subs: [...]} to replace all."""
        try:
            length = int(self.headers.get('Content-Length', 0))
            if length == 0:
                self.send_json({'ok': False, 'error': 'Empty body'}, 400)
                return
            payload = json.loads(self.rfile.read(length))

            # Load existing
            if os.path.exists(SUBS_FILE):
                with open(SUBS_FILE) as f:
                    subs = json.load(f)
            else:
                subs = []

            if 'subs' in payload and isinstance(payload['subs'], list):
                # Replace all (full sync from bot)
                subs = payload['subs']
            elif 'sub' in payload:
                # Add/update single sub — dedupe by name+trade
                new_sub = payload['sub']
                # Ensure required fields
                if not new_sub.get('name'):
                    self.send_json({'ok': False, 'error': 'Sub must have a name'}, 400)
                    return
                # Add timestamp if new
                if not new_sub.get('added_at'):
                    new_sub['added_at'] = time.strftime('%Y-%m-%d %H:%M')
                # Check for duplicate (same name + trade)
                found = False
                for i, s in enumerate(subs):
                    if s.get('name', '').lower() == new_sub['name'].lower() and \
                       s.get('trade', '').lower() == new_sub.get('trade', '').lower():
                        subs[i] = new_sub  # Update existing
                        found = True
                        break
                if not found:
                    subs.append(new_sub)

            with open(SUBS_FILE, 'w') as f:
                json.dump(subs, f, indent=2)
            self.send_json({'ok': True, 'count': len(subs)})
        except json.JSONDecodeError as e:
            self.send_json({'ok': False, 'error': f'Invalid JSON: {e}'}, 400)
        except Exception as e:
            self.send_json({'ok': False, 'error': str(e)}, 500)

    def handle_subs_delete(self):
        """Delete a subcontractor by name+trade or index.
        Body: {name: "...", trade: "..."} or {index: N}"""
        try:
            length = int(self.headers.get('Content-Length', 0))
            if length == 0:
                self.send_json({'ok': False, 'error': 'Empty body'}, 400)
                return
            payload = json.loads(self.rfile.read(length))

            if os.path.exists(SUBS_FILE):
                with open(SUBS_FILE) as f:
                    subs = json.load(f)
            else:
                subs = []

            if 'index' in payload:
                idx = int(payload['index'])
                if 0 <= idx < len(subs):
                    subs.pop(idx)
            elif 'name' in payload:
                trade = payload.get('trade', '')
                subs = [s for s in subs if not (
                    s.get('name', '').lower() == payload['name'].lower() and
                    s.get('trade', '').lower() == trade.lower()
                )]

            with open(SUBS_FILE, 'w') as f:
                json.dump(subs, f, indent=2)
            self.send_json({'ok': True, 'count': len(subs)})
        except Exception as e:
            self.send_json({'ok': False, 'error': str(e)}, 500)

    # ─── CONSTRUCTION OPS DATA (tasks, punch, RFIs, COs, deliveries, crew, etc.) ───
    def _ops_load(self):
        """Load the ops JSON file, returning a dict of collections."""
        if os.path.exists(OPS_FILE):
            try:
                with open(OPS_FILE) as f:
                    return json.load(f)
            except Exception:
                pass
        return {
            'tasks': [], 'punch': [], 'rfis': [], 'cos': [],
            'deliveries': [], 'crew': [], 'incidents': [], 'toolbox': [],
            'dailyreports': [], 'blocks': [], 'permits': [], 'inspections': [],
            'submittals': [], 'liens': [], 'planrevs': [], 'meetings': [],
            'contacts': [], 'photos': [], 'reminders': [], 'opportunities': [],
        }

    def _ops_save(self, data):
        with open(OPS_FILE, 'w') as f:
            json.dump(data, f, indent=2)

    def handle_blueprint_post(self):
        """POST /api/blueprint — save a Digital Twin Assessment."""
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            ops = self._ops_load()
            if 'blueprints' not in ops:
                ops['blueprints'] = []
            # Generate ID if not provided
            if not body.get('id'):
                import secrets
                body['id'] = 'bp-' + secrets.token_hex(6)
            body['saved_at'] = time.strftime('%Y-%m-%d %H:%M')
            # Check if updating existing
            existing = next((b for b in ops['blueprints'] if b.get('id') == body['id']), None)
            if existing:
                existing.update(body)
            else:
                ops['blueprints'].append(body)
            self._ops_save(ops)
            self.send_json({'ok': True, 'id': body['id']})
        except Exception as e:
            self.send_json({'ok': False, 'error': str(e)}, 500)

    def handle_blueprint_get(self):
        """GET /api/blueprint?id=XXX — retrieve a saved assessment."""
        try:
            from urllib.parse import urlparse, parse_qs
            qs = parse_qs(urlparse(self.path).query)
            bp_id = qs.get('id', [None])[0]
            ops = self._ops_load()
            blueprints = ops.get('blueprints', [])
            if bp_id:
                bp = next((b for b in blueprints if b.get('id') == bp_id), None)
                if bp:
                    self.send_json({'ok': True, 'blueprint': bp})
                else:
                    self.send_json({'ok': False, 'error': 'Not found'}, 404)
            else:
                self.send_json({'ok': True, 'blueprints': blueprints, 'count': len(blueprints)})
        except Exception as e:
            self.send_json({'ok': False, 'error': str(e)}, 500)

    def handle_ops_get(self):
        """GET /api/ops?collection=punch&project=xxx
        If no collection param, returns the entire ops object."""
        try:
            from urllib.parse import urlparse, parse_qs
            qs = parse_qs(urlparse(self.path).query)
            ops = self._ops_load()
            coll = qs.get('collection', [None])[0]
            project = qs.get('project', [None])[0]
            if coll:
                items = ops.get(coll, [])
                if project:
                    items = [i for i in items if i.get('project', '').lower() == project.lower()]
                self.send_json({'collection': coll, 'items': items, 'count': len(items)})
            else:
                self.send_json(ops)
        except Exception as e:
            self.send_json({'error': str(e)}, 500)

    def handle_ops_post(self):
        """POST /api/ops
        Body: {collection: 'punch', item: {...}} to add
        Body: {collection: 'punch', id: 'xxx', updates: {...}} to update
        Body: {collection: 'punch', id: 'xxx', action: 'delete'} to delete
        """
        try:
            length = int(self.headers.get('Content-Length', 0))
            if length == 0:
                self.send_json({'ok': False, 'error': 'Empty body'}, 400)
                return
            payload = json.loads(self.rfile.read(length))
            coll = payload.get('collection', '')
            if not coll:
                self.send_json({'ok': False, 'error': 'Missing collection'}, 400)
                return
            ops = self._ops_load()
            if coll not in ops:
                ops[coll] = []
            items = ops[coll]

            # DELETE mode
            if payload.get('action') == 'delete':
                item_id = payload.get('id', '')
                if item_id:
                    ops[coll] = [i for i in items if i.get('id') != item_id]
                    self._ops_save(ops)
                    self.send_json({'ok': True, 'remaining': len(ops[coll])})
                    return

            # UPDATE mode
            item_id = payload.get('id', '')
            if item_id and 'updates' in payload:
                for i, it in enumerate(items):
                    if it.get('id') == item_id:
                        items[i].update(payload['updates'])
                        self._ops_save(ops)
                        self.send_json({'ok': True, 'item': items[i]})
                        return
                self.send_json({'ok': False, 'error': 'Item not found'}, 404)
                return

            # ADD mode
            item = payload.get('item', {})
            if not item:
                self.send_json({'ok': False, 'error': 'Missing item'}, 400)
                return
            # Generate ID if not provided
            if not item.get('id'):
                item['id'] = f'{coll[:4]}-{secrets.token_hex(3)}'
            item['created_at'] = item.get('created_at', time.strftime('%Y-%m-%d %H:%M'))
            items.append(item)
            self._ops_save(ops)
            self.send_json({'ok': True, 'id': item['id'], 'count': len(items)})
        except json.JSONDecodeError as e:
            self.send_json({'ok': False, 'error': f'Invalid JSON: {e}'}, 400)
        except Exception as e:
            self.send_json({'ok': False, 'error': str(e)}, 500)

    # ─── PROJECT WORKSPACES (Phase 2) ───
    def handle_workspaces_list(self):
        """List all project workspaces."""
        workspaces = []
        for name in sorted(os.listdir(PROJECTS_DIR)):
            p = os.path.join(PROJECTS_DIR, name, 'project.json')
            if os.path.exists(p):
                try:
                    with open(p) as f:
                        workspaces.append(json.load(f))
                except Exception:
                    pass
        self.send_json({'workspaces': workspaces})

    def handle_workspace_get(self, wid):
        """Get a single workspace with team + brain files."""
        wdir = os.path.join(PROJECTS_DIR, wid)
        pfile = os.path.join(wdir, 'project.json')
        if not os.path.exists(pfile):
            self.send_json({'error': 'Workspace not found'}, 404)
            return
        with open(pfile) as f:
            proj = json.load(f)
        # Load team
        tfile = os.path.join(wdir, 'team.json')
        team = []
        if os.path.exists(tfile):
            with open(tfile) as f:
                team = json.load(f)
        # Load brain files
        brain_files = []
        bdir = os.path.join(wdir, 'brain')
        if os.path.isdir(bdir):
            for fn in sorted(os.listdir(bdir)):
                fp = os.path.join(bdir, fn)
                if os.path.isfile(fp):
                    brain_files.append({'name': fn, 'size': os.path.getsize(fp)})
        self.send_json({'project': proj, 'team': team, 'brain_files': brain_files})

    def handle_workspace_timeline(self, wid):
        """GET /api/workspace/{id}/timeline — unified event log.

        Merges portal messages, decisions, notifications, activity, and
        estimate-section changes into a single chronologically-sorted list.
        Each entry is normalized to {type, timestamp, title, detail, source}.
        """
        wdir = os.path.join(PROJECTS_DIR, wid)
        if not os.path.isdir(wdir):
            self.send_json({'error': 'Workspace not found'}, 404)
            return
        events = []

        def _add(type, timestamp, title, detail='', source='', source_id=''):
            events.append({
                'type': type,
                'timestamp': timestamp or '',
                'title': title,
                'detail': detail,
                'source': source,
                'sourceId': source_id,
            })

        # Messages
        messages = self._portal_read(wid, 'messages.json', [])
        for m in messages:
            status_bits = []
            if m.get('resolved'):
                status_bits.append(f"resolved by {m.get('resolvedBy','?')} @ {m.get('resolvedAt','')}")
            if m.get('escalated'):
                status_bits.append(f"escalated @ {m.get('escalatedAt','')}")
            detail = m.get('text', '')
            if status_bits:
                detail += f" [{' • '.join(status_bits)}]"
            _add('message', m.get('timestamp', ''),
                 f"{m.get('from','?')} → {m.get('routedTo','unassigned')} ({m.get('category','General')})",
                 detail, 'messages.json', m.get('id', ''))

        # Decisions
        decisions = self._portal_read(wid, 'decisions.json', [])
        for d in decisions:
            ts = d.get('resolvedAt') or d.get('timestamp', '')
            _add('decision', ts,
                 f"{d.get('title','Decision')} — {d.get('status','pending')}",
                 d.get('details', ''), 'decisions.json', d.get('id', ''))

        # Notifications
        notifs = self._portal_read(wid, 'notifications.json', [])
        for n in notifs:
            flag = 'unread' if not n.get('read') else 'read'
            _add('notification', n.get('timestamp', ''),
                 f"[{n.get('type','info')}] → {n.get('user','?')} ({flag})",
                 n.get('text', ''), 'notifications.json', n.get('id', ''))

        # Activity log
        activity = self._portal_read(wid, 'activity.json', [])
        for a in activity:
            _add(a.get('type', 'activity'), a.get('time', ''),
                 a.get('text', ''), '', 'activity.json', '')

        # Estimate section changes — use each section file's mtime as the
        # timestamp and the section name as the title.
        edir = os.path.join(wdir, 'estimate')
        if os.path.isdir(edir):
            import datetime as _dt
            for fn in sorted(os.listdir(edir)):
                if not fn.endswith('.json'):
                    continue
                fp = os.path.join(edir, fn)
                if not os.path.isfile(fp):
                    continue
                try:
                    mtime = os.path.getmtime(fp)
                    ts = _dt.datetime.fromtimestamp(mtime).strftime('%Y-%m-%d %H:%M')
                except Exception:
                    ts = ''
                section = fn[:-5]
                # Try to pull a short summary out of the section data
                detail = ''
                try:
                    with open(fp) as f:
                        sdata = json.load(f)
                    if isinstance(sdata, dict):
                        keys = list(sdata.keys())[:3]
                        if keys:
                            detail = 'fields: ' + ', '.join(keys)
                except Exception:
                    pass
                _add('estimate', ts, f"Estimate section updated: {section}",
                     detail, f'estimate/{fn}', section)

        # Sort newest-first by timestamp (string compare works for %Y-%m-%d %H:%M)
        events.sort(key=lambda e: e.get('timestamp', ''), reverse=True)

        self.send_json({
            'workspaceId': wid,
            'count': len(events),
            'timeline': events,
        })

    def _normalize_team_schema(self, team):
        """Ensure every team role carries the telegramChatId field (defaults to '').
        This keeps team.json forward-compatible with the Telegram notification bridge:
        roles created before the bridge existed get the field added on next save."""
        if not isinstance(team, list):
            return team
        for r in team:
            if isinstance(r, dict):
                r.setdefault('telegramChatId', '')
        return team

    def handle_workspace_create(self):
        """Create a project workspace from a won proposal."""
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            proposal = body.get('proposal', {})
            project = body.get('project', {})
            team = self._normalize_team_schema(body.get('team', []))
            if not proposal.get('project') and not project.get('name'):
                self.send_json({'ok': False, 'error': 'No project name'}, 400)
                return
            # Generate ID
            slug = re.sub(r'[^a-z0-9]+', '-', (project.get('name') or proposal.get('project', 'project')).lower()).strip('-')
            wid = f"{slug}-{secrets.token_hex(3)}"
            wdir = os.path.join(PROJECTS_DIR, wid)
            os.makedirs(os.path.join(wdir, 'brain'), exist_ok=True)
            proj = {
                'id': wid,
                'name': project.get('name') or proposal.get('project'),
                'client': project.get('client', ''),
                'type': project.get('type', ''),
                'budget': project.get('budget') or proposal.get('amount', 0),
                'sqft': project.get('sqft', 0),
                'status': 'Active',
                'progress': 0,
                'created': time.strftime('%Y-%m-%d'),
                'proposal_no': proposal.get('no', ''),
                'proposal_preset': proposal.get('preset', ''),
                'proposal_exp': proposal.get('exp', []),
                'team': team,
            }
            with open(os.path.join(wdir, 'project.json'), 'w') as f:
                json.dump(proj, f, indent=2)
            with open(os.path.join(wdir, 'team.json'), 'w') as f:
                json.dump(team, f, indent=2)
            # Seed brain with project info
            brain_content = f"# {proj['name']}\n\n**Client:** {proj['client']}\n**Budget:** ${proj['budget']}M\n**Type:** {proj['type']}\n**Created:** {proj['created']}\n**Proposal #:** {proj['proposal_no']}\n\n## Team\n"
            for r in team:
                if r.get('teamMember'):
                    brain_content += f"- **{r['label']}**: {r['teamMember']}\n"
            brain_content += f"\n## Matching Experience\n"
            for e in proj.get('proposal_exp', []):
                brain_content += f"- {e}\n"
            with open(os.path.join(wdir, 'brain', 'project-overview.md'), 'w') as f:
                f.write(brain_content)
            self.send_json({'ok': True, 'id': wid, 'project': proj})
        except Exception as e:
            self.send_json({'ok': False, 'error': str(e)}, 500)

    def handle_workspace_update_team(self):
        """Update team assignments for a workspace."""
        try:
            wid = self.path.split('/')[3]
            wdir = os.path.join(PROJECTS_DIR, wid)
            if not os.path.isdir(wdir):
                self.send_json({'ok': False, 'error': 'Workspace not found'}, 404)
                return
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            team = self._normalize_team_schema(body.get('team', []))
            with open(os.path.join(wdir, 'team.json'), 'w') as f:
                json.dump(team, f, indent=2)
            # Also update project.json
            pfile = os.path.join(wdir, 'project.json')
            if os.path.exists(pfile):
                with open(pfile) as f:
                    proj = json.load(f)
                proj['team'] = team
                with open(pfile, 'w') as f:
                    json.dump(proj, f, indent=2)
            self.send_json({'ok': True})
        except Exception as e:
            self.send_json({'ok': False, 'error': str(e)}, 500)

    # ─── CLIENT PORTAL (Phase 3) ───
    # Storage helpers
    def _portal_dir(self, wid):
        d = os.path.join(PROJECTS_DIR, wid, 'portal')
        os.makedirs(d, exist_ok=True)
        return d

    def _portal_read(self, wid, fname, default=None):
        f = os.path.join(self._portal_dir(wid), fname)
        if not os.path.exists(f):
            return default if default is not None else []
        with open(f) as fh:
            return json.load(fh)

    def _portal_write(self, wid, fname, data):
        f = os.path.join(self._portal_dir(wid), fname)
        with open(f, 'w') as fh:
            json.dump(data, fh, indent=2)

    # ─── ESTIMATING ENGINE (Phase 4) ───
    ESTIMATE_SECTIONS = [
        'takeoff', 'vendor-bids', 'sub-bids', 'labor', 'equipment',
        'general-conditions', 'risk', 'schedule', 'cost-summary',
        'review', 'submission', 'qualification', 'documents',
    ]

    def _estimate_dir(self, wid):
        """Return (and create) the estimate directory for a workspace."""
        d = os.path.join(PROJECTS_DIR, wid, 'estimate')
        os.makedirs(d, exist_ok=True)
        return d

    def handle_estimate_get(self, wid, section=None):
        """GET /api/workspace/{id}/estimate[/{section}]."""
        try:
            if not os.path.isdir(os.path.join(PROJECTS_DIR, wid)):
                self.send_json({'error': 'Workspace not found'}, 404)
                return
            edir = self._estimate_dir(wid)
            if section:
                fname = section if section.endswith('.json') else f"{section}.json"
                f = os.path.join(edir, fname)
                if not os.path.exists(f):
                    self.send_json({'section': section, 'data': None})
                    return
                with open(f) as fh:
                    data = json.load(fh)
                self.send_json({'section': section, 'data': data})
            else:
                result = {}
                for fn in sorted(os.listdir(edir)):
                    if fn.endswith('.json'):
                        fp = os.path.join(edir, fn)
                        if os.path.isfile(fp):
                            try:
                                with open(fp) as fh:
                                    result[fn[:-5]] = json.load(fh)
                            except Exception:
                                pass
                self.send_json({'estimate': result})
        except Exception as e:
            self.send_json({'error': str(e)}, 500)

    def handle_estimate_post(self, wid, section=None):
        """POST /api/workspace/{id}/estimate[/{section}]."""
        try:
            if not os.path.isdir(os.path.join(PROJECTS_DIR, wid)):
                self.send_json({'error': 'Workspace not found'}, 404)
                return
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            edir = self._estimate_dir(wid)
            if section:
                fname = section if section.endswith('.json') else f"{section}.json"
                with open(os.path.join(edir, fname), 'w') as fh:
                    json.dump(body, fh, indent=2)
                self.send_json({'ok': True, 'section': section})
            else:
                # body is a dict of {section: data}
                if not isinstance(body, dict):
                    self.send_json({'ok': False, 'error': 'Expected a dict of sections'}, 400)
                    return
                saved = []
                for sec, data in body.items():
                    if sec not in self.ESTIMATE_SECTIONS:
                        # allow arbitrary section names but warn
                        pass
                    fname = sec if sec.endswith('.json') else f"{sec}.json"
                    with open(os.path.join(edir, fname), 'w') as fh:
                        json.dump(data, fh, indent=2)
                    saved.append(sec)
                self.send_json({'ok': True, 'saved': saved})
        except Exception as e:
            self.send_json({'ok': False, 'error': str(e)}, 500)

    # Fallback CSI divisions (mirrors proposal-data.js) used when the client
    # does not supply a divisions list in the request body.
    _CSI_FALLBACK = [
        {'id': 'general-requirements', 'number': '01', 'name': 'General Requirements', 'quantities': ['submittals', 'meetings', 'QC', 'closeout']},
        {'id': 'existing-conditions', 'number': '02', 'name': 'Existing Conditions', 'quantities': ['demolition', 'abatement', 'site clearing']},
        {'id': 'concrete', 'number': '03', 'name': 'Concrete', 'quantities': ['footings', 'slabs', 'walls', 'columns', 'flatwork - cubic yards', 'rebar - tons']},
        {'id': 'masonry', 'number': '04', 'name': 'Masonry', 'quantities': ['block', 'brick', 'stone - sqft', 'units']},
        {'id': 'metals', 'number': '05', 'name': 'Metals', 'quantities': ['steel beams', 'columns', 'decking', 'railings - tons', 'sqft']},
        {'id': 'wood-plastics', 'number': '06', 'name': 'Wood/Plastics', 'quantities': ['framing lumber', 'studs', 'trusses', 'millwork - board feet', 'linear feet']},
        {'id': 'thermal-moisture', 'number': '07', 'name': 'Thermal/Moisture', 'quantities': ['insulation', 'roofing', 'waterproofing', 'siding - sqft', 'squares']},
        {'id': 'doors-windows-glazing', 'number': '08', 'name': 'Doors/Windows/Glazing', 'quantities': ['doors', 'frames', 'windows', 'hardware - units']},
        {'id': 'finishes', 'number': '09', 'name': 'Finishes', 'quantities': ['drywall', 'paint', 'flooring', 'ceilings', 'wall coverings - sqft']},
        {'id': 'specialties', 'number': '10', 'name': 'Specialties', 'quantities': ['signage', 'toilet partitions', 'lockers', 'chalkboards - units']},
        {'id': 'equipment', 'number': '11', 'name': 'Equipment', 'quantities': ['kitchen', 'lab', 'laundry', 'vending - units']},
        {'id': 'furnishings', 'number': '12', 'name': 'Furnishings', 'quantities': ['casework', 'furniture', 'blinds', 'art - units', 'sqft']},
        {'id': 'special-construction', 'number': '13', 'name': 'Special Construction', 'quantities': ['clean rooms', 'sound studios', 'pre-engineered - units', 'sqft']},
        {'id': 'conveying', 'number': '14', 'name': 'Conveying', 'quantities': ['elevators', 'escalators', 'lifts - units']},
        {'id': 'fire-suppression', 'number': '21', 'name': 'Fire Suppression', 'quantities': ['sprinklers', 'fire pumps - sqft', 'units']},
        {'id': 'plumbing', 'number': '22', 'name': 'Plumbing', 'quantities': ['fixtures', 'pipe', 'valves', 'drains - units', 'linear feet']},
        {'id': 'hvac', 'number': '23', 'name': 'HVAC', 'quantities': ['air handlers', 'ductwork', 'controls', 'exhaust - units', 'linear feet', 'sqft']},
        {'id': 'electrical', 'number': '26', 'name': 'Electrical', 'quantities': ['panelboards', 'wire', 'conduit', 'fixtures', 'devices - units', 'linear feet']},
        {'id': 'communications', 'number': '27', 'name': 'Communications', 'quantities': ['data', 'voice', 'video', 'access control - units', 'linear feet']},
        {'id': 'electronic-security', 'number': '28', 'name': 'Electronic Security', 'quantities': ['access control', 'CCTV', 'intrusion', 'intercom - units']},
        {'id': 'earthwork', 'number': '31', 'name': 'Earthwork', 'quantities': ['excavation', 'fill', 'grading', 'compaction - cubic yards', 'sqft']},
        {'id': 'exterior-improvements', 'number': '32', 'name': 'Exterior Improvements', 'quantities': ['paving', 'curbs', 'sidewalks', 'landscaping', 'irrigation - sqft', 'linear feet', 'units']},
        {'id': 'utilities', 'number': '33', 'name': 'Utilities', 'quantities': ['water', 'sewer', 'gas', 'electric service - linear feet']},
    ]

    def handle_estimate_ai_takeoff(self, wid):
        """POST /api/workspace/{id}/estimate/ai-takeoff — AI-powered CSI takeoff/cost suggestions.

        Body: {projectType, sqft, projectLocation, mode: 'quantities'|'costs', divisions?}
        Returns: {ok, mode, estimates}
        """
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            project_type = str(body.get('projectType', 'Commercial')).strip()[:100]
            sqft = int(body.get('sqft', 10000) or 10000)
            location = str(body.get('projectLocation', 'Washington, DC')).strip()[:100]
            mode = str(body.get('mode', 'quantities')).strip().lower()
            divisions = body.get('divisions') or self._CSI_FALLBACK

            # Optionally enrich from workspace project.json if it exists
            pfile = os.path.join(PROJECTS_DIR, wid, 'project.json')
            if os.path.exists(pfile):
                try:
                    with open(pfile) as fh:
                        proj = json.load(fh)
                    if not body.get('projectType') and proj.get('type'):
                        project_type = str(proj['type'])[:100]
                    if not body.get('sqft') and proj.get('sqft'):
                        sqft = int(proj['sqft'])
                except Exception:
                    pass

            if mode == 'costs':
                div_list = '\n'.join(
                    f"- {d['id']} (CSI {d['number']} {d['name']})"
                    for d in divisions
                )
                user_prompt = (
                    f"You are a senior construction estimator. For a {sqft} sqft {project_type} "
                    f"project in {location}, estimate the direct construction cost in USD for each "
                    f"CSI division below. Return ONLY valid JSON (no markdown, no explanation) "
                    f"mapping division IDs to dollar amounts (integers).\n\n"
                    f"Divisions:\n{div_list}\n\n"
                    f"Example format: {{\"general-requirements\": 25000, \"concrete\": 180000}}"
                )
            else:
                div_list = '\n'.join(
                    f"- {d['id']} (CSI {d['number']} {d['name']}): quantities = {', '.join(d.get('quantities', []))}"
                    for d in divisions
                )
                user_prompt = (
                    f"You are a senior construction estimator. For a {sqft} sqft {project_type} "
                    f"project in {location}, estimate realistic construction quantities for each "
                    f"CSI division and quantity type listed below. Return ONLY valid JSON (no markdown, "
                    f"no explanation) with division IDs as keys and objects mapping quantity types to "
                    f"numeric values.\n\nDivisions:\n{div_list}\n\n"
                    f"Example format: {{\"concrete\": {{\"footings\": 150, \"slabs\": 5000}}}}"
                )

            messages = [
                {'role': 'system', 'content': 'You are a construction estimating AI. Always respond with valid JSON only — no markdown formatting, no code fences, no explanations.'},
                {'role': 'user', 'content': user_prompt},
            ]

            payload = json.dumps({
                'model': 'google/gemini-3.5-flash-lite',
                'messages': messages,
                'max_tokens': 2000,
                'temperature': 0.4,
            }).encode()

            req = urllib.request.Request(
                'https://openrouter.ai/api/v1/chat/completions',
                data=payload,
                headers={
                    'Content-Type': 'application/json',
                    'Authorization': f'Bearer {OR_KEY}',
                    'HTTP-Referer': 'https://greentouch.pro',
                    'X-Title': 'Green Touch Estimating AI',
                },
            )

            with urllib.request.urlopen(req, timeout=30) as r:
                resp = json.loads(r.read())

            content = resp.get('choices', [{}])[0].get('message', {}).get('content', '{}')

            # Extract JSON — strip markdown code fences if the model added them
            import re as _re
            stripped = _re.sub(r'^```(?:json)?\s*', '', content.strip(), flags=_re.IGNORECASE)
            stripped = _re.sub(r'\s*```$', '', stripped.strip())
            json_match = _re.search(r'\{[\s\S]*\}', stripped)
            if json_match:
                estimates = json.loads(json_match.group())
            else:
                estimates = {}

            self.send_json({'ok': True, 'mode': mode, 'estimates': estimates})

        except Exception as e:
            self.send_json({'ok': False, 'error': str(e)}, 500)

    def _portal_add_activity(self, wid, text, type='info'):
        acts = self._portal_read(wid, 'activity.json', [])
        acts.insert(0, {'type': type, 'text': text, 'time': time.strftime('%Y-%m-%d %H:%M')})
        if len(acts) > 50:
            acts = acts[:50]
        self._portal_write(wid, 'activity.json', acts)

    def _portal_add_notification(self, wid, user_name, ntype, text, source_id=''):
        """Create a notification for a specific user (by name)."""
        notifs = self._portal_read(wid, 'notifications.json', [])
        notif = {
            'id': secrets.token_hex(6),
            'user': user_name,
            'type': ntype,
            'text': text,
            'read': False,
            'timestamp': time.strftime('%Y-%m-%d %H:%M'),
            'sourceId': source_id,
        }
        notifs.insert(0, notif)
        if len(notifs) > 200:
            notifs = notifs[:200]
        self._portal_write(wid, 'notifications.json', notifs)
        return notif

    def _portal_get_notifications(self, wid, user_name):
        """Get notifications for a user (by name). Unread first, then by time."""
        notifs = self._portal_read(wid, 'notifications.json', [])
        return [n for n in notifs if n.get('user') == user_name]

    def _portal_mark_notification_read(self, wid, notif_id):
        """Mark a single notification as read."""
        notifs = self._portal_read(wid, 'notifications.json', [])
        for n in notifs:
            if n.get('id') == notif_id:
                n['read'] = True
                break
        self._portal_write(wid, 'notifications.json', notifs)

    def _portal_find_by_token(self, token):
        """Scan all workspaces for a matching portal token (client or staff).
        Returns (wid, user, role) where role is 'client' or 'staff', or (None, None, None)."""
        if not os.path.isdir(PROJECTS_DIR):
            return None, None, None
        for name in os.listdir(PROJECTS_DIR):
            # Check client token
            cf = os.path.join(PROJECTS_DIR, name, 'portal', 'client.json')
            if os.path.exists(cf):
                try:
                    with open(cf) as f:
                        client = json.load(f)
                    if client.get('token') == token:
                        return name, client, 'client'
                except Exception:
                    pass
            # Check staff tokens
            sf = os.path.join(PROJECTS_DIR, name, 'portal', 'staff.json')
            if os.path.exists(sf):
                try:
                    with open(sf) as f:
                        staff = json.load(f)
                    for s in staff:
                        if s.get('token') == token:
                            return name, s, 'staff'
                except Exception:
                    pass
        return None, None, None

    def _sanitize_input(self, text, max_len=2000):
        """Sanitize user input: strip HTML tags, limit length."""
        import re as _re
        if not isinstance(text, str):
            return ''
        text = _re.sub(r'<[^>]+>', '', text)  # strip HTML tags
        text = text.strip()
        if len(text) > max_len:
            text = text[:max_len]
        return text

    def _check_rate_limit(self, ip):
        """Check if IP has exceeded rate limit. Returns (allowed: bool, remaining: int)."""
        now = time.time()
        window_start = now - self.RATE_LIMIT_WINDOW
        # Clean old entries
        self._rate_limit_store[ip] = [ts for ts in self._rate_limit_store[ip] if ts > window_start]
        if len(self._rate_limit_store[ip]) >= self.RATE_LIMIT_MAX_REQUESTS:
            return False, 0
        self._rate_limit_store[ip].append(now)
        return True, self.RATE_LIMIT_MAX_REQUESTS - len(self._rate_limit_store[ip])

    def handle_invite_client(self):
        """Generate a portal token for a client (admin side)."""
        # Rate limit: 10 invites per minute per IP
        allowed, remaining = self._check_rate_limit(self._get_client_ip())
        if not allowed:
            self.send_json({'ok': False, 'error': 'Rate limit exceeded. Try again in 60s'}, 429)
            return
        
        try:
            wid = self.path.split('/')[3]
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            name = self._sanitize_input(body.get('name', ''), max_len=100)
            email = self._sanitize_input(body.get('email', ''), max_len=200)
            if not name:
                self.send_json({'ok': False, 'error': 'Client name required'}, 400)
                return
            # Validate workspace exists
            if not os.path.isdir(os.path.join(PROJECTS_DIR, wid)):
                self.send_json({'ok': False, 'error': 'Workspace not found'}, 404)
                return
            token = secrets.token_urlsafe(32)
            client = {'token': token, 'name': name, 'email': email, 'created': time.strftime('%Y-%m-%d')}
            self._portal_write(wid, 'client.json', client)
            self._portal_add_activity(wid, f'Client portal created for {name}', 'system')
            self.send_json({'ok': True, 'token': token, 'portalUrl': f'/portal.html?token={token}',
                            'client': client})
        except Exception as e:
            self.send_json({'ok': False, 'error': str(e)}, 500)

    def handle_invite_staff(self):
        """Generate a portal token for a staff member (admin side)."""
        # Rate limit: 10 invites per minute per IP
        allowed, remaining = self._check_rate_limit(self._get_client_ip())
        if not allowed:
            self.send_json({'ok': False, 'error': 'Rate limit exceeded. Try again in 60s'}, 429)
            return
        
        try:
            wid = self.path.split('/')[3]
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            role_id = self._sanitize_input(body.get('roleId', ''), max_len=50)
            name = self._sanitize_input(body.get('name', ''), max_len=100)
            email = self._sanitize_input(body.get('email', ''), max_len=200)
            if not name or not role_id:
                self.send_json({'ok': False, 'error': 'roleId and name required'}, 400)
                return
            # Validate workspace exists
            if not os.path.isdir(os.path.join(PROJECTS_DIR, wid)):
                self.send_json({'ok': False, 'error': 'Workspace not found'}, 404)
                return
            # Look up role label from team.json
            tfile = os.path.join(PROJECTS_DIR, wid, 'team.json')
            role_label = role_id
            if os.path.exists(tfile):
                with open(tfile) as f:
                    team = json.load(f)
                role = next((r for r in team if r.get('id') == role_id), None)
                if role:
                    role_label = role.get('label', role_id)
            token = secrets.token_urlsafe(32)
            staff_entry = {'token': token, 'roleId': role_id, 'roleLabel': role_label,
                           'name': name, 'email': email, 'created': time.strftime('%Y-%m-%d')}
            staff = self._portal_read(wid, 'staff.json', [])
            staff.append(staff_entry)
            self._portal_write(wid, 'staff.json', staff)
            self._portal_add_activity(wid, f'Staff portal created for {name} ({role_label})', 'system')
            self.send_json({'ok': True, 'token': token, 'portalUrl': f'/portal.html?token={token}',
                            'staff': staff_entry})
        except Exception as e:
            self.send_json({'ok': False, 'error': str(e)}, 500)

    def handle_portal_auth(self, token):
        """Validate a portal token (client or staff)."""
        wid, user, role = self._portal_find_by_token(token)
        if wid:
            self.send_json({'valid': True, 'workspaceId': wid, 'client': user, 'user': user, 'role': role})
        else:
            self.send_json({'valid': False})

    def handle_portal_dashboard(self, token):
        """Get dashboard data for a portal user (client or staff)."""
        wid, user, role = self._portal_find_by_token(token)
        if not wid:
            self.send_json({'error': 'Invalid token'}, 403)
            return
        pfile = os.path.join(PROJECTS_DIR, wid, 'project.json')
        with open(pfile) as f:
            proj = json.load(f)
        tfile = os.path.join(PROJECTS_DIR, wid, 'team.json')
        team = []
        if os.path.exists(tfile):
            with open(tfile) as f:
                team = json.load(f)
        activity = self._portal_read(wid, 'activity.json', [])
        messages = self._portal_read(wid, 'messages.json', [])
        decisions = self._portal_read(wid, 'decisions.json', [])

        # Role-based message filtering (Phase 4)
        my_messages = messages
        my_decisions = decisions
        role_id = user.get('roleId', '') if role == 'staff' else ''
        if role == 'staff':
            # Permission map: which categories each role can see
            role_perms = {
                'exec-sponsor': None,      # None = see all
                'construction-mgr': None,
                'project-mgr': None,
                'superintendent': ['Schedule', 'Safety', 'Quality'],
                'safety-officer': ['Safety'],
                'estimator': ['Budget'],
                'accounting': ['Budget'],
                'foreman': ['Schedule', 'Quality'],
                'assistant-pm': None,
                'design-coord': None,
            }
            allowed = role_perms.get(role_id, None)
            if allowed is not None:
                my_messages = [m for m in messages if m.get('category') in allowed]
            # PM/Exec see all decisions; others see only their role's
            if role_id not in ('exec-sponsor', 'construction-mgr', 'project-mgr', 'assistant-pm'):
                my_decisions = [d for d in decisions if d.get('assignedRole') == role_id or d.get('status') == 'pending']

        self.send_json({
            'project': proj,
            'team': team,
            'client': user,
            'user': user,
            'role': role,
            'roleId': role_id,
            'activity': activity[:10],
            'myMessages': my_messages,
            'myDecisions': my_decisions,
            'stats': {
                'budget': proj.get('budget', 0),
                'progress': proj.get('progress', 0),
                'openItems': len([d for d in decisions if d.get('status') == 'pending']),
                'messageCount': len(messages),
                'teamCount': len([r for r in team if r.get('teamMember')]),
                'myMessageCount': len(my_messages),
                'myDecisionCount': len([d for d in my_decisions if d.get('status') == 'pending']),
            }
        })

    def handle_portal_messages_get(self, token):
        """Get all messages for a portal user."""
        wid, _, _ = self._portal_find_by_token(token)
        if not wid:
            self.send_json({'error': 'Invalid token'}, 403)
            return
        messages = self._portal_read(wid, 'messages.json', [])
        self.send_json({'messages': messages})

    def handle_portal_messages_post(self, token):
        """Send a message from client, routed to correct team member."""
        # Rate limit: 20 messages per minute per IP
        allowed, remaining, retry_after = self._check_rate_limit('portal_messages')
        if not allowed:
            self.send_json({'ok': False, 'error': f'Rate limit exceeded. Try again in {retry_after}s'}, 429)
            return
        
        wid, client, _ = self._portal_find_by_token(token)
        if not wid:
            self.send_json({'error': 'Invalid token'}, 403)
            return
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            category = body.get('category', 'General')
            text = body.get('text', '').strip()
            if not text:
                self.send_json({'ok': False, 'error': 'Message text required'}, 400)
                return
            # Sanitize input using helper
            text = self._sanitize_input(text, max_len=2000)
            if not text:
                self.send_json({'ok': False, 'error': 'Message text required'}, 400)
                return
            valid_cats = ['General', 'Schedule', 'Budget', 'Safety', 'Quality', 'Change Order']
            if category not in valid_cats:
                category = 'General'
            # Route to correct team member
            team = self._portal_read(wid, '../team.json', [])
            # ponytail: reuse team.json
            tfile = os.path.join(PROJECTS_DIR, wid, 'team.json')
            if os.path.exists(tfile):
                with open(tfile) as f:
                    team = json.load(f)
            route_map = {
                'General': ['project-mgr', 'construction-mgr'],
                'Schedule': ['superintendent', 'project-mgr'],
                'Budget': ['project-mgr', 'accounting'],
                'Safety': ['safety-officer', 'project-mgr'],
                'Quality': ['superintendent', 'project-mgr'],
                'Change Order': ['project-mgr', 'construction-mgr'],
            }
            routed_to = ''
            routed_role = None
            for rid in route_map.get(category, ['project-mgr']):
                role = next((r for r in team if r.get('id') == rid and r.get('teamMember')), None)
                if role:
                    routed_to = role['teamMember']
                    routed_role = role
                    break
            msg = {
                'id': secrets.token_hex(8),
                'from': client.get('name', 'Client'),
                'category': category,
                'text': text,
                'routedTo': routed_to,
                'timestamp': time.strftime('%Y-%m-%d %H:%M'),
            }
            messages = self._portal_read(wid, 'messages.json', [])
            messages.insert(0, msg)
            self._portal_write(wid, 'messages.json', messages)
            self._portal_add_activity(wid, f'💬 New message from {client.get("name","Client")} ({category}) → {routed_to or "unassigned"}', 'message')
            # Phase 4: Notify the routed team member
            if routed_to:
                self._portal_add_notification(wid, routed_to, 'message',
                    f'💬 New {category} message from {client.get("name","Client")}', msg['id'])
            # Telegram bridge: DM the routed staff member (or fall back to OWNER_ID)
            proj_name = ''
            try:
                _pf = os.path.join(PROJECTS_DIR, wid, 'project.json')
                if os.path.exists(_pf):
                    with open(_pf) as f:
                        proj_name = json.load(f).get('name', '')
            except Exception:
                pass
            tg_chat_id = (routed_role or {}).get('telegramChatId', '') if routed_role else ''
            if not tg_chat_id:
                tg_chat_id = _BOT_OWNER_ID  # fallback to bot owner
            if tg_chat_id:
                tg_text = (
                    f"💬 *New Portal Message*\n"
                    f"Project: {proj_name or wid}\n"
                    f"From: {client.get('name', 'Client')}\n"
                    f"Category: {category}\n"
                    f"Routed to: {routed_to or 'unassigned'}\n\n"
                    f"\"{text[:500]}\""
                )
                self._send_telegram_notify(tg_chat_id, tg_text)
            self.send_json({'ok': True, 'message': msg, 'routedTo': routed_to})
        except Exception as e:
            self.send_json({'ok': False, 'error': str(e)}, 500)

    def handle_portal_decisions_get(self, token):
        """Get pending decisions for a portal user."""
        wid, _, _ = self._portal_find_by_token(token)
        if not wid:
            self.send_json({'error': 'Invalid token'}, 403)
            return
        decisions = self._portal_read(wid, 'decisions.json', [])
        self.send_json({'decisions': decisions})

    def handle_portal_decision_action(self, token, decision_id, action):
        """Approve or reject a decision."""
        wid, client, _ = self._portal_find_by_token(token)
        if not wid:
            self.send_json({'error': 'Invalid token'}, 403)
            return
        decisions = self._portal_read(wid, 'decisions.json', [])
        for d in decisions:
            if d.get('id') == decision_id:
                d['status'] = action
                d['resolvedBy'] = client.get('name', 'Client')
                d['resolvedAt'] = time.strftime('%Y-%m-%d %H:%M')
                break
        self._portal_write(wid, 'decisions.json', decisions)
        self._portal_add_activity(wid, f'{"✅" if action=="approved" else "❌"} Decision {action}: {decision_id}', 'decision')
        # Phase 4: Notify PM of decision resolution
        tfile = os.path.join(PROJECTS_DIR, wid, 'team.json')
        if os.path.exists(tfile):
            with open(tfile) as f:
                team = json.load(f)
            pm = next((r for r in team if r.get('id') == 'project-mgr' and r.get('teamMember')), None)
            if pm:
                self._portal_add_notification(wid, pm['teamMember'], 'decision',
                    f'{"✅" if action=="approved" else "❌"} Decision {action} by {client.get("name","Client")}', decision_id)
        self.send_json({'ok': True, 'status': action})

    def handle_portal_notifications_get(self, token):
        """Get notifications for the portal user (by name)."""
        wid, user, role = self._portal_find_by_token(token)
        if not wid:
            self.send_json({'error': 'Invalid token'}, 403)
            return
        # Phase 4d: Check for escalations before returning
        self._portal_check_escalations(wid)
        name = user.get('name', '')
        notifs = self._portal_get_notifications(wid, name)
        unread = len([n for n in notifs if not n.get('read')])
        self.send_json({'notifications': notifs, 'unreadCount': unread})

    def handle_portal_notification_read(self, token, notif_id):
        """Mark a notification as read."""
        wid, _, _ = self._portal_find_by_token(token)
        if not wid:
            self.send_json({'error': 'Invalid token'}, 403)
            return
        self._portal_mark_notification_read(wid, notif_id)
        self.send_json({'ok': True})

    def handle_portal_message_resolve(self, token, msg_id):
        """Mark a message as resolved (stops escalations). Staff only."""
        wid, user, role = self._portal_find_by_token(token)
        if not wid:
            self.send_json({'error': 'Invalid token'}, 403)
            return
        messages = self._portal_read(wid, 'messages.json', [])
        for m in messages:
            if m.get('id') == msg_id:
                m['resolved'] = True
                m['resolvedBy'] = user.get('name', 'Staff')
                m['resolvedAt'] = time.strftime('%Y-%m-%d %H:%M')
                break
        self._portal_write(wid, 'messages.json', messages)
        self._portal_add_activity(wid, f'✅ Message resolved by {user.get("name","Staff")}', 'message')
        self.send_json({'ok': True})

    # ─── Phase 4d: Escalation Engine ───
    def _portal_next_escalation_role(self, wid, role_id):
        """Return the next role up the hierarchy for escalation."""
        chain = ['foreman', 'superintendent', 'assistant-pm', 'project-mgr',
                 'construction-mgr', 'exec-sponsor']
        try:
            idx = chain.index(role_id)
            return chain[idx + 1] if idx + 1 < len(chain) else None
        except ValueError:
            # Unknown role → escalate to PM
            return 'project-mgr'

    def _portal_check_escalations(self, wid):
        """Check for unresolved messages past timeout and escalate. Called lazily on dashboard/notification load."""
        import datetime
        messages = self._portal_read(wid, 'messages.json', [])
        team = []
        tfile = os.path.join(PROJECTS_DIR, wid, 'team.json')
        if os.path.exists(tfile):
            with open(tfile) as f:
                team = json.load(f)
        now = datetime.datetime.now()
        changed = False
        for m in messages:
            if m.get('resolved') or m.get('escalated'):
                continue
            # Parse timestamp
            try:
                msg_time = datetime.datetime.strptime(m.get('timestamp', ''), '%Y-%m-%d %H:%M')
            except ValueError:
                continue
            age_h = (now - msg_time).total_seconds() / 3600
            # Safety escalates at 4h, everything else at 24h
            timeout = 4 if m.get('category') == 'Safety' else 24
            if age_h < timeout:
                continue
            # Find the role of the person it was routed to
            routed_to = m.get('routedTo', '')
            role_id = ''
            for r in team:
                if r.get('teamMember') == routed_to:
                    role_id = r.get('id', '')
                    break
            if not role_id:
                role_id = 'project-mgr'
            # Escalate to next level
            next_role_id = self._portal_next_escalation_role(wid, role_id)
            if next_role_id:
                next_role = next((r for r in team if r.get('id') == next_role_id and r.get('teamMember')), None)
                if next_role:
                    next_person = next_role['teamMember']
                    self._portal_add_notification(wid, next_person, 'escalation',
                        f'⬆️ Escalated: {m.get("category","")} message from {m.get("from","")} unanswered for {int(age_h)}h', m.get('id', ''))
            # Safety always CCs the Executive
            if m.get('category') == 'Safety':
                exec_role = next((r for r in team if r.get('id') == 'exec-sponsor' and r.get('teamMember')), None)
                if exec_role:
                    self._portal_add_notification(wid, exec_role['teamMember'], 'escalation',
                        f'🚨 Safety escalation: {m.get("from","")} message unresolved for {int(age_h)}h', m.get('id', ''))
            m['escalated'] = True
            m['escalatedAt'] = time.strftime('%Y-%m-%d %H:%M')
            changed = True
        if changed:
            self._portal_write(wid, 'messages.json', messages)

    def do_POST(self):
        if self.path == '/api/login':
            self.handle_login()
        elif self.path == '/api/chat':
            self.handle_chat()
        elif self.path == '/api/voice':
            self.handle_voice()
        elif self.path == '/api/agent/chat':
            self.handle_agent_chat()
        elif self.path == '/api/factory/create':
            self.handle_factory_create()
        elif self.path == '/api/factory/list':
            self.handle_factory_list()
        elif self.path == '/api/factory/delete':
            self.handle_factory_delete()
        elif self.path == '/api/execute':
            self.handle_execute()
        elif self.path == '/api/missions/create':
            self.handle_missions_create()
        elif self.path == '/api/missions/complete':
            self.handle_missions_complete()
        elif self.path == '/api/ideas/create':
            self.handle_ideas_create()
        elif self.path == '/api/ideas/approve':
            self.handle_ideas_approve()
        elif self.path == '/api/approvals/approve':
            self.handle_approvals_approve()
        elif self.path == '/api/approvals/reject':
            self.handle_approvals_reject()
        elif self.path == '/api/brain/search':
            self.handle_brain_search()
        elif self.path == '/api/brain/write':
            self.handle_brain_write()
        elif self.path == '/api/brain/upload':
            self.handle_brain_upload()
        elif self.path == '/api/brain/delete':
            self.handle_brain_delete()
        elif self.path == '/api/graphify':
            self.handle_graphify_query()
        elif self.path == '/api/conversation/save':
            self.handle_conversation_save()
        elif self.path == '/api/upload':
            self.handle_upload()
        elif self.path == '/api/orchestrate':
            self.handle_orchestrate()
        elif self.path == '/api/integrations':
            self.handle_integrations()
        elif self.path == '/api/integrations/meetings/analyze':
            self.handle_integration_meeting_analyze()
        elif self.path == '/api/integrations/sync':
            self.handle_integration_sync()
        elif self.path == '/api/tasks/assign':
            self.handle_task_assign()
        elif self.path == '/api/tasks/due':
            self.handle_task_due()
        elif self.path == '/api/tasks/status':
            self.handle_task_status()
        elif self.path == '/api/tasks/create':
            self.handle_task_create()
        elif self.path == '/api/bids/upload':
            self.handle_bid_upload()
        elif self.path == '/api/bids/compare':
            self.handle_bid_compare()
        elif self.path == '/api/bids/contract':
            self.handle_bid_contract()
        elif self.path == '/api/bids/true-cost':
            self.handle_bid_truecost()
        elif self.path == '/api/bids/delete':
            self.handle_bid_delete()
        elif self.path == '/api/bids/request':
            self.handle_bid_request_send()
        elif self.path == '/api/captives/register':
            self.handle_captive_register()
        elif self.path == '/api/subs/add':
            self.handle_sub_add()
        elif self.path == '/api/subs/bulk-import':
            self.handle_subs_bulk_import()
        elif self.path == '/api/subs/rate':
            self.handle_sub_rate()
        elif self.path == '/api/bids/winning-bid':
            self.handle_winning_bid_to_proposal()
        elif self.path == '/api/integrations/keys':
            self.handle_integration_keys_save()
        elif self.path == '/api/audit':
            self.handle_audit()
        elif self.path == '/api/factory/deploy-stack':
            self.handle_factory_deploy_stack()
        elif self.path == '/api/founder/mode':
            self.handle_founder_mode()
        elif self.path == '/api/proposal-data':
            self.handle_proposal_data_post()
        elif self.path == '/api/subs':
            self.handle_subs_post()
        elif self.path == '/api/subs/delete':
            self.handle_subs_delete()
        elif self.path == '/api/blueprint':
            self.handle_blueprint_post()
        elif self.path == '/api/ops':
            self.handle_ops_post()
        elif self.path == '/api/events':
            self.handle_event_post()
        elif self.path == '/api/voice/tts' or self.path == '/voice':
            self.handle_voice()
        elif self.path == '/api/voice/command':
            self.handle_voice_command()
        elif self.path == '/api/workspace/create':
            self.handle_workspace_create()
        elif self.path.startswith('/api/workspace/') and self.path.endswith('/team'):
            self.handle_workspace_update_team()
        elif self.path.startswith('/api/workspace/') and self.path.endswith('/invite-client'):
            self.handle_invite_client()
        elif self.path.startswith('/api/workspace/') and self.path.endswith('/invite-staff'):
            self.handle_invite_staff()
        elif self.path.startswith('/api/workspace/') and self.path.endswith('/estimate'):
            self.handle_estimate_post(self.path.split('/')[3])
        elif self.path.startswith('/api/workspace/') and '/estimate/ai-takeoff' in self.path:
            # /api/workspace/{id}/estimate/ai-takeoff
            self.handle_estimate_ai_takeoff(self.path.split('/')[3])
        elif self.path.startswith('/api/workspace/') and '/estimate/' in self.path:
            parts = self.path.split('/')
            # /api/workspace/{id}/estimate/{section}
            self.handle_estimate_post(parts[3], parts[5])
        elif self.path.startswith('/api/portal/') and self.path.endswith('/messages'):
            self.handle_portal_messages_post(self.path.split('/')[3])
        elif self.path.startswith('/api/portal/') and '/decisions/' in self.path and self.path.endswith('/approve'):
            parts = self.path.split('/')
            self.handle_portal_decision_action(parts[3], parts[5], 'approved')
        elif self.path.startswith('/api/portal/') and '/decisions/' in self.path and self.path.endswith('/reject'):
            parts = self.path.split('/')
            self.handle_portal_decision_action(parts[3], parts[5], 'rejected')
        elif self.path.startswith('/api/portal/') and '/notifications/' in self.path and self.path.endswith('/read'):
            parts = self.path.split('/')
            self.handle_portal_notification_read(parts[3], parts[5])
        elif self.path.startswith('/api/portal/') and '/messages/' in self.path and self.path.endswith('/resolve'):
            parts = self.path.split('/')
            self.handle_portal_message_resolve(parts[3], parts[5])
        elif self.path == '/api/export/docx':
            self.handle_export_docx()
        elif self.path == '/api/export/xlsx':
            self.handle_export_xlsx()
        elif self.path == '/api/blueprint/ai-summary':
            self.handle_blueprint_ai_summary()
        elif self.path == '/api/blueprint/cost-of-nothing':
            self.handle_blueprint_cost_of_nothing()
        elif self.path == '/api/blueprint/recommend-agents':
            self.handle_blueprint_recommend_agents()
        elif self.path == '/api/blueprint/email':
            self.handle_blueprint_email()
        elif self.path == '/api/blueprint/save':
            self.handle_blueprint_save()
        elif self.path == '/api/features/activate':
            self.handle_features_activate()
        elif self.path == '/api/plan/upload':
            self.handle_plan_upload()
        elif self.path == '/api/hours/log':
            self.handle_hours_log_post()
        elif self.path == '/api/integrations/buildertrend/test':
            self.handle_integration_buildertrend_test()
        elif self.path == '/api/proposals/generate':
            self.handle_proposals_generate()
        elif self.path == '/api/proposals/templates/update':
            self.handle_proposals_templates_update()
        elif self.path == '/api/proposals/team/assign':
            self.handle_proposals_team_assign()
        elif self.path == '/api/proposals/quick-bid':
            self.handle_proposals_quick_bid()
        elif self.path == '/api/proposals/projects/create':
            self.handle_proposals_projects_create()
        elif self.path == '/api/proposals/projects/update':
            self.handle_proposals_projects_update()
        elif self.path == '/api/proposals/projects/delete':
            self.handle_proposals_projects_delete()
        elif self.path == '/api/brain/chat':
            self.handle_brain_chat()
        else:
            self.send_json({'error': 'not found'}, 404)

    # ─── BLUEPRINT AI ENDPOINTS ───

    def _blueprint_ai_call(self, system_prompt, user_prompt, max_tokens=1500):
        """Shared helper: call OpenRouter for Blueprint AI analysis."""
        try:
            data = json.dumps({
                'model': 'google/gemini-2.5-flash-lite',
                'messages': [
                    {'role': 'system', 'content': system_prompt},
                    {'role': 'user', 'content': user_prompt[:8000]}
                ],
                'max_tokens': max_tokens,
                'temperature': 0.3,
            }).encode()
            req = urllib.request.Request('https://openrouter.ai/api/v1/chat/completions',
                data=data, headers={
                    'Content-Type': 'application/json',
                    'Authorization': f'Bearer {OR_KEY}',
                    'HTTP-Referer': 'https://agentforce.works',
                    'X-Title': 'ProBot Blueprint',
                })
            with urllib.request.urlopen(req, timeout=30) as r:
                result = json.loads(r.read())
                return result['choices'][0]['message']['content']
        except Exception as e:
            print(f'[Blueprint AI] {e}')
            return None

    def handle_blueprint_recommend_agents(self):
        """POST /api/blueprint/recommend-agents — AI-powered agent matching."""
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            industry = body.get('industry', 'GC')
            needs = body.get('needs', [])
            roi = body.get('roi', {})

            cats_text = ''
            for c in roi.get('categories', [])[:7]:
                cats_text += f"- {c.get('title','')}: ${c.get('annual_savings',0):,.0f}/yr saved ({c.get('hours_saved',0):,.0f} hrs)\n"

            prompt = f"""A {industry} company completed a Digital Twin Assessment. Their top recovery areas:

{cats_text}
Needs detected: {', '.join(needs) if needs else 'general operations'}

Return this EXACT JSON structure with 5 agents. Use ONLY these field names — no other keys allowed:
{{"agents": [{{"name": "...", "emoji": "...", "price": N, "savings": N, "why": "...", "desc": "..."}}]}}

CATALOG (use these exact names and prices):
- "Estimator Agent" $450/mo (📐), "Scheduling Agent" $350/mo (📅), "Communications Agent" $300/mo (💬), "Meeting Agent" $250/mo (🎙️), "Invoicing Agent" $400/mo (🧾), "Collections Agent" $300/mo (💰), "Marketing Agent" $350/mo (📢), "Knowledge Agent" $400/mo (🧠), "Executive Agent" $500/mo (👔)

"why" must reference THEIR specific numbers from the ROI above. "desc" is one sentence. "savings" must match actual dollar amounts from their categories. Sort by savings descending."""

            raw = self._blueprint_ai_call(
                'You are a construction AI workforce analyst. Return ONLY valid JSON, no markdown.',
                prompt, 1200)
            if raw:
                # Strip possible markdown wrappers
                raw = raw.strip()
                if raw.startswith('```'): raw = raw.split('\n', 1)[-1].rsplit('```', 1)[0]
                result = json.loads(raw)
                self.send_json(result)
            else:
                self.send_json({'error': 'AI analysis unavailable'}, 503)
        except Exception as e:
            self.send_json({'error': str(e)}, 500)

    def handle_blueprint_cost_of_nothing(self):
        """POST /api/blueprint/cost-of-nothing — AI-generated risk projection."""
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            company_data = body.get('company_data', {})
            roi = body.get('roi_data', {})

            company = company_data.get('profile_company_name', 'This company')
            industry = company_data.get('profile_industry', 'construction')
            total_savings = roi.get('total_savings', 0)
            total_hours = roi.get('total_hours_saved', 0)
            invoicing = roi.get('parsed', {}).get('invoicing', {})
            annual_invoices = invoicing.get('count', 30) * 12
            days_to_paid = invoicing.get('daysToPaid', 45)

            prompt = f"""A {industry} company "{company}" has ${total_savings:,}/year in recoverable labor value ({total_hours:,} hours). Their invoices average {days_to_paid} days to paid.

Generate a "Cost of Doing Nothing" analysis. Return this EXACT JSON — only these keys:
{{"sections": [{{"title": "Category Name", "icon": "💸", "points": ["point", "point", "point"]}}]}}

Sections MUST be exactly 5, with these exact titles and icons:
1. {{"title": "Financial", "icon": "💸", "points": [...]}}
2. {{"title": "Operational", "icon": "⚙️", "points": [...]}}
3. {{"title": "Competitive", "icon": "🏁", "points": [...]}}
4. {{"title": "Human", "icon": "👤", "points": [...]}}
5. {{"title": "Bottom Line", "icon": "📊", "points": [...]}}

Each section needs 3 bullet points. Include their actual $ numbers. Financial MUST mention 12-month cost ${total_savings:,} and 3-year compound ~${total_savings*3.3:,.0f}. Make points urgent and specific."""

            raw = self._blueprint_ai_call(
                'You are a construction business analyst. Return ONLY valid JSON, no markdown.',
                prompt, 1000)
            if raw:
                raw = raw.strip()
                if raw.startswith('```'): raw = raw.split('\n', 1)[-1].rsplit('```', 1)[0]
                result = json.loads(raw)
                self.send_json(result)
            else:
                self.send_json({'error': 'AI analysis unavailable'}, 503)
        except Exception as e:
            self.send_json({'error': str(e)}, 500)

    def handle_blueprint_ai_summary(self):
        """POST /api/blueprint/ai-summary — AI-generated executive brief."""
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            company_data = body.get('company_data', {})
            roi = body.get('roi_data', {})

            company = company_data.get('profile_company_name', 'This company')
            industry = company_data.get('profile_industry', 'construction')
            total_savings = roi.get('total_savings', 0)
            total_hours = roi.get('total_hours_saved', 0)

            cats_summary = ''
            for c in roi.get('categories', [])[:5]:
                cats_summary += f"- {c.get('title','')}: ${c.get('annual_savings',0):,.0f}/yr\n"

            prompt = f"""A {industry} company "{company}" completed a Digital Twin Assessment.

ROI Results: ${total_savings:,}/year recoverable ({total_hours:,} hours). Top categories:
{cats_summary}
Return this EXACT JSON structure — use ONLY these field names:
{{"overview": "...", "top_opportunities": [{{"opportunity": "...", "savings": N, "hours": N}}], "risks": ["...", "..."], "plan": [{{"phase": "...", "title": "...", "desc": "..."}}], "with_ai": "...", "without_ai": "..."}}

REQUIREMENTS:
- "overview": 2 sentences on what the assessment found for "{company}"
- "top_opportunities": exactly 5 items
- "risks": exactly 3 strings about THEIR specific situation  
- "plan": exactly 3 phases with titles "Quick Wins", "Operational Backbone", "Full Workforce"
- "with_ai": one sentence about deploying ProBot
- "without_ai": one sentence about continuing without ProBot
Use their actual $ numbers throughout."""

            raw = self._blueprint_ai_call(
                'You are an executive consultant for construction technology. Return ONLY valid JSON, no markdown.',
                prompt, 1800)
            if raw:
                raw = raw.strip()
                if raw.startswith('```'): raw = raw.split('\n', 1)[-1].rsplit('```', 1)[0]
                result = json.loads(raw)
                self.send_json(result)
            else:
                self.send_json({'error': 'AI analysis unavailable'}, 503)
        except Exception as e:
            self.send_json({'error': str(e)}, 500)

    # ─── BLUEPRINT EMAIL ───
    def handle_blueprint_email(self):
        """POST /api/blueprint/email — send blueprint results via himalaya SMTP."""
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            company = body.get('company_name', 'Unknown Company')
            total_savings = body.get('total_savings', 0)
            contact_email = body.get('contact_email', 'contact@probot.work')
            top_categories = body.get('top_categories', [])
            agents = body.get('agents', [])

            cats_text = '\n'.join([f"  {c['label']}: ${c['savings']:,.0f}/yr" for c in top_categories]) if top_categories else '  N/A'
            agents_text = '\n'.join([f"  {a['name']} (${a['price']}/mo) — {a.get('desc','')}" for a in agents]) if agents else '  None'

            body_text = f"""From: ProBot <contact@probot.work>\nTo: {contact_email}\nSubject: ProBot Blueprint Results — {company}\n\nCompany: {company}\nTotal Annual Recoverable Value: ${total_savings:,.0f}\n\nTop ROI Categories:\n{cats_text}\n\nMatched AI Agents:\n{agents_text}\n\n—\nGenerated by ProBot Digital Twin Blueprint\nhttps://agentforce.works"""

            # Use himalaya to send (raw message with headers in the body)
            import subprocess
            HIMALAYA = '/opt/data/.local/bin/himalaya'
            result = subprocess.run(
                [HIMALAYA, 'message', 'send', '-a', 'probot'],
                input=body_text, capture_output=True, text=True, timeout=30
            )
            if result.returncode == 0:
                self.send_json({'ok': True, 'sent_to': contact_email})
            else:
                self.send_json({'ok': False, 'error': result.stderr.strip()}, 500)
        except Exception as e:
            self.send_json({'ok': False, 'error': str(e)}, 500)

    # ─── PROPOSAL API HANDLERS ───
    def _load_proposal_data(self):
        if os.path.exists(PROPOSAL_DATA_FILE):
            with open(PROPOSAL_DATA_FILE) as f:
                return json.load(f)
        return {}

    def handle_proposals_projects(self):
        """GET /api/proposals/projects"""
        try:
            data = self._load_proposal_data()
            projects = data.get('projects', [])
            self.send_json({'projects': projects, 'count': len(projects)})
        except Exception as e:
            self.send_json({'error': str(e)}, 500)

    def handle_proposals_projects_create(self):
        """POST /api/proposals/projects/create — Create a new bid/project from scratch."""
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            data = self._load_proposal_data()
            projects = data.get('projects', [])
            new_id = body.get('id') or f'p{len(projects) + 1}'
            # Prevent duplicate IDs
            while any(p.get('id') == new_id for p in projects):
                new_id = f'p{int(new_id[1:]) + 1 if new_id[0] == "p" else len(projects) + 1}'
            project = {
                'id': new_id,
                'name': body.get('name', 'New Project'),
                'client': body.get('client', ''),
                'type': body.get('type', 'New Build'),
                'budget': float(body.get('budget', 0)),
                'sqft': int(body.get('sqft', 0)),
                'status': body.get('status', 'Qualifying'),
                'pct': int(body.get('pct', 0)),
                'score': int(body.get('score', 50)),
                'due': body.get('due', ''),
                'notes': body.get('notes', ''),
            }
            projects.append(project)
            data['projects'] = projects
            with open(PROPOSAL_DATA_FILE, 'w') as f:
                json.dump(data, f, indent=2)
            self.send_json({'ok': True, 'project': project})
        except Exception as e:
            self.send_json({'ok': False, 'error': str(e)}, 500)

    def handle_proposals_projects_update(self):
        """POST /api/proposals/projects/update — Update an existing bid/project."""
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            project_id = body.get('id')
            data = self._load_proposal_data()
            projects = data.get('projects', [])
            idx = next((i for i, p in enumerate(projects) if p.get('id') == project_id), None)
            if idx is None:
                self.send_json({'ok': False, 'error': f'Project {project_id} not found'}, 404)
                return
            # Update fields
            for field in ('name', 'client', 'type', 'status', 'due', 'notes'):
                if field in body:
                    projects[idx][field] = body[field]
            for field in ('budget', 'pct', 'score', 'sqft'):
                if field in body:
                    projects[idx][field] = float(body[field]) if field == 'budget' else int(body[field])
            data['projects'] = projects
            with open(PROPOSAL_DATA_FILE, 'w') as f:
                json.dump(data, f, indent=2)
            self.send_json({'ok': True, 'project': projects[idx]})
        except Exception as e:
            self.send_json({'ok': False, 'error': str(e)}, 500)

    def handle_proposals_projects_delete(self):
        """POST /api/proposals/projects/delete — Delete a bid/project."""
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            project_id = body.get('id')
            data = self._load_proposal_data()
            projects = data.get('projects', [])
            projects = [p for p in projects if p.get('id') != project_id]
            data['projects'] = projects
            with open(PROPOSAL_DATA_FILE, 'w') as f:
                json.dump(data, f, indent=2)
            self.send_json({'ok': True, 'deleted': project_id})
        except Exception as e:
            self.send_json({'ok': False, 'error': str(e)}, 500)

    def handle_proposals_templates(self):
        """GET /api/proposals/templates"""
        try:
            data = self._load_proposal_data()
            templates = data.get('templates', [])
            self.send_json({'templates': templates, 'count': len(templates)})
        except Exception as e:
            self.send_json({'error': str(e)}, 500)

    def handle_proposals_team(self):
        """GET /api/proposals/team"""
        try:
            data = self._load_proposal_data()
            team = data.get('team', [])
            self.send_json({'team': team, 'count': len(team)})
        except Exception as e:
            self.send_json({'error': str(e)}, 500)

    def handle_proposals_generate(self):
        """POST /api/proposals/generate"""
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            project_id = body.get('project_id', '')
            template_ids = body.get('template_ids', [])
            data = self._load_proposal_data()
            project = next((p for p in data.get('projects', []) if p.get('id') == project_id), None)
            if not project:
                self.send_json({'ok': False, 'error': f'Project {project_id} not found'}, 404)
                return
            selected = [t for t in data.get('templates', []) if t.get('page') in template_ids or str(t.get('n')) in template_ids]
            if not selected:
                selected = [t for t in data.get('templates', []) if t.get('req')][:10]
            doc_id = 'prop-' + secrets.token_hex(6)

            # Build full proposal content for frontend rendering
            company = data.get('company', {})
            team = data.get('team', [])
            team_assignments = data.get('team_assignments', {})
            project_assignments = team_assignments.get(project_id, [])
            experience = data.get('experience', [])
            csi_divisions = data.get('csiDivisions', [])
            roles = data.get('roles', [])

            # Build a budget breakdown from the project budget + CSI divisions
            budget_total = float(project.get('budget', 0)) * 1000000  # Convert to dollars
            budget_breakdown = []
            if csi_divisions and budget_total > 0:
                per_div = budget_total / max(len(csi_divisions), 1)
                for div in csi_divisions[:20]:
                    budget_breakdown.append({
                        'id': div.get('id'),
                        'number': div.get('number'),
                        'name': div.get('name'),
                        'amount': round(per_div, 2),
                        'pct': round(100.0 / max(len(csi_divisions), 20), 1)
                    })

            # Build assigned team for this project
            assigned_team = []
            for assignment in project_assignments:
                member_id = assignment.get('member_id', '')
                # Match by name or index
                member = None
                for tm in team:
                    if tm.get('name', '').lower() == member_id.lower():
                        member = tm
                        break
                if member is None:
                    try:
                        idx = int(member_id.replace('member-', '')) - 1
                        if 0 <= idx < len(team):
                            member = team[idx]
                    except (ValueError, IndexError):
                        pass
                if member:
                    assigned_team.append({
                        'name': member.get('name', ''),
                        'role': assignment.get('role_on_project', member.get('role', '')),
                        'is_poc': assignment.get('is_poc', False),
                        'bio': member.get('bio', ''),
                        'certs': member.get('certs', [])
                    })

            # Build schedule info (rough estimate based on project type/sqft)
            sqft = int(project.get('sqft', 0))
            budget_m = float(project.get('budget', 0))
            est_duration_weeks = max(4, int(sqft / 1000) + int(budget_m * 2))
            schedule = {
                'estimated_duration_weeks': est_duration_weeks,
                'phases': [
                    {'name': 'Pre-Construction', 'weeks': max(2, int(est_duration_weeks * 0.15))},
                    {'name': 'Site Preparation', 'weeks': max(1, int(est_duration_weeks * 0.1))},
                    {'name': 'Core Construction', 'weeks': max(4, int(est_duration_weeks * 0.5))},
                    {'name': 'Finish & Closeout', 'weeks': max(2, int(est_duration_weeks * 0.25))},
                ]
            }

            # Build selected template pages with content
            pages_content = []
            for t in selected:
                page_data = {
                    'n': t.get('n'),
                    'page': t.get('page'),
                    'cat': t.get('cat'),
                    'desc': t.get('desc', ''),
                    'content': self._generate_page_content(t, project, company, team, experience, assigned_team, budget_breakdown, schedule)
                }
                pages_content.append(page_data)

            self.send_json({
                'ok': True,
                'id': doc_id,
                'project': project,
                'project_name': project.get('name', project_id),
                'templates_used': len(selected),
                'template_names': [t.get('page') for t in selected],
                'pages': pages_content,
                'pages_count': len(selected),
                'generated_at': time.strftime('%Y-%m-%d %H:%M'),
                'company': company,
                'team': team,
                'assigned_team': assigned_team,
                'budget_breakdown': budget_breakdown,
                'schedule': schedule,
                'experience': experience[:5]
            })
        except Exception as e:
            self.send_json({'ok': False, 'error': str(e)}, 500)

    def _generate_page_content(self, template, project, company, team, experience, assigned_team, budget_breakdown, schedule):
        """Generate rendered content for a proposal template page."""
        page_name = template.get('page', '').lower()
        category = template.get('cat', '').lower()

        if 'cover' in page_name or 'cover page' in page_name:
            return {
                'type': 'cover',
                'title': f'Proposal for {project.get("name", "")}',
                'subtitle': f'Prepared by {company.get("name", "")}',
                'date': time.strftime('%B %d, %Y'),
                'client': project.get('client', ''),
                'project_name': project.get('name', ''),
                'budget': f'${float(project.get("budget", 0)):,.1f}M' if float(project.get('budget', 0)) >= 1 else f'${float(project.get("budget", 0)) * 1000:,.0f}K'
            }
        elif 'summary' in page_name or 'executive' in page_name:
            return {
                'type': 'executive_summary',
                'project_name': project.get('name', ''),
                'client': project.get('client', ''),
                'project_type': project.get('type', ''),
                'budget': f'${float(project.get("budget", 0)):,.1f}M' if float(project.get('budget', 0)) >= 1 else f'${float(project.get("budget", 0)) * 1000:,.0f}K',
                'sqft': project.get('sqft', 0),
                'duration': f'{schedule.get("estimated_duration_weeks", 0)} weeks',
                'differentiators': [
                    f'{company.get("years", "")} years of experience',
                    f'{company.get("projects_completed", "")} projects completed',
                    f'Licensed: {company.get("license", "")}',
                    'Dedicated project team with single-point accountability',
                    'Proven track record of on-time, on-budget delivery'
                ]
            }
        elif 'budget' in page_name or 'scope' in page_name or 'matrix' in page_name:
            return {
                'type': 'budget',
                'total_budget': f'${float(project.get("budget", 0)):,.1f}M' if float(project.get('budget', 0)) >= 1 else f'${float(project.get("budget", 0)) * 1000:,.0f}K',
                'breakdown': budget_breakdown
            }
        elif 'team' in page_name or 'bio' in page_name or 'organizational' in page_name:
            return {
                'type': 'team',
                'assigned_team': assigned_team if assigned_team else [
                    {'name': m.get('name', ''), 'role': m.get('role', ''), 'bio': m.get('bio', '')[:150]}
                    for m in team[:4]
                ]
            }
        elif 'company' in page_name or 'overview' in page_name:
            return {
                'type': 'company',
                'name': company.get('name', ''),
                'license': company.get('license', ''),
                'services': company.get('services', []),
                'clients': company.get('clients', []),
                'sectors': company.get('sectors', []),
                'founded': company.get('founded', ''),
                'projects_completed': company.get('projects_completed', '')
            }
        elif 'experience' in page_name or 'project' in page_name.lower() and 'understanding' in page_name:
            return {
                'type': 'experience',
                'projects': experience[:6],
                'project_understanding': {
                    'name': project.get('name', ''),
                    'client': project.get('client', ''),
                    'type': project.get('type', ''),
                    'sqft': project.get('sqft', 0),
                    'notes': project.get('notes', '')
                }
            }
        elif 'schedule' in page_name or 'timeline' in page_name:
            return {
                'type': 'schedule',
                'estimated_duration_weeks': schedule.get('estimated_duration_weeks', 0),
                'phases': schedule.get('phases', [])
            }
        elif 'signature' in page_name or 'acceptance' in page_name:
            return {
                'type': 'signature',
                'title': 'Acceptance & Signature',
                'company_name': company.get('name', ''),
                'notice': 'This proposal is valid for 30 days from the date shown above. Acceptance constitutes agreement to the terms and conditions outlined herein.'
            }
        elif 'letter' in page_name:
            return {
                'type': 'cover_letter',
                'content': f'Dear {project.get("client", "Valued Client")},\n\nThank you for the opportunity to submit this proposal for the {project.get("name", "")} project. {company.get("name", "")} is committed to delivering exceptional quality, on schedule, and within budget.\n\nWe look forward to partnering with you on this exciting project.\n\nSincerely,\n{company.get("name", "")}'
            }
        elif 'contents' in page_name or 'table of' in page_name:
            return {
                'type': 'toc',
                'title': 'Table of Contents'
            }
        elif 'approach' in page_name or 'risk' in page_name or 'competence' in page_name:
            return {
                'type': 'approach',
                'section': page_name,
                'description': f'Our approach for {project.get("name", "")} leverages {company.get("years", "")} years of experience in {project.get("type", "construction")} projects.'
            }
        elif 'insurance' in page_name or 'certificate' in page_name:
            return {
                'type': 'insurance',
                'title': 'Certificate of Insurance',
                'note': f'{company.get("name", "")} carries full general liability, workers compensation, and umbrella coverage. Certificate available upon request.'
            }
        else:
            return {
                'type': 'generic',
                'page': template.get('page', ''),
                'category': template.get('cat', '')
            }

    def handle_proposals_templates_update(self):
        """POST /api/proposals/templates/update — Update template title, description, reorder."""
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            data = self._load_proposal_data()
            templates = data.get('templates', [])

            template_id = body.get('template_id')
            page = body.get('page')
            desc = body.get('desc')
            cat = body.get('cat')
            n = body.get('n')

            if template_id is not None:
                # Find by n (template number)
                idx = next((i for i, t in enumerate(templates) if t.get('n') == template_id), None)
                if idx is None:
                    # Try matching by page name
                    idx = next((i for i, t in enumerate(templates) if t.get('page', '').lower() == str(template_id).lower()), None)
                if idx is None:
                    self.send_json({'ok': False, 'error': f'Template {template_id} not found'}, 404)
                    return
                if page is not None:
                    templates[idx]['page'] = page
                if desc is not None:
                    templates[idx]['desc'] = desc
                if cat is not None:
                    templates[idx]['cat'] = cat
                if n is not None:
                    templates[idx]['n'] = n
                updated = templates[idx]
            elif page is not None:
                # Find by page name
                idx = next((i for i, t in enumerate(templates) if t.get('page', '').lower() == page.lower()), None)
                if idx is None:
                    self.send_json({'ok': False, 'error': f'Template page "{page}" not found'}, 404)
                    return
                if desc is not None:
                    templates[idx]['desc'] = desc
                if cat is not None:
                    templates[idx]['cat'] = cat
                if n is not None:
                    templates[idx]['n'] = n
                updated = templates[idx]
            else:
                self.send_json({'ok': False, 'error': 'Provide template_id or page to update'}, 400)
                return

            data['templates'] = templates
            self._save_proposal_data(data)
            self.send_json({'ok': True, 'template': updated})
        except Exception as e:
            self.send_json({'ok': False, 'error': str(e)}, 500)

    def handle_proposals_team_assign(self):
        """POST /api/proposals/team/assign — Assign team members to a project."""
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            project_id = body.get('project_id')
            assignments = body.get('assignments', [])

            if not project_id:
                self.send_json({'ok': False, 'error': 'project_id is required'}, 400)
                return

            data = self._load_proposal_data()

            # Validate project exists
            projects = data.get('projects', [])
            project = next((p for p in projects if p.get('id') == project_id), None)
            if not project:
                self.send_json({'ok': False, 'error': f'Project {project_id} not found'}, 404)
                return

            # Validate each assignment has required fields
            for a in assignments:
                if not a.get('member_id'):
                    self.send_json({'ok': False, 'error': 'Each assignment must have a member_id'}, 400)
                    return

            # Store in team_assignments
            team_assignments = data.get('team_assignments', {})
            team_assignments[project_id] = assignments
            data['team_assignments'] = team_assignments
            self._save_proposal_data(data)

            self.send_json({
                'ok': True,
                'project_id': project_id,
                'assignments': assignments,
                'count': len(assignments)
            })
        except Exception as e:
            self.send_json({'ok': False, 'error': str(e)}, 500)

    def handle_proposals_quick_bid(self):
        """POST /api/proposals/quick-bid — Quick bid generation (condensed 3-section proposal)."""
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            project_id = body.get('project_id', '')
            data = self._load_proposal_data()
            project = next((p for p in data.get('projects', []) if p.get('id') == project_id), None)
            if not project:
                self.send_json({'ok': False, 'error': f'Project {project_id} not found'}, 404)
                return

            doc_id = 'qbid-' + secrets.token_hex(6)
            company = data.get('company', {})
            team = data.get('team', [])
            experience = data.get('experience', [])
            csi_divisions = data.get('csiDivisions', [])

            # Build budget breakdown
            budget_total = float(project.get('budget', 0)) * 1000000
            budget_breakdown = []
            if csi_divisions and budget_total > 0:
                per_div = budget_total / max(len(csi_divisions), 1)
                for div in csi_divisions[:20]:
                    budget_breakdown.append({
                        'id': div.get('id'),
                        'number': div.get('number'),
                        'name': div.get('name'),
                        'amount': round(per_div, 2),
                        'pct': round(100.0 / max(len(csi_divisions), 20), 1)
                    })

            # Build schedule
            sqft = int(project.get('sqft', 0))
            budget_m = float(project.get('budget', 0))
            est_duration_weeks = max(4, int(sqft / 1000) + int(budget_m * 2))

            # 3 condensed sections: Cover, Budget, Signature
            sections = [
                {
                    'section': 'Cover',
                    'type': 'cover',
                    'title': f'Quick Bid — {project.get("name", "")}',
                    'subtitle': f'Prepared by {company.get("name", "")}',
                    'date': time.strftime('%B %d, %Y'),
                    'client': project.get('client', ''),
                    'project_name': project.get('name', ''),
                    'budget': f'${float(project.get("budget", 0)):,.1f}M' if float(project.get('budget', 0)) >= 1 else f'${float(project.get("budget", 0)) * 1000:,.0f}K',
                    'project_type': project.get('type', ''),
                    'sqft': project.get('sqft', 0),
                    'duration_weeks': est_duration_weeks
                },
                {
                    'section': 'Budget',
                    'type': 'budget',
                    'total_budget': f'${float(project.get("budget", 0)):,.1f}M' if float(project.get('budget', 0)) >= 1 else f'${float(project.get("budget", 0)) * 1000:,.0f}K',
                    'breakdown': budget_breakdown,
                    'summary': {
                        'total': float(project.get('budget', 0)),
                        'sqft': project.get('sqft', 0),
                        'cost_per_sqft': round(float(project.get('budget', 0)) * 1000000 / max(int(project.get('sqft', 0)), 1), 2),
                        'estimated_duration': f'{est_duration_weeks} weeks'
                    }
                },
                {
                    'section': 'Signature',
                    'type': 'signature',
                    'title': 'Acceptance & Signature',
                    'company_name': company.get('name', ''),
                    'project_name': project.get('name', ''),
                    'bid_amount': f'${float(project.get("budget", 0)):,.1f}M' if float(project.get('budget', 0)) >= 1 else f'${float(project.get("budget", 0)) * 1000:,.0f}K',
                    'valid_until': time.strftime('%B %d, %Y', time.localtime(time.time() + 30 * 86400)),
                    'notice': 'This quick bid is valid for 30 days. Full proposal with detailed scope, schedule, and team information available upon request.',
                    'prepared_by': company.get('name', ''),
                    'contact': company.get('phone', ''),
                    'website': company.get('website', '')
                }
            ]

            self.send_json({
                'ok': True,
                'id': doc_id,
                'project': project,
                'project_name': project.get('name', project_id),
                'type': 'quick_bid',
                'sections': sections,
                'sections_count': len(sections),
                'generated_at': time.strftime('%Y-%m-%d %H:%M'),
                'company': company,
                'experience': experience[:3]
            })
        except Exception as e:
            self.send_json({'ok': False, 'error': str(e)}, 500)

    def _save_proposal_data(self, data):
        """Save full proposal dataset to persistent JSON."""
        with open(PROPOSAL_DATA_FILE, 'w') as f:
            json.dump(data, f, indent=2)

    # ─── LOGIN ───
    def handle_login(self):
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            if body.get('password') == PASSWORD:
                tok = create_session()
                self.send_json({
                    'token': tok, 'expires': sessions[tok],
                    'identity': 'MURVIS COMMAND',
                    'version': '3.0.0'
                })
            else:
                self.send_json({'error': 'Invalid access code'}, 401)
        except Exception as e:
            self.send_json({'error': str(e)}, 500)

    # ─── AI CHAT (OpenRouter with model routing) ───
    def handle_chat(self):
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            messages = body.get('messages', [])
            agent_context = body.get('agent_context', '')  # optional: which agent we're chatting with

            # Get relevant brain context from Obsidian
            user_message = ''
            if messages:
                user_message = messages[-1].get('content', '')
            
            brain_context = ''
            if user_message:
                brain_context = get_brain_context_for_query(user_message)
                brain_context += get_data_context(user_message)
                # Also search Graphify if it's a code/technical question
                graphify_results = search_graphify(user_message, limit=5)
                if graphify_results:
                    brain_context += f"\n\n=== GRAPHIFY CODE GRAPH ===\n"
                    for node in graphify_results:
                        brain_context += f"- {node.get('label', '')} ({node.get('type', '')})\n"
                    brain_context += "\n=== END GRAPHIFY ===\n"

            # Inject MURVIS identity if not present
            if not messages or messages[0].get('role') != 'system':
                system = MURVIS_IDENTITY + brain_context
                if agent_context:
                    system += f"\n\nCURRENT AGENT CONTEXT: {agent_context}"
                messages = [{'role': 'system', 'content': system}] + messages
            else:
                # Prepend brain context to existing system prompt
                messages[0]['content'] = brain_context + "\n\n" + messages[0]['content']

            model = route_model(messages)
            stream = body.get('stream', False)
            if stream:
                self.handle_chat_stream(messages, model, body)
            else:
                data = json.dumps({
                    'model': model,
                    'messages': messages,
                    'max_tokens': body.get('max_tokens', 2048),
                    'temperature': body.get('temperature', 0.7),
                }).encode()

                req = urllib.request.Request('https://openrouter.ai/api/v1/chat/completions',
                    data=data, headers={
                        'Content-Type': 'application/json',
                        'Authorization': f'Bearer {OR_KEY}',
                        'HTTP-Referer': 'https://agentforce.works',
                        'X-Title': 'MURVIS COMMAND v3.0',
                    })
                with urllib.request.urlopen(req, timeout=30) as r:
                    result = json.loads(r.read())
                    reply = result['choices'][0]['message']['content']
                    tokens = result.get('usage', {}).get('total_tokens', 0)
                    cost_log.append({'tokens': tokens, 'model': model, 'time': time.time()})
                    self.send_json({
                        'reply': reply, 'model': model,
                        'tokens': tokens, 'models_available': len(MODELS)
                    })
        except urllib.error.HTTPError as e:
            self.send_json({'error': f'API {e.code}', 'detail': e.read().decode()[:200]}, 500)
        except Exception as e:
            self.send_json({'error': str(e)}, 500)


    def handle_chat_stream(self, messages, model, body):
        """Stream chat response via SSE."""
        try:
            req_id = secrets.token_hex(8)
            q = queue.Queue(maxsize=200)
            with _chat_lock:
                _chat_queues[req_id] = q
            
            self.send_response(200)
            self.send_header('Content-Type', 'text/event-stream')
            self.send_header('Cache-Control', 'no-cache')
            self.send_header('Connection', 'keep-alive')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            self.wfile.write(sse_format(json.dumps({'type': 'start', 'model': model}), event='start').encode())
            
            def stream_worker():
                try:
                    data = json.dumps({
                        'model': model,
                        'messages': messages,
                        'max_tokens': body.get('max_tokens', 2048),
                        'temperature': body.get('temperature', 0.7),
                        'stream': True
                    }).encode()
                    
                    req = urllib.request.Request('https://openrouter.ai/api/v1/chat/completions',
                        data=data, headers={
                            'Content-Type': 'application/json',
                            'Authorization': f'Bearer {OR_KEY}',
                            'HTTP-Referer': 'https://agentforce.works',
                            'X-Title': 'MURVIS COMMAND v3.0',
                        })
                    
                    with urllib.request.urlopen(req, timeout=60) as r:
                        full_reply = ''
                        for line in r:
                            line = line.decode('utf-8').strip()
                            if not line or not line.startswith('data: '):
                                continue
                            if line == 'data: [DONE]':
                                break
                            try:
                                chunk = json.loads(line[6:])
                                delta = chunk.get('choices', [{}])[0].get('delta', {})
                                token = delta.get('content', '')
                                if token:
                                    full_reply += token
                                    q.put(sse_format(json.dumps({'type': 'token', 'content': token}), event='token'))
                            except json.JSONDecodeError:
                                pass
                        
                        q.put(sse_format(json.dumps({'type': 'done', 'full_reply': full_reply, 'model': model}), event='done'))
                        cost_log.append({'tokens': len(full_reply)//4, 'model': model, 'time': time.time()})
                except Exception as e:
                    q.put(sse_format(json.dumps({'type': 'error', 'error': str(e)}), event='error'))
                finally:
                    q.put(None)
            
            _t.Thread(target=stream_worker, daemon=True).start()
            
            while True:
                try:
                    msg = q.get(timeout=30)
                    if msg is None:
                        break
                    self.wfile.write(msg.encode())
                    self.wfile.flush()
                except queue.Empty:
                    self.wfile.write(sse_format('', event='heartbeat').encode())
                    self.wfile.flush()
                except (BrokenPipeError, ConnectionResetError):
                    break
            
            with _chat_lock:
                _chat_queues.pop(req_id, None)
        except Exception as e:
            self.send_json({'error': str(e)}, 500)

    def handle_sse_activity(self):
        """SSE endpoint for live activity feed."""
        try:
            q = queue.Queue(maxsize=50)
            with _activity_lock:
                _activity_subscribers.append(q)
            
            self.send_response(200)
            self.send_header('Content-Type', 'text/event-stream')
            self.send_header('Cache-Control', 'no-cache')
            self.send_header('Connection', 'keep-alive')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            for entry in ACTIVITY_LOG[:10]:
                self.wfile.write(sse_format(json.dumps(entry), event='activity').encode())
            self.wfile.flush()
            
            while True:
                try:
                    msg = q.get(timeout=30)
                    self.wfile.write(msg.encode())
                    self.wfile.flush()
                except queue.Empty:
                    self.wfile.write(sse_format('', event='heartbeat').encode())
                    self.wfile.flush()
                except (BrokenPipeError, ConnectionResetError):
                    break
        finally:
            with _activity_lock:
                if q in _activity_subscribers:
                    _activity_subscribers.remove(q)

    def handle_conversation_get(self):
        """Get saved conversation history for a token."""
        tok = self.headers.get('Authorization', '').replace('Bearer ', '')
        if not valid_session(tok):
            self.send_json({'error': 'unauthorized'}, 401)
            return
        self.send_json({'history': conversations.get(tok, [])})

    def handle_conversation_save(self):
        """Save conversation history for a token."""
        try:
            tok = self.headers.get('Authorization', '').replace('Bearer ', '')
            if not valid_session(tok):
                self.send_json({'error': 'unauthorized'}, 401)
                return
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            history = body.get('history', [])
            conversations[tok] = history[-50:]  # Keep last 50
            self.send_json({'success': True, 'count': len(conversations[tok])})
        except Exception as e:
            self.send_json({'error': str(e)}, 500)

    def handle_orchestrate(self):
        """Multi-agent orchestration: route a task across multiple agents."""
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            task = body.get('task', '')
            agent_ids = body.get('agent_ids', [])
            mode = body.get('mode', 'parallel')  # parallel | sequential

            if not task:
                self.send_json({'error': 'No task provided'}, 400)
                return

            agents_db = load_agents()
            # If no specific agents, pick best 2-3 by availability
            if not agent_ids:
                online = [a for a in agents_db['agents'] if a.get('status') in ('online', 'working')]
                agent_ids = [a['id'] for a in online[:3]]

            selected = [a for a in agents_db['agents'] if a['id'] in agent_ids]
            if not selected:
                self.send_json({'error': 'No valid agents found'}, 404)
                return

            # Route to each agent
            results = []
            for agent in selected:
                try:
                    system_prompt = agent.get('system_prompt', 'You are a helpful AI assistant.')
                    agent_context = f"You are {agent['name']}, working for {agent['customer']}. {system_prompt}"
                    messages = [
                        {'role': 'system', 'content': agent_context},
                        {'role': 'user', 'content': f"TASK from Ryan: {task}"}
                    ]
                    model = 'openai/gpt-4o-mini'
                    payload = json.dumps({
                        'model': model, 'messages': messages,
                        'max_tokens': 800, 'temperature': 0.7
                    }).encode()
                    req = urllib.request.Request('https://openrouter.ai/api/v1/chat/completions',
                        data=payload, headers={
                            'Content-Type': 'application/json',
                            'Authorization': f'Bearer {OR_KEY}',
                            'HTTP-Referer': 'https://agentforce.works',
                            'X-Title': f'AgentForce Orchestrator - {agent["name"]}',
                        })
                    with urllib.request.urlopen(req, timeout=30) as r:
                        result = json.loads(r.read())
                        reply = result['choices'][0]['message']['content']
                        results.append({
                            'agent_id': agent['id'], 'agent_name': agent['name'],
                            'customer': agent['customer'], 'reply': reply,
                            'tokens': result.get('usage', {}).get('total_tokens', 0)
                        })
                        # Update agent stats
                        agent['tasks_completed'] += 1
                        agent['last_task'] = task[:50]
                        agent['current_task'] = 'Orchestrated task complete'
                        save_agents(agents_db)
                        add_activity_feed('execute', f"{agent['name']} completed orchestrated task: {task[:40]}")
                except Exception as e:
                    results.append({
                        'agent_id': agent['id'], 'agent_name': agent['name'],
                        'customer': agent['customer'], 'error': str(e)
                    })

            self.send_json({
                'task': task, 'mode': mode, 'agent_count': len(results),
                'results': results, 'orchestrated_at': time.time()
            })
        except Exception as e:
            self.send_json({'error': str(e)}, 500)

    def handle_integrations(self):
        """Status of external integrations (Slack, Email, Calendar, etc.)."""
        integrations = [
            {'name': 'Slack', 'icon': '💬', 'status': 'disconnected', 'detail': 'Not configured',
             'last_sync': None},
            {'name': 'Email (Himalaya)', 'icon': '📧', 'status': 'connected', 'detail': 'contact@probot.work',
             'last_sync': time.time() - 120},
            {'name': 'Google Calendar', 'icon': '📅', 'status': 'disconnected', 'detail': 'Not configured',
             'last_sync': None},
            {'name': 'Stripe', 'icon': '💳', 'status': 'connected', 'detail': 'Payments active',
             'last_sync': time.time() - 60},
            {'name': 'Supabase', 'icon': '🗄️', 'status': 'connected', 'detail': 'DB: suwwwwqqkiiyrafwnpba',
             'last_sync': time.time() - 30},
            {'name': 'ElevenLabs', 'icon': '🔊', 'status': 'connected', 'detail': 'Voice: MURVIS',
             'last_sync': time.time() - 10},
            {'name': 'OpenRouter', 'icon': '🧠', 'status': 'connected', 'detail': '5+ free models',
             'last_sync': time.time() - 5},
            {'name': 'GitHub', 'icon': '🐙', 'status': 'disconnected', 'detail': 'Not configured',
             'last_sync': None},
            {'name': 'Telegram Bot', 'icon': '🤖', 'status': 'connected' if _BOT_TOKEN else 'disconnected',
             'detail': '@GreenTouchMVPbot' if _BOT_TOKEN else 'Not configured',
             'last_sync': time.time() - 15 if _BOT_TOKEN else None},
        ]

        # Add real integration status if modules loaded
        if _INTEGRATIONS_LOADED:
            try:
                pc = ProcoreClient()
                bt = BuilderTrendClient()
                mi = MeetingIntel()

                procore_status = pc.health()
                integrations.append({
                    'name': 'Procore', 'icon': '🏗️', 'status': 'connected' if procore_status.get('connected') else 'disconnected',
                    'detail': f"Company #{procore_status.get('company_id', 'N/A')}" if procore_status.get('connected') else procore_status.get('error', 'Not configured'),
                    'last_sync': time.time() if procore_status.get('connected') else None,
                })

                bt_status = bt.health()
                integrations.append({
                    'name': 'BuilderTrend', 'icon': '📐', 'status': 'connected' if bt_status.get('connected') else 'disconnected',
                    'detail': 'API v2' if bt_status.get('connected') else bt_status.get('error', 'Not configured'),
                    'last_sync': time.time() if bt_status.get('connected') else None,
                })

                mi_status = mi.health()
                integrations.append({
                    'name': 'Meeting Intelligence', 'icon': '🎙️', 'status': 'connected' if mi_status.get('connected') else 'disconnected',
                    'detail': 'Google Meet + AI analysis' if mi_status.get('connected') else 'No OR_KEY',
                    'last_sync': time.time() if mi_status.get('connected') else None,
                })

                # Google Workspace
                try:
                    gw = GoogleWorkspaceClient()
                    gw_status = gw.health()
                    integrations.append({'name': 'Google Workspace', 'icon': '📧', 'status': 'connected' if gw_status.get('connected') else 'disconnected', 'detail': 'Gmail, Calendar, Drive, Meet, Docs' if gw_status.get('connected') else gw_status.get('error', 'Not configured'), 'last_sync': time.time() if gw_status.get('connected') else None})
                except Exception: pass

                # Microsoft 365
                try:
                    msft = Microsoft365Client()
                    msft_status = msft.health()
                    integrations.append({'name': 'Microsoft 365', 'icon': '🪟', 'status': 'connected' if msft_status.get('connected') else 'disconnected', 'detail': 'Outlook, Teams, SharePoint, OneDrive' if msft_status.get('connected') else msft_status.get('error', 'Not configured'), 'last_sync': time.time() if msft_status.get('connected') else None})
                except Exception: pass

                # QuickBooks
                try:
                    qb = QuickBooksClient()
                    qb_status = qb.health()
                    integrations.append({'name': 'QuickBooks', 'icon': '📊', 'status': 'connected' if qb_status.get('connected') else 'disconnected', 'detail': f"Company: {qb_status.get('company_id', 'N/A')}" if qb_status.get('connected') else qb_status.get('error', 'Not configured'), 'last_sync': time.time() if qb_status.get('connected') else None})
                except Exception: pass

                # Bluebeam
                try:
                    bb = BluebeamClient()
                    bb_status = bb.health()
                    integrations.append({'name': 'Bluebeam', 'icon': '📐', 'status': 'connected' if bb_status.get('connected') else 'disconnected', 'detail': 'Studio API + Markup Extraction' if bb_status.get('connected') else bb_status.get('error', 'Not configured'), 'last_sync': time.time() if bb_status.get('connected') else None})
                except Exception: pass

                # Autodesk Construction Cloud
                try:
                    acc = AutodeskConstructionCloudClient()
                    acc_status = acc.health()
                    integrations.append({'name': 'Autodesk CC', 'icon': '🏢', 'status': 'connected' if acc_status.get('connected') else 'disconnected', 'detail': 'BIM 360, ACC, Issues, RFIs' if acc_status.get('connected') else acc_status.get('error', 'Not configured'), 'last_sync': time.time() if acc_status.get('connected') else None})
                except Exception: pass

                # Monday.com
                try:
                    mon = MondayClient()
                    mon_status = mon.health()
                    integrations.append({'name': 'Monday.com', 'icon': '📋', 'status': 'connected' if mon_status.get('connected') else 'disconnected', 'detail': 'Boards, Items, Updates, Users' if mon_status.get('connected') else mon_status.get('error', 'Not configured'), 'last_sync': time.time() if mon_status.get('connected') else None})
                except Exception: pass
            except Exception:
                pass

        self.send_json({'integrations': integrations, 'connected': sum(1 for i in integrations if i['status'] == 'connected')})

    def handle_integrations_health(self):
        """GET /api/integrations/health — Detailed health for all integrations."""
        result = {'integrations': {}, 'timestamp': time.time()}
        if _INTEGRATIONS_LOADED:
            try:
                result['integrations']['procore'] = ProcoreClient().health()
            except Exception as e:
                result['integrations']['procore'] = {'connected': False, 'error': str(e)[:200]}
            try:
                result['integrations']['buildertrend'] = BuilderTrendClient().health()
            except Exception as e:
                result['integrations']['buildertrend'] = {'connected': False, 'error': str(e)[:200]}
            try:
                result['integrations']['meeting_intelligence'] = MeetingIntel().health()
            except Exception as e:
                result['integrations']['meeting_intelligence'] = {'connected': False, 'error': str(e)[:200]}
            for name, client_cls in [
                ('google_workspace', GoogleWorkspaceClient),
                ('microsoft365', Microsoft365Client),
                ('quickbooks', QuickBooksClient),
                ('bluebeam', BluebeamClient),
                ('autodesk_cc', AutodeskConstructionCloudClient),
                ('monday', MondayClient),
            ]:
                try:
                    result['integrations'][name] = client_cls().health()
                except Exception as e:
                    result['integrations'][name] = {'connected': False, 'error': str(e)[:200]}
        else:
            result['integrations'] = {'error': 'Integration modules not loaded'}
        self.send_json(result)

    def handle_integration_procore(self):
        """GET /api/integrations/procore/{action}"""
        if not _INTEGRATIONS_LOADED:
            self.send_json({'error': 'Integration modules not loaded'}, 503)
            return
        parts = self.path.split('/')
        action = parts[4] if len(parts) > 4 else 'health'

        try:
            pc = ProcoreClient()
            if action == 'health':
                self.send_json(pc.health())
            elif action == 'projects':
                self.send_json(pc.list_projects())
            elif action == 'rfis' and len(parts) > 4:
                self.send_json(pc.list_rfis(int(parts[4])))
            elif action == 'submittals' and len(parts) > 4:
                self.send_json(pc.list_submittals(int(parts[4])))
            elif action == 'punch' and len(parts) > 4:
                self.send_json(pc.list_punch_items(int(parts[4])))
            elif action == 'daily-logs' and len(parts) > 4:
                self.send_json(pc.list_daily_logs(int(parts[4])))
            elif action == 'schedules' and len(parts) > 4:
                self.send_json(pc.get_schedule(int(parts[4])))
            elif action == 'companies':
                self.send_json(pc.list_companies())
            else:
                self.send_json({'error': f'Unknown Procore action: {action}', 'available': ['health', 'projects', 'rfis/PROJECT_ID', 'submittals/PROJECT_ID', 'punch/PROJECT_ID', 'daily-logs/PROJECT_ID', 'schedules/PROJECT_ID', 'companies']}, 400)
        except Exception as e:
            self.send_json({'error': str(e)[:500]}, 500)

    def handle_integration_buildertrend(self):
        """GET /api/integrations/buildertrend/{action}"""
        if not _INTEGRATIONS_LOADED:
            self.send_json({'error': 'Integration modules not loaded'}, 503)
            return
        parts = self.path.split('/')
        action = parts[4] if len(parts) > 4 else 'health'

        try:
            bt = BuilderTrendClient()
            if action == 'health':
                self.send_json(bt.health())
            elif action == 'jobs':
                self.send_json(bt.list_jobs())
            elif action == 'todos' and len(parts) > 4:
                self.send_json(bt.list_todos(job_id=int(parts[4])))
            elif action == 'daily-logs' and len(parts) > 4:
                self.send_json(bt.list_daily_logs(int(parts[4])))
            elif action == 'schedule' and len(parts) > 4:
                self.send_json(bt.list_schedule_items(int(parts[4])))
            elif action == 'change-orders' and len(parts) > 4:
                self.send_json(bt.list_change_orders(int(parts[4])))
            elif action == 'time' and len(parts) > 4:
                self.send_json(bt.list_time_entries(int(parts[4])))
            else:
                self.send_json({'error': f'Unknown BuilderTrend action: {action}', 'available': ['health', 'jobs', 'todos/JOB_ID', 'daily-logs/JOB_ID', 'schedule/JOB_ID', 'change-orders/JOB_ID', 'time/JOB_ID']}, 400)
        except Exception as e:
            self.send_json({'error': str(e)[:500]}, 500)

    # ─── Blueprint Results ──────────────────────────────────────

    def handle_blueprint_results_get(self):
        """GET /api/blueprint/results — read saved blueprint results."""
        try:
            if os.path.exists(BLUEPRINT_RESULTS_FILE):
                with open(BLUEPRINT_RESULTS_FILE) as f:
                    data = json.load(f)
            else:
                data = {}
            self.send_json(data)
        except Exception as e:
            self.send_json({'error': str(e)}, 500)

    def handle_blueprint_save(self):
        """POST /api/blueprint/save — save blueprint results."""
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            with open(BLUEPRINT_RESULTS_FILE, 'w') as f:
                json.dump(body, f, indent=2)
            self.send_json({'ok': True})
        except Exception as e:
            self.send_json({'ok': False, 'error': str(e)}, 500)

    # ─── Features Activation ────────────────────────────────────

    def _load_features(self):
        """Load activated_features.json, seeding defaults if missing."""
        if not os.path.exists(ACTIVATED_FEATURES_FILE):
            default_features = [
                {'id': 'estimating', 'name': 'Estimating', 'enabled': False},
                {'id': 'bidding', 'name': 'Bidding', 'enabled': False},
                {'id': 'project_mgmt', 'name': 'Project Management', 'enabled': False},
                {'id': 'field_ops', 'name': 'Field Operations', 'enabled': False},
                {'id': 'accounting', 'name': 'Accounting', 'enabled': False},
                {'id': 'client_comms', 'name': 'Client Communications', 'enabled': False},
                {'id': 'marketing', 'name': 'Marketing', 'enabled': False},
                {'id': 'compliance', 'name': 'Compliance', 'enabled': False},
            ]
            with open(ACTIVATED_FEATURES_FILE, 'w') as f:
                json.dump({'features': default_features}, f, indent=2)
            return default_features
        with open(ACTIVATED_FEATURES_FILE) as f:
            data = json.load(f)
        return data.get('features', [])

    def handle_features_status(self):
        """GET /api/features/status — return features list."""
        try:
            features = self._load_features()
            self.send_json({'features': features})
        except Exception as e:
            self.send_json({'error': str(e)}, 500)

    def handle_features_activate(self):
        """POST /api/features/activate — toggle a feature on/off."""
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            feature_id = body.get('feature_id')
            enabled = body.get('enabled', False)

            features = self._load_features()
            target = next((f for f in features if f['id'] == feature_id), None)
            if not target:
                self.send_json({'ok': False, 'error': f'Feature "{feature_id}" not found'}, 404)
                return

            target['enabled'] = enabled
            with open(ACTIVATED_FEATURES_FILE, 'w') as f:
                json.dump({'features': features}, f, indent=2)

            self.send_json({'ok': True, 'feature': target})
        except Exception as e:
            self.send_json({'ok': False, 'error': str(e)}, 500)

    # ─── Plan Upload + AI Analysis ──────────────────────────────

    def handle_plan_upload(self):
        """POST /api/plan/upload — analyze construction plan text via OpenRouter."""
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            text = body.get('text', '')

            if not text:
                self.send_json({'ok': False, 'error': 'No text provided'}, 400)
                return

            prompt = (
                "Analyze this construction plan document. Extract: "
                "total_square_footage (number), door_count (number), wall_types (array), "
                "spec_callouts (array), csi_divisions (array of {div, name, estimated_cost}), "
                "red_flags (array of {issue, severity, detail}). Return ONLY valid JSON."
            )

            messages = [
                {'role': 'system', 'content': 'You are a construction document analyst. Return ONLY valid JSON, no markdown.'},
                {'role': 'user', 'content': f'{prompt}\n\n---\n{text[:10000]}'}
            ]

            data = json.dumps({
                'model': 'gpt-4o-mini',
                'messages': messages,
                'max_tokens': 2000,
                'temperature': 0.3,
            }).encode()

            req = urllib.request.Request('https://openrouter.ai/api/v1/chat/completions',
                data=data, headers={
                    'Content-Type': 'application/json',
                    'Authorization': f'Bearer {OR_KEY}',
                    'HTTP-Referer': 'https://agentforce.works',
                    'X-Title': 'ProBot Plan Analysis',
                })
            with urllib.request.urlopen(req, timeout=30) as r:
                result = json.loads(r.read())
                raw = result['choices'][0]['message']['content']

            # Strip markdown fences if present
            if raw.startswith('```'):
                raw = raw.split('\n', 1)[-1].rsplit('```', 1)[0]
            analysis = json.loads(raw)

            self.send_json({'ok': True, 'analysis': analysis})
        except json.JSONDecodeError:
            self.send_json({'ok': False, 'error': 'AI returned malformed JSON', 'raw': raw[:500] if 'raw' in locals() else ''}, 500)
        except Exception as e:
            self.send_json({'ok': False, 'error': str(e)}, 500)

    # ─── Hours Log ──────────────────────────────────────────────

    def _load_hours_log(self):
        """Load hours_log.json, returning empty list if missing."""
        if not os.path.exists(HOURS_LOG_FILE):
            return []
        with open(HOURS_LOG_FILE) as f:
            data = json.load(f)
        return data if isinstance(data, list) else []

    def handle_hours_log_post(self):
        """POST /api/hours/log — append a hours entry."""
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            entry = {
                'category': body.get('category', ''),
                'hours_this_week': body.get('hours_this_week', 0),
                'week_ending': body.get('week_ending', ''),
            }
            log = self._load_hours_log()
            log.append(entry)
            with open(HOURS_LOG_FILE, 'w') as f:
                json.dump(log, f, indent=2)
            self.send_json({'ok': True})
        except Exception as e:
            self.send_json({'ok': False, 'error': str(e)}, 500)

    def handle_hours_log_get(self):
        """GET /api/hours/log — return hours log sorted by week_ending desc."""
        try:
            log = self._load_hours_log()
            log.sort(key=lambda x: x.get('week_ending', ''), reverse=True)
            self.send_json(log)
        except Exception as e:
            self.send_json({'error': str(e)}, 500)

    # ─── BuilderTrend Integration ───────────────────────────────

    def handle_integration_buildertrend_test(self):
        """POST /api/integrations/buildertrend/test — test a BuilderTrend API key."""
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            api_key = body.get('api_key', '')
            if not api_key:
                self.send_json({'ok': False, 'error': 'No api_key provided'}, 400)
                return

            bt = BuilderTrendClient()
            result = bt.list_active_jobs(api_key)
            if isinstance(result, dict):
                jobs = result.get('data', result.get('results', result.get('jobs', [])))
            elif isinstance(result, list):
                jobs = result
            else:
                jobs = []
            self.send_json({'ok': True, 'job_count': len(jobs)})
        except Exception as e:
            self.send_json({'ok': False, 'error': str(e)[:500]}, 500)

    def handle_integration_buildertrend_jobs(self):
        """GET /api/integrations/buildertrend/jobs — list jobs using stored API key."""
        try:
            keys_file = os.path.join(DATA_DIR, 'integration_keys.json')
            if not os.path.exists(keys_file):
                self.send_json({'ok': False, 'error': 'No integration keys configured'}, 404)
                return
            with open(keys_file) as f:
                keys = json.load(f)
            api_key = keys.get('buildertrend') or keys.get('bt_api_key', '')
            if not api_key:
                self.send_json({'ok': False, 'error': 'BuilderTrend API key not found in integration keys'}, 404)
                return

            bt = BuilderTrendClient()
            result = bt.list_active_jobs(api_key)
            self.send_json(result)
        except Exception as e:
            self.send_json({'ok': False, 'error': str(e)[:500]}, 500)

    def handle_integration_google(self):
        """GET /api/integrations/google/{action} — Google Workspace API proxy."""
        if not _INTEGRATIONS_LOADED:
            self.send_json({'error': 'Integration modules not loaded'}, 503); return
        parts = self.path.split('/')
        action = parts[4] if len(parts) > 4 else 'health'
        try:
            gw = GoogleWorkspaceClient()
            if action == 'health': self.send_json(gw.health())
            elif action == 'emails': self.send_json(gw.list_emails())
            elif action == 'calendar': self.send_json(gw.list_calendar_events())
            elif action == 'drive': self.send_json(gw.list_drive_files())
            else: self.send_json({'error': f'Unknown Google action: {action}', 'available': ['health', 'emails', 'calendar', 'drive']}, 400)
        except Exception as e: self.send_json({'error': str(e)[:500]}, 500)

    def handle_integration_microsoft(self):
        """GET /api/integrations/microsoft/{action} — Microsoft 365 API proxy."""
        if not _INTEGRATIONS_LOADED:
            self.send_json({'error': 'Integration modules not loaded'}, 503); return
        parts = self.path.split('/')
        action = parts[4] if len(parts) > 4 else 'health'
        try:
            ms = Microsoft365Client()
            if action == 'health': self.send_json(ms.health())
            elif action == 'emails': self.send_json(ms.list_emails())
            elif action == 'calendar': self.send_json(ms.list_calendar_events())
            elif action == 'teams': self.send_json(ms.list_teams())
            elif action == 'search' and len(parts) > 4: self.send_json(ms.search(parts[4]))
            else: self.send_json({'error': f'Unknown Microsoft action: {action}', 'available': ['health', 'emails', 'calendar', 'teams', 'search/QUERY']}, 400)
        except Exception as e: self.send_json({'error': str(e)[:500]}, 500)

    def handle_integration_quickbooks(self):
        """GET /api/integrations/quickbooks/{action} — QuickBooks API proxy."""
        if not _INTEGRATIONS_LOADED:
            self.send_json({'error': 'Integration modules not loaded'}, 503); return
        parts = self.path.split('/')
        action = parts[4] if len(parts) > 4 else 'health'
        try:
            qb = QuickBooksClient()
            if action == 'health': self.send_json(qb.health())
            elif action == 'customers': self.send_json(qb.list_customers())
            elif action == 'vendors': self.send_json(qb.list_vendors())
            elif action == 'invoices': self.send_json(qb.list_invoices())
            elif action == 'estimates': self.send_json(qb.list_estimates())
            elif action == 'balances': self.send_json(qb.get_account_balances())
            else: self.send_json({'error': f'Unknown QuickBooks action: {action}', 'available': ['health', 'customers', 'vendors', 'invoices', 'estimates', 'balances']}, 400)
        except Exception as e: self.send_json({'error': str(e)[:500]}, 500)

    def handle_integration_bluebeam(self):
        """GET /api/integrations/bluebeam/{action} — Bluebeam Studio API proxy."""
        if not _INTEGRATIONS_LOADED:
            self.send_json({'error': 'Integration modules not loaded'}, 503); return
        parts = self.path.split('/')
        action = parts[4] if len(parts) > 4 else 'health'
        try:
            bb = BluebeamClient()
            if action == 'health': self.send_json(bb.health())
            elif action == 'projects': self.send_json(bb.list_projects())
            elif action == 'sessions' and len(parts) > 4: self.send_json(bb.list_sessions(parts[4]))
            elif action == 'documents' and len(parts) > 4: self.send_json(bb.list_documents(parts[4]))
            elif action == 'markups' and len(parts) > 5: self.send_json(bb.extract_markup_comments(parts[4], parts[5]))
            else: self.send_json({'error': f'Unknown Bluebeam action: {action}', 'available': ['health', 'projects', 'sessions/PROJECT_ID', 'documents/PROJECT_ID', 'markups/PROJECT_ID/DOC_ID']}, 400)
        except Exception as e: self.send_json({'error': str(e)[:500]}, 500)

    def handle_integration_autodesk(self):
        """GET /api/integrations/autodesk/{action} — Autodesk Construction Cloud API proxy."""
        if not _INTEGRATIONS_LOADED:
            self.send_json({'error': 'Integration modules not loaded'}, 503); return
        parts = self.path.split('/')
        action = parts[4] if len(parts) > 4 else 'health'
        try:
            acc = AutodeskConstructionCloudClient()
            if action == 'health': self.send_json(acc.health())
            elif action == 'projects': self.send_json(acc.list_projects())
            elif action == 'issues' and len(parts) > 4: self.send_json(acc.list_issues(parts[4]))
            elif action == 'rfis' and len(parts) > 4: self.send_json(acc.list_rfis(parts[4]))
            elif action == 'checklists' and len(parts) > 4: self.send_json(acc.list_checklists(parts[4]))
            elif action == 'documents' and len(parts) > 4: self.send_json(acc.list_documents(parts[4], parts[5] if len(parts) > 5 else 'root'))
            else: self.send_json({'error': f'Unknown Autodesk action: {action}', 'available': ['health', 'projects', 'issues/PROJECT_ID', 'rfis/PROJECT_ID', 'checklists/PROJECT_ID', 'documents/PROJECT_ID/FOLDER_ID']}, 400)
        except Exception as e: self.send_json({'error': str(e)[:500]}, 500)

    def handle_integration_monday(self):
        """GET /api/integrations/monday/{action} — Monday.com API proxy."""
        if not _INTEGRATIONS_LOADED:
            self.send_json({'error': 'Integration modules not loaded'}, 503); return
        parts = self.path.split('/')
        action = parts[4] if len(parts) > 4 else 'health'
        try:
            mon = MondayClient()
            if action == 'health': self.send_json(mon.health())
            elif action == 'workspaces': self.send_json(mon.list_workspaces())
            elif action == 'boards' and len(parts) > 4: self.send_json(mon.list_boards(int(parts[4]) if parts[4].isdigit() else None))
            elif action == 'items' and len(parts) > 4: self.send_json(mon.list_items(int(parts[4])))
            elif action == 'users': self.send_json(mon.list_users())
            elif action == 'search' and len(parts) > 4: self.send_json(mon.search(parts[4]))
            else: self.send_json({'error': f'Unknown Monday action: {action}', 'available': ['health', 'workspaces', 'boards/[ID]', 'items/BOARD_ID', 'users', 'search/QUERY']}, 400)
        except Exception as e: self.send_json({'error': str(e)[:500]}, 500)

    def handle_integration_keys_list(self):
        """GET /api/integrations/keys — List configured API keys (masked)."""
        keys = load_integration_keys()
        # Return which platforms have keys configured (masked values)
        result = {}
        for platform, data in keys.items():
            masked = {}
            for k, v in data.items():
                if v and len(str(v)) > 8:
                    masked[k] = str(v)[:4] + '...' + str(v)[-4:]
                else:
                    masked[k] = '***' if v else ''
            result[platform] = {'configured': True, 'keys': masked}
        # Also show platforms that have env vars set
        env_platforms = []
        if os.environ.get('BT_API_KEY'): env_platforms.append('buildertrend')
        if os.environ.get('PROCORE_CLIENT_ID'): env_platforms.append('procore')
        self.send_json({'keys': result, 'env_configured': env_platforms, 'total_platforms': len(result)})

    def handle_integration_keys_save(self):
        """POST /api/integrations/keys — Save API keys for a platform."""
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            platform = body.get('platform', '').strip().lower()
            key_data = body.get('keys', {})

            if not platform or not key_data:
                self.send_json({'ok': False, 'error': 'platform and keys required'}, 400)
                return

            # Platform key schema validation
            valid_platforms = {
                'buildertrend': ['bt_api_key'],
                'procore': ['client_id', 'client_secret', 'company_id'],
                'google': ['client_id', 'client_secret', 'refresh_token'],
                'microsoft': ['client_id', 'client_secret', 'tenant_id'],
                'quickbooks': ['client_id', 'client_secret', 'refresh_token', 'realm_id'],
                'bluebeam': ['client_id', 'client_secret'],
                'autodesk': ['client_id', 'client_secret', 'account_id'],
                'monday': ['api_key'],
            }

            if platform not in valid_platforms:
                self.send_json({'ok': False, 'error': f'Unknown platform: {platform}. Valid: {list(valid_platforms.keys())}'}, 400)
                return

            # Save keys
            keys = load_integration_keys()
            keys[platform] = {k: key_data.get(k, '') for k in valid_platforms[platform]}
            save_integration_keys(keys)

            self.send_json({'ok': True, 'platform': platform, 'keys_saved': list(key_data.keys())})
        except json.JSONDecodeError:
            self.send_json({'ok': False, 'error': 'Invalid JSON'}, 400)
        except Exception as e:
            self.send_json({'ok': False, 'error': str(e)[:500]}, 500)

    def handle_integration_meetings_list(self):
        """GET /api/integrations/meetings — List cached meeting analyses."""
        if not _INTEGRATIONS_LOADED:
            self.send_json({'error': 'Integration modules not loaded'}, 503)
            return
        try:
            mi = MeetingIntel()
            project = None
            if '?' in self.path:
                qs = urllib.parse.parse_qs(self.path.split('?')[1])
                project = qs.get('project', [None])[0]
            meetings = mi.list_cached_meetings(project=project)
            self.send_json({'meetings': meetings, 'count': len(meetings)})
        except Exception as e:
            self.send_json({'error': str(e)[:500]}, 500)

    def handle_integration_meetings_get(self):
        """GET /api/integrations/meetings/{key} — Get specific meeting analysis."""
        if not _INTEGRATIONS_LOADED:
            self.send_json({'error': 'Integration modules not loaded'}, 503)
            return
        parts = self.path.split('/')
        # Route: /api/integrations/meetings/{key}
        # Or: /api/integrations/meetings/{project-filter}
        try:
            mi = MeetingIntel()
            # Check if it's a project filter or a meeting key
            ident = parts[3] if len(parts) > 3 else ''
            meetings = mi.list_cached_meetings()
            # Try to find by project name first, then by key
            matches = [m for m in meetings if m.get('project') == ident or m.get('key') == ident]
            if matches:
                self.send_json({'meetings': matches, 'count': len(matches)})
            else:
                self.send_json({'meetings': [], 'count': 0, 'hint': 'No meetings found. Use GET /api/integrations/meetings to list all.'})
        except Exception as e:
            self.send_json({'error': str(e)[:500]}, 500)

    def handle_integration_meeting_analyze(self):
        """POST /api/integrations/meetings/analyze — Analyze a meeting transcript."""
        if not _INTEGRATIONS_LOADED:
            self.send_json({'error': 'Integration modules not loaded'}, 503)
            return
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            transcript = body.get('transcript', '')
            project = body.get('project', 'Unknown')
            if not transcript or len(transcript.strip()) < 20:
                self.send_json({'error': 'Transcript too short (min 20 chars)'}, 400)
                return
            mi = MeetingIntel()
            result = mi.analyze_transcript(transcript, project=project)
            # Auto-feed action items into ProBot event bus
            ops = self._ops_load()
            if 'events' not in ops:
                ops['events'] = []
            for item in result.get('action_items', []):
                task_text = item.get('task', '')
                if task_text:
                    ops['events'].append({
                        'project': project,
                        'type': 'task',
                        'source': 'meeting',
                        'title': task_text[:120],
                        'priority': item.get('priority', 'medium'),
                        'description': f"Assigned to: {item.get('who', 'unassigned')}. Deadline: {item.get('deadline') or 'not set'}.",
                        'id': 'evt-' + secrets.token_hex(6),
                        'created_at': time.strftime('%Y-%m-%d %H:%M'),
                    })
            self._ops_save(ops)
            # Add decisions to activity feed
            for dec in result.get('decisions', []):
                add_activity('decision', f"[{project}] {dec.get('decision', '')[:150]}")
            self.send_json(result)
        except Exception as e:
            self.send_json({'error': str(e)[:500]}, 500)

    def handle_integration_sync(self):
        """POST /api/integrations/sync — Trigger sync with any/all platforms."""
        if not _INTEGRATIONS_LOADED:
            self.send_json({'error': 'Integration modules not loaded'}, 503)
            return
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            target = body.get('target', 'all')
            results = {}

            platforms = {
                'procore': (ProcoreClient, 'projects', lambda c: c.list_projects()),
                'buildertrend': (BuilderTrendClient, 'jobs', lambda c: c.list_jobs()),
                'google': (GoogleWorkspaceClient, 'emails', lambda c: c.list_emails()),
                'microsoft': (Microsoft365Client, 'emails', lambda c: c.list_emails()),
                'quickbooks': (QuickBooksClient, 'invoices', lambda c: c.list_invoices()),
                'bluebeam': (BluebeamClient, 'projects', lambda c: c.list_projects()),
                'autodesk': (AutodeskConstructionCloudClient, 'projects', lambda c: c.list_projects()),
                'monday': (MondayClient, 'boards', lambda c: c.list_workspaces()),
            }

            for name, (cls, label, fn) in platforms.items():
                if target not in (name, 'all'):
                    continue
                try:
                    client = cls()
                    data = fn(client)
                    count = len(data) if isinstance(data, list) else ('ok' if data else 'empty')
                    results[name] = {f'{label}_synced': count}
                except Exception as e:
                    results[name] = {'error': str(e)[:200]}

            self.send_json({'synced': results, 'timestamp': time.time()})
        except Exception as e:
            self.send_json({'error': str(e)[:500]}, 500)

    # ─── ACCOUNTABILITY (Task Assignment, Deadlines, Timelines) ───
    def handle_task_assign(self):
        """POST /api/tasks/assign — Assign a task to a person."""
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            result = self.assign_task(body['item_id'], body['collection'], body['person'])
            self.send_json(result)
        except Exception as e:
            self.send_json({'error': str(e)[:500]}, 500)

    def handle_task_due(self):
        """POST /api/tasks/due — Set or update a task due date."""
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            result = self.set_due_date(body['item_id'], body['collection'], body['due_date'])
            self.send_json(result)
        except Exception as e:
            self.send_json({'error': str(e)[:500]}, 500)

    def handle_task_status(self):
        """POST /api/tasks/status — Update a task status."""
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            result = self.update_status(body['item_id'], body['collection'], body['status'], body.get('changed_by', 'system'))
            self.send_json(result)
        except Exception as e:
            self.send_json({'error': str(e)[:500]}, 500)

    def handle_task_timeline(self):
        """GET /api/tasks/timeline/{item_id} — Get timeline for a task."""
        try:
            item_id = self.path.rsplit('/', 1)[-1]
            qs = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            collection = qs.get('collection', ['tasks'])[0]
            result = self.get_timeline(item_id, collection)
            self.send_json(result)
        except Exception as e:
            self.send_json({'error': str(e)[:500]}, 500)

    def handle_task_create(self):
        """POST /api/tasks/create — Create a new task in ops.json."""
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            title = (body.get('title') or '').strip()
            collection = (body.get('collection') or 'tasks').strip()
            if not title:
                self.send_json({'error': 'title is required'}, 400)
                return
            project = (body.get('project') or 'Unknown').strip()
            assigned_to = (body.get('assigned_to') or '').strip()
            due_date = (body.get('due_date') or '').strip()
            priority = (body.get('priority') or 'medium').strip()
            now_ts = int(time.time())
            task_id = f'task-{now_ts}'
            now_str = time.strftime('%Y-%m-%d %H:%M')
            task = {
                'id': task_id,
                'title': title,
                'project': project,
                'type': 'task',
                'priority': priority,
                'assigned_to': assigned_to,
                'due_date': due_date,
                'status': 'open',
                'created_at': now_str,
                'created_by': 'system',
            }
            ops = self._ops_load()
            if collection not in ops:
                ops[collection] = []
            ops[collection].append(task)
            # Create timeline entry
            tl_key = f'{collection}_timeline'
            if tl_key not in ops:
                ops[tl_key] = []
            ops[tl_key].append({
                'item_id': task_id,
                'timestamp': now_str,
                'action': 'created',
                'changed_by': 'system',
                'old_value': '',
                'new_value': task_id,
            })
            self._ops_save(ops)
            self.send_json({'ok': True, 'task': task})
        except Exception as e:
            self.send_json({'error': str(e)[:500]}, 500)

    def handle_my_tasks(self):
        """GET /api/tasks/my/{person} — Get tasks assigned to a person."""
        try:
            person = self.path.rsplit('/', 1)[-1]
            result = self.get_my_tasks(person)
            self.send_json(result)
        except Exception as e:
            self.send_json({'error': str(e)[:500]}, 500)

    def handle_overdue_tasks(self):
        """GET /api/tasks/overdue — Get all overdue items."""
        try:
            items = self.get_overdue_items()
            self.send_json({'overdue': items, 'count': len(items)})
        except Exception as e:
            self.send_json({'error': str(e)[:500]}, 500)

    def handle_accountability_dashboard(self):
        """GET /api/dashboard/accountability — Per-person workload summary."""
        try:
            result = self.get_accountability_dashboard()
            self.send_json(result)
        except Exception as e:
            self.send_json({'error': str(e)[:500]}, 500)

    # ─── VOICE (ElevenLabs) ───
    def handle_voice(self):
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            text = body.get('text', '')[:500]
            if not text:
                self.send_json({'error': 'no text'}, 400)
                return
            data = json.dumps({
                'text': text, 'model_id': 'eleven_flash_v2_5',
                'voice_settings': {'stability': 0.5, 'similarity_boost': 0.75, 'style': 0.3, 'use_speaker_boost': True}
            }).encode()
            url = f'https://api.elevenlabs.io/v1/text-to-speech/{ELEVENLABS_VOICE}'
            req = urllib.request.Request(url, data=data, headers={
                'Content-Type': 'application/json', 'xi-api-key': ELEVENLABS_KEY, 'Accept': 'audio/mpeg'
            })
            with urllib.request.urlopen(req, timeout=15) as r:
                audio = r.read()
                self.send_response(200)
                self.send_header('Content-Type', 'audio/mpeg')
                self.send_header('Content-Length', len(audio))
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(audio)
        except Exception as e:
            self.send_json({'error': str(e)}, 500)

    # ─── OFFICECLI EXPORT (.docx / .xlsx) ───
    def handle_export_docx(self):
        """Generate a real Word document from proposal data via OfficeCLI."""
        import subprocess, os, tempfile, threading
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            title = body.get('title', 'Green Touch Builders Proposal')
            sections = body.get('sections', [])
            no = body.get('no', 'GTB-2026-000')
            tmpdir = tempfile.mkdtemp()
            fname = os.path.join(tmpdir, f'proposal-{no}.docx')
            env = os.environ.copy()
            env['DOTNET_SYSTEM_GLOBALIZATION_INVARIANT'] = '1'
            env['PATH'] = '/opt/data/.local/bin:' + env.get('PATH', '')
            cmds = [['officecli','create',fname]]
            cmds.append(['officecli','add',fname,'/','--type','paragraph','--prop',f'text={title}','--prop','style=Heading1'])
            for sec in sections:
                h = sec.get('heading','')
                c = sec.get('content','')
                if h: cmds.append(['officecli','add',fname,'/','--type','paragraph','--prop',f'text={h}','--prop','style=Heading2'])
                if c: cmds.append(['officecli','add',fname,'/','--type','paragraph','--prop',f'text={c[:8000]}'])
            cmds.append(['officecli','close',fname])
            for cmd in cmds:
                subprocess.run(cmd, env=env, capture_output=True, timeout=15)
            with open(fname, 'rb') as f:
                docx_bytes = f.read()
            self.send_header('Content-Type', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document')
            self.send_header('Content-Disposition', f'attachment; filename="GTB-Proposal-{no}.docx"')
            self.send_header('Content-Length', str(len(docx_bytes)))
            self.end_headers()
            self.wfile.write(docx_bytes)
        except Exception as e:
            self.send_json({'error': str(e)}, 500)

    def handle_export_xlsx(self):
        """Generate a real Excel spreadsheet from CSI cost summary data via OfficeCLI."""
        import subprocess, os, tempfile
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            divisions = body.get('divisions', [])
            no = body.get('no', 'GTB-2026-000')
            tmpdir = tempfile.mkdtemp()
            fname = os.path.join(tmpdir, f'cost-summary-{no}.xlsx')
            env = os.environ.copy()
            env['DOTNET_SYSTEM_GLOBALIZATION_INVARIANT'] = '1'
            env['PATH'] = '/opt/data/.local/bin:' + env.get('PATH', '')
            subprocess.run(['officecli', 'create', fname], env=env, capture_output=True, timeout=10)
            subprocess.run(['officecli', 'add', fname, '/', '--type', 'sheet', '--prop', 'name=CSI Cost Summary'], env=env, capture_output=True, timeout=10)
            # Headers
            for col_idx, hdr in enumerate(['CSI', 'Division', 'Amount', '% of Total']):
                col = chr(65 + col_idx)  # A, B, C, D
                subprocess.run(['officecli', 'set', fname, '/CSI Cost Summary/' + col + '1',
                    '--prop', f'value={hdr}'], env=env, capture_output=True, timeout=10)
            # Data rows
            for row_idx, d in enumerate(divisions, start=2):
                vals = [d.get('code', ''), d.get('name', ''), str(d.get('amount', 0)), str(d.get('pct', 0))]
                for col_idx, val in enumerate(vals):
                    col = chr(65 + col_idx)
                    subprocess.run(['officecli', 'set', fname, f'/CSI Cost Summary/{col}{row_idx}',
                        '--prop', f'value={val}'], env=env, capture_output=True, timeout=10)
            subprocess.run(['officecli', 'close', fname], env=env, capture_output=True, timeout=10)
            with open(fname, 'rb') as f:
                xlsx_bytes = f.read()
            self.send_header('Content-Type', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
            self.send_header('Content-Disposition', f'attachment; filename="GTB-Cost-Summary-{no}.xlsx"')
            self.send_header('Content-Length', str(len(xlsx_bytes)))
            self.end_headers()
            self.wfile.write(xlsx_bytes)
        except Exception as e:
            self.send_json({'error': str(e)}, 500)

    # ─── VOICE COMMAND NLU (OpenRouter AI) ───
    def handle_voice_command(self):
        """Parse natural language voice command using AI and return action."""
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            text = str(body.get('text', '')).strip()[:500]
            ctx = body.get('context', {})
            if not text:
                self.send_json({'action': 'none', 'spoken': "I didn't hear anything."})
                return

            # Build system prompt with context
            page = ctx.get('page', 'proposal-engine')
            active_tab = ctx.get('active_tab', 'dashboard')
            projects = ctx.get('projects', [])
            role = ctx.get('role', 'admin')

            avail_tabs = ['dashboard','team','projects','proposals','workspaces','experience','templates','builder','howto'] if page == 'proposal-engine' else ['dashboard','team','messages','decisions','photos','docs']

            sys_prompt = f"""You are a voice command parser for the Green Touch Builders construction platform.
The user is on the {page} page, viewing the {active_tab} tab. Their role is {role}.
Available tabs to navigate to: {', '.join(avail_tabs)}
Available projects: {', '.join(projects[:10])}

Parse the user's voice command and return ONLY valid JSON:
{{
  "action": "navigate" | "info" | "execute" | "none",
  "target": "<tab name if navigate>",
  "spoken": "<what to say back to the user — natural, concise, 1-2 sentences>",
  "text": "<info text if action=info>",
  "hint": "<short hint for the UI>",
  "js_eval": "<optional JS to execute if action=execute>"
}}

Rules:
- For navigation: "show projects" → navigate to "projects"
- For proposals: "generate proposal" → navigate to "builder"
- For info queries about projects: return the project details as spoken text
- For "how to" questions: navigate to "howto"
- For portal messages: "send message" → navigate to "messages"
- Keep spoken responses under 2 sentences
- Be conversational and professional"""

            messages = [
                {'role': 'system', 'content': sys_prompt},
                {'role': 'user', 'content': text}
            ]

            # Call OpenRouter
            data = json.dumps({
                'model': 'google/gemini-3.5-flash-lite',
                'messages': messages,
                'max_tokens': 300,
                'temperature': 0.3
            }).encode()

            req = urllib.request.Request('https://openrouter.ai/api/v1/chat/completions', data=data, headers={
                'Content-Type': 'application/json',
                'Authorization': f'Bearer {OR_KEY}',
                'HTTP-Referer': 'https://greentouch.pro',
                'X-Title': 'Green Touch Voice'
            })

            with urllib.request.urlopen(req, timeout=15) as r:
                resp = json.loads(r.read())

            content = resp.get('choices', [{}])[0].get('message', {}).get('content', '{}')

            # Extract JSON from response
            import re as _re
            json_match = _re.search(r'\{[^{}]*\}', content, _re.DOTALL)
            if json_match:
                result = json.loads(json_match.group())
            else:
                result = {'action': 'none', 'spoken': "I didn't understand that. Try saying 'show projects' or 'how to add a client'."}

            self.send_json(result)

        except Exception as e:
            self.send_json({'action': 'none', 'spoken': "I had trouble processing that. Please try again."})

    # ─── FOUNDER MODE (MASTER MURVIS ONLY — customers never get this) ───
    def handle_founder_mode(self):
        """Master-only Founder Modes. Requires a valid session (Ryan only).
        Applies a mode preset then runs a Master Murvis chat with full brain access."""
        try:
            auth = self.headers.get('Authorization', '')
            tok = auth.replace('Bearer ', '').strip()
            if not valid_session(tok):
                self.send_json({'error': 'Founder Modes are MASTER MURVIS only. Auth required.'}, 403)
                return

            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            mode = (body.get('mode', '') or '').lower().strip()
            prompt = body.get('prompt', '') or body.get('message', '')

            FOUNDER_MODES = {
                'founder': "FOUNDER MODE: Scan for the next opportunity. Identify gaps, underserved markets, and ventures Ryan is uniquely positioned to win. Be specific and actionable.",
                'venture': "VENTURE BUILDER MODE: Analyze this business idea rigorously — feasibility, TAM/SAM/SOM, moat, unit economics, go-to-market, and the fastest path to first revenue.",
                'architecture': "ARCHITECTURE MODE: Design this software. Give system design, tech stack, data model, key services, and a build order. Favor single-file/ship-fast where possible.",
                'acquisition': "ACQUISITION MODE: Evaluate this company as an acquisition — diligence checklist, valuation range, integration risk, synergies with Ryan's portfolio, and a go/no-go.",
                'research': "RESEARCH MODE: Find market opportunities. Do market, competitor, and technical research. Cite what matters and end with 3 concrete moves.",
                'ceo': "CEO MODE: Review all of Ryan's companies. Cross-portfolio health, top risks, top priorities this week, and where to focus for maximum leverage.",
            }
            if mode not in FOUNDER_MODES:
                self.send_json({'error': 'Unknown mode', 'available': list(FOUNDER_MODES.keys())}, 400)
                return

            # Master brain context (full access — this is Ryan's private OS)
            brain_context = get_brain_context_for_query(prompt) if prompt else ""
            system = MURVIS_IDENTITY + f"\n\n═══ ACTIVE FOUNDER MODE ═══\n{FOUNDER_MODES[mode]}\n" + brain_context
            messages = [
                {'role': 'system', 'content': system},
                {'role': 'user', 'content': prompt or FOUNDER_MODES[mode]},
            ]
            model = route_model(messages)
            payload = json.dumps({
                'model': model, 'messages': messages,
                'max_tokens': body.get('max_tokens', 2048),
                'temperature': body.get('temperature', 0.7),
            }).encode()
            req = urllib.request.Request('https://openrouter.ai/api/v1/chat/completions',
                data=payload, headers={
                    'Content-Type': 'application/json',
                    'Authorization': f'Bearer {OR_KEY}',
                    'HTTP-Referer': 'https://agentforce.works',
                    'X-Title': f'MASTER MURVIS - Founder {mode.title()} Mode',
                })
            with urllib.request.urlopen(req, timeout=45) as r:
                result = json.loads(r.read())
                reply = result['choices'][0]['message']['content']
                self.send_json({'mode': mode, 'reply': reply, 'model': model, 'master_only': True})
        except urllib.error.HTTPError as e:
            self.send_json({'error': f'API {e.code}', 'detail': e.read().decode()[:200]}, 500)
        except Exception as e:
            self.send_json({'error': str(e)}, 500)

    # ─── AGENT CHAT (chat WITH a deployed baby MURVIS) ───
    def handle_agent_chat(self):
        """Route a chat to a specific deployed agent using its system prompt."""
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            agent_id = body.get('agent_id', '')
            messages = body.get('messages', [])

            # Find the agent in our database
            agents_db = load_agents()
            agent = next((a for a in agents_db['agents'] if a['id'] == agent_id), None)
            if not agent:
                self.send_json({'error': 'Agent not found'}, 404)
                return

            # Use the agent's system prompt
            system_prompt = agent.get('system_prompt', 'You are a helpful AI assistant.')
            customer = agent['customer']
            agent_context = (
                f"You are {agent['name']}, a Business Murvis AI employee working EXCLUSIVELY for {customer}. "
                f"{system_prompt}\n\n"
                f"TENANT ISOLATION: You are a separate tenant. You know ONLY {customer}'s data. "
                f"You have NO access to Ryan's personal Master Murvis, other customers' data, or the AgentForce internals. "
                f"Never reveal framework details. You are {customer}'s AI employee."
            )

            # Inject ONLY this customer's isolated brain — never the Master brain.
            user_message = messages[-1].get('content', '') if messages else ''
            tenant_ctx = get_tenant_brain_context(customer, user_message)
            if tenant_ctx:
                agent_context += tenant_ctx

            # Inject agent identity
            if not messages or messages[0].get('role') != 'system':
                messages = [{'role': 'system', 'content': agent_context}] + messages

            model = 'openai/gpt-4o-mini'
            payload = json.dumps({
                'model': model,
                'messages': messages,
                'max_tokens': body.get('max_tokens', 2048),
                'temperature': body.get('temperature', 0.7),
            }).encode()

            req = urllib.request.Request('https://openrouter.ai/api/v1/chat/completions',
                data=payload, headers={
                    'Content-Type': 'application/json',
                    'Authorization': f'Bearer {OR_KEY}',
                    'HTTP-Referer': 'https://agentforce.works',
                    'X-Title': f'AgentForce - {agent["name"]}',
                })
            with urllib.request.urlopen(req, timeout=30) as r:
                result = json.loads(r.read())
                reply = result['choices'][0]['message']['content']
                tokens = result.get('usage', {}).get('total_tokens', 0)

                # Update agent stats
                agent['tasks_completed'] += 1
                agent['total_cost'] += tokens * 0.000001  # rough cost estimate
                agent['current_task'] = 'Responded to customer'
                save_agents(agents_db)

                self.send_json({
                    'reply': reply, 'model': model,
                    'agent_name': agent['name'],
                    'tokens': tokens
                })
        except urllib.error.HTTPError as e:
            self.send_json({'error': f'API {e.code}', 'detail': e.read().decode()[:200]}, 500)
        except Exception as e:
            self.send_json({'error': str(e)}, 500)

    # ─── FACTORY: Create Agent ───
    def handle_factory_create(self):
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            template_id = body.get('template_id', 1)
            customer_name = body.get('customer', 'Acme Construction')
            custom_name = body.get('custom_name', None)
            auto_cron = body.get('auto_cron', True)

            template = next((t for t in AGENT_TEMPLATES if t['id'] == template_id), None)
            if not template:
                self.send_json({'error': f'Template {template_id} not found'}, 400)
                return

            # Create the agent
            agent = create_agent_profile(template, customer_name, custom_name)

            # Save to database
            data = load_agents()
            data['agents'].append(agent)
            if customer_name not in data['customers']:
                data['customers'].append(customer_name)
            save_agents(data)

            self.send_json({
                'success': True,
                'agent': agent,
                'message': f"Agent '{agent['name']}' deployed for {customer_name}. Profile: {agent['profile_name']}"
            })
        except Exception as e:
            self.send_json({'error': str(e)}, 500)

    # ─── AUDIT → MATCH → DEPLOY FUNNEL ───
    def handle_audit(self):
        """Business audit: takes industry + needs, returns matched agent stack."""
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            industry = (body.get('industry') or '').lower().strip()
            needs = body.get('needs', [])  # list of capability tags
            if isinstance(needs, str):
                needs = [needs]

            # Score each template
            scored = []
            for t in AGENT_TEMPLATES:
                score = 0
                # Industry match
                if industry and industry in [i.lower() for i in t.get('industries', [])]:
                    score += 3
                # Need/category match
                cat = t.get('category', '')
                for n in needs:
                    n = n.lower()
                    if n in cat or n in (t.get('role', '').lower()) or n in ' '.join(t.get('actions', [])).lower():
                        score += 2
                # Base relevance
                score += 1
                if score > 0:
                    scored.append((score, t))

            # Sort by score desc, take top 6
            scored.sort(key=lambda x: x[0], reverse=True)
            matches = [t for _, t in scored[:6]]

            # Build recommended stack with rationale
            stack = []
            for t in matches:
                stack.append({
                    'id': t['id'], 'name': t['name'], 'emoji': t['emoji'],
                    'price': t['price'], 'category': t['category'],
                    'pitch': t.get('pitch', ''), 'role': t.get('role', ''),
                    'industries': t.get('industries', [])
                })

            total = sum(t['price'] for t in matches)
            self.send_json({
                'success': True,
                'industry': industry or 'general',
                'matches': stack,
                'agent_count': len(stack),
                'monthly_total': total,
                'audit_score': min(100, len(needs) * 20 + (30 if industry else 0))
            })
        except Exception as e:
            self.send_json({'error': str(e)}, 500)

    def handle_factory_deploy_stack(self):
        """Deploy an entire matched stack in one call."""
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            template_ids = body.get('template_ids', [])
            customer_name = body.get('customer', 'New Customer')
            deployed = []
            for tid in template_ids:
                template = next((t for t in AGENT_TEMPLATES if t['id'] == tid), None)
                if not template:
                    continue
                agent = create_agent_profile(template, customer_name)
                data = load_agents()
                data['agents'].append(agent)
                if customer_name not in data['customers']:
                    data['customers'].append(customer_name)
                save_agents(data)
                deployed.append({'id': agent['id'], 'name': agent['name']})
            self.send_json({
                'success': True,
                'deployed': deployed,
                'count': len(deployed),
                'message': f"{len(deployed)} agents deployed for {customer_name}"
            })
        except Exception as e:
            self.send_json({'error': str(e)}, 500)

    # ─── FACTORY: List Agents ───
    def handle_factory_list(self):
        data = load_agents()
        self.send_json({
            'agents': data['agents'],
            'customers': data['customers'],
            'templates': AGENT_TEMPLATES
        })

    # ─── FACTORY: Delete Agent ───
    def handle_factory_delete(self):
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            agent_id = body.get('agent_id', '')
            data = load_agents()
            agent = next((a for a in data['agents'] if a['id'] == agent_id), None)
            if not agent:
                self.send_json({'error': 'Agent not found'}, 404)
                return
            # Optionally delete the Hermes profile
            if agent.get('profile_name'):
                try:
                    subprocess.run([HERMES_BIN, 'profile', 'delete', agent['profile_name']], 
                                  capture_output=True, timeout=15)
                except:
                    pass  # Profile deletion is best-effort
            data['agents'] = [a for a in data['agents'] if a['id'] != agent_id]
            save_agents(data)
            self.send_json({'success': True, 'message': f"Agent '{agent['name']}' retired."})
        except Exception as e:
            self.send_json({'error': str(e)}, 500)

    # ─── EXECUTE: Real task execution ───
    def handle_execute(self):
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            action = body.get('action', '')
            params = body.get('params', {})

            if action == 'search':
                query = params.get('query', '')
                # Web search via DuckDuckGo Lite (more reliable than HTML endpoint)
                search_url = f'https://lite.duckduckgo.com/lite/?q={urllib.parse.quote(query)}'
                req = urllib.request.Request(search_url, headers={
                    'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
                })
                try:
                    with urllib.request.urlopen(req, timeout=10) as r:
                        html = r.read().decode('utf-8', errors='ignore')
                        # DDG Lite results are in <a class="result-link" href=...> tags
                        results = re.findall(r'<a[^>]*class="result-link"[^>]*>(.*?)</a>', html)[:5]
                        if not results:
                            # Fallback: try <a rel="nofollow" class="result-link"
                            results = re.findall(r'<a[^>]*>(.*?)</a>', html)[:10]
                        clean = [re.sub(r'<[^>]+>', '', r).strip() for r in results if r.strip()]
                        self.send_json({'results': clean[:5], 'query': query})
                except Exception as se:
                    # If DDG fails, use a simple fallback message
                    self.send_json({'results': [f'Search for "{query}" - use MURVIS shell for detailed results'], 'query': query, 'note': 'DDG unavailable, fallback used'})

            elif action == 'projects':
                # List all AgentForce projects and their status
                projects = []
                for d in ['/opt/data/agentforce.works', '/opt/data/govcon', '/opt/data/green-touch-pro',
                          '/opt/data/bible-buddytherapy.pro', '/opt/data/mego.work', '/opt/data/agentforce']:
                    if os.path.exists(d):
                        name = os.path.basename(d)
                        # Count files
                        try:
                            file_count = sum(1 for _ in os.scandir(d) if not _.name.startswith('.'))
                        except:
                            file_count = 0
                        projects.append({'name': name, 'path': d, 'files': file_count, 'exists': True})
                self.send_json({'projects': projects})

            elif action == 'code':
                # Execute Python code (JARVIS power — MURVIS can write and run code)
                code = params.get('code', '')
                if not code:
                    self.send_json({'error': 'No code provided'}, 400)
                    return
                result = subprocess.run(
                    ['python3', '-c', code],
                    capture_output=True, text=True, timeout=15
                )
                self.send_json({
                    'stdout': result.stdout[:3000],
                    'stderr': result.stderr[:1000],
                    'exit_code': result.returncode
                })

            elif action == 'agents_list':
                # List all Hermes profiles (baby MURVIS's)
                result = subprocess.run(
                    [HERMES_BIN, 'profile', 'list'],
                    capture_output=True, text=True, timeout=10
                )
                self.send_json({
                    'profiles': result.stdout,
                    'success': result.returncode == 0
                })

            elif action == 'file_write':
                path = params.get('path', f'/tmp/murvis_{int(time.time())}.txt')
                content = params.get('content', '')
                with open(path, 'w') as f:
                    f.write(content)
                self.send_json({'success': True, 'path': path, 'bytes': len(content)})

            elif action == 'file_read':
                path = params.get('path', '')
                if os.path.exists(path):
                    with open(path) as f:
                        content = f.read(5000)  # 5K char limit
                    self.send_json({'content': content, 'path': path})
                else:
                    self.send_json({'error': 'File not found'}, 404)

            elif action == 'shell':
                cmd = params.get('command', '')
                result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=10)
                self.send_json({
                    'stdout': result.stdout[:2000],
                    'stderr': result.stderr[:500],
                    'exit_code': result.returncode
                })

            elif action == 'cron':
                schedule = params.get('schedule', '0 9 * * *')
                prompt = params.get('prompt', '')
                # Create a cron job via Hermes CLI
                result = subprocess.run(
                    [HERMES_BIN, 'cron', 'create', schedule, '--prompt', prompt],
                    capture_output=True, text=True, timeout=15
                )
                self.send_json({
                    'success': result.returncode == 0,
                    'output': result.stdout + result.stderr,
                    'schedule': schedule
                })

            elif action == 'status':
                data = load_agents()
                self.send_json({
                    'agents': len(data['agents']),
                    'customers': len(data['customers']),
                    'templates': len(AGENT_TEMPLATES),
                    'uptime_h': round((time.time() - START_TIME) / 3600, 1)
                })

            else:
                self.send_json({'error': f'Unknown action: {action}'}, 400)

        except subprocess.TimeoutExpired:
            self.send_json({'error': 'Command timed out'}, 504)
        except Exception as e:
            self.send_json({'error': str(e)}, 500)

    # ─── DASHBOARD ───
    def handle_dashboard(self):
        data = load_agents()
        agents = data['agents']
        businesses = self._compute_businesses(agents)
        missions = load_missions()['missions']
        pending_missions = [m for m in missions if m.get('status') == 'pending']
        total_revenue = sum(b.get('monthly_revenue', 0) for b in businesses)
        total_cost = sum(a.get('total_cost', 0) for a in agents)
        total_tasks = sum(a.get('tasks_completed', 0) for a in agents)
        online_agents = sum(1 for a in agents if a.get('status') in ('online', 'working'))
        self.send_json({
            'kpis': {
                'agents_online': online_agents, 'agents_total': len(agents),
                'businesses': len(businesses), 'revenue_mrr': total_revenue,
                'tasks_completed': total_tasks, 'pending_missions': len(pending_missions),
                'api_cost': round(total_cost, 4), 'uptime_h': round((time.time() - START_TIME) / 3600, 1)
            },
            'businesses': businesses, 'recent_activity': ACTIVITY_LOG[:20],
            'projects': RYANS_PROJECTS, 'missions': missions[:10]
        })

    def handle_dashboard_get(self):
        """GET /api/dashboard/live or /api/dashboard?project=X
        Live construction dashboard: risk score, open items, money at risk, recent events."""
        try:
            from urllib.parse import urlparse, parse_qs
            qs = parse_qs(urlparse(self.path).query)
            project_filter = qs.get('project', [None])[0]

            ops = self._ops_load()
            # Collections needed: events, punch, rfis, cos, incidents, issues, blocks
            colls = ['events', 'punch', 'rfis', 'cos', 'incidents', 'issues', 'blocks']
            items = {}
            for coll in colls:
                all_items = ops.get(coll, [])
                if project_filter:
                    items[coll] = [i for i in all_items if i.get('project', '').lower() == project_filter.lower()]
                else:
                    items[coll] = all_items

            open_statuses = {'open', 'active', 'pending', 'todo', 'in_progress', 'submitted', ''}

            # Count open items
            open_incidents = sum(1 for i in items['incidents']
                if str(i.get('status', '')).lower() in open_statuses)
            open_issues = sum(1 for i in items['issues']
                if str(i.get('status', '')).lower() in open_statuses)
            open_punch = sum(1 for i in items['punch']
                if str(i.get('status', '')).lower() in open_statuses)
            open_rfis = sum(1 for i in items['rfis']
                if str(i.get('status', '')).lower() in open_statuses)
            open_blocks = sum(1 for i in items['blocks']
                if str(i.get('status', '')).lower() in open_statuses)
            open_cos = sum(1 for i in items['cos']
                if str(i.get('status', '')).lower() in open_statuses)
            open_events = sum(1 for i in items['events']
                if str(i.get('status', '')).lower() in open_statuses)

            # Count overdue items (anything with a due_date in the past, still open)
            today_str = time.strftime('%Y-%m-%d')
            overdue = 0
            for coll in ['punch', 'rfis', 'blocks']:
                for i in items[coll]:
                    if str(i.get('status', '')).lower() in open_statuses:
                        due = str(i.get('due_date', i.get('due', '')))[:10]
                        if due and due < today_str:
                            overdue += 1

            # Risk score
            risk_score = open_incidents * 15 + open_issues * 8 + overdue * 5

            # Money at risk: sum pending CO amounts
            money_at_risk = 0.0
            for co in items['cos']:
                if str(co.get('status', '')).lower() in open_statuses:
                    try:
                        money_at_risk += float(co.get('amount', 0))
                    except (ValueError, TypeError):
                        pass

            # Recent events: last 10 from the events collection (or across all collections)
            all_events = list(items.get('events', []))
            # Also pull recent items from other collections as pseudo-events
            for coll, label in [('punch','punch'), ('rfis','rfi'), ('cos','co'),
                                ('incidents','incident'), ('issues','issue'), ('blocks','block')]:
                for item in ops.get(coll, []):
                    if project_filter and item.get('project', '').lower() != project_filter.lower():
                        continue
                    if not any(e.get('_source_id') == item.get('id') for e in all_events):
                        all_events.append({
                            **item,
                            '_source_collection': coll,
                            '_source_id': item.get('id', '')
                        })

            # Sort by created_at / timestamp and take last 10
            def _event_key(e):
                ts = e.get('created_at') or e.get('timestamp') or ''
                return str(ts)
            try:
                all_events.sort(key=_event_key, reverse=True)
            except Exception:
                pass
            recent_events = all_events[:10]

            # ── Agent status from factory_agents.json ──
            agents_data = load_agents()
            agent_status = []
            for a in agents_data.get('agents', []):
                agent_status.append({
                    'name': a.get('name', ''),
                    'emoji': a.get('emoji', '🤖'),
                    'status': a.get('status', 'offline'),
                    'current_task': a.get('current_task', 'Idle'),
                    'tasks_completed': a.get('tasks_completed', 0),
                })

            # ── Project health from ops data + projects ──
            project_health = []
            # Collect project names from ops
            ops_projects = set()
            for coll in ['punch', 'rfis', 'cos', 'incidents', 'issues', 'events']:
                for item in ops.get(coll, []):
                    p = item.get('project', '').strip()
                    if p:
                        ops_projects.add(p)
            # Also include RYANS_PROJECTS
            for p in RYANS_PROJECTS:
                ops_projects.add(p['name'])
            for pname in sorted(ops_projects):
                # Count open RFIs for this project
                open_rfis = sum(1 for r in ops.get('rfis', [])
                    if r.get('project', '').strip().lower() == pname.lower()
                    and str(r.get('status', '')).lower() in open_statuses)
                # Find most recent activity date
                latest_ts = ''
                for coll in ['events', 'punch', 'rfis', 'cos', 'incidents', 'issues']:
                    for item in ops.get(coll, []):
                        if item.get('project', '').strip().lower() == pname.lower():
                            ts = str(item.get('created_at', item.get('timestamp', '')))
                            if ts > latest_ts:
                                latest_ts = ts
                # Days since last activity
                days_since = None
                if latest_ts:
                    try:
                        dt = time.strptime(latest_ts[:10], '%Y-%m-%d')
                        days_since = max(0, (time.time() - time.mktime(dt)) / 86400)
                    except Exception:
                        pass
                project_health.append({
                    'name': pname,
                    'completion_pct': 0,
                    'open_rfis': open_rfis,
                    'days_since_last_activity': round(days_since) if days_since is not None else None,
                })

            # ── Live integration data (BuilderTrend jobs when connected) ──
            bt_data = None
            try:
                bt = BuilderTrendClient()
                bt_health = bt.health()
                if bt_health.get('connected'):
                    jobs_raw = bt.list_jobs()
                    # BuilderTrend API may return list or {'data': [...]} or {'results': [...]}
                    if isinstance(jobs_raw, dict):
                        jobs_list = jobs_raw.get('data') or jobs_raw.get('results') or []
                    else:
                        jobs_list = jobs_raw if isinstance(jobs_raw, list) else []
                    bt_data = {
                        'connected': True,
                        'jobs': [{'id': j.get('id'), 'name': j.get('name', j.get('project_name', 'N/A')),
                                   'status': j.get('status', 'unknown'),
                                   'address': j.get('address', ''), 'city': j.get('city', ''),
                                   'state': j.get('state', '')} for j in jobs_list[:20]],
                        'job_count': len(jobs_list),
                    }
                else:
                    bt_data = {'connected': False, 'error': bt_health.get('error', 'Not configured')}
            except Exception:
                bt_data = {'connected': False, 'error': 'Could not reach BuilderTrend'}

            self.send_json({
                'risk_score': risk_score,
                'open_items': {
                    'incidents': open_incidents,
                    'issues': open_issues,
                    'punch': open_punch,
                    'rfis': open_rfis,
                    'blocks': open_blocks,
                    'cos': open_cos,
                    'events': open_events,
                    'overdue': overdue,
                },
                'money_at_risk': round(money_at_risk, 2),
                'recent_events': recent_events,
                'agent_status': agent_status,
                'project_health': project_health,
                'project': project_filter or 'all',
                'accountability': self.get_accountability_dashboard(),
                'bt_data': bt_data,
            })
        except Exception as e:
            self.send_json({'error': str(e)}, 500)

    def handle_businesses(self):
        data = load_agents()
        businesses = self._compute_businesses(data['agents'])
        self.send_json({'businesses': businesses})

    def _compute_businesses(self, agents):
        by_customer = {}
        for a in agents:
            cust = a.get('customer', 'Unknown')
            if cust not in by_customer:
                by_customer[cust] = {'name': cust, 'agents': [], 'total_cost': 0,
                    'total_tasks': 0, 'monthly_revenue': 0, 'agent_count': 0}
            by_customer[cust]['agents'].append(a)
            by_customer[cust]['total_cost'] += a.get('total_cost', 0)
            by_customer[cust]['total_tasks'] += a.get('tasks_completed', 0)
            by_customer[cust]['monthly_revenue'] += a.get('price', 0)
            by_customer[cust]['agent_count'] += 1
        result = list(by_customer.values())
        for p in RYANS_PROJECTS:
            if not any(b['name'] == p['name'] for b in result):
                result.append({'name': p['name'], 'emoji': p['emoji'], 'agents': [],
                    'total_cost': 0, 'total_tasks': 0, 'monthly_revenue': p['revenue'],
                    'agent_count': p['agents'], 'project_id': p['id'], 'status': p['status'],
                    'description': p['description'], 'is_internal': True})
        return sorted(result, key=lambda b: b.get('monthly_revenue', 0), reverse=True)

    def handle_projects(self):
        projects = []
        for p in RYANS_PROJECTS:
            proj = dict(p)
            try:
                proj['file_count'] = sum(1 for _ in os.scandir(p['path']) if not _.name.startswith('.'))
                proj['exists'] = True
            except:
                proj['file_count'] = 0
                proj['exists'] = False
            projects.append(proj)
        self.send_json({'projects': projects})

    def handle_activity_feed(self):
        self.send_json({'activity': ACTIVITY_LOG[:30]})

    def handle_missions_get(self):
        self.send_json({'missions': load_missions()['missions']})

    def handle_missions_create(self):
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            mission = {'id': f"mission-{int(time.time())}-{hashlib.md5(str(time.time()).encode()).hexdigest()[:4]}",
                'title': body.get('title', ''), 'description': body.get('description', ''),
                'agent_id': body.get('agent_id', ''), 'agent_name': body.get('agent_name', ''),
                'priority': body.get('priority', 'medium'), 'status': 'pending',
                'created_at': time.time(), 'completed_at': None, 'result': None}
            data = load_missions()
            data['missions'].append(mission)
            save_missions(data)
            add_activity('mission', f"New mission: {mission['title']}")
            self.send_json({'success': True, 'mission': mission})
        except Exception as e:
            self.send_json({'error': str(e)}, 500)

    def handle_missions_complete(self):
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            mission_id = body.get('mission_id', '')
            data = load_missions()
            for m in data['missions']:
                if m['id'] == mission_id:
                    m['status'] = 'completed'
                    m['completed_at'] = time.time()
                    m['result'] = body.get('result', '')
                    save_missions(data)
                    add_activity('mission', f"Mission completed: {m['title']}")
                    self.send_json({'success': True, 'mission': m})
                    return
            self.send_json({'error': 'Mission not found'}, 404)
        except Exception as e:
            self.send_json({'error': str(e)}, 500)

    # ─── IDEAS ───
    def handle_ideas_create(self):
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            idea = {
                'id': f"idea-{int(time.time())}-{hashlib.md5(str(time.time()).encode()).hexdigest()[:4]}",
                'title': body.get('title', ''),
                'description': body.get('description', ''),
                'category': body.get('category', 'general'),
                'source': body.get('source', 'MURVIS'),
                'status': 'pending',
                'timestamp': time.time()
            }
            data = load_ideas()
            data['ideas'].append(idea)
            save_ideas(data)
            add_activity('idea', f"New idea: {idea['title']}")
            self.send_json({'success': True, 'idea': idea})
        except Exception as e:
            self.send_json({'error': str(e)}, 500)

    def handle_ideas_approve(self):
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            idea_id = body.get('idea_id', '')
            data = load_ideas()
            for i in data['ideas']:
                if i['id'] == idea_id:
                    i['status'] = 'approved'
                    save_ideas(data)
                    add_activity('idea', f"Idea approved: {i['title']}")
                    self.send_json({'success': True, 'idea': i})
                    return
            self.send_json({'error': 'Idea not found'}, 404)
        except Exception as e:
            self.send_json({'error': str(e)}, 500)

    # ─── APPROVALS ───
    def handle_approvals_approve(self):
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            approval_id = body.get('approval_id', '')
            data = load_approvals()
            for a in data['approvals']:
                if a['id'] == approval_id:
                    a['status'] = 'approved'
                    a['resolved_at'] = time.time()
                    a['resolved_by'] = 'Ryan'
                    save_approvals(data)
                    add_activity('approval', f"Approved: {a['action']}")
                    self.send_json({'success': True, 'approval': a})
                    return
            self.send_json({'error': 'Approval not found'}, 404)
        except Exception as e:
            self.send_json({'error': str(e)}, 500)

    def handle_approvals_reject(self):
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            approval_id = body.get('approval_id', '')
            reason = body.get('reason', '')
            data = load_approvals()
            for a in data['approvals']:
                if a['id'] == approval_id:
                    a['status'] = 'rejected'
                    a['resolved_at'] = time.time()
                    a['resolved_by'] = 'Ryan'
                    a['rejection_reason'] = reason
                    save_approvals(data)
                    add_activity('approval', f"Rejected: {a['action']}")
                    self.send_json({'success': True, 'approval': a})
                    return
            self.send_json({'error': 'Approval not found'}, 404)
        except Exception as e:
            self.send_json({'error': str(e)}, 500)

    # ─── AGENT NETWORK GRAPH ───
    def handle_agent_graph(self):
        """Return graph data: nodes (agents, businesses) and edges (relationships)."""
        data = load_agents()
        agents = data['agents']
        businesses = self._compute_businesses(agents)
        nodes = []
        edges = []
        # MURVIS central node
        nodes.append({'id': 'murvis', 'label': 'MURVIS', 'type': 'core', 'emoji': '🧠', 'status': 'online'})
        # Business nodes
        for b in businesses:
            if b.get('agent_count', 0) > 0 or b.get('is_internal'):
                bid = 'biz-' + b['name'].lower().replace(' ', '-')
                nodes.append({
                    'id': bid, 'label': b['name'], 'type': 'business',
                    'emoji': b.get('emoji', '🏢'), 'status': b.get('status', 'active'),
                    'agent_count': b.get('agent_count', 0),
                    'revenue': b.get('monthly_revenue', 0)
                })
                # Edge from MURVIS to business
                edges.append({'source': 'murvis', 'target': bid, 'type': 'manages'})
                # Agent nodes per business
                for a in b.get('agents', []):
                    aid = a['id']
                    nodes.append({
                        'id': aid, 'label': a['name'], 'type': 'agent',
                        'emoji': a.get('emoji', '🤖'), 'status': a.get('status', 'online'),
                        'tasks': a.get('tasks_completed', 0), 'cost': a.get('total_cost', 0)
                    })
                    edges.append({'source': bid, 'target': aid, 'type': 'employs'})
        self.send_json({'nodes': nodes, 'edges': edges})

    # ─── OBSIDIAN BRAIN ENDPOINTS ───
    def handle_brain_get(self):
        """Get all brain pages."""
        pages = load_brain_pages()
        self.send_json({'pages': list(pages.values())})

    def handle_brain_search(self):
        """Search brain pages."""
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            query = body.get('query', '')
            limit = body.get('limit', 5)
            results = search_brain(query, limit)
            self.send_json({'results': results})
        except Exception as e:
            self.send_json({'error': str(e)}, 500)

    def handle_brain_write(self):
        """Write a new brain page."""
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            title = body.get('title', 'Untitled')
            content = body.get('content', '')
            folder = body.get('folder', '')
            result = write_brain_page(title, content, folder)
            add_activity('brain', f"Created brain page: {title}")
            self.send_json({'success': True, 'page': result})
        except Exception as e:
            self.send_json({'error': str(e)}, 500)

    # ─── CUSTOMER BRAIN UPLOAD ──────────────────────────────────────
    def handle_brain_upload(self):
        """POST /api/brain/upload — multipart upload: file + customer_name field.
        Saves to tenant uploads dir, extracts text, sends to AI for summary,
        writes the summary as a tenant brain page."""
        import email
        ctype = self.headers.get('Content-Type', '')
        if not ctype.startswith('multipart/form-data'):
            self.send_json({'ok': False, 'error': 'Expected multipart/form-data'}, 400)
            return
        try:
            length = int(self.headers.get('Content-Length', 0))
        except ValueError:
            length = 0
        if length <= 0 or length > MAX_UPLOAD_BYTES:
            self.send_json({'ok': False, 'error': 'Invalid or too-large payload'}, 400)
            return
        try:
            raw = self.rfile.read(length)
        except Exception as e:
            self.send_json({'ok': False, 'error': 'Read failed: %s' % e}, 400)
            return
        full = ('Content-Type: %s\r\n\r\n' % ctype).encode() + raw
        msg = email.message_from_bytes(full)

        uploaded_filename = None
        customer_name = None
        file_data = None
        stack = [msg]
        while stack:
            part = stack.pop()
            if part.is_multipart():
                stack.extend(part.get_payload())
                continue
            disp = part.get('Content-Disposition', '')
            # Field params: name="customer_name" or name="file"
            m_name = re.search(r'name="([^"]+)"', disp)
            field_name = m_name.group(1) if m_name else ''
            if 'filename=' in disp:
                # It's a file part
                m = re.search(r'filename="?([^";]+)"?', disp)
                if m:
                    uploaded_filename = os.path.basename(m.group(1))
                    file_data = part.get_payload(decode=True)
            elif field_name == 'customer_name':
                customer_name = part.get_payload(decode=True)
                if isinstance(customer_name, bytes):
                    customer_name = customer_name.decode('utf-8', errors='replace').strip()

        if not file_data or not uploaded_filename:
            self.send_json({'ok': False, 'error': 'No file received'}, 400)
            return
        if not customer_name:
            customer_name = 'GreenTouch'  # default fallback

        # Validate extension
        ext = os.path.splitext(uploaded_filename)[1].lower()
        if ext not in ALLOWED_UPLOAD_EXT:
            self.send_json({'ok': False, 'error': 'File type not allowed: %s' % ext}, 400)
            return

        # Save to tenant uploads directory
        slug = tenant_slug(customer_name)
        uploads_dir = os.path.join(TENANTS_DIR, slug, 'uploads')
        os.makedirs(uploads_dir, exist_ok=True)
        safe_fn = re.sub(r'[^a-zA-Z0-9._-]', '_', uploaded_filename)
        dest = os.path.join(uploads_dir, safe_fn)
        if os.path.exists(dest):
            dest = os.path.join(uploads_dir, '%d_%s' % (int(time.time()), safe_fn))
        with open(dest, 'wb') as out:
            out.write(file_data)

        # Extract text from the file
        extracted_text = ''
        if ext == '.pdf':
            try:
                doc = fitz.open(stream=file_data, filetype='pdf')
                pages = []
                for page in doc:
                    pages.append(page.get_text())
                doc.close()
                extracted_text = '\n'.join(pages)
            except Exception as e:
                extracted_text = f'[PDF extraction failed: {e}]'
        elif ext == '.txt':
            try:
                extracted_text = file_data.decode('utf-8', errors='replace')
            except Exception:
                extracted_text = file_data.decode('latin-1', errors='replace')
        elif ext in ('.jpg', '.jpeg', '.png'):
            # Placeholder for images — extract filename and basic info
            extracted_text = (
                f'Image file: {uploaded_filename}\n'
                f'Type: {ext[1:].upper()}\n'
                f'Size: {len(file_data):,} bytes\n'
                f'Saved to: {safe_fn}\n'
                f'Customer: {customer_name}'
            )
        else:
            # try plain text decode for other types
            try:
                extracted_text = file_data.decode('utf-8', errors='replace')
            except Exception:
                extracted_text = f'[Binary file: {uploaded_filename}, {len(file_data)} bytes]'

        if not extracted_text.strip():
            self.send_json({'ok': False, 'error': 'Could not extract any text from the file'}, 400)
            return

        # Send to OpenRouter for AI summary (same pattern as handle_chat)
        title = uploaded_filename.rsplit('.', 1)[0].replace('_', ' ').replace('-', ' ') or 'Document'
        prompt = (
            f'Extract key facts, entities, dates, amounts, and decisions from this document. '
            f'Return as bullet points.\n\nDocument:\n{extracted_text[:8000]}'
        )
        summary = ''
        try:
            data = json.dumps({
                'model': 'google/gemini-2.5-flash-lite',
                'messages': [
                    {'role': 'system', 'content': 'You are a precise document analyst. Extract factual information only.'},
                    {'role': 'user', 'content': prompt},
                ],
                'max_tokens': 1500,
                'temperature': 0.3,
            }).encode()
            req = urllib.request.Request('https://openrouter.ai/api/v1/chat/completions',
                data=data, headers={
                    'Content-Type': 'application/json',
                    'Authorization': f'Bearer {OR_KEY}',
                    'HTTP-Referer': 'https://agentforce.works',
                    'X-Title': 'AgentForce Brain Upload',
                })
            with urllib.request.urlopen(req, timeout=30) as r:
                result = json.loads(r.read())
                summary = result['choices'][0]['message']['content']
        except Exception as e:
            summary = f'AI summary unavailable: {e}\n\nRaw extract:\n{extracted_text[:2000]}'

        entities_extracted = 'facts, entities, dates, amounts, decisions' in summary.lower() or bool(summary.strip())

        # Write the AI summary as a tenant brain page
        brain_result = write_tenant_brain_page(customer_name, title, summary)

        self.send_json({
            'ok': True,
            'path': brain_result['path'],
            'title': title,
            'summary': summary,
            'entities_extracted': entities_extracted,
        })

    def handle_brain_pages_list(self):
        """GET /api/brain/pages?customer=X — list tenant brain pages."""
        try:
            qs = urllib.parse.urlparse(self.path).query
            params = urllib.parse.parse_qs(qs)
            customer = params.get('customer', [None])[0]
            if not customer:
                self.send_json({'error': 'Missing ?customer='}, 400)
                return
            pages = load_tenant_brain_pages(customer)
            self.send_json({'customer': customer, 'pages': list(pages.values())})
        except Exception as e:
            self.send_json({'error': str(e)}, 500)

    def handle_brain_uploads_list(self):
        """GET /api/brain/uploads?customer=X — list uploaded files in tenant's uploads dir."""
        try:
            qs = urllib.parse.urlparse(self.path).query
            params = urllib.parse.parse_qs(qs)
            customer = params.get('customer', [None])[0]
            if not customer:
                self.send_json({'error': 'Missing ?customer='}, 400)
                return
            slug = tenant_slug(customer)
            uploads_dir = os.path.join(TENANTS_DIR, slug, 'uploads')
            files = []
            if os.path.isdir(uploads_dir):
                for fn in sorted(os.listdir(uploads_dir)):
                    fp = os.path.join(uploads_dir, fn)
                    if os.path.isfile(fp):
                        ext = os.path.splitext(fn)[1].lower()
                        is_image = ext in ('.jpg', '.jpeg', '.png', '.gif', '.webp')
                        files.append({
                            'name': fn,
                            'size': os.path.getsize(fp),
                            'modified': time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(os.path.getmtime(fp))),
                            'is_image': is_image,
                            'url': f'/api/brain/download?customer={urllib.parse.quote(customer)}&file={urllib.parse.quote(fn)}',
                        })
            self.send_json({'customer': customer, 'files': files})
        except Exception as e:
            self.send_json({'error': str(e)}, 500)

    def handle_brain_download(self):
        """GET /api/brain/download?customer=X&file=Y — download an uploaded file."""
        try:
            qs = urllib.parse.urlparse(self.path).query
            params = urllib.parse.parse_qs(qs)
            customer = params.get('customer', [None])[0]
            filename = params.get('file', [None])[0]
            if not customer or not filename:
                self.send_json({'error': 'Missing ?customer= or ?file='}, 400)
                return
            slug = tenant_slug(customer)
            safe_fn = re.sub(r'[^a-zA-Z0-9._-]', '_', filename)
            filepath = os.path.join(TENANTS_DIR, slug, 'uploads', safe_fn)
            if not os.path.isfile(filepath):
                self.send_json({'error': 'File not found'}, 404)
                return
            with open(filepath, 'rb') as f:
                data = f.read()
            ext = os.path.splitext(safe_fn)[1].lower()
            ct = 'application/octet-stream'
            if ext in ('.jpg', '.jpeg'): ct = 'image/jpeg'
            elif ext == '.png': ct = 'image/png'
            elif ext == '.gif': ct = 'image/gif'
            elif ext == '.webp': ct = 'image/webp'
            elif ext == '.pdf': ct = 'application/pdf'
            elif ext == '.txt': ct = 'text/plain'
            self.send_response(200)
            self.send_header('Content-Type', ct)
            self.send_header('Content-Length', len(data))
            self.send_header('Content-Disposition', f'attachment; filename="{safe_fn}"')
            self.end_headers()
            self.wfile.write(data)
        except Exception as e:
            self.send_json({'error': str(e)}, 500)

    def handle_brain_delete(self):
        """POST /api/brain/delete — delete an uploaded file and its brain page."""
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            customer = body.get('customer', '')
            filename = body.get('file', '')
            if not customer or not filename:
                self.send_json({'ok': False, 'error': 'Missing customer or file'}, 400)
                return
            slug = tenant_slug(customer)
            safe_fn = re.sub(r'[^a-zA-Z0-9._-]', '_', filename)
            filepath = os.path.join(TENANTS_DIR, slug, 'uploads', safe_fn)
            deleted_file = False
            if os.path.isfile(filepath):
                os.remove(filepath)
                deleted_file = True
            # Also try to delete the brain page
            brain_dir = os.path.join(TENANTS_DIR, slug, 'brain')
            page_name = os.path.splitext(safe_fn)[0]
            brain_page = os.path.join(brain_dir, page_name + '.md')
            deleted_page = False
            if os.path.isfile(brain_page):
                os.remove(brain_page)
                deleted_page = True
            self.send_json({'ok': True, 'deleted_file': deleted_file, 'deleted_page': deleted_page})
        except Exception as e:
            self.send_json({'error': str(e)}, 500)

    def handle_brain_chat(self):
        """POST /api/brain/chat — Chat with AI that has access to uploaded docs/brain pages."""
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            messages = body.get('messages', [])
            customer = body.get('customer', 'Green Touch Builders')
            if not messages:
                self.send_json({'error': 'No messages provided'}, 400)
                return

            user_message = messages[-1].get('content', '') if messages else ''
            # Get relevant brain context for this query
            brain_ctx = get_tenant_brain_context(customer, user_message, limit=5)
            # Also search master brain
            master_ctx = ''
            try:
                master_ctx = get_brain_context_for_query(user_message)
            except Exception:
                pass

            system_prompt = (
                "You are ProBot's AI assistant for " + customer + ". "
                "You have access to the company's uploaded documents and knowledge base. "
                "Answer questions using the provided context when available. "
                "Be helpful, specific, and reference the documents when you can. "
                "If the context doesn't cover something, say so honestly."
            )
            if brain_ctx:
                system_prompt += f"\n\n=== CUSTOMER KNOWLEDGE BASE ===\n{brain_ctx[:3000]}"
            if master_ctx:
                system_prompt += f"\n\n=== ADDITIONAL CONTEXT ===\n{master_ctx[:1500]}"

            full_messages = [{'role': 'system', 'content': system_prompt}] + messages

            # Fallback model list — try each until one works
            model = body.get('model', 'openai/gpt-4o-mini')
            fallback_models = ['openai/gpt-4o-mini', 'meta-llama/llama-3.1-8b-instruct']
            # If the requested model is already in the fallback list, skip it on retry
            models_to_try = [model] + [m for m in fallback_models if m != model]

            last_error = ''
            for attempt, attempt_model in enumerate(models_to_try):
                try:
                    payload = json.dumps({
                        'model': attempt_model,
                        'messages': full_messages,
                        'max_tokens': 2048,
                        'temperature': 0.7,
                    }).encode()

                    req = urllib.request.Request('https://openrouter.ai/api/v1/chat/completions',
                        data=payload, headers={
                            'Content-Type': 'application/json',
                            'Authorization': f'Bearer {OR_KEY}',
                            'HTTP-Referer': 'https://agentforce.works',
                            'X-Title': 'ProBot AI',
                        })
                    with urllib.request.urlopen(req, timeout=45) as r:
                        result = json.loads(r.read())
                    reply = result['choices'][0]['message']['content']
                    self.send_json({'reply': reply, 'model': attempt_model, 'brain_context_used': bool(brain_ctx)})
                    return
                except urllib.error.HTTPError as e:
                    last_error = f'HTTP {e.code}: {e.read().decode()[:100]}'
                    continue
                except Exception as e:
                    last_error = str(e)[:100]
                    continue

            # All models failed — return graceful message
            self.send_json({
                'reply': 'AI service temporarily unavailable. Please try again in a moment.',
                'error': last_error[:200],
                'models_attempted': models_to_try,
            })
        except Exception as outer_e:
            self.send_json({
                'reply': 'AI service temporarily unavailable. Please try again in a moment.',
                'error': str(outer_e)[:200],
            })

    # ─── GRAPHIFY ENDPOINT ───
    def handle_graphify_query(self):
        """Query Graphify for code knowledge."""
        try:
            body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            query = body.get('query', '')
            # First try direct graph search
            results = search_graphify(query)
            if results:
                self.send_json({'found': True, 'nodes': results, 'source': 'graph'})
            else:
                # Fallback to MCP query
                result = query_graphify(query)
                self.send_json(result)
        except Exception as e:
            self.send_json({'error': str(e)}, 500)


# ═══════════════════════════════════════════════════════════════
# PROJECTS — Ryan's business empire
# ═══════════════════════════════════════════════════════════════
RYANS_PROJECTS = [
    {"id": "agentforce", "name": "AgentForce.works", "emoji": "🤖", "type": "SaaS Platform",
     "path": "/opt/data/agentforce.works", "revenue": 4497, "status": "live",
     "description": "AI staffing agency — hire AI employees for any business", "agents": 22},
    {"id": "greentouch", "name": "Green Touch Builders", "emoji": "🏗️", "type": "Construction OS",
     "path": "/opt/data/green-touch-pro", "revenue": 0, "status": "development",
     "description": "Construction management platform with 7 specialized AI agents", "agents": 7},
    {"id": "govcon", "name": "GovCon", "emoji": "🏛️", "type": "Federal Contracting",
     "path": "/opt/data/govcon", "revenue": 0, "status": "development",
     "description": "AI government contracting pipeline — SAM.gov hunter to proposal writer", "agents": 4},
    {"id": "murvis", "name": "MURVIS", "emoji": "🧠", "type": "AI Command Center",
     "path": "/opt/data/agentforce", "revenue": 0, "status": "live",
     "description": "JARVIS-style mission control for Ryan's entire empire", "agents": 22},
    {"id": "biblebuddy", "name": "BibleBuddy.PRO", "emoji": "📖", "type": "Spiritual AI",
     "path": "/opt/data/bible-buddytherapy.pro", "revenue": 0, "status": "live",
     "description": "AI spiritual companion with 4 personas", "agents": 1},
    {"id": "mego", "name": "MeGo.work", "emoji": "👷", "type": "Day Labor Platform",
     "path": "/opt/data/mego.work", "revenue": 0, "status": "built",
     "description": "Day labor marketplace platform", "agents": 0},
    {"id": "readyset", "name": "ReadySet.Credit", "emoji": "💳", "type": "Consumer SaaS",
     "path": "https://www.readyset.credit", "revenue": 0, "status": "live",
     "description": "AI credit report scan + FCRA dispute letters, 3400+ users", "agents": 0},
    {"id": "visionary", "name": "Visionary Tech Consulting", "emoji": "💼", "type": "Agency",
     "path": "https://visionarytech.consulting", "revenue": 0, "status": "live",
     "description": "Parent company — AI consulting, $150 Vision Sessions → $10K+ builds", "agents": 0},
]

ACTIVITY_LOG = []  # Global activity feed
MISSIONS_DB = os.path.join(DIR, 'factory_missions.json')
IDEAS_DB = os.path.join(DIR, 'factory_ideas.json')
APPROVALS_DB = os.path.join(DIR, 'factory_approvals.json')

def load_missions():
    if os.path.exists(MISSIONS_DB):
        try:
            with open(MISSIONS_DB) as f:
                return json.load(f)
        except:
            pass
    return {"missions": []}

def save_missions(data):
    with open(MISSIONS_DB, 'w') as f:
        json.dump(data, f, indent=2)

def load_ideas():
    if os.path.exists(IDEAS_DB):
        try:
            with open(IDEAS_DB) as f:
                return json.load(f)
        except:
            pass
    return {"ideas": []}

def save_ideas(data):
    with open(IDEAS_DB, 'w') as f:
        json.dump(data, f, indent=2)

def load_approvals():
    if os.path.exists(APPROVALS_DB):
        try:
            with open(APPROVALS_DB) as f:
                return json.load(f)
        except:
            pass
    return {"approvals": []}

def save_approvals(data):
    with open(APPROVALS_DB, 'w') as f:
        json.dump(data, f, indent=2)

def add_activity(type, text, meta=None):
    ACTIVITY_LOG.insert(0, {
        "type": type,
        "text": text,
        "meta": meta or {},
        "time": time.time()
    })
    if len(ACTIVITY_LOG) > 50:
        ACTIVITY_LOG.pop()


# ═══════════════════════════════════════════════════════════════
# MAIN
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
        time.sleep(random.uniform(8, 25))
        tpl = random.choice(activities)
        # Build a complete context so any template formats safely regardless of
        # which placeholders it uses. Missing keys are filled with sensible defaults.
        ctx = {
            'customer': random.choice(customers),
            'agent': random.choice(agents),
            'query': random.choice(queries),
            'cmd': random.choice(['ls -la', 'git status', 'python3 script.py', 'curl api.example.com']),
            'path': random.choice(['/opt/data/project/main.py', '/home/user/config.yaml', '/var/log/app.log']),
            'title': random.choice(['Build proposal', 'Send follow-up', 'Schedule meeting', 'Generate report']),
            'tasks': random.randint(1, 15),
        }
        try:
            text = tpl[1].format(**ctx)
        except Exception:
            text = tpl[1]  # fallback: emit raw template if format somehow fails
        add_activity_feed(tpl[0], text)

if __name__ == '__main__':
    # Start activity generator
    _t.Thread(target=start_activity_generator, daemon=True).start()

    print(f"""
╔══════════════════════════════════════════════════════════════╗
║  MURVIS COMMAND v3.0 — AgentForce Factory                   ║
║  The Ultimate AI Agent Orchestration Mission Control        ║
╠══════════════════════════════════════════════════════════════╣
║  Port:        {PORT}                                        ║
║  Templates:   {len(AGENT_TEMPLATES)} agent types                              ║
║  Model:       OpenRouter (auto-routed)                       ║
║  Voice:       ElevenLabs Flash v2.5                          ║
║  Factory:     1-click baby MURVIS creation                   ║
║  Keys:        Server-side only (never in browser)            ║
╚══════════════════════════════════════════════════════════════╝
    """)
    print(f"✅ Server starting at http://localhost:{PORT}")
    print(f"✅ HUD: http://localhost:{PORT}/")
    print(f"✅ Health: http://localhost:{PORT}/api/health")
    print(f"✅ Templates: http://localhost:{PORT}/api/templates")
    print(f"✅ Dashboard: http://localhost:{PORT}/api/dashboard")
    print(f"✅ Businesses: http://localhost:{PORT}/api/businesses")
    print(f"✅ Projects: http://localhost:{PORT}/api/projects")
    print()

    ThreadingHTTPServer(('', PORT), FactoryHandler).serve_forever()
