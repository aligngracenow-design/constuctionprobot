#!/usr/bin/env python3
"""
Monday.com REST API v2 Client
Stdlib-only — no pip dependencies. API Key auth over GraphQL POST.

Base URL: https://api.monday.com/v2
Auth: API Key (v2 token from Monday.com Admin → API)
All requests: POST with JSON body {"query": "<GraphQL>"}
Responses:  {data: {...}} or {errors: [...]}

Integration: PMs update Monday boards → ProBot reads → alerts field team
via Telegram. Field team texts updates → ProBot writes to Monday.

Usage:
  from monday_client import MondayClient
  mc = MondayClient(api_key='...')
  workspaces = mc.list_workspaces()
  items = mc.list_items(board_id=123456)
  mc.create_item(board_id=123456, group_id='new_group',
                 item_name='Fix leak', column_values={'status': 'In Progress'})
"""

import json
import os
import time
import urllib.request
import urllib.error

# ═══════════════════════════════════════════════════════════════
# CONFIG
# ═══════════════════════════════════════════════════════════════
MONDAY_BASE = os.environ.get('MONDAY_BASE_URL', 'https://api.monday.com/v2')
MONDAY_API_KEY = os.environ.get('MONDAY_API_KEY', '')


class MondayClient:
    """Stdlib Monday.com REST API v2 client (GraphQL over POST)."""

    def __init__(self, api_key=None):
        self.api_key = api_key or MONDAY_API_KEY

    # ─── Core ──────────────────────────────────────────────────

    def _query(self, graphql_query, variables=None):
        """POST a GraphQL query to /v2. Raises MondayError on errors."""
        body = {'query': graphql_query}
        if variables:
            body['variables'] = variables
        data = json.dumps(body).encode()
        req = urllib.request.Request(MONDAY_BASE, data=data, method='POST')
        req.add_header('Authorization', self.api_key)
        req.add_header('Content-Type', 'application/json')
        req.add_header('Accept', 'application/json')
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                resp = json.loads(r.read())
        except urllib.error.HTTPError as e:
            err_body = e.read().decode(errors='replace')
            raise MondayError(f'Monday API → HTTP {e.code}: {err_body[:500]}') from e
        if resp.get('errors'):
            msgs = [e.get('message', str(e)) for e in resp['errors']]
            raise MondayError('; '.join(msgs[:5]))
        return resp.get('data', {})

    def health(self):
        """→ {connected: bool, workspace_count: int}"""
        if not self.api_key:
            return {'connected': False, 'workspace_count': 0,
                    'error': 'Not configured — set MONDAY_API_KEY'}
        try:
            data = self._query('query { workspaces { id } }')
            return {'connected': True,
                    'workspace_count': len(data.get('workspaces', []))}
        except MondayError as e:
            return {'connected': False, 'workspace_count': 0,
                    'error': str(e)[:200]}

    # ─── 1. Workspaces ─────────────────────────────────────────

    def list_workspaces(self):
        """→ [{id, name, description}, ...]"""
        return self._query(
            'query { workspaces { id name description } }'
        ).get('workspaces', [])

    # ─── 2. Boards ─────────────────────────────────────────────

    def list_boards(self, workspace_id=None):
        """→ [{id, name, state, board_folder_id}, ...]"""
        ws_filter = f'(workspace_ids: [{workspace_id}])' if workspace_id else ''
        return self._query(
            f'query {{ boards{ws_filter} {{ id name state board_folder_id }} }}'
        ).get('boards', [])

    def get_board(self, board_id):
        """→ {id, name, state, items[], columns[], groups[]}"""
        data = self._query(f"""
            query {{ boards(ids: [{board_id}]) {{
                id name state description board_kind
                items {{ id name state }}
                columns {{ id title type }}
                groups {{ id title color }}
            }} }}
        """)
        boards = data.get('boards', [])
        return boards[0] if boards else None

    # ─── 3. Items ──────────────────────────────────────────────

    def list_items(self, board_id):
        """→ [{id, name, state, created_at, updated_at, column_values, group}, ...]"""
        data = self._query(f"""
            query {{ boards(ids: [{board_id}]) {{
                items {{
                    id name state created_at updated_at
                    column_values {{ id text value }}
                    group {{ id title }}
                }}
            }} }}
        """)
        boards = data.get('boards', [])
        return boards[0].get('items', []) if boards else []

    def create_item(self, board_id, group_id, item_name, column_values=None):
        """Create an item. column_values is dict → JSON-encoded automatically."""
        cv_json = json.dumps(json.dumps(column_values or {}))
        return self._query(f"""
            mutation {{ create_item(
                board_id: {board_id}, group_id: "{group_id}",
                item_name: "{self._escape(item_name)}",
                column_values: {cv_json}
            ) {{ id name }} }}
        """).get('create_item')

    def update_item(self, board_id, item_id, column_values):
        """Update column values on an item. column_values: dict of col_id → value."""
        cv_json = json.dumps(json.dumps(column_values))
        return self._query(f"""
            mutation {{ change_multiple_column_values(
                board_id: {board_id}, item_id: {item_id},
                column_values: {cv_json}
            ) {{ id name }} }}
        """).get('change_multiple_column_values')

    def move_item(self, item_id, group_id):
        """Move item to another group on the same board."""
        return self._query(f"""
            mutation {{ move_item_to_group(
                item_id: {item_id}, group_id: "{group_id}"
            ) {{ id }} }}
        """).get('move_item_to_group')

    # ─── 4. Users ──────────────────────────────────────────────

    def list_users(self):
        """→ [{id, name, email}, ...]"""
        return self._query(
            'query { users { id name email } }'
        ).get('users', [])

    # ─── 5. Updates ────────────────────────────────────────────

    def list_updates(self, item_id, limit=25):
        """→ [{id, body, created_at, creator: {name}}, ...]"""
        data = self._query(f"""
            query {{ items(ids: [{item_id}]) {{
                updates(limit: {limit}) {{
                    id body created_at
                    creator {{ name }}
                }}
            }} }}
        """)
        items = data.get('items', [])
        return items[0].get('updates', []) if items else []

    def create_update(self, item_id, body):
        """Post a comment/update on an item."""
        return self._query(f"""
            mutation {{ create_update(
                item_id: {item_id}, body: "{self._escape(body)}"
            ) {{ id created_at }} }}
        """).get('create_update')

    # ─── 6. Search ─────────────────────────────────────────────

    def search(self, board_id, query):
        """Search items by name on a board → [{id, name, board: {id, name}}, ...]"""
        return self._query(f"""
            query {{ items_by_column_values(
                board_id: {board_id},
                column_id: "name",
                column_value: "{self._escape(query)}"
            ) {{ id name board {{ id name }} }} }}
        """).get('items_by_column_values', [])

    # ─── Helpers ───────────────────────────────────────────────

    @staticmethod
    def _escape(s):
        """Escape a string for embedding inside GraphQL double-quoted strings."""
        return (s.replace('\\', '\\\\').replace('"', '\\"')
                .replace('\n', '\\n').replace('\r', '\\r').replace('\t', '\\t'))


