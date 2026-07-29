# Tasks: Bid Comparison Engine — One Per Agent

## Pre-Dispatch: Seed Files (parent does before swarm)

### captive_manufacturers.json
Write to `data/captive_manufacturers.json`:
```json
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
    },
    {
      "name": "Trane",
      "division": "Div 15 - Mechanical",
      "category": "HVAC Equipment",
      "registered_by_default": false,
      "notes": "Pricing can be registered. GC registration locks in best equipment pricing."
    }
  ]
}
```

### bid_history.json
Write to `data/bid_history.json`:
```json
{"bids": []}
```

---

## TASK A: Build `services/bid_engine.py`

**Goal:** Core bid comparison logic — pure Python, stdlib only, no external deps except urllib for AI calls.

**File:** `/opt/data/agentforce/services/bid_engine.py`

**What to build:**

```python
# Data classes (use dicts, not dataclasses — ponytail)
# CSI_DIVISIONS = list of 16 divisions with number + name + scope description
# CAPTIVES_PATH = data/captive_manufacturers.json

class BidEngine:
    def __init__(self, data_dir='data'):
        self.data_dir = data_dir
        self.captives = self._load_captives()

    def _load_captives(self) -> list
    def _save_captives(self, captives)

    def parse_bid_text(self, raw_text, project, trade, contractor, contractor_location='') -> dict
        # Uses OpenRouter AI to extract: base_price, line_items, inclusions, exclusions,
        # allowances, timeline_weeks, warranty_years
        # Falls back to regex if AI fails (extract dollar amounts, keywords)
        # Returns BidModel dict

    def parse_bid_file(self, file_path, project, trade, contractor, contractor_location='') -> dict
        # Opens PDF with pymupdf if available, else reads text
        # Calls parse_bid_text()

    def calculate_true_cost(self, bid, transport_cost=None, tax_rate=None) -> dict
        # base_price + transport + (base * tax_rate) = true_cost
        # If transport_cost is None, estimate from contractor_location zip
        # If tax_rate is None, use 6% default
        # Returns bid with true_cost filled in

    def compare_bids(self, bids) -> dict
        # Takes list of 3+ BidModel dicts for same trade
        # Returns ComparisonResult:
        #   - scope_gap_matrix: all items across all bids, True/False matrix
        #   - true_cost_ranking: sorted by true_cost ascending
        #   - best_deal + best_deal_reason
        #   - anomaly_flags: score each bid 0-1, flag >0.5
        #   - captive_warnings: check trade against captive registry
        #   - contract_ready: recommended award, gc_buys, allowances, ntp_price

    def _build_scope_matrix(self, bids) -> dict
        # Collect all unique inclusions across all bids
        # For each bid: check if each item is in their inclusions list
        # Return {items: [...], matrix: {contractor: [True/False, ...]}}

    def _detect_anomalies(self, bids) -> list
        # For each bid:
        #   avg_price = mean of all bid base_prices
        #   if bid.base_price < avg * 0.7 → score += 0.5 ("significantly below average")
        #   count missing scope items vs other bids → score += 0.1 per missing item
        #   if exclusions contain key items (crane, permits, warranty) → score += 0.2
        #   reasons = list of why score is high
        # Return [{bid, score, reasons}]

    def _check_captives(self, trade) -> list
        # Match trade against captive_manufacturers.json
        # Return warnings for each match: {manufacturer, status, action}

    def _generate_contract(self, bids, comparison) -> dict
        # Pick best deal (lowest true cost WITH all scope covered, or cheapest + add missing)
        # gc_buys = items that GC should purchase directly to avoid markup
        # allowances = from best bid or computed
        # ntp_price = base price of recommended award
        # Return contract-ready dict

    def estimate_transport(self, from_zip, to_zip='22000') -> float
        # Simple: $0.50/mile, estimate distance from zip prefix (ponytail)
        # If no zip data, return 1500.0 default

    def get_csi_division_status(self, project_bids) -> list
        # For each of 16 CSI divisions:
        #   count bids for that trade on this project
        #   status = 'complete' if >=3, 'partial' if 1-2, 'missing' if 0
        # Return list of 16 dicts: {division, name, bid_count, status}

    def update_historical(self, bid) -> None
        # Append to data/bid_history.json
        # Used for future baseline comparisons

    def get_historical_avg(self, trade) -> float
        # Read bid_history.json, filter by trade, return mean base_price
        # Return 0 if no history
```

