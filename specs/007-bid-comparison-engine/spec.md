# Spec: Construction Bid Comparison Engine

## Problem Statement

Every construction job needs 3 bids per trade across 16 CSI divisions. GCs currently compare bids manually in Excel — staring at sticker prices, missing hidden exclusions, forgetting to register with captive manufacturers, and signing sub contracts that cost them $20K+ in hidden markup. The cheapest bid is rarely the cheapest delivered.

## Goal

Build a Bid Comparison Engine inside ProBot that ingests subcontractor proposals (PDF/DOCX), extracts structured data using AI, normalizes costs across geography/tax/equipment, detects captive manufacturers, and generates contract-ready output with the real best deal highlighted. This is the feature that proves "Quantify Loss" from the ProBot Method.

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    PROBOT BID ENGINE                         │
│                                                             │
│  ┌──────────┐   ┌──────────┐   ┌──────────────────────┐    │
│  │ PDF/DOCX  │──▶│ AI Parse │──▶│ Structured Bid Model │    │
│  │ Upload   │   │(OpenRouter)│  │ (JSON)               │    │
│  └──────────┘   └──────────┘   └──────────────────────┘    │
│                                       │                     │
│                    ┌──────────────────┐                     │
│                    │ Comparison Engine│                     │
│                    │ - Scope Gap Matrix│                    │
│                    │ - True Cost Calc  │                    │
│                    │ - Anomaly Score   │                    │
│                    │ - Captive Detect  │                    │
│                    └──────────────────┘                     │
│                           │                                 │
│              ┌────────────┼────────────┐                    │
│              ▼            ▼            ▼                     │
│  ┌────────────┐  ┌──────────────┐  ┌─────────────┐          │
│  │ CSI 16-Div │  │ Contract Gen │  │ Frontend UI │          │
│  │ Tracker    │  │ (NTP-ready)  │  │ (React page)│          │
│  └────────────┘  └──────────────┘  └─────────────┘          │
│                                                             │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ Captive Manufacturer Registry (JSON, growing)        │   │
│  │ Bowers, CaptiveAire, ... + registered/unregistered    │   │
│  └──────────────────────────────────────────────────────┘   │
│                                                             │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ Historical Bid Baseline (JSON, per-trade averages)   │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

## Deliverables

### Backend (Python, stdlib-only, ponytail mode)

| File | What It Contains | Lines (est) |
|------|-----------------|-------------|
| `services/bid_engine.py` | Core engine: BidModel dataclass, parse_bid_pdf(), compare_bids(), normalize_costs(), detect_captives(), generate_contract(), scope_gap_matrix() | ~400 |
| `services/bid_store.py` | JSON storage: save_bid(), get_bids_for_project(), get_bids_for_trade(), save_captive(), get_captives(), update_captive_status(), get_historical_avg() | ~200 |
| `data/captive_manufacturers.json` | Initial captive registry: Bowers (mechanical/BMS), CaptiveAire (restaurant hood systems), with fields: name, division, category, registered_by_default, notes | ~50 |
| `data/bid_history.json` | Empty seed — fills as bids are stored | ~5 |
| `factory/factory_bid_mixin.py` | Mixin with 12 methods for FactoryHandler: handle_bid_upload, handle_bid_compare, handle_bid_list, handle_captive_list, handle_captive_register, handle_csi_tracker, handle_bid_contract, handle_bid_anomaly, handle_bid_truecost, handle_bid_scope_gap, handle_bid_history, handle_bid_delete | ~300 |
| `factory_server.py` (patch) | Wire mixin + 12 API routes (4 GET, 8 POST) | ~80 lines added |

### Frontend (React + shadcn/ui, dark theme, emerald/zinc)

| File | What It Contains | Lines (est) |
|------|-----------------|-------------|
| `frontend/src/pages/BidComparison.tsx` | Full page: upload zone, CSI 16-division tracker grid, 3-bid side-by-side comparison, scope gap matrix, true cost calculator, anomaly score, captive warnings, contract generation button | ~600 |
| `frontend/src/App.tsx` (patch) | Import + route + hero button (FileCompare icon, "Bid Compare" label) | ~15 lines added |

### Spec/Config

| File | What It Contains |
|------|-----------------|
| `specs/007-bid-comparison-engine/plan.md` | Agent dispatch table |
| `specs/007-bid-comparison-engine/tasks.md` | One task per agent |

## Data Contracts

### BidModel (JSON structure for each parsed bid)

```python
{
    "id": "bid-001",
    "project": "Peterson Restaurant",
    "trade": "Div 15 - Mechanical",
    "contractor": "ABC Mechanical",
    "contractor_location": "Philadelphia, PA 19101",
    "base_price": 52000.00,
    "line_items": [
        {"description": "Rooftop HVAC unit", "qty": 1, "unit_cost": 18000.00, "total": 18000.00},
        {"description": "Ductwork installation", "qty": 1, "unit_cost": 12000.00, "total": 12000.00},
    ],
    "inclusions": ["HVAC equipment", "Ductwork", "Thermostat wiring"],
    "exclusions": ["Crane rental", "Permits", "Electrical service to unit"],
    "allowances": [{"item": "Crane", "amount": 5000.00, "not_to_exceed": true}],
    "timeline_weeks": 4,
    "warranty_years": 1,
    "transport_cost": 2200.00,  # calculated from zip-to-zip
    "tax_rate": 0.06,  # PA state sales tax
    "true_cost": 54200.00,  # base + transport + tax
    "captive_warnings": ["Bowers - register job before ordering"],
    "anomaly_score": 0.0,  # 0=normal, 1=suspicious. Calculated
    "anomaly_reasons": [],  # why score is high
    "uploaded_at": "2026-07-29T10:00:00Z",
    "parsed_by": "openrouter/ai-model"
}
```