class MondayError(Exception):
    """Monday.com API error."""
    pass


# ─── CLI test ────────────────────────────────────────────────────
if __name__ == '__main__':
    import sys

    try:
        mc = MondayClient()
    except MondayError as e:
        print(f'ERROR: {e}')
        sys.exit(1)

    cmd = sys.argv[1] if len(sys.argv) > 1 else 'health'

    if cmd == 'health':
        print(json.dumps(mc.health(), indent=2))
    elif cmd == 'workspaces':
        print(json.dumps(mc.list_workspaces(), indent=2)[:3000])
    elif cmd == 'boards':
        ws_id = int(sys.argv[2]) if len(sys.argv) > 2 else None
        print(json.dumps(mc.list_boards(workspace_id=ws_id), indent=2)[:3000])
    elif cmd == 'board' and len(sys.argv) > 2:
        print(json.dumps(mc.get_board(int(sys.argv[2])), indent=2)[:3000])
    elif cmd == 'items' and len(sys.argv) > 2:
        print(json.dumps(mc.list_items(int(sys.argv[2])), indent=2)[:3000])
    elif cmd == 'users':
        print(json.dumps(mc.list_users(), indent=2)[:3000])
    elif cmd == 'search' and len(sys.argv) > 3:
        print(json.dumps(mc.search(int(sys.argv[2]), sys.argv[3]), indent=2)[:3000])
    elif cmd == 'updates' and len(sys.argv) > 2:
        print(json.dumps(mc.list_updates(int(sys.argv[2])), indent=2)[:3000])
    else:
        print(
            'Usage: python3 monday_client.py [health|workspaces|boards [WS_ID]|'
            'board BOARD_ID|items BOARD_ID|users|search BOARD_ID QUERY|'
            'updates ITEM_ID]'
        )
