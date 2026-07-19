# 04 — AGENTFORCE PLATFORM STRATEGY

## The Three-Product Flywheel

```
AUDIT ──────► DEPLOY ──────► MANAGE
(free)        (paid)         (sticky)

AI Readiness  AgentForce.    Mission
Audit Tool    work Platform  Control
```

1. **Audit** — Business takes free assessment → gets personalized agent recommendation
2. **Deploy** — One click provisions real Hermes agents with Telegram interfaces
3. **Manage** — Mission Control dashboard tracks agents, tasks, ROI

Each step feeds the next. Audits generate leads. Deployments generate revenue. Mission Control creates retention.

## Platform Architecture

```
┌──────────────────────────────────────────┐
│           AGENTFORCE.WORKS                │
│                                           │
│  Frontend: Lovable (Next.js + Tailwind)   │
│  Database: Supabase (PostgreSQL)          │
│  Agent OS: Hermes (62 skills, 4 coders)   │
│  Interface: Telegram Bots                 │
│  Hosting: Hostinger Docker Manager        │
│  Payments: Stripe                         │
│  Domain: agentforce.works                 │
└──────────────────────────────────────────┘
```

## Agent Lifecycle

1. **Catalog** — 12 agent types predefined (Project Commander, Smart Estimator, etc.)
2. **Provision** — Hermes creates a new profile, assigns skills, generates Telegram bot
3. **Configure** — Customer sets agent name, working hours, notification preferences
4. **Deploy** — Agent goes live, appears in Mission Control
5. **Operate** — Agent runs cron jobs, responds to Telegram commands, executes tasks
6. **Scale** — Customer adds more agents as needs grow

## Competitive Moat

| Moat | Why |
|---|---|
| **62 Hermes Skills** | No competitor has this ready-made agent library |
| **Telegram-native** | Where construction workers actually communicate |
| **Audit → Deploy pipeline** | 5-minute conversion from prospect to customer |
| **Real agent execution** | Not chatbots — scheduled tasks, API calls, document processing |
| **Construction-first** | Deep domain knowledge, not generic automation |