### ComparisonResult (output of compare_bids())

```python
{
    "project": "Peterson Restaurant",
    "trade": "Div 15 - Mechanical",
    "bid_count": 3,
    "bids": [BidModel, BidModel, BidModel],
    "scope_gap_matrix": {
        "items": ["HVAC equipment", "Ductwork", "Crane rental", "Permits", "Thermostat wiring"],
        "matrix": {
            "ABC Mechanical": [True, True, False, False, True],
            "XYZ Mechanical": [True, False, False, False, False],  # missing ductwork!
            "DEF Mechanical": [True, True, True, True, True],
        }
    },
    "true_cost_ranking": [
        {"contractor": "XYZ Mechanical", "true_cost": 30150, "rank": 1},
        {"contractor": "DEF Mechanical", "true_cost": 45350, "rank": 2},
        {"contractor": "ABC Mechanical", "true_cost": 54200, "rank": 3},
    ],
    "best_deal": "XYZ Mechanical",
    "best_deal_reason": "Lowest true cost but missing ductwork — add $8K for separate ductwork sub = $38,150 still cheapest",
    "captive_warnings": [
        {"manufacturer": "Bowers", "division": "Div 15", "status": "unregistered", "action": "Register job immediately to lock best price"}
    ],
    "anomaly_flags": [
        {"bid": "XYZ Mechanical", "score": 0.75, "reason": "Missing 2 scope items vs other bids. Price 42% below average. Likely excluded crane + permits."}
    ],
    "contract_ready": {
        "recommended_award": "DEF Mechanical at $43,000 base",
        "gc_buys": ["Crane rental (saves $2K markup)"],
        "allowances": [{"item": "Crane", "amount": 5000, "not_to_exceed": true}],
        "ntp_price": 43000,
    }
}
```

### CaptiveManufacturer (JSON config)

```python
{
    "captives": [
        {
            "name": "Bowers",
            "division": "Div 15 - Mechanical",
            "category": "BMS / Controls",
            "registered_by_default": false,
            "notes": "First contact wins. GC must register job before any sub calls. Price fixed at source."
        },
        {
            "name": "CaptiveAire",
            "division": "Div 15 - Mechanical",
            "category": "Restaurant Hood Systems",
            "registered_by_default": false,
            "notes": "First to register gets best price. GC should register before hood sub calls."
        }
    ]
}
```

## API Endpoints

| Method | Path | What It Does |
|--------|------|-------------|
| POST | `/api/bids/upload` | Upload a bid PDF/DOCX → AI parse → store → return BidModel |
| GET | `/api/bids/{project}` | List all bids for a project, grouped by trade |
| GET | `/api/bids/{project}/{trade}` | Get all bids for specific trade on a project |
| POST | `/api/bids/compare` | Body: {project, trade} → returns ComparisonResult |
| GET | `/api/bids/csi-tracker/{project}` | Returns 16-division grid showing bid counts per trade |
| POST | `/api/bids/contract` | Body: {project, trade, contractor} → generates contract-ready JSON |
| GET | `/api/captives` | List all captive manufacturers from registry |
| POST | `/api/captives/register` | Body: {name, project} → marks captive as registered for project |
| GET | `/api/bids/history/{trade}` | Returns historical bid averages for a trade |
| DELETE | `/api/bids/{bid_id}` | Delete a bid |
| POST | `/api/bids/true-cost` | Body: {bid_id, transport_cost, tax_rate} → recalculate true cost |
| GET | `/api/bids/scope-gap/{project}/{trade}` | Returns scope gap matrix for a trade |

## Non-Goals

- NOT building OCR from scratch — using OpenRouter AI to parse PDFs (text extraction via pymupdf if available, raw text send to AI)
- NOT building a full contract management system — just generating contract-ready JSON output
- NOT integrating with DocuSign or e-signature platforms (Phase 2)
- NOT replacing the estimating engine — complementing it with bid comparison
- NOT storing actual PDF files — parsing them and storing structured data only

## Success Criteria

- [ ] Can upload 3 PDF bids for same trade → get side-by-side comparison in <30 seconds
- [ ] Scope gap matrix shows which bid is missing what
- [ ] True cost calculator factors transport + tax + equipment markup
- [ ] Captive manufacturer warnings fire when relevant trade is detected
- [ ] CSI 16-division tracker shows which trades have 3 bids (green) vs <3 (red)
- [ ] Contract-ready output includes recommended award, GC-buys list, allowances, NTP price
- [ ] Anomaly score flags suspiciously low bids with explanation
- [ ] Frontend page is accessible from hero with "Bid Compare" button
- [ ] All endpoints return valid JSON and handle errors gracefully
- [ ] Zero new pip dependencies — stdlib + existing OpenRouter integration only
