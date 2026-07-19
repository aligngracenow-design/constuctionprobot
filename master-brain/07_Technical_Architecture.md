# 07 — TECHNICAL ARCHITECTURE

## Stack Decisions

| Layer | Choice | Why |
|---|---|---|
| **Frontend** | Lovable (Next.js + Tailwind + ShadCN) | Fastest path to polished UI |
| **Backend** | FastAPI (Python) | Already proven in Green Touch, async-native |
| **Database** | Supabase (PostgreSQL) | Real-time, auth built-in, generous free tier |
| **Agent OS** | Hermes Agent | 62 skills, cron, profiles, memory, delegation |
| **Interface** | Telegram Bots | Where construction workers live |
| **Hosting** | Hostinger Docker Manager | Already owned, Docker-native |
| **Payments** | Stripe | Standard, reliable, subscription-native |
| **AI Models** | OpenRouter (DeepSeek, Claude) | Multi-model, cost-effective |
| **Automation** | Hermes cron jobs | No n8n needed — Hermes IS the automation layer |

## Database Schema (Supabase)

```
organizations          — Company accounts
users                  — Team members (auth via Supabase)
audits                 — AI readiness assessments (JSONB answers + scores)
agent_catalog          — 12 predefined agent types with skills
deployed_agents        — Running agents per org (Hermes profile + Telegram bot)
tasks                  — Work dispatched to agents
task_logs              — Agent activity feed
orders                 — Subscription billing
order_items            — Line items per agent
```

Full schema at: `/opt/data/agentforce/backend/schema.sql`

## Agent Provisioning Flow

```
1. Audit completes → scores + recommendations stored in Supabase
2. User clicks "Deploy Agents" → API call to Hermes provisioning engine
3. Provisioning engine:
   a. Creates new Hermes profile (hermes profile create agentforce-{org}-{agent})
   b. Assigns skills based on agent catalog (skill_manage for each skill)
   c. Creates Telegram bot via @BotFather API
   d. Writes deployed_agents record to Supabase
   e. Starts heartbeat cron job
4. Agent appears in Mission Control → user configures preferences
5. Agent begins executing tasks via cron + Telegram commands
```

## Hermes as the Automation Layer

Don't reach for n8n, Zapier, or Make. Hermes handles:
- **Scheduled tasks** → `cronjob action=create`
- **Multi-agent workflows** → `delegate_task` (parallel subagents)
- **Persistent memory** → Cross-session memory tool
- **External APIs** → HTTP via Python scripts in terminal
- **Notifications** → Telegram webhook delivery