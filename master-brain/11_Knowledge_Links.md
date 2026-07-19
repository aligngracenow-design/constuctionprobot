# 11 — KNOWLEDGE LINKS & REPOSITORIES

## Active Repositories

### 1. Green Touch OS (MVP)
```
Path: /opt/data/green-touch-os/
Stack: FastAPI + Supabase + Hermes AI + Telegram Bot
Purpose: Construction meeting management via Telegram
Status: Core MVP built and documented
Key Files:
  - backend/app.py — FastAPI application
  - backend/telegram/bot.py — Telegram bot handlers
  - backend/agents/meeting_agent.py — Hermes AI integration
  - backend/db/schema.sql — Database schema
  - README.md — Full documentation with deployment guide
```

### 2. Green Touch Pro (Expanded)
```
Path: /opt/data/green-touch-pro/
Stack: FastAPI + Supabase + Jinja2 Dashboard + Email + 50+ Connectors
Purpose: Full construction management OS
Status: Backend built, web dashboard started
Key Files:
  - backend/app.py — FastAPI web dashboard
  - backend/db/supabase_service.py — Database layer with in-memory fallback
  - backend/agents/hermes_agent.py — AI analysis (meetings, tasks, risks)
  - backend/services/ — Meeting, task, risk services
  - backend/email/ — Email notification service
  - ARCHITECTURE.md — 50+ connector blueprint
  - ai-audit.html — AI Readiness Audit tool (new!)
  - web-dashboard/ — Jinja2 templates
```

### 3. AgentForce.work (New Platform)
```
Path: /opt/data/agentforce/
Stack: Hermes + Supabase + Lovable + Telegram
Purpose: AI staffing platform and agent marketplace
Status: Schema built, provisioning engine in progress
Key Files:
  - backend/schema.sql — AgentForce database (orgs, agents, tasks, catalog)
  - master-brain/ — 12 knowledge files (company OS)
  - AGENTFORCE-BUSINESS-PLAN.md — Complete business plan
```

## Platform Accounts

| Platform | Account/URL | Purpose |
|---|---|---|
| **Hostinger** | Dashboard | VPS + Docker hosting |
| **Supabase** | xulvakvvnfhpffhtysis | Primary database |
| **Lovable** | lovable.dev | Frontend builder |
| **Stripe** | (setup pending) | Payment processing |
| **OpenRouter** | API key configured | AI model access |
| **GitHub** | (auth pending) | Code hosting, CI/CD |
| **Telegram** | @Greentouchbot, @GreenTouchBuildersBot | Bot interfaces |

## Domains Owned

| Domain | Registrar | Purpose |
|---|---|---|
| **agentforce.works** | Hostinger | AI workforce platform |
| **greentouchbuilders.com** | — | Construction brand |
| **greentouch.pro** | — | Pro dashboard |

## Key Documentation

| Document | Path | Purpose |
|---|---|---|
| Business Plan | `/opt/data/agentforce/AGENTFORCE-BUSINESS-PLAN.md` | Full business strategy |
| Architecture | `/opt/data/green-touch-pro/ARCHITECTURE.md` | 50+ connector map |
| DB Schema | `/opt/data/agentforce/backend/schema.sql` | AgentForce database |
| Audit Tool | `/opt/data/green-touch-pro/ai-audit.html` | Lead generation funnel |
| Master Brain | `/opt/data/agentforce/master-brain/` | Company operating system |

## External Knowledge Sources

- Hermes Agent Docs: https://hermes-agent.nousresearch.com/docs
- Supabase Docs: https://supabase.com/docs
- Lovable Docs: https://lovable.dev/docs
- OpenRouter Models: https://openrouter.ai/models
- Stripe API: https://stripe.com/docs/api