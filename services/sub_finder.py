#!/usr/bin/env python3
"""
Sub Finder Service — Sub directory management, trade+geography matching, bid request generation.

Pure Python, stdlib only. Ponytail mode.
"""

import json
import os
import re
import time

# ─── CSI MasterFormat Divisions (16) ─────────────────────────────────────────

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


class SubFinder:
    """
    Subcontractor directory management + bid request generation.
    Load/save sub_directory.json, search by trade (exact) and geography (zip prefix),
    add subs, generate bid request emails, send (track) bid requests,
    CSI coverage analysis and missing-trade suggestions.
    """

    def __init__(self, data_dir='data'):
        self.data_dir = data_dir
        self.subs_file = os.path.join(data_dir, 'sub_directory.json')
        self.subs = self._load_subs()

    # ─── Persistence ──────────────────────────────────────────────────────

    def _load_subs(self):
        """Load data/sub_directory.json, return subs list."""
        if not os.path.exists(self.subs_file):
            return []
        try:
            with open(self.subs_file, 'r') as f:
                data = json.load(f)
            subs = data.get('subs', [])
            for sub in subs:
                self._ensure_performance_fields(sub)
            return subs
        except (json.JSONDecodeError, IOError):
            return []

    def _ensure_performance_fields(self, sub):
        """Ensure a sub dict has all the new performance-related fields with defaults."""
        defaults = {
            'availability': 'available',
            'jobs_completed': 0,
            'on_time_pct': 100,
            'budget_accuracy_pct': 100,
            'avg_cost': 0.0,
        }
        for key, val in defaults.items():
            sub.setdefault(key, val)
        return sub

    def _save_subs(self, subs):
        """Write back to sub_directory.json."""
        with open(self.subs_file, 'w') as f:
            json.dump({"subs": subs}, f, indent=2)
        self.subs = subs

    # ─── Search ───────────────────────────────────────────────────────────

    def search(self, trade=None, zip_code=None, radius=50):
        """
        Filter subs by trade (flexible match) and/or geography.
        Trade matching: compares first N chars where N = min(len(query), len(sub_trade)).
        So 'Div 15 - Mechanical' matches 'Div 15 - Mechanical/Electrical/Plumbing (MEP)'.
        Also tries prefix match on 'Div NN'.
        If no zip_code, return all subs for that trade.
        Return list sorted by rating (desc) then zip proximity (asc).
        """
        results = []
        trade_q = trade.strip().lower() if trade else ''
        # Extract division prefix (e.g. "Div 15" from any trade string)
        div_prefix = ''
        m = re.match(r'(div\s+\d+)', trade_q)
        if m:
            div_prefix = m.group(1)

        for sub in self.subs:
            if trade:
                sub_trade = sub.get('trade', '').lower().strip()
                # Flexible match: prefix, contains, or first-N chars
                match = False
                # Exact division prefix matches (e.g. "div 15" in "div 15 - mechanical/electrical/plumbing (mep)")
                if div_prefix and sub_trade.startswith(div_prefix):
                    match = True
                # Query is a prefix or subset of sub trade
                elif sub_trade.startswith(trade_q) or trade_q.startswith(sub_trade):
                    match = True
                # Contains match (e.g. "mechanical" matches "Div 15 - Mechanical/Electrical/Plumbing (MEP)")
                elif trade_q in sub_trade or sub_trade in trade_q:
                    match = True
                if not match:
                    continue
            if zip_code and not self._zip_match(sub.get('zip', ''), zip_code, radius):
                continue
            results.append(sub)

        def sort_key(s):
            prox = self._zip_proximity(s.get('zip', ''), zip_code) if zip_code else 0
            return (-s.get('rating', 0), prox)

        results.sort(key=sort_key)
        return results

    @staticmethod
    def _zip_match(sub_zip, target_zip, radius):
        """Simple radius match: same first 3 digits = within ~50mi."""
        if not sub_zip or not target_zip:
            return False
        if sub_zip[:3] == target_zip[:3]:
            return True
        # radius >= 100 allows adjacent prefix (first 2 digits match)
        return radius >= 100 and sub_zip[:2] == target_zip[:2]

    @staticmethod
    def _zip_proximity(sub_zip, target_zip):
        """Return a proximity score (0 = exact, higher = farther)."""
        if not sub_zip or not target_zip:
            return 999
        score = 0
        for i in range(min(len(sub_zip), len(target_zip), 5)):
            if sub_zip[i] != target_zip[i]:
                score += (5 - i)
        return score

    # ─── Add Sub ──────────────────────────────────────────────────────────

    def add_sub(self, name, trade, city, state, zip_code, phone, email, rating=3, notes=''):
        """Add a new sub to the directory. Generate ID (sub-XXX). Return created sub."""
        max_num = 0
        for s in self.subs:
            m = re.match(r'sub-(\d+)', s.get('id', ''))
            if m:
                max_num = max(max_num, int(m.group(1)))
        new_id = f"sub-{max_num + 1:03d}"

        sub = {
            'id': new_id, 'name': name, 'trade': trade, 'city': city,
            'state': state, 'zip': zip_code, 'phone': phone, 'email': email,
            'rating': rating, 'notes': notes,
            'availability': 'available',
            'jobs_completed': 0,
            'on_time_pct': 100,
            'budget_accuracy_pct': 100,
            'avg_cost': 0.0,
        }
        subs = list(self.subs)
        subs.append(sub)
        self._save_subs(subs)
        return sub

    # ─── Bid Request Email ────────────────────────────────────────────────

    def generate_bid_request_email(self, sub, project, trade, due_date=None):
        """
        Generate email body string for a bid request.
        Return {to, subject, body}.
        """
        due_str = due_date if due_date else 'the scheduled bid date'
        sub_name = sub.get('name', 'Subcontractor')
        body = (
            f"Dear {sub_name},\n\n"
            f"Green Touch Builders is requesting a bid for {trade} on the {project} project. "
            f"Please submit your proposal by {due_str}. "
            f"Include: base price, scope of work, inclusions, exclusions, allowances, timeline. "
            f"Reply to contact@probot.work. Thank you."
        )
        return {
            'to': sub.get('email', ''),
            'subject': f"Bid Request: {trade} — {project}",
            'body': body,
        }

    # ─── Send Bid Requests (create tracking entries) ──────────────────────

    def send_bid_requests(self, subs, project, trade, due_date=None, store=None):
        """
        For each sub: generate email, create tracking entry via store.create_bid_request().
        Return list of created tracking entries.
        NOTE: actual email sending handled separately — this creates tracking entries + logs.
        """
        entries = []
        for sub in subs:
            email = self.generate_bid_request_email(sub, project, trade, due_date)
            print(f"[BID REQUEST] To: {email['to']} | Subject: {email['subject']}")
            if store and hasattr(store, 'create_bid_request'):
                entry = store.create_bid_request(
                    sub_id=sub.get('id'), sub_name=sub.get('name'),
                    sub_email=sub.get('email'), project=project, trade=trade, due_date=due_date,
                )
                entries.append(entry)
            else:
                entries.append({
                    'id': f"br-{int(time.time() * 1000)}",
                    'sub_id': sub.get('id'), 'sub_name': sub.get('name'),
                    'sub_email': sub.get('email'), 'project': project, 'trade': trade,
                    'due_date': due_date, 'status': 'sent',
                    'sent_at': time.strftime('%Y-%m-%dT%H:%M:%S'), 'responded_at': None,
                })
        return entries

    # ─── Request Status ──────────────────────────────────────────────────

    def get_request_status(self, project, store):
        """
        Return all bid requests for a project from bid_store, grouped by trade.
        Return {trade: [{sub_name, status, sent_at, responded_at}], ...}
        """
        requests = []
        if store and hasattr(store, 'get_bid_requests_for_project'):
            requests = store.get_bid_requests_for_project(project)
        elif store and hasattr(store, 'get_bids_for_project'):
            all_items = store.get_bids_for_project(project)
            requests = [b for b in all_items if b.get('type') == 'bid_request' or 'sub_name' in b]

        grouped = {}
        for req in requests:
            trade = req.get('trade', 'Unknown')
            grouped.setdefault(trade, []).append({
                'sub_name': req.get('sub_name', ''),
                'status': req.get('status', 'sent'),
                'sent_at': req.get('sent_at'),
                'responded_at': req.get('responded_at'),
            })
        return grouped

    # ─── CSI Coverage ─────────────────────────────────────────────────────

    def get_csi_coverage(self, project, store):
        """
        For each of 16 CSI divisions: count bid requests sent AND bids received.
        Return list of 16 dicts:
        {division, name, requests_sent, bids_received, status}
        status: 'covered' (>=3 requests), 'partial' (1-2), 'missing' (0)
        """
        requests, bids = [], []
        if store:
            if hasattr(store, 'get_bid_requests_for_project'):
                requests = store.get_bid_requests_for_project(project)
            if hasattr(store, 'get_bids_for_project'):
                bids = store.get_bids_for_project(project)

        coverage = []
        for div_num, div_name in CSI_DIVISIONS:
            trade_str = f"{div_num} - {div_name}"
            req_count = sum(
                1 for r in requests
                if r.get('trade', '').startswith(div_num) or r.get('trade') == trade_str
            )
            bid_count = sum(
                1 for b in bids
                if b.get('trade', '').startswith(div_num) or b.get('trade') == trade_str
            )
            if req_count >= 3:
                status = 'covered'
            elif req_count >= 1:
                status = 'partial'
            else:
                status = 'missing'
            coverage.append({
                'division': div_num, 'name': div_name,
                'requests_sent': req_count, 'bids_received': bid_count, 'status': status,
            })
        return coverage

    # ─── Suggest Subs for Missing Trades ──────────────────────────────────

    def suggest_subs_for_missing_trades(self, project, store):
        """
        For each CSI division with <3 bids on this project: search sub_directory
        for subs in that trade. Return dict mapping trade names to sub lists.
        {'Div 04 - Masonry': [sub, sub, ...], ...}
        """
        coverage = self.get_csi_coverage(project, store)
        suggestions = {}
        for div in coverage:
            if div['bids_received'] >= 3:
                continue
            trade_str = f"{div['division']} - {div['name']}"
            found = self.search(trade=trade_str)
            if not found:
                # Fallback: match by division prefix
                found = [s for s in self.subs if s.get('trade', '').startswith(div['division'])]
            if found:
                found.sort(key=lambda s: -s.get('rating', 0))
                suggestions[trade_str] = found
        return suggestions

    # ─── Bulk CSV Import ──────────────────────────────────────────────────

    def bulk_import_csv(self, csv_text):
        """
        Parse CSV text (columns: name, trade, city, state, zip, phone, email, rating, notes).
        Each row gets auto-ID sub-XXX. Returns {imported: N, errors: [{row, reason}], ...}.
        Preserves existing subs — appends new ones, does not overwrite or deduplicate.
        """
        import csv
        import io

        reader = csv.DictReader(io.StringIO(csv_text))
        result = {'imported': 0, 'errors': []}

        # Find max existing ID number
        max_num = 0
        for s in self.subs:
            m = re.match(r'sub-(\d+)', s.get('id', ''))
            if m:
                max_num = max(max_num, int(m.group(1)))

        new_subs = list(self.subs)
        for row_num, row in enumerate(reader, start=2):  # row 1 = header
            try:
                name = (row.get('name') or '').strip()
                if not name:
                    result['errors'].append({'row': row_num, 'reason': 'Missing name'})
                    continue

                trade = (row.get('trade') or '').strip()
                if not trade:
                    result['errors'].append({'row': row_num, 'reason': 'Missing trade'})
                    continue

                max_num += 1
                new_id = f"sub-{max_num:03d}"

                try:
                    rating = float((row.get('rating') or '3').strip())
                except ValueError:
                    rating = 3.0

                sub = {
                    'id': new_id,
                    'name': name,
                    'trade': trade,
                    'city': (row.get('city') or '').strip(),
                    'state': (row.get('state') or '').strip(),
                    'zip': (row.get('zip') or '').strip(),
                    'phone': (row.get('phone') or '').strip(),
                    'email': (row.get('email') or '').strip(),
                    'rating': rating,
                    'notes': (row.get('notes') or '').strip(),
                    'availability': 'available',
                    'jobs_completed': 0,
                    'on_time_pct': 100,
                    'budget_accuracy_pct': 100,
                    'avg_cost': 0.0,
                }
                new_subs.append(sub)
                result['imported'] += 1
            except Exception as exc:
                result['errors'].append({'row': row_num, 'reason': str(exc)})

        self._save_subs(new_subs)
        return result

    # ─── Sub Performance Tracking ─────────────────────────────────────────

    def update_performance(self, sub_id, jobs_completed, on_time_pct, budget_accuracy_pct, avg_cost):
        """
        Update a sub's performance metrics.
        Validates ranges (on_time_pct, budget_accuracy_pct: 0-100).
        Returns updated sub dict, or None if sub_id not found.
        """
        for sub in self.subs:
            if sub.get('id') == sub_id:
                sub['jobs_completed'] = max(0, int(jobs_completed))
                sub['on_time_pct'] = max(0, min(100, float(on_time_pct)))
                sub['budget_accuracy_pct'] = max(0, min(100, float(budget_accuracy_pct)))
                sub['avg_cost'] = max(0.0, float(avg_cost))
                self._save_subs(self.subs)
                return sub
        return None

    # ─── Weighted Score Helper ────────────────────────────────────────────

    @staticmethod
    def _weighted_score(sub):
        """Calculate weighted recommendation score for a sub (0-100 scale)."""
        rating = sub.get('rating', 0)
        on_time = sub.get('on_time_pct', 100)
        budget_acc = sub.get('budget_accuracy_pct', 100)
        avg_cost = float(sub.get('avg_cost', 0))
        avail = sub.get('availability', 'available')

        avail_score = 1.0 if avail == 'available' else (0.5 if avail == 'committed' else 0.0)
        cost_factor = 1.0 - (avg_cost / 100000.0)
        cost_factor = max(0.0, min(1.0, cost_factor))

        score = (
            rating * 0.3 +
            (on_time / 100.0) * 0.25 +
            (budget_acc / 100.0) * 0.2 +
            cost_factor * 0.15 +
            avail_score * 0.1
        ) * 100.0  # Scale to 0-100

        return score, {
            'rating_score': round(rating * 0.3 * 100.0, 2),
            'on_time_score': round((on_time / 100.0) * 0.25 * 100.0, 2),
            'budget_accuracy_score': round((budget_acc / 100.0) * 0.2 * 100.0, 2),
            'cost_score': round(cost_factor * 0.15 * 100.0, 2),
            'availability_score': round(avail_score * 0.1 * 100.0, 2),
        }

    # ─── Availability Search ──────────────────────────────────────────────

    def search_available(self, trade, zip_code=None):
        """
        Search for subs by trade where availability='available'.
        Sorted by weighted score descending.
        """
        results = []
        for sub in self.subs:
            if sub.get('trade') != trade:
                continue
            if sub.get('availability') != 'available':
                continue
            if zip_code and not self._zip_match(sub.get('zip', ''), zip_code, radius=50):
                continue
            score, _ = self._weighted_score(sub)
            results.append((score, sub))

        results.sort(key=lambda x: -x[0])
        return [sub for _, sub in results]

    # ─── Weighted Recommendation ──────────────────────────────────────────

    def recommend_subs(self, project, trade, store=None):
        """
        Recommend subs for a given trade, sorted by weighted score.
        Returns top 5 subs with score breakdowns.
        """
        candidates = []
        for sub in self.subs:
            if sub.get('trade') != trade:
                continue
            score, breakdown = self._weighted_score(sub)
            candidates.append((score, sub, breakdown))

        candidates.sort(key=lambda x: -x[0])
        top5 = candidates[:5]

        return [
            {
                'id': sub['id'],
                'name': sub['name'],
                'trade': sub['trade'],
                'rating': sub.get('rating', 0),
                'availability': sub.get('availability', 'available'),
                'total_score': round(score, 2),
                'score_breakdown': breakdown,
            }
            for score, sub, breakdown in top5
        ]

    # ─── Get Performance Stats ────────────────────────────────────────────

    def get_performance_stats(self, sub_id):
        """
        Return performance statistics for a sub.
        Returns dict with total_jobs, avg_rating, on_time_rate, budget_accuracy,
        last_used, trade, cost_trend, or None if sub not found.
        """
        for sub in self.subs:
            if sub.get('id') == sub_id:
                return {
                    'total_jobs': sub.get('jobs_completed', 0),
                    'avg_rating': sub.get('rating', 0),
                    'on_time_rate': sub.get('on_time_pct', 100),
                    'budget_accuracy': sub.get('budget_accuracy_pct', 100),
                    'last_used': None,
                    'trade': sub.get('trade', ''),
                    'cost_trend': float(sub.get('avg_cost', 0)),
                }
        return None

    # ─── Rate After Job ───────────────────────────────────────────────────

    def rate_after_job(self, sub_id, new_rating, completed_on_time, within_budget):
        """
        Update a sub's metrics after a completed job.
        - Rating: moving average (weight new = 1/(jobs_completed+1) * 0.3 + existing * 0.7)
        - jobs_completed incremented by 1
        - on_time_pct: updated rolling average
        - budget_accuracy_pct: updated rolling average
        Returns updated sub dict, or None if sub not found.
        """
        for sub in self.subs:
            if sub.get('id') == sub_id:
                prev_jobs = max(0, int(sub.get('jobs_completed', 0)))
                prev_rating = float(sub.get('rating', 0))
                prev_on_time = float(sub.get('on_time_pct', 100))
                prev_budget = float(sub.get('budget_accuracy_pct', 100))

                # Moving average for rating (weighted 70/30 blend of old avg vs new rating)
                if prev_jobs > 0:
                    new_rating_val = prev_rating * 0.7 + float(new_rating) * 0.3
                else:
                    new_rating_val = float(new_rating)

                sub['rating'] = round(new_rating_val, 2)
                sub['jobs_completed'] = prev_jobs + 1

                # Rolling average for on_time_pct
                on_time_val = 100.0 if completed_on_time else 0.0
                sub['on_time_pct'] = round(
                    (prev_on_time * prev_jobs + on_time_val) / (prev_jobs + 1), 1
                )

                # Rolling average for budget_accuracy_pct
                budget_val = 100.0 if within_budget else 0.0
                sub['budget_accuracy_pct'] = round(
                    (prev_budget * prev_jobs + budget_val) / (prev_jobs + 1), 1
                )

                self._save_subs(self.subs)
                return sub
        return None


