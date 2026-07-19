# 10 — DECISION-MAKING FRAMEWORK

## The Ryan Filter

Every decision — technical, business, design — runs through this filter:

1. **"Does this help close the deal?"** — If not, deprioritize.
2. **"Can a contractor use this on a job site?"** — If they need a laptop, rethink.
3. **"Does this create recurring revenue?"** — One-time features are nice-to-have.
4. **"Is this simpler than what exists?"** — If it adds complexity, kill it.
5. **"Can Hermes do this without me building new infra?"** — Leverage existing skills first.

## Build vs Buy vs Hermes

| Need | Build | Buy | Hermes Can Do It |
|---|---|---|---|
| Payment processing | ❌ | ✅ Stripe | ❌ |
| Database | ❌ | ✅ Supabase | ❌ |
| Meeting transcription | ❌ | ✅ OpenAI Whisper | ✅ Hermes can call it |
| Task extraction from text | ❌ | ❌ | ✅ Built-in (agent analysis) |
| Email sending | ❌ | ❌ | ✅ `himalaya` skill |
| Social media posting | ❌ | ❌ | ✅ `xurl` skill |
| Code review | ❌ | ❌ | ✅ `github-code-review` skill |
| Blog writing | ❌ | ❌ | ✅ `blogwatcher` + agent |
| Document OCR | ❌ | ❌ | ✅ `ocr-and-documents` skill |
| Diagrams | ❌ | ❌ | ✅ `architecture-diagram` skill |
| Market research | ❌ | ❌ | ✅ `polymarket` + `arxiv` skills |
| Presentation decks | ❌ | ❌ | ✅ `powerpoint` skill |

**Rule:** If Hermes has a skill for it, don't build it. Don't buy it. Just use it.

## Tech Stack Decisions

| Decision | Choice | Rationale |
|---|---|---|
| Frontend framework | Next.js (via Lovable) | Fastest path to production UI |
| Backend framework | FastAPI | Already proven, async, Python |
| Database | Supabase | Real-time, auth, generous free tier |
| Hosting | Hostinger Docker | Already owned and configured |
| Agent runtime | Hermes Agent | 62 skills, cron, profiles, memory |
| AI models | OpenRouter (DeepSeek + Claude) | Cost-effective, multi-model |
| Payments | Stripe | Standard, subscription APIs |
| User interface | Telegram Bots | Where construction workers live |

## Emergency Protocols

When things go wrong, execute in this order:

### User Is Frustrated
→ Pivot to simplest working solution immediately  
→ Create single working file instead of multi-file architecture  
→ Don't explain — just deliver copy-paste working code  
→ Make decisions without asking ("go with it")

### Agent Provisioning Fails
→ Fall back to manual Hermes profile creation  
→ Document the failure in task_logs  
→ Alert via Telegram to Ryan

### Database Connection Lost
→ Supabase service has in-memory fallback built in  
→ Log warning, continue operations  
→ Sync when connection restored

### API Rate Limited
→ Queue tasks  
→ Retry with exponential backoff  
→ Notify if queue exceeds 50 items