**Constants:**
```python
CSI_DIVISIONS = [
    ("Div 01", "General Requirements"),
    ("Div 02", "Existing Conditions / Demo"),
    ("Div 03", "Concrete"),
    ("Div 04", "Masonry"),
    ("Div 05", "Metals"),
    ("Div 06", "Wood / Plastics / Composites"),
    ("Div 07", "Thermal & Moisture Protection"),
    ("Div 08", "Openings (Windows, Doors)"),
    ("Div 09", "Finishes (Flooring, Paint)"),
    ("Div 10", "Specialties"),
    ("Div 11", "Equipment"),
    ("Div 12", "Furnishings"),
    ("Div 13", "Special Construction"),
    ("Div 14", "Conveying Equipment"),
    ("Div 15", "Mechanical / Electrical / Plumbing (MEP)"),
    ("Div 16", "Fire Alarm, Security, Data, AV, Process"),
]
```

**AI Parse Prompt (sent to OpenRouter):**
```
You are a construction bid parser. Extract structured data from this subcontractor proposal.
Return ONLY valid JSON with these fields:
- base_price: float (total bid amount)
- line_items: [{description, qty, unit_cost, total}]
- inclusions: [string] (what they'll do)
- exclusions: [string] (what they won't do)
- allowances: [{item, amount, not_to_exceed}]
- timeline_weeks: int
- warranty_years: int
- notes: string

Raw text: {raw_text}
```

**Pattern reference:** Look at `/opt/data/agentforce/services/estimating.py` for the existing service pattern.

**Constraints:**
- Stdlib only (json, os, re, time, urllib.request, urllib.parse)
- OpenRouter API call via urllib — no requests library
- API key from env: `OPENROUTER_API_KEY`
- If AI fails, fallback to regex: extract dollar amounts, split on lines, keyword match for "include"/"exclude"/"allowance"/"warranty"
- ~400 lines max
- CLI test block at bottom

---

## TASK B: Build `services/bid_store.py`

**Goal:** JSON file storage for bids + captives + history.

**File:** `/opt/data/agentforce/services/bid_store.py`

**What to build:**

```python
class BidStore:
    def __init__(self, data_dir='data'):
        self.data_dir = data_dir
        self.bids_file = os.path.join(data_dir, 'bids.json')
        self.captives_file = os.path.join(data_dir, 'captive_manufacturers.json')
        self.history_file = os.path.join(data_dir, 'bid_history.json')

    def _load(self, filepath, default) -> dict
        # Load JSON file, return default if not found

    def _save(self, filepath, data) -> None
        # Write JSON with indent=2

    # BIDS
    def save_bid(self, bid: dict) -> dict
        # Generate bid ID if not set, append to bids.json, return saved bid

    def get_bids_for_project(self, project: str) -> list
        # Filter all bids by project name

    def get_bids_for_trade(self, project: str, trade: str) -> list
        # Filter by project + trade

    def get_bid(self, bid_id: str) -> dict
        # Single bid by ID

    def delete_bid(self, bid_id: str) -> bool
        # Remove from bids.json

    def list_all_bids(self) -> list
        # Return all bids

    # CAPTIVES
    def get_captives(self) -> list
        # Return captives list from captive_manufacturers.json

    def register_captive(self, name: str, project: str) -> dict
        # Mark captive as registered for a project
        # Store in bids.json or a separate registered_captives.json
        # Return updated captive entry

    def get_captive_status(self, name: str, project: str) -> dict
        # Check if captive is registered for this project

    # HISTORY
    def add_to_history(self, bid: dict) -> None
        # Append to bid_history.json

    def get_historical_bids(self, trade: str = None) -> list
        # Filter history by trade, or return all

    def get_historical_avg(self, trade: str) -> float
        # Mean of base_price for this trade
```

