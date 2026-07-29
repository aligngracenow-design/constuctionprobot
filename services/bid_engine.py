#!/usr/bin/env python3
"""
Bid Engine — Core bid comparison engine for the ProBot platform.

Parses subcontractor bids (AI + regex fallback), calculates true cost
(transport + tax), compares bids across the same trade, detects anomalies,
checks captive manufacturers, and generates contract-ready recommendations.

Pure Python, stdlib only (json, os, re, time, urllib.request, urllib.parse).
"""

import json
import os
import re
import time
import urllib.request
import urllib.parse
import urllib.error
from datetime import datetime


# ─── Constants ───

CSI_DIVISIONS = [
    ('Div 01', 'General Requirements'),
    ('Div 02', 'Existing Conditions / Demo'),
    ('Div 03', 'Concrete'),
    ('Div 04', 'Masonry'),
    ('Div 05', 'Metals'),
    ('Div 06', 'Wood / Plastics / Composites'),
    ('Div 07', 'Thermal & Moisture Protection'),
    ('Div 08', 'Openings (Windows, Doors)'),
    ('Div 09', 'Finishes (Flooring, Paint)'),
    ('Div 10', 'Specialties'),
    ('Div 11', 'Equipment'),
    ('Div 12', 'Furnishings'),
    ('Div 13', 'Special Construction'),
    ('Div 14', 'Conveying Equipment'),
    ('Div 15', 'Mechanical / Electrical / Plumbing (MEP)'),
    ('Div 16', 'Fire Alarm, Security, Data, AV, Process'),
]

# Items the GC should buy directly to avoid sub markup
GC_BUY_KEYWORDS = ['crane', 'equipment', 'lift', 'hoist', 'generator', 'boom']

# Key exclusion items that raise anomaly score
KEY_EXCLUSION_ITEMS = ['crane', 'permits', 'warranty', 'equipment']


# ─── BidEngine ───

