# Spec: AI Preconstruction Estimating Engine

**Feature**: Full 16-phase estimating workflow — opportunity qualification to proposal submission.
**Input**: Existing proposal engine (Phases 1 partial, 14 partial).

## Problem
The proposal engine generates a 22-page document but skips the entire estimating workflow. No takeoffs, CSI scope, vendor/sub bids, labor, equipment, itemized GC, risk, schedule, line-item cost summary, internal review, or submission tracking. Proposal missing 10 of 22 sections.

## User Stories

### US1 — Opportunity Qualification (P1)
Extended project fields: delivery method, decision makers, funding status, competitors, win probability.

### US2 — Document Collection (P1)
Checklist of 17 document types with received/missing status.

### US3 — Quantity Takeoff (P1)
CSI division structure (01-33), per-division quantity input, AI-assisted suggestions.

### US4 — Vendor & Subcontractor Pricing (P1)
Vendor quote tracker, sub bid comparison table, link to Sub Finder.

### US5 — Labor & Equipment Estimate (P2)
Crew size, labor hours, production rates, equipment list with rates.

### US6 — General Conditions (P2)
Itemized GC checklist with duration-based cost calculation.

### US7 — Risk Analysis (P2)
Risk register with probability/impact scoring, auto-contingency suggestion.

### US8 — Schedule (P2)
Phase-based milestone schedule with dates.

### US9 — Cost Summary (P1)
CSI-structured table rolling up all phases. Insurance, bond, contingency, overhead, profit, taxes.

### US10 — Enhanced Proposal (P1)
Add 10 missing sections: exec summary, scope matrix, exclusions, assumptions, safety, QC, comm plan, CO process, warranty, alternates, terms.

### US11 — Internal Review (P2)
Review checklist with sign-off tracking.

### US12 — Submission Tracking (P2)
Platform selector, date, confirmation, status.

## API Contract
- `GET/POST /api/workspace/{id}/estimate` — full estimate CRUD
- `POST /api/workspace/{id}/estimate/takeoff` — save takeoff
- `POST /api/workspace/{id}/estimate/vendor-bid` — add vendor bid
- `POST /api/workspace/{id}/estimate/sub-bid` — add sub bid

## Success Criteria
1. Estimator fills full qualification data
2. Tracks document collection
3. Inputs takeoff by CSI division
4. Adds vendor/sub bids
5. Calculates labor/equipment/GC
6. Scores risks
7. Builds schedule
8. Generates CSI cost summary
9. Generates enhanced 22-page proposal
10. Runs review checklist
11. Tracks submission

## Non-Goals
- No AI plan reading/DWG parsing (future)
- No real-time vendor API (manual entry)
- No Procore/BuildingConnected sync (manual tracking)