# ─── CLI Test Block ───────────────────────────────────────────────────────────

if __name__ == '__main__':
    DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data')
    sf = SubFinder(data_dir=DATA_DIR)
    print(f"Loaded {len(sf.subs)} subs from {sf.subs_file}")

    print("\n=== Search: trade='Div 03 - Concrete', zip='22201' ===")
    for r in sf.search(trade='Div 03 - Concrete', zip_code='22201'):
        print(f"  {r['name']} (rating={r['rating']}, zip={r['zip']})")

    print("\n=== Search: trade='Div 15 - Mechanical' (no zip) ===")
    for r in sf.search(trade='Div 15 - Mechanical'):
        print(f"  {r['name']} (rating={r['rating']}, zip={r['zip']})")

    print("\n=== Generate Bid Request Email ===")
    if sf.subs:
        email = sf.generate_bid_request_email(sf.subs[0], "Oakwood Office Build", "Div 03 - Concrete", "2026-08-15")
        print(f"  To: {email['to']}\n  Subject: {email['subject']}\n  Body: {email['body'][:120]}...")

    print("\n=== Send Bid Requests (no store, local tracking) ===")
    subs_for_bid = sf.search(trade='Div 03 - Concrete')[:2]
    for e in sf.send_bid_requests(subs_for_bid, "Oakwood Office Build", "Div 03 - Concrete", "2026-08-15"):
        print(f"  {e.get('id')} -> {e.get('sub_name')} [{e.get('status')}]")

    print("\n=== CSI Coverage (no store, all 'missing') ===")
    for c in sf.get_csi_coverage("Oakwood Office Build", store=None):
        print(f"  {c['division']} {c['name']}: sent={c['requests_sent']} recv={c['bids_received']} [{c['status']}]")

    print("\n=== Suggest Subs for Missing Trades ===")
    for trade, subs in sf.suggest_subs_for_missing_trades("Oakwood Office Build", store=None).items():
        print(f"  {trade}: {len(subs)} subs suggested")
        for s in subs[:3]:
            print(f"    - {s['name']} (rating={s['rating']})")

    print("\n✓ SubFinder CLI test complete.")
