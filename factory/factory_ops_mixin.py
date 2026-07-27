"""Domain mixin for FactoryHandler."""
import os, json, time, secrets, re
import urllib.request, urllib.parse


class OpsMixin:
    def handle_subs_get(self):
        """Return all subcontractors in the directory."""
        try:
            if os.path.exists(SUBS_FILE):
                with open(SUBS_FILE) as f:
                    subs = json.load(f)
            else:
                subs = []
            self.send_json({'subs': subs, 'count': len(subs)})
        except Exception as e:
            self.send_json({'subs': [], 'error': str(e)})
    def handle_subs_post(self):
        """Add or update a subcontractor in the directory.
        Body: {sub: {...}} to add one, or {subs: [...]} to replace all."""
        try:
            length = int(self.headers.get('Content-Length', 0))
            if length == 0:
                self.send_json({'ok': False, 'error': 'Empty body'}, 400)
                return
            payload = json.loads(self.rfile.read(length))

            # Load existing
            if os.path.exists(SUBS_FILE):
                with open(SUBS_FILE) as f:
                    subs = json.load(f)
            else:
                subs = []

            if 'subs' in payload and isinstance(payload['subs'], list):
                # Replace all (full sync from bot)
                subs = payload['subs']
            elif 'sub' in payload:
                # Add/update single sub — dedupe by name+trade
                new_sub = payload['sub']
                # Ensure required fields
                if not new_sub.get('name'):
                    self.send_json({'ok': False, 'error': 'Sub must have a name'}, 400)
                    return
                # Add timestamp if new
                if not new_sub.get('added_at'):
                    new_sub['added_at'] = time.strftime('%Y-%m-%d %H:%M')
                # Check for duplicate (same name + trade)
                found = False
                for i, s in enumerate(subs):
                    if s.get('name', '').lower() == new_sub['name'].lower() and \
                       s.get('trade', '').lower() == new_sub.get('trade', '').lower():
                        subs[i] = new_sub  # Update existing
                        found = True
                        break
                if not found:
                    subs.append(new_sub)

            with open(SUBS_FILE, 'w') as f:
                json.dump(subs, f, indent=2)
            self.send_json({'ok': True, 'count': len(subs)})
        except json.JSONDecodeError as e:
            self.send_json({'ok': False, 'error': f'Invalid JSON: {e}'}, 400)
        except Exception as e:
            self.send_json({'ok': False, 'error': str(e)}, 500)
    def handle_subs_delete(self):
        """Delete a subcontractor by name+trade or index.
        Body: {name: "...", trade: "..."} or {index: N}"""
        try:
            length = int(self.headers.get('Content-Length', 0))
            if length == 0:
                self.send_json({'ok': False, 'error': 'Empty body'}, 400)
                return
            payload = json.loads(self.rfile.read(length))

            if os.path.exists(SUBS_FILE):
                with open(SUBS_FILE) as f:
                    subs = json.load(f)
            else:
                subs = []

            if 'index' in payload:
                idx = int(payload['index'])
                if 0 <= idx < len(subs):
                    subs.pop(idx)
            elif 'name' in payload:
                trade = payload.get('trade', '')
                subs = [s for s in subs if not (
                    s.get('name', '').lower() == payload['name'].lower() and
                    s.get('trade', '').lower() == trade.lower()
                )]

            with open(SUBS_FILE, 'w') as f:
                json.dump(subs, f, indent=2)
            self.send_json({'ok': True, 'count': len(subs)})
        except Exception as e:
            self.send_json({'ok': False, 'error': str(e)}, 500)
    def _ops_load(self):
        """Load the ops JSON file, returning a dict of collections."""
        if os.path.exists(OPS_FILE):
            try:
                with open(OPS_FILE) as f:
                    return json.load(f)
            except Exception:
                pass
        return {
            'tasks': [], 'punch': [], 'rfis': [], 'cos': [],
            'deliveries': [], 'crew': [], 'incidents': [], 'toolbox': [],
            'dailyreports': [], 'blocks': [], 'permits': [], 'inspections': [],
            'submittals': [], 'liens': [], 'planrevs': [], 'meetings': [],
            'contacts': [], 'photos': [], 'reminders': [], 'opportunities': [],
        }
    def _ops_save(self, data):
        with open(OPS_FILE, 'w') as f:
            json.dump(data, f, indent=2)
    def handle_ops_get(self):
        """GET /api/ops?collection=punch&project=xxx
        If no collection param, returns the entire ops object."""
        try:
            from urllib.parse import urlparse, parse_qs
            qs = parse_qs(urlparse(self.path).query)
            ops = self._ops_load()
            coll = qs.get('collection', [None])[0]
            project = qs.get('project', [None])[0]
            if coll:
                items = ops.get(coll, [])
                if project:
                    items = [i for i in items if i.get('project', '').lower() == project.lower()]
                self.send_json({'collection': coll, 'items': items, 'count': len(items)})
            else:
                self.send_json(ops)
        except Exception as e:
            self.send_json({'error': str(e)}, 500)
    def handle_ops_post(self):
        """POST /api/ops
        Body: {collection: 'punch', item: {...}} to add
        Body: {collection: 'punch', id: 'xxx', updates: {...}} to update
        Body: {collection: 'punch', id: 'xxx', action: 'delete'} to delete
        """
        try:
            length = int(self.headers.get('Content-Length', 0))
            if length == 0:
                self.send_json({'ok': False, 'error': 'Empty body'}, 400)
                return
            payload = json.loads(self.rfile.read(length))
            coll = payload.get('collection', '')
            if not coll:
                self.send_json({'ok': False, 'error': 'Missing collection'}, 400)
                return
            ops = self._ops_load()
            if coll not in ops:
                ops[coll] = []
            items = ops[coll]

            # DELETE mode
            if payload.get('action') == 'delete':
                item_id = payload.get('id', '')
                if item_id:
                    ops[coll] = [i for i in items if i.get('id') != item_id]
                    self._ops_save(ops)
                    self.send_json({'ok': True, 'remaining': len(ops[coll])})
                    return

            # UPDATE mode
            item_id = payload.get('id', '')
            if item_id and 'updates' in payload:
                for i, it in enumerate(items):
                    if it.get('id') == item_id:
                        items[i].update(payload['updates'])
                        self._ops_save(ops)
                        self.send_json({'ok': True, 'item': items[i]})
                        return
                self.send_json({'ok': False, 'error': 'Item not found'}, 404)
                return

            # ADD mode
            item = payload.get('item', {})
            if not item:
                self.send_json({'ok': False, 'error': 'Missing item'}, 400)
                return
            # Generate ID if not provided
            if not item.get('id'):
                item['id'] = f'{coll[:4]}-{secrets.token_hex(3)}'
            item['created_at'] = item.get('created_at', time.strftime('%Y-%m-%d %H:%M'))
            items.append(item)
            self._ops_save(ops)
            self.send_json({'ok': True, 'id': item['id'], 'count': len(items)})
        except json.JSONDecodeError as e:
            self.send_json({'ok': False, 'error': f'Invalid JSON: {e}'}, 400)
        except Exception as e:
            self.send_json({'ok': False, 'error': str(e)}, 500)