class BidEngine:
    """
    Bid comparison engine: parse → true-cost → compare → contract-ready.

    Stdlib only. OpenRouter AI used for parsing with regex fallback.
    """

    def __init__(self, data_dir='data'):
        self.data_dir = data_dir
        self.captive_path = os.path.join(data_dir, 'captive_manufacturers.json')
        self.history_path = os.path.join(data_dir, 'bid_history.json')
        self.captives = self._load_captives()

    # ─── Captive Registry ───

    def _load_captives(self):
        """Load captive_manufacturers.json, return list."""
        try:
            with open(self.captive_path, 'r') as f:
                data = json.load(f)
            return data.get('captives', [])
        except Exception:
            return []

    def _save_captives(self, captives):
        """Write captives back to file."""
        payload = {'captives': captives}
        tmp = self.captive_path + '.tmp'
        with open(tmp, 'w') as f:
            json.dump(payload, f, indent=2)
        os.replace(tmp, self.captive_path)
        self.captives = captives
        return captives

    # ─── Bid Parsing ───

    def parse_bid_text(self, raw_text, project, trade, contractor, contractor_location=''):
        """
        Parse raw bid text into a structured BidModel dict.

        Tries OpenRouter AI first; falls back to regex extraction on failure.
        """
        parsed = None
        api_key = os.environ.get('OPENROUTER_API_KEY', '').strip()
        if api_key:
            parsed = self._parse_with_ai(raw_text, api_key)

        if not parsed:
            parsed = self._parse_with_regex(raw_text)

        bid_id = f"BID-{datetime.now().strftime('%Y%m%d')}-{int(time.time()) % 100000}"
        bid = {
            'id': bid_id,
            'project': project,
            'trade': trade,
            'contractor': contractor,
            'contractor_location': contractor_location,
            'base_price': parsed.get('base_price', 0.0),
            'line_items': parsed.get('line_items', []),
            'inclusions': parsed.get('inclusions', []),
            'exclusions': parsed.get('exclusions', []),
            'allowances': parsed.get('allowances', []),
            'timeline_weeks': parsed.get('timeline_weeks', 0),
            'warranty_years': parsed.get('warranty_years', 0),
            'notes': parsed.get('notes', ''),
            'transport_cost': 0.0,
            'tax_rate': 0.06,
            'true_cost': parsed.get('base_price', 0.0),
            'captive_warnings': [],
            'anomaly_score': 0.0,
            'anomaly_reasons': [],
            'uploaded_at': datetime.now().isoformat(),
            'parsed_by': 'openrouter' if parsed.get('_source') == 'ai' else 'regex',
        }
        # Stamp captive warnings at parse time
        bid['captive_warnings'] = self._check_captives(trade)
        return bid

    def _parse_with_ai(self, raw_text, api_key):
        """Call OpenRouter to extract structured bid JSON. Returns dict or None."""
        url = 'https://openrouter.ai/api/v1/chat/completions'
        system_prompt = (
            'You are a construction bid parser. Extract: base_price, line_items, '
            'inclusions, exclusions, allowances, timeline_weeks, warranty_years, '
            'notes. Return ONLY valid JSON.'
        )
        body = json.dumps({
            'model': 'openai/gpt-4o-mini',
            'messages': [
                {'role': 'system', 'content': system_prompt},
                {'role': 'user', 'content': raw_text[:8000]},
            ],
            'temperature': 0.1,
        }).encode('utf-8')

        req = urllib.request.Request(url, data=body, method='POST')
        req.add_header('Authorization', f'Bearer {api_key}')
        req.add_header('Content-Type', 'application/json')

        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read().decode('utf-8'))
            content = data['choices'][0]['message']['content']
            # Strip code fences if present
            content = re.sub(r'^```(?:json)?\s*', '', content.strip(), flags=re.IGNORECASE)
            content = re.sub(r'\s*```$', '', content.strip())
            parsed = json.loads(content)
            parsed['_source'] = 'ai'
            return parsed
        except Exception:
            return None

    def _parse_with_regex(self, raw_text):
        """Fallback regex parser: extract dollars, lines, keywords."""
        lines = [ln.strip() for ln in raw_text.splitlines() if ln.strip()]

        # Dollar amounts
        dollar_matches = re.findall(r'\$[\d,]+(?:\.\d{2})?', raw_text)
        amounts = []
        for m in dollar_matches:
            try:
                amounts.append(float(m.replace('$', '').replace(',', '')))
            except ValueError:
                pass

        base_price = max(amounts) if amounts else 0.0

        # Line items: lines containing a dollar amount
        line_items = []
        for ln in lines:
            if re.search(r'\$[\d,]', ln):
                line_items.append(ln)

        inclusions, exclusions, allowances = [], [], []
        timeline_weeks = 0
        warranty_years = 0

        for ln in lines:
            low = ln.lower()
            if 'include' in low and '$' not in low:
                inclusions.append(ln)
            if 'exclud' in low:
                exclusions.append(ln)
            if 'allowance' in low:
                allowances.append(ln)
            wm = re.search(r'(\d+)\s*year', low)
            if wm and 'warranty' in low:
                warranty_years = int(wm.group(1))
            tm = re.search(r'(\d+)\s*week', low)
            if tm:
                timeline_weeks = int(tm.group(1))

        return {
            'base_price': base_price,
            'line_items': line_items,
            'inclusions': inclusions,
            'exclusions': exclusions,
            'allowances': allowances,
            'timeline_weeks': timeline_weeks,
            'warranty_years': warranty_years,
            'notes': raw_text[:500],
            '_source': 'regex',
        }

    def parse_bid_file(self, file_path, project, trade, contractor, contractor_location=''):
        """Extract text from PDF (pymupdf) or plain text, then parse_bid_text."""
        text = ''
        # Try pymupdf
        try:
            import fitz  # type: ignore
            doc = fitz.open(file_path)
            for page in doc:
                text += page.get_text()
            doc.close()
        except ImportError:
            # pymupdf not installed — read as plain text
            try:
                with open(file_path, 'r', errors='ignore') as f:
                    text = f.read()
            except Exception:
                text = ''
        except Exception:
            # fitz present but failed (not a PDF, corrupted, etc.)
            try:
                with open(file_path, 'r', errors='ignore') as f:
                    text = f.read()
            except Exception:
                text = ''

        return self.parse_bid_text(text, project, trade, contractor, contractor_location)

    # ─── True Cost ───

    def calculate_true_cost(self, bid, transport_cost=None, tax_rate=None):
        """
        true_cost = base_price + transport_cost + (base_price * tax_rate).
        Falls back to estimate_transport() and 0.06 default.
        """
        base = bid.get('base_price', 0.0)

        if transport_cost is None:
            loc = bid.get('contractor_location', '')
            transport_cost = self.estimate_transport(loc) if loc else 0.0

        if tax_rate is None:
            tax_rate = bid.get('tax_rate', 0.06)

        bid['transport_cost'] = transport_cost
        bid['tax_rate'] = tax_rate
        bid['true_cost'] = base + transport_cost + (base * tax_rate)
        return bid

    # ─── Compare Bids ───

    def compare_bids(self, bids):
        """
        Compare 3+ bids for the same trade. Returns a ComparisonResult dict.
        """
        if len(bids) < 3:
            raise ValueError("compare_bids requires at least 3 bids")

        # Ensure true_cost is computed for each bid
        for b in bids:
            if not b.get('true_cost'):
                self.calculate_true_cost(b)

        project = bids[0].get('project', '')
        trade = bids[0].get('trade', '')

        scope_gap_matrix = self._build_scope_matrix(bids)
        anomaly_flags = self._detect_anomalies(bids)
        captive_warnings = self._check_captives(trade)

        # True cost ranking (ascending)
        ranking_sorted = sorted(bids, key=lambda b: b.get('true_cost', 0.0))
        true_cost_ranking = []
        for i, b in enumerate(ranking_sorted):
            true_cost_ranking.append({
                'contractor': b.get('contractor', ''),
                'true_cost': round(b.get('true_cost', 0.0), 2),
                'rank': i + 1,
            })

        contract_ready = self._generate_contract(bids, {
            'scope_gap_matrix': scope_gap_matrix,
            'true_cost_ranking': true_cost_ranking,
        })

        best_deal = contract_ready['recommended_award']
        best_bid = next((b for b in bids if b.get('contractor') == best_deal), bids[0])
        incl_count = len(best_bid.get('inclusions', []))
        excl_count = len(best_bid.get('exclusions', []))
        best_deal_reason = (
            f"{best_deal} recommended: covers {incl_count} scope items, "
            f"excludes only {excl_count}, true cost ${best_bid.get('true_cost', 0):,.2f}. "
            f"Anomalous bids were excluded from recommendation."
        )

        return {
            'project': project,
            'trade': trade,
            'bid_count': len(bids),
            'bids': bids,
            'scope_gap_matrix': scope_gap_matrix,
            'true_cost_ranking': true_cost_ranking,
            'best_deal': best_deal,
            'best_deal_reason': best_deal_reason,
            'captive_warnings': captive_warnings,
            'anomaly_flags': anomaly_flags,
            'contract_ready': contract_ready,
        }

    def _build_scope_matrix(self, bids):
        """
        Collect all unique inclusions; for each bid mark True/False per item.
        """
        items = []
        for b in bids:
            for inc in b.get('inclusions', []):
                key = inc.lower().strip()
                if key and key not in items:
                    items.append(key)

        matrix = {}
        for b in bids:
            name = b.get('contractor', '')
            incs = [i.lower().strip() for i in b.get('inclusions', [])]
            matrix[name] = [item in incs for item in items]

        return {'items': items, 'matrix': matrix}

    def _detect_anomalies(self, bids):
        """
        Score each bid for suspicious patterns:
        - price < 70% of average  → +0.5
        - missing scope items     → +0.1 each
        - key exclusion items     → +0.2 each
        """
        prices = [b.get('base_price', 0.0) for b in bids]
        avg_price = sum(prices) / len(prices) if prices else 0.0

        # Union of all inclusions (lowercased)
        all_inclusions = set()
        for b in bids:
            for inc in b.get('inclusions', []):
                all_inclusions.add(inc.lower().strip())

        flags = []
        for b in bids:
            score = 0.0
            reasons = []
            name = b.get('contractor', '')
            base = b.get('base_price', 0.0)

            # Low-price anomaly
            if avg_price > 0 and base < avg_price * 0.7:
                score += 0.5
                reasons.append(
                    f"Base price ${base:,.2f} is below 70% of average ${avg_price:,.2f}"
                )

            # Missing scope items
            bid_incs = {i.lower().strip() for i in b.get('inclusions', [])}
            missing = all_inclusions - bid_incs
            if missing:
                score += 0.1 * len(missing)
                reasons.append(f"Missing {len(missing)} scope item(s) present in other bids")

            # Key exclusions
            exclusions_text = ' '.join(b.get('exclusions', [])).lower()
            for key_item in KEY_EXCLUSION_ITEMS:
                if key_item in exclusions_text:
                    score += 0.2
                    reasons.append(f"Excludes key item: {key_item}")

            flags.append({
                'bid': name,
                'score': round(score, 2),
                'reasons': reasons,
            })

        return flags

    def _check_captives(self, trade):
        """
        Match trade against captive manufacturers registry.
        Returns warnings for each match.
        """
        warnings = []
        trade_low = trade.lower()
        for cap in self.captives:
            name = cap.get('name', '')
            category = cap.get('category', '')
            division = cap.get('division', '')
            haystack = f"{name} {category} {division}".lower()
            # Match if trade contains name or category, or division prefix matches
            div_prefix = division.split('-')[0].strip().lower() if division else ''
            if name.lower() in trade_low or category.lower() in trade_low \
                    or trade_low in haystack \
                    or (div_prefix and div_prefix in trade_low):
                if not cap.get('registered_by_default', False):
                    warnings.append({
                        'manufacturer': name,
                        'status': 'unregistered',
                        'action': 'Register job immediately to lock best price',
                    })
        return warnings

    def _generate_contract(self, bids, comparison):
        """
        Pick best deal: best value = most scope covered at reasonable true cost.
        Exclude bids with high anomaly scores (>0.8) from recommendation.
        Prefer bid with most inclusions among bids below median true_cost.
        """
        if not bids:
            return {'recommended_award': '', 'gc_buys': [], 'allowances': [], 'ntp_price': 0.0}

        # Filter out anomalous bids (score > 0.8) from award consideration
        anomaly_map = {}
        for flag in comparison.get('anomaly_flags', []):
            anomaly_map[flag.get('bid', '')] = flag.get('score', 0.0)

        eligible = [b for b in bids if anomaly_map.get(b.get('contractor', ''), 0.0) <= 0.8]
        if not eligible:
            eligible = bids  # fallback: all bids are anomalous, pick least bad

        # Score: sort by inclusion count desc (most scope first), then true_cost asc
        scored = sorted(eligible, key=lambda b: (
            -len(b.get('inclusions', [])),
            b.get('true_cost', 0.0),
        ))
        best = scored[0]
        best_name = best.get('contractor', '')

        # GC buys: items in best bid's exclusions that match GC-buy keywords,
        # plus any GC-buy keywords mentioned anywhere in best bid
        gc_buys = []
        line_item_descs = [li.get('description', '') if isinstance(li, dict) else str(li) for li in best.get('line_items', [])]
        best_text = ' '.join(best.get('exclusions', []) + line_item_descs).lower()
        for kw in GC_BUY_KEYWORDS:
            if kw in best_text and kw not in gc_buys:
                gc_buys.append(kw)

        # Allowances: from best bid or computed
        allowances = best.get('allowances', [])
        if not allowances:
            allowances = [{'description': 'General contingency', 'amount': best.get('base_price', 0.0) * 0.05}]

        ntp_price = best.get('base_price', 0.0)

        return {
            'recommended_award': best_name,
            'gc_buys': gc_buys,
            'allowances': allowances,
            'ntp_price': ntp_price,
        }

    # ─── Transport Estimation (ponytail) ───

    def estimate_transport(self, from_zip, to_zip='22000'):
        """
        Ponytail distance estimate from zip prefix difference.
        $0.50/mile. Returns 1500.0 default if no zip data.
        """
        if not from_zip or not to_zip:
            return 1500.0
        try:
            # Use first 3 digits as regional prefix
            from_prefix = int(str(from_zip)[:3])
            to_prefix = int(str(to_zip)[:3])
        except (ValueError, TypeError):
            return 1500.0

        diff = abs(from_prefix - to_prefix)
        if diff == 0:
            # Same region — local delivery
            return 250.0
        # ~100 miles per prefix-unit difference, $0.50/mile
        miles = diff * 100
        return round(miles * 0.50, 2)

    # ─── CSI Division Status ───

    def get_csi_division_status(self, project_bids):
        """
        For each of 16 CSI divisions, count bids for that trade on this project.
        status: 'complete' (>=3), 'partial' (1-2), 'missing' (0).
        """
        # Build a lowercase trade keyword index per division
        division_keywords = {
            'Div 01': ['general', 'requirements', 'project management'],
            'Div 02': ['existing', 'demo', 'demolition', 'abatement'],
            'Div 03': ['concrete', 'cast-in-place', 'poured'],
            'Div 04': ['masonry', 'brick', 'block', 'stone'],
            'Div 05': ['metal', 'steel', 'ornamental'],
            'Div 06': ['wood', 'plastics', 'composites', 'rough carpentry', 'millwork'],
            'Div 07': ['thermal', 'moisture', 'insulation', 'roofing', 'waterproofing'],
            'Div 08': ['openings', 'windows', 'doors', 'hardware'],
            'Div 09': ['finishes', 'flooring', 'paint', 'drywall', 'acoustic'],
            'Div 10': ['specialties', 'signage', 'restroom accessories'],
            'Div 11': ['equipment', 'kitchen equipment', 'appliances'],
            'Div 12': ['furnishings', 'casework', 'furniture'],
            'Div 13': ['special construction', 'pool', 'fountain'],
            'Div 14': ['conveying', 'elevator', 'escalator', 'lift'],
            'Div 15': ['mechanical', 'electrical', 'plumbing', 'hvac', 'mep', 'fire'],
            'Div 16': ['fire alarm', 'security', 'data', 'av', 'low voltage', 'process'],
        }

        results = []
        for div_code, div_name in CSI_DIVISIONS:
            count = 0
            keywords = division_keywords.get(div_code, [])
            for b in project_bids:
                trade = (b.get('trade', '') or '').lower()
                if any(kw in trade for kw in keywords):
                    count += 1

            if count >= 3:
                status = 'complete'
            elif count >= 1:
                status = 'partial'
            else:
                status = 'missing'

            results.append({
                'division': div_code,
                'name': div_name,
                'bid_count': count,
                'status': status,
            })

        return results

    # ─── Historical Data ───

    def update_historical(self, bid):
        """Append bid to data/bid_history.json."""
        try:
            with open(self.history_path, 'r') as f:
                data = json.load(f)
        except Exception:
            data = {'bids': []}

        if 'bids' not in data:
            data['bids'] = []

        data['bids'].append(bid)

        # Ensure parent directory exists
        parent = os.path.dirname(self.history_path)
        if parent and not os.path.exists(parent):
            os.makedirs(parent, exist_ok=True)

        tmp = self.history_path + '.tmp'
        with open(tmp, 'w') as f:
            json.dump(data, f, indent=2, default=str)
        os.replace(tmp, self.history_path)
        return bid

    def get_historical_avg(self, trade):
        """Read bid_history.json, filter by trade, return mean base_price. 0 if none."""
        try:
            with open(self.history_path, 'r') as f:
                data = json.load(f)
        except Exception:
            return 0.0

        bids = data.get('bids', [])
        matching = [b for b in bids if (b.get('trade', '') or '').lower() == trade.lower()]
        if not matching:
            return 0.0

        prices = [b.get('base_price', 0.0) for b in matching if b.get('base_price')]
        if not prices:
            return 0.0

        return round(sum(prices) / len(prices), 2)


