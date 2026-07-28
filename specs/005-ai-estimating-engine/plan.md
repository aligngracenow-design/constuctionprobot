# Plan: AI Preconstruction Estimating Engine

## Tech Context
- Server: factory_server.py (Python http.server, 3200+ lines)
- Frontend: proposal-engine.html + proposal-app.js (~1000 lines)
- Storage: File-based JSON under data/projects/{wid}/
- UI Skills: Apply baseline-ui, fixing-accessibility, improve-ui principles

## UI Design Principles (from ui-skills)
- No gradients unless explicitly requested
- No glow effects as primary affordances
- One accent color per view (green = primary)
- tabular-nums for all data/numbers
- text-balance for headings, text-pretty for body
- Accessible names on all interactive controls
- Never use div/span as buttons without keyboard support
- Show errors next to where the action happens
- Fixed z-index scale (no arbitrary z-*)
- Respect prefers-reduced-motion
- Empty states with one clear next action

## Architecture

### New Storage
```
data/projects/{wid}/estimate/
├── takeoff.json       ← CSI quantities
├── vendor-bids.json   ← vendor quotes
├── sub-bids.json      ← sub bids
├── labor.json         ← labor estimate
├── equipment.json     ← equipment costs
├── general-conditions.json ← itemized GC
├── risk.json          ← risk register
├── schedule.json      ← milestones
├── cost-summary.json  ← rolled-up summary
├── review.json        ← review checklist
└── submission.json    ← submission tracking
```

### New Tab: "📐 Estimating"
Sub-navigation with 11 sections. Uses same card/grid/table CSS as existing tabs.

### CSI Data
Add to proposal-data.js: 33 divisions with id, number, name, quantity categories.

## Constitution Check
- ✅ Single-File Deployable — estimating tab in proposal-app.js
- ✅ Editable In-Place — all fields editable
- ✅ Brand Consistency — same theme, same layout patterns
- ✅ Proposal as Product — estimating feeds proposal
- ✅ Keep What Works — extends existing

## Implementation Order
1. CSI data structure
2. Server endpoints
3. Estimating tab + sub-nav
4. Takeoff, vendor bids, sub bids
5. Labor, equipment, GC
6. Risk, schedule
7. Cost summary
8. Enhanced proposal renderer
9. Review + submission
10. AI takeoff suggestions
