# Plan: Bid Comparison Engine — Agent Dispatch Table

## Swarm Strategy: 4 Agents, 4 Files, Zero Collisions

Each agent gets a different file. No two agents touch the same file. Parent wires imports + verifies.

### Pre-Dispatch (parent does this)
1. Write `data/captive_manufacturers.json` seed data
2. Write `data/bid_history.json` empty seed
3. Read existing `factory_server.py` to find exact insertion points for routes + mixin

### Agent Dispatch

| Agent | File | Dependency | Est. Time |
|-------|------|-----------|-----------|
| **Agent A** | `services/bid_engine.py` | None — pure logic module | 3 min |
| **Agent B** | `services/bid_store.py` | None — pure storage module | 2 min |
| **Agent C** | `factory/factory_bid_mixin.py` | Needs to know BidEngine + BidStore method signatures (provided in context) | 3 min |
| **Agent D** | `frontend/src/pages/BidComparison.tsx` | Needs to know API endpoints (provided in context) | 4 min |

### Post-Dispatch (parent does this)
1. Patch `factory_server.py` — import mixin, add to class MRO, wire 12 API routes
2. Patch `frontend/src/App.tsx` — import page, add route, add hero button
3. Run `npx vite build` to compile frontend
4. Restart `factory_server.py`
5. Smoke test: `curl` every endpoint
6. Seed demo data: 3 fake bids for "Peterson Restaurant" Div 15 Mechanical
7. Hit `/api/bids/compare` → verify ComparisonResult JSON
8. Open browser → verify BidComparison page renders

### Agent Context Map

```
Agent A (bid_engine.py)
  ├── Gets: spec.md data contracts (BidModel, ComparisonResult, CaptiveManufacturer)
  ├── Gets: captive_manufacturers.json path
  ├── Gets: existing services/estimating.py for pattern reference
  └── Produces: services/bid_engine.py

Agent B (bid_store.py)
  ├── Gets: spec.md data contracts
  ├── Gets: existing data/ops.json structure for pattern
  ├── Gets: path to data/ directory
  └── Produces: services/bid_store.py

Agent C (factory_bid_mixin.py)
  ├── Gets: BidEngine + BidStore method signatures (from spec, not code)
  ├── Gets: existing factory/factory_accountability_mixin.py for pattern
  ├── Gets: 12 endpoint specs from spec.md
  └── Produces: factory/factory_bid_mixin.py

Agent D (BidComparison.tsx)
  ├── Gets: 12 API endpoints + JSON shapes
  ├── Gets: existing IntegrationsSettings.tsx for card pattern
  ├── Gets: existing AccountabilityDashboard.tsx for modal pattern
  ├── Gets: shadcn/ui components list
  └── Produces: frontend/src/pages/BidComparison.tsx
```

### Risk Mitigation

| Risk | Mitigation |
|------|-----------|
| Agent A AI parsing depends on OpenRouter being up | Fallback: if AI parse fails, store raw text + flag as "needs manual review" |
| Agent C mixin doesn't match parent class | Parent patches factory_server.py manually after seeing what Agent C produced |
| Agent D TypeScript errors | Parent runs `npx vite build` and fixes any import issues |
| Demo data doesn't look realistic | Parent seeds 3 bids with real-looking concrete numbers from Graham's playbook |

### Verification Gate (parent, after swarm returns)

```bash
# 1. Python compiles
python3 -c "import services.bid_engine; import services.bid_store; print('OK')"

# 2. Mixin loads
python3 -c "from factory.factory_bid_mixin import BidMixin; print('OK')"

# 3. Server starts
pkill -f "python3 factory_server" 2>/dev/null; sleep 2
cd /opt/data/agentforce && .venv/bin/python3 factory_server.py &

# 4. Endpoints respond
curl -s localhost:3100/api/captives | python3 -m json.tool
curl -s localhost:3100/api/bids/csi-tracker/Peterson\ Restaurant | python3 -m json.tool
curl -s -X POST localhost:3100/api/bids/compare -d '{"project":"Peterson Restaurant","trade":"Div 15 - Mechanical"}' | python3 -m json.tool

# 5. Frontend compiles
cd frontend && npx vite build

# 6. Page renders in browser
browser_navigate → https://<tunnel>/app/
browser_snapshot → find "Bid Compare" button
```
