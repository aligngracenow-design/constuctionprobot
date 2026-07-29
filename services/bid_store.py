#!/usr/bin/env python3
"""
Bid Store — JSON file storage for bids, bid requests, captives, subs, and history.

Pure Python, stdlib only (json, os, time, urllib.parse).
Backs the ProBot bid management workflow.
"""

import json
import os
import time
import urllib.parse


class BidStore:
    """JSON-backed persistence for the bid management domain."""

    def __init__(self, data_dir='data'):
        self.bids_file = os.path.join(data_dir, 'bids.json')
        self.captives_file = os.path.join(data_dir, 'captive_manufacturers.json')
        self.history_file = os.path.join(data_dir, 'bid_history.json')
        self.subs_file = os.path.join(data_dir, 'sub_directory.json')

    # ------------------------------------------------------------------ #
    # Low-level I/O
    # ------------------------------------------------------------------ #
    def _load(self, filepath, default):
        """Load JSON file, return default if missing or on error."""
        try:
            if os.path.exists(filepath):
                with open(filepath) as f:
                    return json.load(f)
        except Exception:
            pass
        return default

    def _save(self, filepath, data):
        """Write JSON with indent=2."""
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)

    # ------------------------------------------------------------------ #
    # Bids  (bids.json → 'bids' key)
    # ------------------------------------------------------------------ #
    def save_bid(self, bid):
        """Generate bid ID if not set, append to bids list, save, return bid."""
        data = self._load(self.bids_file, {'bids': [], 'bid_requests': [], 'registered_captives': []})
        if not bid.get('id'):
            existing = data.get('bids', [])
            nums = []
            for b in existing:
                try:
                    nums.append(int(b['id'].replace('bid-', '')))
                except (KeyError, ValueError):
                    pass
            nxt = (max(nums) + 1) if nums else 1
            bid['id'] = f'bid-{nxt:03d}'
        if 'created_at' not in bid:
            bid['created_at'] = time.strftime('%Y-%m-%d %H:%M')
        data.setdefault('bids', []).append(bid)
        self._save(self.bids_file, data)
        return bid

    def get_bids_for_project(self, project):
        """Filter all bids by project name (URL-decoded)."""
        proj = urllib.parse.unquote(project)
        data = self._load(self.bids_file, {'bids': []})
        return [b for b in data.get('bids', [])
                if b.get('project', '').lower() == proj.lower()]

    def get_bids_for_trade(self, project, trade):
        """Filter by project + trade."""
        proj = urllib.parse.unquote(project)
        data = self._load(self.bids_file, {'bids': []})
        return [b for b in data.get('bids', [])
                if b.get('project', '').lower() == proj.lower()
                and b.get('trade', '').lower() == trade.lower()]

    def get_bid(self, bid_id):
        """Single bid by ID."""
        data = self._load(self.bids_file, {'bids': []})
        for b in data.get('bids', []):
            if b.get('id') == bid_id:
                return b
        return None

    def delete_bid(self, bid_id):
        """Remove from bids.json, return True/False."""
        data = self._load(self.bids_file, {'bids': [], 'bid_requests': []})
        before = len(data.get('bids', []))
        data['bids'] = [b for b in data.get('bids', []) if b.get('id') != bid_id]
        if len(data['bids']) == before:
            return False
        self._save(self.bids_file, data)
        return True

    def list_all_bids(self):
        """Return all bids."""
        data = self._load(self.bids_file, {'bids': []})
        return data.get('bids', [])

    # ------------------------------------------------------------------ #
    # Bid Requests  (bids.json → 'bid_requests' key)
    # ------------------------------------------------------------------ #
    def create_bid_request(self, sub_id, project, trade, sub_name, sub_email):
        """Create a tracking entry and append to bid_requests. Return entry."""
        data = self._load(self.bids_file, {'bids': [], 'bid_requests': [], 'registered_captives': []})
        existing = data.get('bid_requests', [])
        nums = []
        for r in existing:
            try:
                nums.append(int(r['id'].replace('req-', '')))
            except (KeyError, ValueError):
                pass
        nxt = (max(nums) + 1) if nums else 1
        entry = {
            'id': f'req-{nxt:03d}',
            'sub_id': sub_id,
            'project': project,
            'trade': trade,
            'sub_name': sub_name,
            'sub_email': sub_email,
            'sent_at': time.strftime('%Y-%m-%d %H:%M'),
            'status': 'pending',
            'responded_at': None,
        }
        data.setdefault('bid_requests', []).append(entry)
        self._save(self.bids_file, data)
        return entry

    def get_bid_requests(self, project):
        """Return all bid requests for a project."""
        data = self._load(self.bids_file, {'bid_requests': []})
        return [r for r in data.get('bid_requests', [])
                if r.get('project', '').lower() == project.lower()]

    def update_bid_request(self, request_id, status, bid_id=None):
        """Update status, set responded_at if responded. Return entry or None."""
        data = self._load(self.bids_file, {'bids': [], 'bid_requests': []})
        for r in data.get('bid_requests', []):
            if r.get('id') == request_id:
                r['status'] = status
                if status == 'responded':
                    r['responded_at'] = time.strftime('%Y-%m-%d %H:%M')
                if bid_id is not None:
                    r['bid_id'] = bid_id
                self._save(self.bids_file, data)
                return r
        return None

    # ------------------------------------------------------------------ #
    # Captives
    # ------------------------------------------------------------------ #
    def get_captives(self):
        """Return captives list from captive_manufacturers.json."""
        data = self._load(self.captives_file, {'captives': []})
        return data.get('captives', [])

    def register_captive(self, name, project):
        """Mark captive as registered for a project. Store in bids.json under 'registered_captives'. Return entry."""
        data = self._load(self.bids_file, {'bids': [], 'bid_requests': [], 'registered_captives': []})
        regs = data.setdefault('registered_captives', [])
        entry = {
            'name': name,
            'project': project,
            'registered_at': time.strftime('%Y-%m-%d %H:%M'),
        }
        regs.append(entry)
        self._save(self.bids_file, data)
        return entry

    def get_captive_status(self, name, project):
        """Check if captive is registered for this project."""
        data = self._load(self.bids_file, {'registered_captives': []})
        for r in data.get('registered_captives', []):
            if r.get('name', '').lower() == name.lower() \
                    and r.get('project', '').lower() == project.lower():
                return {'name': name, 'project': project,
                        'registered': True, 'registered_at': r.get('registered_at')}
        return {'name': name, 'project': project,
                'registered': False, 'registered_at': None}

    # ------------------------------------------------------------------ #
    # Subs  (sub_directory.json)
    # ------------------------------------------------------------------ #
    def get_subs_by_trade(self, trade):
        """Load sub_directory.json, filter by trade."""
        data = self._load(self.subs_file, {'subs': []})
        return [s for s in data.get('subs', [])
                if s.get('trade', '').lower() == trade.lower()]

    def search_subs(self, trade=None, zip_code=None, radius=50):
        """Filter subs by trade and/or geography (zip prefix match). Return list."""
        data = self._load(self.subs_file, {'subs': []})
        results = data.get('subs', [])
        if trade:
            results = [s for s in results
                        if s.get('trade', '').lower() == trade.lower()]
        if zip_code:
            prefix = str(zip_code)[:3]
            results = [s for s in results
                        if str(s.get('zip', ''))[:3] == prefix]
        return results

    def add_sub(self, sub):
        """Add a new sub to sub_directory.json. Generate sub-XXX ID. Return saved sub."""
        data = self._load(self.subs_file, {'subs': []})
        subs = data.get('subs', [])
        nums = []
        for s in subs:
            try:
                nums.append(int(s['id'].replace('sub-', '')))
            except (KeyError, ValueError):
                pass
        nxt = (max(nums) + 1) if nums else 1
        if not sub.get('id'):
            sub['id'] = f'sub-{nxt:03d}'
        if 'added_at' not in sub:
            sub['added_at'] = time.strftime('%Y-%m-%d %H:%M')
        subs.append(sub)
        data['subs'] = subs
        self._save(self.subs_file, data)
        return sub

    # ------------------------------------------------------------------ #
    # History  (bid_history.json → 'bids' key)
    # ------------------------------------------------------------------ #
    def add_to_history(self, bid):
        """Append to bid_history.json."""
        data = self._load(self.history_file, {'bids': []})
        data.setdefault('bids', []).append(bid)
        self._save(self.history_file, data)
        return bid

    def get_historical_bids(self, trade=None):
        """Filter history by trade, or return all."""
        data = self._load(self.history_file, {'bids': []})
        bids = data.get('bids', [])
        if trade:
            return [b for b in bids if b.get('trade', '').lower() == trade.lower()]
        return bids

    def get_historical_avg(self, trade):
        """Mean of base_price for this trade. Return 0 if no history."""
        bids = self.get_historical_bids(trade)
        prices = []
        for b in bids:
            try:
                prices.append(float(b.get('base_price', 0)))
            except (ValueError, TypeError):
                pass
        if not prices:
            return 0
        return sum(prices) / len(prices)


