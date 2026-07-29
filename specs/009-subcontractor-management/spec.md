# Spec 009 — Subcontractor Management & Winning Bid → Contract → Proposal Flow

## Problem
Green Touch needs a full sub management workflow:
1. Upload hundreds of subs (not one at a time — CSV bulk import)
2. Track sub performance (rating, on-time %, budget accuracy, past jobs)
3. See sub availability (available/committed/busy)
4. Score/rank subs by performance × availability × cost for each trade
5. Select winning bid from comparison → generate contract → push into proposal

## Architecture

### Backend Changes
- **services/sub_finder.py** — Add: bulk_import_csv(), update_sub_rating(after job), get_performance_stats(sub_id), get_available_subs(trade, zip), recommend_subs(project, trade)
- **factory/factory_bid_mixin.py** — Add: POST /api/subs/bulk-import (CSV), POST /api/subs/rate (performance update), POST /api/bids/winning-bid (add winning bid to proposal-data.json as contract)  
- **data/sub_directory.json** — Add fields: availability, jobs_completed, on_time_pct, budget_accuracy_pct, avg_cost

### Frontend Changes
- **BidComparison.tsx** — Add: Sub Directory tab (bulk CSV import, search/filter, performance stats), "Add to Proposal" button on winning bid, enhanced contract preview

### Data Flow
Sub Directory → Find Subs for Trade → Send Bid Requests → Receive Bids → Compare (ranking) → Select Winning Bid → Generate Contract → Add to Proposal → Editable Preview → Download

## Deliverables
1. Backend: enhanced sub_finder.py + new bid mixin endpoints
2. Frontend: BidComparison.tsx enhancements
3. Seed: 60+ demo subs across all 16 CSI divisions for realistic demo