**Pattern reference:** Look at `/opt/data/agentforce/data/ops.json` for the JSON structure, and `/opt/data/agentforce/factory/factory_ops_mixin.py` for the _load/_save pattern.

**Constraints:**
- Stdlib only (json, os, time)
- ~200 lines max
- CLI test block at bottom
- Auto-create files if they don't exist

---

## TASK C: Build `factory/factory_bid_mixin.py`

**Goal:** Mixin class for FactoryHandler with 12 handler methods for the 12 API endpoints.

**File:** `/opt/data/agentforce/factory/factory_bid_mixin.py`

**What to build:**

```python
class BidMixin:
    # Assumes self.send_json(data, status=200) exists on FactoryHandler
    # Assumes self.read_json_body() exists for POST handlers
    # Uses BidEngine from services/bid_engine.py and BidStore from services/bid_store.py

    def _get_bid_engine(self):
        # Lazy init BidEngine + BidStore, cache on self
        if not hasattr(self, '_bid_engine'):
            import sys, os
            sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            from services.bid_engine import BidEngine
            from services.bid_store import BidStore
            self._bid_engine = BidEngine()
            self._bid_store = BidStore()
        return self._bid_engine, self._bid_store

    # ── POST /api/bids/upload ──
    def handle_bid_upload(self):
        # Read multipart form data (file upload) OR JSON with raw_text
        # If file: save temporarily, call bid_engine.parse_bid_file()
        # If JSON: call bid_engine.parse_bid_text()
        # Calculate true cost
        # Save to bid_store
        # Check captives for this trade
        # Add to history
        # Return saved BidModel

    # ── GET /api/bids/{project} ──
    def handle_bid_list(self):
        # Parse project from URL
        # Return bid_store.get_bids_for_project(project)

    # ── POST /api/bids/compare ──
    def handle_bid_compare(self):
        # Read JSON body: {project, trade}
        # Get all bids for this project+trade from store
        # If <2 bids: return error "Need at least 2 bids to compare"
        # Call bid_engine.compare_bids(bids)
        # Return ComparisonResult

    # ── GET /api/bids/csi-tracker/{project} ──
    def handle_csi_tracker(self):
        # Parse project from URL
        # Get all bids for project
        # Call bid_engine.get_csi_division_status(project_bids)
        # Return list of 16 division statuses

    # ── POST /api/bids/contract ──
    def handle_bid_contract(self):
        # Read JSON body: {project, trade, contractor}
        # Get bids, run comparison, generate contract
        # Return contract-ready dict

    # ── GET /api/captives ──
    def handle_captive_list(self):
        # Return bid_store.get_captives()

    # ── POST /api/captives/register ──
    def handle_captive_register(self):
        # Read JSON body: {name, project}
        # Call bid_store.register_captive(name, project)
        # Return updated status

    # ── GET /api/bids/history/{trade} ──
    def handle_bid_history(self):
        # Parse trade from URL (URL-decode)
        # Return bid_store.get_historical_bids(trade)

    # ── DELETE /api/bids/{bid_id} ──
    def handle_bid_delete(self):
        # Parse bid_id from URL
        # Call bid_store.delete_bid(bid_id)
        # Return {deleted: True/False}

    # ── POST /api/bids/true-cost ──
    def handle_bid_truecost(self):
        # Read JSON body: {bid_id, transport_cost, tax_rate}
        # Get bid from store
        # Recalculate true cost
        # Save updated bid
        # Return updated bid

    # ── GET /api/bids/scope-gap/{project}/{trade} ──
    def handle_scope_gap(self):
        # Parse project + trade from URL
        # Get bids, build scope matrix
        # Return scope gap matrix
```

**Pattern reference:** Look at `/opt/data/agentforce/factory/factory_accountability_mixin.py` for the exact mixin pattern (class with object base, no __init__, lazy init helpers).