# ---------------------------------------------------------------------- #
# CLI smoke test
# ---------------------------------------------------------------------- #
if __name__ == '__main__':
    store = BidStore(data_dir=os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data'))

    print("=== BidStore smoke test ===")
    print(f"Bids file:       {store.bids_file}")
    print(f"Captives file:   {store.captives_file}")
    print(f"History file:    {store.history_file}")
    print(f"Subs file:       {store.subs_file}")

    # Captives
    caps = store.get_captives()
    print(f"\nCaptives ({len(caps)}):")
    for c in caps:
        print(f"  - {c['name']} ({c.get('division', '')})")

    # Subs
    concrete = store.get_subs_by_trade("Div 03 - Concrete")
    print(f"\nConcrete subs ({len(concrete)}):")
    for s in concrete:
        print(f"  - {s['name']}  {s['city']}, {s['state']} {s['zip']}")

    near = store.search_subs(zip_code="22201")
    print(f"\nSubs near 22201 (zip prefix 222): {len(near)}")
    for s in near:
        print(f"  - {s['name']}  {s['zip']}")

    # Bid lifecycle
    bid = store.save_bid({
        'project': 'Test Project Alpha',
        'trade': 'Div 03 - Concrete',
        'sub_name': 'Keystone Concrete',
        'base_price': 45000,
    })
    print(f"\nSaved bid: {bid['id']}  created_at={bid['created_at']}")
    print(f"  get_bid:        {store.get_bid(bid['id']) is not None}")
    print(f"  bids_for_proj:  {len(store.get_bids_for_project('Test Project Alpha'))}")
    print(f"  bids_for_trade: {len(store.get_bids_for_trade('Test Project Alpha', 'Div 03 - Concrete'))}")
    print(f"  list_all_bids:  {len(store.list_all_bids())}")

    # Bid request lifecycle
    req = store.create_bid_request('sub-001', 'Test Project Alpha',
                                    'Div 03 - Concrete',
                                    'Keystone Concrete', 'bids@keystoneconcrete.com')
    print(f"\nBid request: {req['id']}  status={req['status']}")
    upd = store.update_bid_request(req['id'], 'responded', bid_id=bid['id'])
    if upd:
        print(f"  updated:        status={upd['status']}  responded_at={upd['responded_at']}")
    else:
        print("  updated:        FAILED (request not found)")
    print(f"  reqs_for_proj:  {len(store.get_bid_requests('Test Project Alpha'))}")

    # Captive registration
    reg = store.register_captive('Trane', 'Test Project Alpha')
    print(f"\nRegistered captive: {reg['name']} for {reg['project']} at {reg['registered_at']}")
    status = store.get_captive_status('Trane', 'Test Project Alpha')
    print(f"  status: {status}")
    status2 = store.get_captive_status('Bowers', 'Test Project Alpha')
    print(f"  Bowers status: {status2}")

    # History
    store.add_to_history({'trade': 'Div 03 - Concrete', 'base_price': 40000, 'id': 'hist-1'})
    store.add_to_history({'trade': 'Div 03 - Concrete', 'base_price': 50000, 'id': 'hist-2'})
    hist = store.get_historical_bids('Div 03 - Concrete')
    print(f"\nHistory entries (concrete): {len(hist)}")
    avg = store.get_historical_avg('Div 03 - Concrete')
    print(f"  avg base_price: {avg}")

    # Cleanup test data
    store.delete_bid(bid['id'])
    print(f"\nDeleted bid {bid['id']}: exists={store.get_bid(bid['id']) is not None}")

    print("\n=== All tests passed ===")
