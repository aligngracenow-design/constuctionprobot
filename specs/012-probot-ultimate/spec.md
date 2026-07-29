# Spec 012 — ProBot Ultimate: Blueprint → Agent Builder → Plan Reader → Real Data

## P0 — Foundation Fixes

### 1. Save Blueprint to Server
- `POST /api/blueprint/save` — accepts `{answers, results, savedAt}` → writes to `data/blueprint_results.json`
- `GET /api/blueprint/results` — returns saved results
- Modify `BlueprintResults.tsx` to POST to `/api/blueprint/save` on mount

### 2. Verify Proposal Engine
- Navigate to app, select project + templates, click Generate
- Confirm preview renders. If crash, fix.

### 3. BuilderTrend Real (one endpoint)
- `integrations/buildertrend_client.py`: Add `list_active_jobs()` method that calls BuilderTrend API
- `POST /api/integrations/buildertrend/test` — test connection with API key
- `GET /api/integrations/buildertrend/jobs` — list active jobs from BT
- IntegrationsSettings page: "Test Connection" button shows job count

## P1 — Agent Automation Builder

### 4. `data/blueprint_results.json` schema
```json
{
  "saved_at": "2026-07-29T15:00:00",
  "answers": { "stage1_q1": "answer", ... },
  "categories": [
    { "name": "estimating", "hours_per_week": 52, "wage": 75, "savings_potential": 0.5, "annual_value": 101400 },
    ...
  ],
  "total_savings": 187000,
  "total_hours": 227
}
```

### 5. AgentAutomation.tsx
- 3 tabs: Blueprint Results | Feature Catalog | Activated
- Blueprint Results: ranked by hours/week, progress bar, "Activate" button
- Feature Catalog: all 8 features with descriptions
- Activated: shows what's enabled with status
- "Activate" → `POST /api/features/activate` → writes `data/activated_features.json`

### 6. `data/activated_features.json` schema
```json
{
  "features": [
    { "id": "estimating", "name": "Estimating Agent", "enabled": true, "activated_at": "...", "category_hours": 52, "projected_recovery": 0.5 },
    ...
  ]
}
```

### 7. Endpoints
- `POST /api/features/activate` — toggle feature on/off
- `GET /api/features/status` — list all features with enabled/disabled

### 8. App.tsx wiring
- New page: `"automation"`
- Hero button: `⚡ Automation`
- Import AgentAutomation component

## P2 — Telegram Dynamic Routing

### 9. `process_natural_language()` reads `activated_features.json`
- If "estimating" not activated, `/estimate` returns "Estimating Agent not activated. Go to probot.works/automation to enable it."

## P3 — Plan Reader

### 10. `POST /api/plan/upload`
- Accepts PDF file upload
- Extracts text with PyMuPDF (fitz)
- Sends to gpt-4o-mini: "Analyze this construction plan. Extract: square footage, door count, wall types, spec callouts, CSI divisions, red flags"
- Returns structured JSON

### 11. PlanReader.tsx
- Upload zone (drag & drop PDF)
- Results page: quantities extracted, CSI budget breakdown, red flags
- "Create Proposal" button → feeds into Proposal Engine

## P4 — Before/After + Reliability

### 12. `POST /api/hours/log` — self-reported hours per category
### 13. CEO Brief shows before/after from hours_log.json
### 14. OS crontab registration via `crontab -l | crontab -`
### 15. Watchdog: `probot_health_check.sh` restart on failure

## Files to Create/Modify
- NEW: `frontend/src/pages/AgentAutomation.tsx`
- NEW: `frontend/src/pages/PlanReader.tsx`
- NEW: `data/blueprint_results.json`
- NEW: `data/activated_features.json`
- NEW: `data/hours_log.json`
- MODIFY: `factory_server.py` — 6+ new endpoints
- MODIFY: `frontend/src/App.tsx` — 2 new routes + buttons
- MODIFY: `frontend/src/pages/BlueprintResults.tsx` — save to server
- MODIFY: `frontend/src/pages/CEODashboard.tsx` — before/after metrics
- MODIFY: `frontend/src/pages/IntegrationsSettings.tsx` — BT test connection
- MODIFY: `integrations/buildertrend_client.py` — real API call
- MODIFY: `telegram_bot.py` — dynamic command routing