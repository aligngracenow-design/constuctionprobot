"""BidMixin — bid comparison engine + sub finder API handlers for FactoryHandler."""
import os, sys, json, time, urllib.parse

# ── Lazy imports (deferred to first request) ──
_DIR = os.path.dirname(os.path.abspath(__file__))
_PARENT = os.path.dirname(_DIR)
sys.path.insert(0, _PARENT)

# DATA_DIR is the single persistent mount point — all runtime-writable state lives under it.
from factory.factory_core import DATA_DIR


class BidMixin:
    """20 handlers for the Bid Comparison Engine + Sub Finder."""

    def _get_bid_engine(self):
        """Lazy-init BidEngine, BidStore, SubFinder. Cached on self."""
        if not hasattr(self, '_bid_engine'):
            from services.bid_engine import BidEngine
            from services.bid_store import BidStore
            from services.sub_finder import SubFinder
            self._bid_engine = BidEngine()
            self._bid_store = BidStore()
            self._sub_finder = SubFinder()
        return self._bid_engine, self._bid_store, self._sub_finder

    # ═══════════════════════════════════════════════════════
    # GET HANDLERS (9)
    # ═══════════════════════════════════════════════════════

    def handle_bid_list(self):
        """GET /api/bids/{project} — list all bids for a project."""
        try:
            project = urllib.parse.unquote(self.path.split('/')[3])
            _, store, _ = self._get_bid_engine()
            self.send_json(store.get_bids_for_project(project))
        except Exception as e:
            self.send_json({'error': str(e)[:500]}, 500)

    def handle_csi_tracker(self):
        """GET /api/bids/csi-tracker/{project} — 16-division bid status grid."""
        try:
            project = urllib.parse.unquote(self.path.split('/')[4])
            engine, store, _ = self._get_bid_engine()
            bids = store.get_bids_for_project(project)
            self.send_json(engine.get_csi_division_status(bids))
        except Exception as e:
            self.send_json({'error': str(e)[:500]}, 500)

    def handle_captive_list(self):
        """GET /api/captives — list all captive manufacturers."""
        try:
            _, store, _ = self._get_bid_engine()
            self.send_json(store.get_captives())
        except Exception as e:
            self.send_json({'error': str(e)[:500]}, 500)

    def handle_bid_history(self):
        """GET /api/bids/history/{trade} — historical bids for a trade."""
        try:
            trade = urllib.parse.unquote(self.path.split('/')[4])
            _, store, _ = self._get_bid_engine()
            self.send_json(store.get_historical_bids(trade))
        except Exception as e:
            self.send_json({'error': str(e)[:500]}, 500)

    def handle_scope_gap(self):
        """GET /api/bids/scope-gap/{project}/{trade} — scope gap matrix."""
        try:
            parts = self.path.split('/')
            project = urllib.parse.unquote(parts[4])
            trade = urllib.parse.unquote(parts[5])
            engine, store, _ = self._get_bid_engine()
            bids = store.get_bids_for_trade(project, trade)
            self.send_json(engine._build_scope_matrix(bids))
        except Exception as e:
            self.send_json({'error': str(e)[:500]}, 500)

    def handle_sub_search(self):
        """GET /api/subs/search?trade=X&zip=Y — search sub directory."""
        try:
            parsed = urllib.parse.urlparse(self.path)
            qs = urllib.parse.parse_qs(parsed.query)
            trade = qs.get('trade', [None])[0]
            zip_code = qs.get('zip', [None])[0]
            _, _, finder = self._get_bid_engine()
            self.send_json(finder.search(trade, zip_code))
        except Exception as e:
            self.send_json({'error': str(e)[:500]}, 500)

    def handle_bid_requests(self):
        """GET /api/bids/requests/{project} — bid request tracking for a project."""
        try:
            project = urllib.parse.unquote(self.path.split('/')[4])
            _, store, _ = self._get_bid_engine()
            self.send_json(store.get_bid_requests(project))
        except Exception as e:
            self.send_json({'error': str(e)[:500]}, 500)

    def handle_csi_coverage(self):
        """GET /api/subs/coverage/{project} — CSI coverage with request counts."""
        try:
            project = urllib.parse.unquote(self.path.split('/')[4])
            _, store, finder = self._get_bid_engine()
            self.send_json(finder.get_csi_coverage(project, store))
        except Exception as e:
            self.send_json({'error': str(e)[:500]}, 500)

    def handle_suggested_subs(self):
        """GET /api/subs/suggest/{project} — suggested subs for missing trades."""
        try:
            project = urllib.parse.unquote(self.path.split('/')[4])
            _, store, finder = self._get_bid_engine()
            self.send_json(finder.suggest_subs_for_missing_trades(project, store))
        except Exception as e:
            self.send_json({'error': str(e)[:500]}, 500)

    # ═══════════════════════════════════════════════════════
    # POST HANDLERS (11)
    # ═══════════════════════════════════════════════════════

    def _read_body(self):
        """Read JSON body from POST request."""
        length = int(self.headers.get('Content-Length', 0))
        return json.loads(self.rfile.read(length))

    def handle_bid_upload(self):
        """POST /api/bids/upload — parse and store a bid."""
        try:
            body = self._read_body()
            engine, store, _ = self._get_bid_engine()
            bid = engine.parse_bid_text(
                body.get('raw_text', ''),
                body.get('project', ''),
                body.get('trade', ''),
                body.get('contractor', ''),
                body.get('contractor_location', '')
            )
            bid = engine.calculate_true_cost(bid)
            bid = store.save_bid(bid)
            engine.update_historical(bid)
            self.send_json(bid)
        except Exception as e:
            self.send_json({'error': str(e)[:500]}, 500)

    def handle_bid_compare(self):
        """POST /api/bids/compare — compare bids for a trade."""
        try:
            body = self._read_body()
            project = body.get('project', '')
            trade = body.get('trade', '')
            engine, store, _ = self._get_bid_engine()
            bids = store.get_bids_for_trade(project, trade)
            if len(bids) < 2:
                self.send_json({'error': 'Need at least 2 bids to compare', 'bid_count': len(bids)})
                return
            result = engine.compare_bids(bids)
            self.send_json(result)
        except Exception as e:
            self.send_json({'error': str(e)[:500]}, 500)

    def handle_bid_contract(self):
        """POST /api/bids/contract — generate contract-ready output."""
        try:
            body = self._read_body()
            project = body.get('project', '')
            trade = body.get('trade', '')
            engine, store, _ = self._get_bid_engine()
            bids = store.get_bids_for_trade(project, trade)
            if len(bids) < 2:
                self.send_json({'error': 'Need at least 2 bids to generate contract'})
                return
            comparison = engine.compare_bids(bids)
            self.send_json(comparison.get('contract_ready', {}))
        except Exception as e:
            self.send_json({'error': str(e)[:500]}, 500)

    def handle_bid_truecost(self):
        """POST /api/bids/true-cost — recalculate true cost for a bid."""
        try:
            body = self._read_body()
            bid_id = body.get('bid_id', '')
            transport_cost = body.get('transport_cost')
            tax_rate = body.get('tax_rate')
            engine, store, _ = self._get_bid_engine()
            bid = store.get_bid(bid_id)
            if not bid:
                self.send_json({'error': 'Bid not found'}, 404)
                return
            bid = engine.calculate_true_cost(bid, transport_cost, tax_rate)
            # Update in store
            store.delete_bid(bid_id)
            store.save_bid(bid)
            self.send_json(bid)
        except Exception as e:
            self.send_json({'error': str(e)[:500]}, 500)

    def handle_bid_delete(self):
        """POST /api/bids/delete — delete a bid."""
        try:
            body = self._read_body()
            _, store, _ = self._get_bid_engine()
            deleted = store.delete_bid(body.get('bid_id', ''))
            self.send_json({'deleted': deleted})
        except Exception as e:
            self.send_json({'error': str(e)[:500]}, 500)

    def handle_captive_register(self):
        """POST /api/captives/register — register a captive manufacturer for a project."""
        try:
            body = self._read_body()
            _, store, _ = self._get_bid_engine()
            result = store.register_captive(body.get('name', ''), body.get('project', ''))
            self.send_json(result)
        except Exception as e:
            self.send_json({'error': str(e)[:500]}, 500)

    def handle_bid_request_send(self):
        """POST /api/bids/request — send bid requests to selected subs."""
        try:
            body = self._read_body()
            sub_ids = body.get('sub_ids', [])
            project = body.get('project', '')
            trade = body.get('trade', '')
            due_date = body.get('due_date')
            _, store, finder = self._get_bid_engine()
            # Look up each sub by ID
            all_subs = store._load(store.subs_file, {'subs': []}).get('subs', [])
            selected = [s for s in all_subs if s.get('id') in sub_ids]
            if not selected:
                self.send_json({'error': 'No matching subs found', 'sub_ids': sub_ids})
                return
            results = finder.send_bid_requests(selected, project, trade, due_date)
            self.send_json({'sent': len(results), 'requests': results})
        except Exception as e:
            self.send_json({'error': str(e)[:500]}, 500)

    def handle_sub_add(self):
        """POST /api/subs/add — add a new sub to the directory."""
        try:
            body = self._read_body()
            _, _, finder = self._get_bid_engine()
            sub = finder.add_sub(
                name=body.get('name', ''),
                trade=body.get('trade', ''),
                city=body.get('city', ''),
                state=body.get('state', ''),
                zip_code=body.get('zip', ''),
                phone=body.get('phone', ''),
                email=body.get('email', ''),
                rating=body.get('rating', 3),
                notes=body.get('notes', '')
            )
            self.send_json(sub)
        except Exception as e:
            self.send_json({'error': str(e)[:500]}, 500)

    def handle_subs_bulk_import(self):
        """POST /api/subs/bulk-import — bulk import subs from CSV text."""
        try:
            body = self._read_body()
            _, _, finder = self._get_bid_engine()
            result = finder.bulk_import_csv(body.get('csv_text', ''))
            result['ok'] = True
            self.send_json(result)
        except Exception as e:
            self.send_json({'ok': False, 'error': str(e)[:500]}, 500)

    def handle_sub_rate(self):
        """POST /api/subs/rate — rate a sub after a job."""
        try:
            body = self._read_body()
            _, _, finder = self._get_bid_engine()
            sub = finder.rate_after_job(
                sub_id=body.get('sub_id', ''),
                new_rating=body.get('new_rating'),
                completed_on_time=body.get('completed_on_time', False),
                within_budget=body.get('within_budget', False),
            )
            self.send_json({'ok': True, 'sub': sub} if sub else {'ok': False, 'error': 'Sub not found'})
        except Exception as e:
            self.send_json({'ok': False, 'error': str(e)[:500]}, 500)

    def handle_winning_bid_to_proposal(self):
        """POST /api/bids/winning-bid — add winning bid as contract entry to proposal-data.json."""
        try:
            body = self._read_body()
            now = time.strftime('%Y-%m-%dT%H:%M:%S')
            contract = {
                'project_id': body.get('project_id', ''),
                'trade': body.get('trade', ''),
                'contractor': body.get('contractor_name', ''),
                'base_price': body.get('base_price', 0),
                'true_cost': body.get('true_cost', 0),
                'scope_items': body.get('scope_items', []),
                'inclusions': body.get('inclusions', []),
                'exclusions': body.get('exclusions', []),
                'status': 'awarded',
                'created_at': now,
            }
            proposal_path = os.path.join(DATA_DIR, 'proposal-data.json')
            if os.path.exists(proposal_path):
                with open(proposal_path, 'r') as f:
                    proposal = json.load(f)
            else:
                proposal = {}
            contracts = proposal.get('contracts', [])
            contracts.append(contract)
            proposal['contracts'] = contracts
            with open(proposal_path, 'w') as f:
                json.dump(proposal, f, indent=2)
            self.send_json({'ok': True, 'contract': contract})
        except Exception as e:
            self.send_json({'error': str(e)[:500]}, 500)
