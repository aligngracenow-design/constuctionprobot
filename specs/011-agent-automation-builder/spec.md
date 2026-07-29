# Spec 011 — Agent Automation Builder (Pairs with Blueprint)

## Problem
The Blueprint Wizard measures operational waste (34 questions, 7 stages, 8 categories) but has NO follow-through. It tells Graham "you're spending 52hrs/wk on estimating" but doesn't offer a button to fix it. The agent deployment infrastructure exists (`/api/factory/deploy-stack`, `/api/tasks/create`, cron scripts) but there's no UI connecting them.

## Solution: Agent Automation Builder Page
A new page that:
1. Reads Blueprint results from localStorage (saved when Blueprint completes)
2. Shows waste categories ranked by hours lost per week (biggest pain point first)
3. For each category, shows suggested ProBot agents that solve that pain
4. Offers 1-click "Deploy Agent" button → creates the agent + cron job + dashboard widget
5. Tracks "Before" vs "After" hours — stored in localStorage, displayed on CEO Brief

## Architecture

### Where Blueprint Results Live
The BlueprintWizard component in App.tsx calls `onComplete(answers)` which stores answers in React state. The `BlueprintResults` component shows the computed waste categories. **Currently:** results are NOT persisted to localStorage.

**Fix:** In `BlueprintResults`, save results to `localStorage.setItem('probot_blueprint', JSON.stringify({answers, results, savedAt}))` on mount.

### The 8 Waste Categories → Agent Mapping

| Category | Typical Waste | Suggested Agent | What It Does |
|----------|-------------|-----------------|-------------|
| Estimating | 52 hrs/wk | **Estimating Agent** | Auto-parse sub bids → CSI budget → true cost |
| Bidding | 35 hrs/wk | **Bid Engine** | Compare 3+ bids, scope gap, anomaly detection, best deal |
| Project Management | 40 hrs/wk | **Accountability Engine** | Task tracking, overdue alerts, team load, daily reports |
| Field Operations | 30 hrs/wk | **Photo Intel + Voice** | Photo analysis, daily logs, voice-to-task |
| Accounting | 20 hrs/wk | **QuickBooks Sync** | Auto-sync invoices, expenses, P&L snapshots |
| Client Comms | 25 hrs/wk | **Proposal Engine** | 22-page proposals, send-to-client, portal access |
| Marketing/BD | 15 hrs/wk | **Company Intel** | Lead tracking, competitor intel, pipeline growth |
| Compliance | 10 hrs/wk | **Audit Trail** | Doc management, safety logs, insurance certs |

### New Frontend Page: `AgentAutomation.tsx`
- Route: `"agents"` page in App.tsx
- States: loading, blueprintFound (results available), noBlueprint, deploying
- Tabs: "Blueprint Results" | "Agent Catalog" | "Deployed Agents"

### New Backend Endpoint (or reuse existing)
- `POST /api/agents/deploy` — accepts `{agent_type, category, target_hours_reduction}` → creates agent config, sets up cron, returns agent_id
- `GET /api/agents/status` — returns list of deployed agents with status
- `DELETE /api/agents/deploy/{agent_id}` — undeploy an agent

### CEO Brief Integration
- Add "Before → After" metric cards showing hours recovered per category
- When an agent is deployed, the CEO Brief shows "Estimating: 52h → 26h (50% reduction)"

## Deliverables

### New Files
- `frontend/src/pages/AgentAutomation.tsx` — the new page
- `data/deployed_agents.json` — deployed agent registry

### Modified Files
- `frontend/src/App.tsx` — add route, hero button, import, icon
- `frontend/src/pages/BlueprintResults.tsx` — save results to localStorage on mount
- `frontend/src/pages/CEODashboard.tsx` — show "Before vs After" from deployed agents
- `factory_server.py` — add `GET /api/agents/status`, `POST /api/agents/deploy` endpoints (or reuse existing orchestrate/deploy)
- `data/factory_agents.json` — seed agent catalog definitions

## Wireframe Sketch (text)

```
┌─────────────────────────────────────────────────────┐
│  ← Back    ⚡ Agent Automation Builder              │
│                                                     │
│  [Blueprint Results] [Agent Catalog] [Deployed]     │
│                                                     │
│  ┌─────────────────────────────────────────────────┐│
│  │ 🏆 Biggest Wins (from your Blueprint)           ││
│  │                                                 ││
│  │ Estimating    52 hrs/wk  ━━━━━━━━━━━□□ 50%     ││
│  │ [Deploy Estimator Agent] → saves 26 hrs/wk      ││
│  │                                                 ││
│  │ Project Mgmt  40 hrs/wk  ━━━━━━━━━□□□ 30%      ││
│  │ [Deploy Accountability Engine] → saves 12h/wk   ││
│  │                                                 ││
│  │ Bidding       35 hrs/wk  ━━━━━━━□□□□ 25%       ││
│  │ [Deploy Bid Engine] → saves 9 hrs/wk            ││
│  └─────────────────────────────────────────────────┘│
│                                                     │
│  Total potential recovery: 72 hrs/wk across team    │
│  Annual value: $187,000                              │
└─────────────────────────────────────────────────────┘
```

## Success Criteria
- [ ] Blueprint results persist in localStorage after completion
- [ ] Agent Automation page loads and shows ranked waste categories
- [ ] Each category has a "Deploy" button with projected savings
- [ ] Deploy creates agent + cron job (via API)
- [ ] CEO Brief shows before/after metrics for deployed agents
- [ ] Frontend builds with zero errors