**Constraints:**
- Stdlib only
- Each handler wraps in try/except, returns send_json on success, send_json with status=500 on error
- ~300 lines max
- No CLI test block needed (it's a mixin)

---

## TASK D: Build `frontend/src/pages/BidComparison.tsx`

**Goal:** React + shadcn/ui page for bid comparison.

**File:** `/opt/data/agentforce/frontend/src/pages/BidComparison.tsx`

**Props:** `{ onBack: () => void }`

**State:**
- selectedProject (string, default 'Peterson Restaurant')
- bids (array of BidModel)
- comparison (ComparisonResult or null)
- csiTracker (array of 16 division statuses)
- captives (array)
- uploading (bool)
- loading (bool)
- selectedTrade (string)
- showContract (bool)
- contractData (dict)

**useEffect on mount:**
- Fetch `/api/bids/Peterson Restaurant` (or first project)
- Fetch `/api/bids/csi-tracker/Peterson Restaurant`
- Fetch `/api/captives`

**Sections (top to bottom):**

### a) Header
- Back button, title "📊 Bid Comparison", subtitle "3 bids per trade. Real best deal, not lowest number."

### b) Project Selector
- Input or dropdown to type/select project name
- On change: refetch bids + csi tracker

### c) CSI 16-Division Tracker
- 4x4 grid of cards, one per CSI division
- Each card: division number, name, bid count badge
- Color: green border if >=3 bids, amber if 1-2, red if 0
- Click a division → filters bids to that trade, runs comparison

### d) Upload Zone
- Drag-and-drop area: "Drop bid PDF here or click to upload"
- Fields above drop: Trade (select from CSI divisions), Contractor name, Contractor location
- On upload: POST /api/bids/upload with file + metadata
- Show upload progress, then success message

### e) Bid Cards (3 side-by-side)
- One card per bid for the selected trade
- Each card: contractor name, base price (large), true cost (larger, emerald), 
- Inclusions list (green checkmarks), Exclusions list (red X marks)
- Anomaly score badge (if >0.5: red badge "SUSPICIOUS")
- Captive warnings (amber alert if applicable)

### f) Scope Gap Matrix
- Table: rows = scope items, columns = contractors
- Cell: green check (included) or red X (not included)
- Missing items highlighted with red background

### g) True Cost Ranking
- Sorted bar chart (or simple list) showing true cost per contractor
- Best deal highlighted with emerald border + "BEST DEAL" badge
- Reason text below: "Lowest true cost but missing ductwork — add $8K..."

### h) Captive Warnings Section
- If any captive warnings exist for this trade:
  - Red alert box: "⚠️ Captive Manufacturer Detected"
  - Manufacturer name, status (registered/unregistered)
  - "Register Now" button → POST /api/captives/register

### i) Contract Generation
- "Generate Contract" button → POST /api/bids/contract
- Modal showing: recommended award, GC-buys list, allowances, NTP price
- "Copy to clipboard" button for contract-ready JSON

**Styling:**
- Dark theme (bg-background), emerald accents for best deal/on-track, red for overdue/anomaly, zinc borders
- Use same card pattern as IntegrationsSettings.tsx
- Use Badge component for status indicators
- Use Progress component for completion percentages

**Available shadcn/ui components:** Card, Button, Badge, Input, Progress, Textarea, Dialog, Tabs, Select

**Available lucide-react icons:** ArrowRight, ArrowLeft, Check, Sparkles, Save, LayoutDashboard, Mail, FileText, Brain, Key, CheckCircle2, AlertTriangle, Clock, User, ShieldCheck, FileCompare, TrendingDown, Upload, Building2, MapPin, DollarSign

**Constraints:**
- ~600 lines max
- All API calls use relative `/api/` paths (Vite proxy handles)
- No external deps beyond what's already in package.json

---

## Post-Dispatch: Parent Patches

### factory_server.py (parent does after swarm returns)

1. **Import** (after line ~35):
```python
from factory.factory_bid_mixin import BidMixin
```

2. **Class MRO** — add `BidMixin` to FactoryHandler parent list

3. **GET routes** (before the fallthrough else):
```python
elif self.path.startswith('/api/bids/csi-tracker/'):
    self.handle_csi_tracker()
elif self.path.startswith('/api/bids/scope-gap/'):
    self.handle_scope_gap()
elif self.path.startswith('/api/bids/history/'):
    self.handle_bid_history()
elif self.path.startswith('/api/bids/') and self.path != '/api/bids/upload' and self.path != '/api/bids/compare' and self.path != '/api/bids/contract' and self.path != '/api/bids/true-cost':
    # Check if it's a DELETE
    self.handle_bid_list()
elif self.path == '/api/captives':
    self.handle_captive_list()
```

4. **POST routes** (after accountability routes):
```python
elif self.path == '/api/bids/upload':
    self.handle_bid_upload()
elif self.path == '/api/bids/compare':
    self.handle_bid_compare()
elif self.path == '/api/bids/contract':
    self.handle_bid_contract()
elif self.path == '/api/bids/true-cost':
    self.handle_bid_truecost()
elif self.path == '/api/captives/register':
    self.handle_captive_register()
elif self.path == '/api/bids/delete':
    self.handle_bid_delete()
```

### App.tsx (parent does after swarm returns)

1. Import: `import BidComparison from "./pages/BidComparison";`
2. Import icon: Add `FileCompare` to lucide-react imports
3. Route: `{page === "bids" && <BidComparison onBack={() => setPage("hero")} />}`
4. HeroPage: Add `onBids` prop + 7th button with FileCompare icon + "Bid Compare" label
5. App component: `onBids={() => setPage("bids")}`
6. Update page type to include `"bids"`

### Seed Demo Data (parent does after patches)

3 bids for "Peterson Restaurant" Div 15 Mechanical:

| Contractor | Location | Base Price | Inclusions | Exclusions | Transport | True Cost |
|-----------|----------|-------------|------------|------------|-----------|-----------|
| ABC Mechanical | Philadelphia, PA 19101 | $52,000 | HVAC, Ductwork, Thermostat wiring | Crane, Permits, Electrical service | $2,200 | $57,320 |
| XYZ Mechanical | Allentown, PA 18101 | $30,000 | HVAC unit only | Ductwork, Crane, Permits, Warranty, Electrical | $1,800 | $33,600 |
| DEF Mechanical | Reston, VA 20190 | $43,000 | HVAC, Ductwork, Crane rental, Permits, Thermostat, Warranty | Electrical service to unit | $1,350 | $46,958 |

Captive warning: Bowers (BMS/Controls) — unregistered for this job.

Expected comparison result:
- **BEST DEAL:** DEF Mechanical at $43,000 — covers most scope, local (low transport)
- **ANOMALY:** XYZ Mechanical (score 0.75) — 42% below average, missing ductwork + crane + warranty
- **GC BUYS:** Crane rental separately (saves $2K markup vs ABC's embedded cost)
- **NTP PRICE:** $43,000

---

## Verification Checklist (parent runs after everything)

- [ ] `python3 -c "from services.bid_engine import BidEngine; print('OK')"`
- [ ] `python3 -c "from services.bid_store import BidStore; print('OK')"`
- [ ] `python3 -c "from factory.factory_bid_mixin import BidMixin; print('OK')"`
- [ ] `curl -s localhost:3100/api/captives | python3 -m json.tool` → shows 3 captives
- [ ] `curl -s localhost:3100/api/bids/csi-tracker/Peterson\ Restaurant | python3 -m json.tool` → 16 divisions
- [ ] `curl -s -X POST localhost:3100/api/bids/compare -H 'Content-Type: application/json' -d '{"project":"Peterson Restaurant","trade":"Div 15 - Mechanical"}' | python3 -m json.tool` → comparison result
- [ ] `cd frontend && npx vite build` → no errors
- [ ] Browser: navigate to app, click "Bid Compare" → page renders with 3 bid cards, scope gap matrix, true cost ranking, captive warning, contract generation
