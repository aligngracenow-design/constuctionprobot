# Graph Report - .  (2026-07-21)

## Corpus Check
- cluster-only mode — file stats not available

## Summary
- 498 nodes · 783 edges · 50 communities (39 shown, 11 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 14 edges (avg confidence: 0.52)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `2de6b4b3`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- FactoryHandler
- proposal-app.js
- Heartbeat
- murvis-command.js
- .handle_chat
- Estimated time: 45 minutes until you can accept money.
- .do_POST
- common.sh
- 12 — FUTURE VISION 2030
- 🚀 AGENTFORCE.WORK — The Billion-Dollar Plan
- .handle_missions_complete
- toast
- factory_server.py
- Onboarding: Day 1-7
- loadDashboard
- switchView
- api.js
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
- 04 — AGENTFORCE PLATFORM STRATEGY
- 07 — TECHNICAL ARCHITECTURE
- package.json
- .handle_graphify_query
- openOrchestrator
- create-new-feature.sh
- watchdog.py
- .handle_brain_search
- loadAgentsView
- deploy_hostinger.sh
- proposal-data.js
- commit_push_murvis.sh
- push_murvis.sh
- push_murvis2.sh
- push_only.sh
- check-prerequisites.sh
- setup-plan.sh
- setup-tasks.sh
- .handle_brain_write

## God Nodes (most connected - your core abstractions)
1. `FactoryHandler` - 47 edges
2. `toast()` - 15 edges
3. `load_agents()` - 13 edges
4. `go()` - 13 edges
5. `Heartbeat` - 12 edges
6. `switchView()` - 12 edges
7. `🚀 AGENTFORCE.WORK — The Billion-Dollar Plan` - 10 edges
8. `Estimated time: 45 minutes until you can accept money.` - 10 edges
9. `AgentProvisioner` - 10 edges
10. `add_activity()` - 8 edges

## Surprising Connections (you probably didn't know these)
- `AgentProvisioner` --uses--> `Heartbeat`  [INFERRED]
  backend/provisioner.py → backend/agentforce_heartbeat.py
- `handler()` --calls--> `runAudit()`  [EXTRACTED]
  netlify/functions/api.js → netlify/functions/shared.js

## Import Cycles
- None detected.

## Communities (50 total, 11 thin omitted)

### Community 0 - "FactoryHandler"
Cohesion: 0.11
Nodes (13): FactoryHandler, Serve the image/file upload tab so the user can send files to the agent., Return list of uploaded files (for the gallery)., Serve a previously uploaded file from UPLOAD_DIR (path-traversal safe)., Accept multipart file uploads and save them to UPLOAD_DIR.         Does NOT use, Load proposal engine data from persistent JSON, falling back to defaults., Save the full proposal engine dataset to persistent JSON., Get saved conversation history for a token. (+5 more)

### Community 1 - "proposal-app.js"
Cohesion: 0.14
Nodes (30): addTemplate(), app, collectEdit(), edInput(), edTextarea(), esc(), go(), money() (+22 more)

### Community 2 - "Heartbeat"
Cohesion: 0.09
Nodes (19): create_appointment_agent(), create_lead_capture(), create_receptionist(), Heartbeat, AgentForce Mission Control — Heartbeat Client Run this from any Hermes agent to, Send one heartbeat to Mission Control., Call after completing a task. Increments counter + cost., Start sending heartbeats automatically every N seconds. (+11 more)

### Community 3 - "murvis-command.js"
Cohesion: 0.11
Nodes (16): applyTheme(), askGraphify(), buildAgentDrawer(), buildCmdK(), cycleTheme(), elevenLabsSpeak(), initTheme(), loadGraphify() (+8 more)

### Community 4 - ".handle_chat"
Cohesion: 0.17
Nodes (9): get_brain_context_for_query(), Format data as SSE message., Stream chat response via SSE., SSE endpoint for live activity feed., Master-only Founder Modes. Requires a valid session (Ryan only).         Applies, Get relevant brain pages for a query to inject as context., Auto-select best free model based on last user message keywords., route_model() (+1 more)

### Community 5 - "Estimated time: 45 minutes until you can accept money."
Cohesion: 0.11
Nodes (17): 🚀 AGENTFORCE.WORKS — LAUNCH CHECKLIST, ALTERNATIVE — Even Simpler (Hostinger Website Builder):, Direct message to existing contacts:, Estimated time: 45 minutes until you can accept money., Hostinger Docker Manager Method:, IF SOMETHING BREAKS, LinkedIn:, Read this. Do each step in order. Don't skip anything. (+9 more)

### Community 6 - ".do_POST"
Cohesion: 0.20
Nodes (9): create_agent_profile(), load_agents(), Multi-agent orchestration: route a task across multiple agents., Route a chat to a specific deployed agent using its system prompt., Deploy an entire matched stack in one call., Load deployed agents from JSON file., Save deployed agents to JSON file., Create a baby MURVIS (Hermes profile) for a customer.     Returns dict with prof (+1 more)

### Community 7 - "common.sh"
Cohesion: 0.13
Nodes (5): get_feature_paths(), get_repo_root(), _persist_feature_json(), resolve_specify_init_dir(), common.sh script

### Community 8 - "12 — FUTURE VISION 2030"
Cohesion: 0.13
Nodes (14): 12 — FUTURE VISION 2030, 2026-2027, 2028-2030, AgentForce in 2030, Industry Expansion Roadmap, North Star, Now (2025), Phase 1 (2025): Construction ✅ (+6 more)

### Community 9 - "🚀 AGENTFORCE.WORK — The Billion-Dollar Plan"
Cohesion: 0.14
Nodes (13): 1. 🏗️ Green Touch Builders (Operational OS), 2. 🔍 AI Readiness Audit (Lead Generation Engine), 3. 🤖 AgentForce.work (AI Staffing Platform), 🚀 AGENTFORCE.WORK — The Billion-Dollar Plan, THE BUSINESS MODEL, THE DOMAINS, THE GO-TO-MARKET, THE MOAT (+5 more)

### Community 11 - "toast"
Cohesion: 0.18
Nodes (14): approveAction(), approveIdea(), completeMission(), loadApprovals(), loadIdeas(), loadMissions(), rejectAction(), renderApprovals() (+6 more)

### Community 12 - "factory_server.py"
Cohesion: 0.14
Nodes (14): add_activity(), add_activity_feed(), broadcast_activity(), create_session(), load_approvals(), load_ideas(), Broadcast activity to all SSE subscribers., Add to activity log AND broadcast to SSE subscribers. (+6 more)

### Community 13 - "Onboarding: Day 1-7"
Cohesion: 0.18
Nodes (10): 09 — CLIENT IMPLEMENTATION FRAMEWORK, Churn Prevention, Day 1: Audit & Agent Selection, Day 2: Agent Provisioning, Day 3-4: Integration, Day 5: Team Training, Day 7: Review & Optimize, Onboarding: Day 1-7 (+2 more)

### Community 14 - "loadDashboard"
Cohesion: 0.20
Nodes (11): addLiveActivity(), chatWithAgent(), closeFactory(), createAgent(), deployAuditStack(), loadDashboard(), renderActivity(), renderKPIs() (+3 more)

### Community 15 - "switchView"
Cohesion: 0.18
Nodes (11): loadBrain(), loadBusinesses(), loadEmpire(), loadGraph(), loadIntegrations(), refreshBrain(), renderBrain(), renderBusinesses() (+3 more)

### Community 16 - "api.js"
Cohesion: 0.27
Nodes (8): handler(), m405(), ok(), { TEMPLATES, runAudit }, fs, path, runAudit(), TEMPLATES

### Community 17 - "tenant_brain_dir"
Cohesion: 0.20
Nodes (10): get_tenant_brain_context(), load_tenant_brain_pages(), Deterministic filesystem-safe slug for a customer tenant., Path to a specific customer's ISOLATED brain. Creates it if missing., Load brain pages for ONE customer tenant only. No master, no other tenants., Relevant context from ONLY this customer's brain. Enforces tenant isolation., Write a page into a customer's isolated brain., tenant_brain_dir() (+2 more)

### Community 18 - "05 — HERMES CORE AGENT"
Cohesion: 0.20
Nodes (9): 05 — HERMES CORE AGENT, Core Capabilities, Execute, Identity, Listen, Operating Rules, Primary Function, The Hermes Commandments (+1 more)

### Community 19 - "10 — DECISION-MAKING FRAMEWORK"
Cohesion: 0.20
Nodes (9): 10 — DECISION-MAKING FRAMEWORK, Agent Provisioning Fails, API Rate Limited, Build vs Buy vs Hermes, Database Connection Lost, Emergency Protocols, Tech Stack Decisions, The Ryan Filter (+1 more)

### Community 20 - "11 — KNOWLEDGE LINKS & REPOSITORIES"
Cohesion: 0.20
Nodes (9): 11 — KNOWLEDGE LINKS & REPOSITORIES, 1. Green Touch OS (MVP), 2. Green Touch Pro (Expanded), 3. AgentForce.work (New Platform), Active Repositories, Domains Owned, External Knowledge Sources, Key Documentation (+1 more)

### Community 21 - "addChatMsg"
Cohesion: 0.33
Nodes (9): addChatMsg(), initSTT(), listAgentsCmd(), loadSavedConversation(), openFactory(), processVoiceCommand(), sendMsg(), streamChat() (+1 more)

### Community 22 - "loadAll"
Cohesion: 0.22
Nodes (9): _d(), doLogin(), loadAll(), loadTemplates(), renderFactoryTemplates(), _s(), selectTemplate(), showLogin() (+1 more)

### Community 23 - "proposal-render.js"
Cohesion: 0.42
Nodes (7): GTB_CSI, GTB_PHASES, gtbBuildDoc(), gtbLetterheadHTML(), gtbMoney(), gtbOpenPrint(), gtbPageHTML()

### Community 24 - "server.py"
Cohesion: 0.25
Nodes (3): donate(), AgentForce.works — One-Click Checkout Server Subscription + setup fee in ONE Str, One-time donation via Stripe Checkout.

### Community 25 - "🚀 AGENTFORCE.WORKS — DEPLOYMENT (THE ONLY STEPS YOU NEED)"
Cohesion: 0.25
Nodes (7): 🚀 AGENTFORCE.WORKS — DEPLOYMENT (THE ONLY STEPS YOU NEED), In Stripe Dashboard → Products:, STEP 1: GET YOUR STRIPE SECRET KEY (2 min), STEP 2: CREATE 6 STRIPE PRICES (10 min), STEP 3: PASTE YOUR CREDENTIALS HERE, STEP 4: I DEPLOY TO HOSTINGER, WHAT HAPPENS WHEN A CUSTOMER CLICKS "GET STARTED"

### Community 26 - "Ryan Williams"
Cohesion: 0.25
Nodes (7): 01 — FOUNDER VISION, Communication Style, Long Game, Ryan Williams, The Founder's Rule, The Mission, Why This Exists

### Community 27 - "02 — COMPANY IDENTITY"
Cohesion: 0.25
Nodes (7): 02 — COMPANY IDENTITY, Brand Voice, Company Name, Core Beliefs, Legal Structure, One-Liner, Positioning

### Community 28 - "03 — BUSINESS MODEL"
Cohesion: 0.25
Nodes (7): 03 — BUSINESS MODEL, Payment Processing, Pricing Tiers, Revenue Model: AI Employees as a Service, Revenue Targets, Sales Channels, Unit Economics

### Community 29 - "06 — PRODUCT ROADMAP"
Cohesion: 0.25
Nodes (7): 06 — PRODUCT ROADMAP, North Star Metric, Phase 1: Foundation (NOW) ✅, Phase 2: Agent Provisioning (THIS WEEK) 🔨, Phase 3: Launch Platform (NEXT 2 WEEKS), Phase 4: Scale (MONTH 2-3), Phase 5: Dominate (MONTH 4-6)

### Community 30 - "08 — SALES & MARKETING BRAIN"
Cohesion: 0.25
Nodes (7): 08 — SALES & MARKETING BRAIN, Conversion Math, Key Differentiators vs Competitors, Marketing Channels, Target Customer Profile, The Audit Funnel, The Pitch (30 seconds)

### Community 31 - "04 — AGENTFORCE PLATFORM STRATEGY"
Cohesion: 0.33
Nodes (5): 04 — AGENTFORCE PLATFORM STRATEGY, Agent Lifecycle, Competitive Moat, Platform Architecture, The Three-Product Flywheel

### Community 32 - "07 — TECHNICAL ARCHITECTURE"
Cohesion: 0.33
Nodes (5): 07 — TECHNICAL ARCHITECTURE, Agent Provisioning Flow, Database Schema (Supabase), Hermes as the Automation Layer, Stack Decisions

### Community 33 - "package.json"
Cohesion: 0.33
Nodes (5): dependencies, description, name, private, version

### Community 34 - ".handle_graphify_query"
Cohesion: 0.29
Nodes (6): query_graphify(), Query Graphify for code knowledge., Query the Graphify MCP server for code knowledge., Query Graphify MCP server for code knowledge., Search Graphify graph for relevant nodes., search_graphify()

### Community 35 - "openOrchestrator"
Cohesion: 0.40
Nodes (5): buildOrchestratorModal(), closeAgentDrawer(), openOrchestrator(), orchestrateWithAgent(), renderOrchestratorAgents()

### Community 37 - "watchdog.py"
Cohesion: 0.60
Nodes (3): kill(), start_factory(), start_tunnel()

### Community 38 - ".handle_brain_search"
Cohesion: 0.33
Nodes (4): load_brain_pages(), Load all markdown pages from the Obsidian brain vault., Search brain pages for relevant content., search_brain()

### Community 39 - "loadAgentsView"
Cohesion: 0.50
Nodes (4): loadAgentsView(), renderAgentsTable(), runOrchestrator(), updateAgentStatus()

### Community 49 - ".handle_brain_write"
Cohesion: 0.50
Nodes (3): Create or update a brain page., Write a new brain page., write_brain_page()

## Knowledge Gaps
- **130 isolated node(s):** `THE VISION`, `1. 🏗️ Green Touch Builders (Operational OS)`, `2. 🔍 AI Readiness Audit (Lead Generation Engine)`, `3. 🤖 AgentForce.work (AI Staffing Platform)`, `THE TECH STACK` (+125 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **11 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `FactoryHandler` connect `FactoryHandler` to `.handle_graphify_query`, `.handle_chat`, `.handle_brain_search`, `.do_POST`, `.handle_missions_complete`, `factory_server.py`, `.handle_brain_write`?**
  _High betweenness centrality (0.021) - this node is a cross-community bridge._
- **Why does `load_agents()` connect `.do_POST` to `FactoryHandler`, `factory_server.py`?**
  _High betweenness centrality (0.002) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `go()` (e.g. with `vBuilder()` and `vDashboard()`) actually correct?**
  _`go()` has 7 INFERRED edges - model-reasoned connections that need verification._
- **Are the 2 inferred relationships involving `Heartbeat` (e.g. with `AgentProvisioner` and `.provision()`) actually correct?**
  _`Heartbeat` has 2 INFERRED edges - model-reasoned connections that need verification._
- **What connects `THE VISION`, `1. 🏗️ Green Touch Builders (Operational OS)`, `2. 🔍 AI Readiness Audit (Lead Generation Engine)` to the rest of the system?**
  _130 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `FactoryHandler` be split into smaller, more focused modules?**
  _Cohesion score 0.11092436974789915 - nodes in this community are weakly interconnected._
- **Should `proposal-app.js` be split into smaller, more focused modules?**
  _Cohesion score 0.14015151515151514 - nodes in this community are weakly interconnected._