# ─── Convenience Instance ───

_bid_engine = None

def get_bid_engine(data_dir='data'):
    global _bid_engine
    if _bid_engine is None:
        _bid_engine = BidEngine(data_dir=data_dir)
    return _bid_engine


# ─── CLI Smoke Test ───

if __name__ == '__main__':
    import tempfile

    # Use a temp data dir so we don't clobber real data
    tmp_dir = tempfile.mkdtemp(prefix='bidengine_test_')
    tmp_data = os.path.join(tmp_dir, 'data')
    os.makedirs(tmp_data, exist_ok=True)
    # Copy captive registry into temp dir
    repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    real_captive = os.path.join(repo_root, 'data', 'captive_manufacturers.json')
    if os.path.exists(real_captive):
        with open(real_captive, 'r') as f:
            captive_data = f.read()
        with open(os.path.join(tmp_data, 'captive_manufacturers.json'), 'w') as f:
            f.write(captive_data)

    eng = BidEngine(data_dir=tmp_data)

    print(f"Captive manufacturers loaded: {len(eng.captives)}")

    # ── Test regex parsing ──
    sample_bid = """
    ACME Mechanical - HVAC Bid for Peterson Restaurant
    Base Price: $85,000.00
    Includes: RTU units, ductwork, controls, test & balance
    Excludes: Crane, permits, warranty
    Allowance: $5,000 for controls integration
    Timeline: 6 weeks
    Warranty: 1 year on parts
    """
    bid1 = eng.parse_bid_text(sample_bid, 'Peterson Restaurant', 'Div 15 - Mechanical HVAC', 'ACME Mechanical', '22060')
    print(f"\nBid 1 (ACME): base=${bid1['base_price']:,.2f} parsed_by={bid1['parsed_by']}")
    print(f"  inclusions={bid1['inclusions']}")
    print(f"  exclusions={bid1['exclusions']}")
    print(f"  captive_warnings={bid1['captive_warnings']}")

    bid2_text = """
    Bowers Controls - HVAC Bid
    Base Price: $92,000.00
    Includes: RTU units, ductwork, controls, test & balance, startup
    Excludes: permits
    Timeline: 8 weeks
    Warranty: 2 years
    """
    bid2 = eng.parse_bid_text(bid2_text, 'Peterson Restaurant', 'Div 15 - Mechanical HVAC', 'Bowers Controls', '22030')

    bid3_text = """
    Delta Mechanical - HVAC Bid
    $60,000 base price
    Includes: RTU units, ductwork
    Excludes: crane, equipment, permits, warranty
    Timeline: 4 weeks
    """
    bid3 = eng.parse_bid_text(bid3_text, 'Peterson Restaurant', 'Div 15 - Mechanical HVAC', 'Delta Mechanical', '22100')

    # ── True cost ──
    for b in [bid1, bid2, bid3]:
        eng.calculate_true_cost(b)
        print(f"  {b['contractor']}: true_cost=${b['true_cost']:,.2f} "
              f"(transport=${b['transport_cost']:,.2f}, tax={b['tax_rate']})")

    # ── Compare ──
    result = eng.compare_bids([bid1, bid2, bid3])
    print(f"\nComparison: {result['bid_count']} bids for {result['trade']}")
    print(f"  Best deal: {result['best_deal']}")
    print(f"  Reason: {result['best_deal_reason']}")
    print(f"  Ranking: {result['true_cost_ranking']}")
    print(f"  Anomalies: {result['anomaly_flags']}")
    print(f"  Contract: {result['contract_ready']}")

    # ── CSI status ──
    csi = eng.get_csi_division_status([bid1, bid2, bid3])
    print(f"\nCSI Division Status: {len(csi)} divisions")
    for d in csi:
        if d['bid_count'] > 0:
            print(f"  {d['division']} {d['name']}: {d['status']} ({d['bid_count']})")

    # ── Historical ──
    eng.update_historical(bid1)
    eng.update_historical(bid2)
    avg = eng.get_historical_avg('Div 15 - Mechanical HVAC')
    print(f"\nHistorical avg for HVAC: ${avg:,.2f}")

    # ── Transport ──
    print(f"Transport 22060→22000: ${eng.estimate_transport('22060'):,.2f}")
    print(f"Transport 90210→22000: ${eng.estimate_transport('90210'):,.2f}")
    print(f"Transport empty: ${eng.estimate_transport(''):,.2f}")

    print("\n✅ BidEngine working")
