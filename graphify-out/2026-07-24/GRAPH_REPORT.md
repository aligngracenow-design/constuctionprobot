# Graph Report - .  (2026-07-24)

## Corpus Check
- cluster-only mode — file stats not available

## Summary
- 771 nodes · 1463 edges · 57 communities (47 shown, 10 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 55 edges (avg confidence: 0.51)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `2de6b4b3`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- proposal-app.js
- telegram_bot.py
- bundle-test.js
- FactoryHandler
- .send_json
- .handle_chat
- Heartbeat
- portal.js
- .do_GET
- murvis-command.js
- factory_server.py
- Estimated time: 45 minutes until you can accept money.
- common.sh
- 12 — FUTURE VISION 2030
- 🚀 AGENTFORCE.WORK — The Billion-Dollar Plan
- toast
- Onboarding: Day 1-7
- loadDashboard
- switchView
- api.js
- voice.js
- tenant_brain_dir
- 05 — HERMES CORE AGENT
- 10 — DECISION-MAKING FRAMEWORK
- 11 — KNOWLEDGE LINKS & REPOSITORIES
- addChatMsg
- loadAll
- proposal-render.js
- server.py
- 🚀 AGENTFORCE.WORKS — DEPLOYMENT (THE ONLY STEPS YOU NEED)
- Ryan Williams
- 02 — COMPANY IDENTITY
- 03 — BUSINESS MODEL
- 06 — PRODUCT ROADMAP
- 08 — SALES & MARKETING BRAIN
- .handle_estimate_get
- .handle_workspace_create
- 04 — AGENTFORCE PLATFORM STRATEGY
- 07 — TECHNICAL ARCHITECTURE
- package.json
- start_cpb_bot.sh
- openOrchestrator
- create-new-feature.sh
- watchdog.py
- loadAgentsView
- start_bot.sh
- deploy_hostinger.sh
- proposal-data.js
- commit_push_murvis.sh
- push_murvis.sh
- push_murvis2.sh
- push_only.sh
- check-prerequisites.sh
- setup-plan.sh
- setup-tasks.sh
- .handle_brain_search

## God Nodes (most connected - your core abstractions)
1. `FactoryHandler` - 82 edges
2. `main()` - 31 edges
3. `api_get()` - 23 edges
4. `esc()` - 22 edges
5. `go()` - 21 edges
6. `toast()` - 15 edges
7. `estSubContent()` - 15 edges
8. `go()` - 13 edges
9. `load_agents()` - 13 edges
10. `handle_text()` - 13 edges

## Surprising Connections (you probably didn't know these)
- `AgentProvisioner` --uses--> `Heartbeat`  [INFERRED]
  backend/provisioner.py → backend/agentforce_heartbeat.py
- `handler()` --calls--> `runAudit()`  [EXTRACTED]
  netlify/functions/api.js → netlify/functions/shared.js

## Import Cycles
- None detected.

## Communities (57 total, 10 thin omitted)

### Community 0 - "proposal-app.js"
Cohesion: 0.05
Nodes (82): addProject(), addProposal(), addTemplate(), aiFillCosts(), _aiProjectContext(), aiTakeoffSuggest(), app, collectEdit() (+74 more)

### Community 1 - "telegram_bot.py"
Cohesion: 0.12
Nodes (57): DEFAULT_TYPE, ai_chat(), api_get(), api_post(), bbb_lookup(), button_callback(), cmd_addclient(), cmd_addsub_manual() (+49 more)

### Community 2 - "bundle-test.js"
Cohesion: 0.10
Nodes (37): addTemplate(), app, collectEdit(), edInput(), edTextarea(), esc(), go(), GTB (+29 more)

### Community 3 - "FactoryHandler"
Cohesion: 0.10
Nodes (18): FactoryHandler, Send a DM to a Telegram chat via the Bot API.          Uses the bot token loaded, Create a notification for a specific user (by name)., Get notifications for a user (by name). Unread first, then by time., Mark a single notification as read., Scan all workspaces for a matching portal token (client or staff).         Retur, Generate a portal token for a client (admin side)., Generate a portal token for a staff member (admin side). (+10 more)

### Community 4 - ".send_json"
Cohesion: 0.10
Nodes (17): create_agent_profile(), load_agents(), Accept multipart file uploads and save them to UPLOAD_DIR.         Does NOT use, Save the full proposal engine dataset to persistent JSON., POST /api/workspace/{id}/estimate/ai-takeoff — AI-powered CSI takeoff/cost sugge, Multi-agent orchestration: route a task across multiple agents., Generate a real Word document from proposal data via OfficeCLI., Generate a real Excel spreadsheet from CSI cost summary data via OfficeCLI. (+9 more)

### Community 5 - ".handle_chat"
Cohesion: 0.11
Nodes (15): get_brain_context_for_query(), query_graphify(), Format data as SSE message., Stream chat response via SSE., SSE endpoint for live activity feed., Query the Graphify MCP server for code knowledge., Master-only Founder Modes. Requires a valid session (Ryan only).         Applies, Get relevant brain pages for a query to inject as context. (+7 more)

### Community 6 - "Heartbeat"
Cohesion: 0.09
Nodes (19): create_appointment_agent(), create_lead_capture(), create_receptionist(), Heartbeat, AgentForce Mission Control — Heartbeat Client Run this from any Hermes agent to, Send one heartbeat to Mission Control., Call after completing a task. Increments counter + cost., Start sending heartbeats automatically every N seconds. (+11 more)

### Community 7 - "portal.js"
Cohesion: 0.15
Nodes (30): app, bellEl, CATS, clickNotif(), CLIENT_TABS, esc(), goPortal(), loadDashboard() (+22 more)

### Community 8 - ".do_GET"
Cohesion: 0.08
Nodes (12): Serve the image/file upload tab so the user can send files to the agent., Return list of uploaded files (for the gallery)., Serve a previously uploaded file from UPLOAD_DIR (path-traversal safe)., Load proposal engine data from persistent JSON, falling back to defaults., List all project workspaces., Get a single workspace with team + brain files., GET /api/workspace/{id}/timeline — unified event log.          Merges portal mes, Validate a portal token (client or staff). (+4 more)

### Community 9 - "murvis-command.js"
Cohesion: 0.11
Nodes (16): applyTheme(), askGraphify(), buildAgentDrawer(), buildCmdK(), cycleTheme(), elevenLabsSpeak(), initTheme(), loadGraphify() (+8 more)

### Community 10 - "factory_server.py"
Cohesion: 0.10
Nodes (19): add_activity(), add_activity_feed(), broadcast_activity(), create_session(), load_approvals(), load_ideas(), load_missions(), Broadcast activity to all SSE subscribers. (+11 more)

### Community 11 - "Estimated time: 45 minutes until you can accept money."
Cohesion: 0.11
Nodes (17): 🚀 AGENTFORCE.WORKS — LAUNCH CHECKLIST, ALTERNATIVE — Even Simpler (Hostinger Website Builder):, Direct message to existing contacts:, Estimated time: 45 minutes until you can accept money., Hostinger Docker Manager Method:, IF SOMETHING BREAKS, LinkedIn:, Read this. Do each step in order. Don't skip anything. (+9 more)

### Community 12 - "common.sh"
Cohesion: 0.13
Nodes (5): get_feature_paths(), get_repo_root(), _persist_feature_json(), resolve_specify_init_dir(), common.sh script

### Community 13 - "12 — FUTURE VISION 2030"
Cohesion: 0.13
Nodes (14): 12 — FUTURE VISION 2030, 2026-2027, 2028-2030, AgentForce in 2030, Industry Expansion Roadmap, North Star, Now (2025), Phase 1 (2025): Construction ✅ (+6 more)

### Community 14 - "🚀 AGENTFORCE.WORK — The Billion-Dollar Plan"
Cohesion: 0.14
Nodes (13): 1. 🏗️ Green Touch Builders (Operational OS), 2. 🔍 AI Readiness Audit (Lead Generation Engine), 3. 🤖 AgentForce.work (AI Staffing Platform), 🚀 AGENTFORCE.WORK — The Billion-Dollar Plan, THE BUSINESS MODEL, THE DOMAINS, THE GO-TO-MARKET, THE MOAT (+5 more)

### Community 15 - "toast"
Cohesion: 0.18
Nodes (14): approveAction(), approveIdea(), completeMission(), loadApprovals(), loadIdeas(), loadMissions(), rejectAction(), renderApprovals() (+6 more)

### Community 16 - "Onboarding: Day 1-7"
Cohesion: 0.18
Nodes (10): 09 — CLIENT IMPLEMENTATION FRAMEWORK, Churn Prevention, Day 1: Audit & Agent Selection, Day 2: Agent Provisioning, Day 3-4: Integration, Day 5: Team Training, Day 7: Review & Optimize, Onboarding: Day 1-7 (+2 more)

### Community 17 - "loadDashboard"
Cohesion: 0.20
Nodes (11): addLiveActivity(), chatWithAgent(), closeFactory(), createAgent(), deployAuditStack(), loadDashboard(), renderActivity(), renderKPIs() (+3 more)

### Community 18 - "switchView"
Cohesion: 0.18
Nodes (11): loadBrain(), loadBusinesses(), loadEmpire(), loadGraph(), loadIntegrations(), refreshBrain(), renderBrain(), renderBusinesses() (+3 more)

### Community 19 - "api.js"
Cohesion: 0.27
Nodes (8): handler(), m405(), ok(), { TEMPLATES, runAudit }, fs, path, runAudit(), TEMPLATES

### Community 20 - "voice.js"
Cohesion: 0.36
Nodes (9): voiceAICommand(), voiceCreateButton(), voiceGetContext(), voiceInit(), voiceNavigate(), voiceSpeak(), voiceToggle(), voiceUpdateButton() (+1 more)

### Community 21 - "tenant_brain_dir"
Cohesion: 0.20
Nodes (10): get_tenant_brain_context(), load_tenant_brain_pages(), Deterministic filesystem-safe slug for a customer tenant., Path to a specific customer's ISOLATED brain. Creates it if missing., Load brain pages for ONE customer tenant only. No master, no other tenants., Relevant context from ONLY this customer's brain. Enforces tenant isolation., Write a page into a customer's isolated brain., tenant_brain_dir() (+2 more)

### Community 22 - "05 — HERMES CORE AGENT"
Cohesion: 0.20
Nodes (9): 05 — HERMES CORE AGENT, Core Capabilities, Execute, Identity, Listen, Operating Rules, Primary Function, The Hermes Commandments (+1 more)

### Community 23 - "10 — DECISION-MAKING FRAMEWORK"
Cohesion: 0.20
Nodes (9): 10 — DECISION-MAKING FRAMEWORK, Agent Provisioning Fails, API Rate Limited, Build vs Buy vs Hermes, Database Connection Lost, Emergency Protocols, Tech Stack Decisions, The Ryan Filter (+1 more)

### Community 24 - "11 — KNOWLEDGE LINKS & REPOSITORIES"
Cohesion: 0.20
Nodes (9): 11 — KNOWLEDGE LINKS & REPOSITORIES, 1. Green Touch OS (MVP), 2. Green Touch Pro (Expanded), 3. AgentForce.work (New Platform), Active Repositories, Domains Owned, External Knowledge Sources, Key Documentation (+1 more)

### Community 25 - "addChatMsg"
Cohesion: 0.33
Nodes (9): addChatMsg(), initSTT(), listAgentsCmd(), loadSavedConversation(), openFactory(), processVoiceCommand(), sendMsg(), streamChat() (+1 more)

### Community 26 - "loadAll"
Cohesion: 0.22
Nodes (9): _d(), doLogin(), loadAll(), loadTemplates(), renderFactoryTemplates(), _s(), selectTemplate(), showLogin() (+1 more)

### Community 27 - "proposal-render.js"
Cohesion: 0.36
Nodes (7): GTB_CSI, GTB_PHASES, gtbBuildDoc(), gtbLetterheadHTML(), gtbMoney(), gtbOpenPrint(), gtbPageHTML()

### Community 28 - "server.py"
Cohesion: 0.25
Nodes (3): donate(), AgentForce.works — One-Click Checkout Server Subscription + setup fee in ONE Str, One-time donation via Stripe Checkout.

### Community 29 - "🚀 AGENTFORCE.WORKS — DEPLOYMENT (THE ONLY STEPS YOU NEED)"
Cohesion: 0.25
Nodes (7): 🚀 AGENTFORCE.WORKS — DEPLOYMENT (THE ONLY STEPS YOU NEED), In Stripe Dashboard → Products:, STEP 1: GET YOUR STRIPE SECRET KEY (2 min), STEP 2: CREATE 6 STRIPE PRICES (10 min), STEP 3: PASTE YOUR CREDENTIALS HERE, STEP 4: I DEPLOY TO HOSTINGER, WHAT HAPPENS WHEN A CUSTOMER CLICKS "GET STARTED"

### Community 30 - "Ryan Williams"
Cohesion: 0.25
Nodes (7): 01 — FOUNDER VISION, Communication Style, Long Game, Ryan Williams, The Founder's Rule, The Mission, Why This Exists

### Community 31 - "02 — COMPANY IDENTITY"
Cohesion: 0.25
Nodes (7): 02 — COMPANY IDENTITY, Brand Voice, Company Name, Core Beliefs, Legal Structure, One-Liner, Positioning

### Community 32 - "03 — BUSINESS MODEL"
Cohesion: 0.25
Nodes (7): 03 — BUSINESS MODEL, Payment Processing, Pricing Tiers, Revenue Model: AI Employees as a Service, Revenue Targets, Sales Channels, Unit Economics

### Community 33 - "06 — PRODUCT ROADMAP"
Cohesion: 0.25
Nodes (7): 06 — PRODUCT ROADMAP, North Star Metric, Phase 1: Foundation (NOW) ✅, Phase 2: Agent Provisioning (THIS WEEK) 🔨, Phase 3: Launch Platform (NEXT 2 WEEKS), Phase 4: Scale (MONTH 2-3), Phase 5: Dominate (MONTH 4-6)

### Community 34 - "08 — SALES & MARKETING BRAIN"
Cohesion: 0.25
Nodes (7): 08 — SALES & MARKETING BRAIN, Conversion Math, Key Differentiators vs Competitors, Marketing Channels, Target Customer Profile, The Audit Funnel, The Pitch (30 seconds)

### Community 35 - ".handle_estimate_get"
Cohesion: 0.33
Nodes (3): Return (and create) the estimate directory for a workspace., GET /api/workspace/{id}/estimate[/{section}]., POST /api/workspace/{id}/estimate[/{section}].

### Community 36 - ".handle_workspace_create"
Cohesion: 0.33
Nodes (3): Ensure every team role carries the telegramChatId field (defaults to '')., Create a project workspace from a won proposal., Update team assignments for a workspace.

### Community 37 - "04 — AGENTFORCE PLATFORM STRATEGY"
Cohesion: 0.33
Nodes (5): 04 — AGENTFORCE PLATFORM STRATEGY, Agent Lifecycle, Competitive Moat, Platform Architecture, The Three-Product Flywheel

### Community 38 - "07 — TECHNICAL ARCHITECTURE"
Cohesion: 0.33
Nodes (5): 07 — TECHNICAL ARCHITECTURE, Agent Provisioning Flow, Database Schema (Supabase), Hermes as the Automation Layer, Stack Decisions

### Community 39 - "package.json"
Cohesion: 0.33
Nodes (5): dependencies, description, name, private, version

### Community 40 - "start_cpb_bot.sh"
Cohesion: 0.33
Nodes (5): FACTORY_URL, start_cpb_bot.sh script, TELEGRAM_BOT_KEY, TELEGRAM_BOT_TOKEN, TUNNEL_URL

### Community 41 - "openOrchestrator"
Cohesion: 0.40
Nodes (5): buildOrchestratorModal(), closeAgentDrawer(), openOrchestrator(), orchestrateWithAgent(), renderOrchestratorAgents()

### Community 43 - "watchdog.py"
Cohesion: 0.60
Nodes (3): kill(), start_factory(), start_tunnel()

### Community 44 - "loadAgentsView"
Cohesion: 0.50
Nodes (4): loadAgentsView(), renderAgentsTable(), runOrchestrator(), updateAgentStatus()

### Community 45 - "start_bot.sh"
Cohesion: 0.50
Nodes (3): FACTORY_URL, start_bot.sh script, TELEGRAM_BOT_TOKEN

### Community 56 - ".handle_brain_search"
Cohesion: 0.33
Nodes (4): load_brain_pages(), Load all markdown pages from the Obsidian brain vault., Search brain pages for relevant content., search_brain()

## Knowledge Gaps
- **159 isolated node(s):** `THE VISION`, `1. 🏗️ Green Touch Builders (Operational OS)`, `2. 🔍 AI Readiness Audit (Lead Generation Engine)`, `3. 🤖 AgentForce.work (AI Staffing Platform)`, `THE TECH STACK` (+154 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **10 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `FactoryHandler` connect `FactoryHandler` to `.handle_estimate_get`, `.send_json`, `.handle_chat`, `.handle_workspace_create`, `.do_GET`, `factory_server.py`, `.handle_brain_search`?**
  _High betweenness centrality (0.031) - this node is a cross-community bridge._
- **Why does `query_graphify()` connect `.handle_chat` to `factory_server.py`?**
  _High betweenness centrality (0.001) - this node is a cross-community bridge._
- **Why does `load_agents()` connect `.send_json` to `.do_GET`, `factory_server.py`?**
  _High betweenness centrality (0.001) - this node is a cross-community bridge._
- **Are the 30 inferred relationships involving `main()` (e.g. with `button_callback()` and `cmd_addclient()`) actually correct?**
  _`main()` has 30 INFERRED edges - model-reasoned connections that need verification._
- **What connects `THE VISION`, `1. 🏗️ Green Touch Builders (Operational OS)`, `2. 🔍 AI Readiness Audit (Lead Generation Engine)` to the rest of the system?**
  _159 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `proposal-app.js` be split into smaller, more focused modules?**
  _Cohesion score 0.0545308740978348 - nodes in this community are weakly interconnected._
- **Should `telegram_bot.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12280701754385964 - nodes in this community are weakly interconnected._