#!/usr/bin/env python3
"""
BuilderTrend REST API Client (v2)
Stdlib-only — no pip dependencies. API key auth.

Base URL: https://api.buildertrend.com/v2
Auth: API Key (x-api-key header)

Usage:
  from buildertrend_client import BuilderTrendClient
  bt = BuilderTrendClient(api_key='...')
  jobs = bt.list_jobs()
  bt.create_todo(job_id=123, name='Fix water damage suite 200', assigned='Paul')
"""

import json
import os
import time
import urllib.request
import urllib.error
import urllib.parse
from .key_store import get_key

# ═══════════════════════════════════════════════════════════════
# CONFIG — loaded from env vars or key store
# ═══════════════════════════════════════════════════════════════
BT_BASE = os.environ.get('BT_BASE_URL', 'https://api.buildertrend.com/v2')
BT_API_KEY = get_key('buildertrend', 'bt_api_key') or os.environ.get('BT_API_KEY', '')


class BuilderTrendClient:
    """Stdlib BuilderTrend REST API client (v2)."""

    def __init__(self, api_key=None):
        self.api_key = api_key or get_key('buildertrend', 'bt_api_key') or os.environ.get('BT_API_KEY', '')

    # ─── Core HTTP ─────────────────────────────────────────────

    def _api(self, method, path, body=None, params=None):
        """Make an authenticated API call."""
        url = f"{BT_BASE}{path}"
        if params:
            url += '?' + urllib.parse.urlencode(params)

        data = json.dumps(body).encode() if body else None
        req = urllib.request.Request(url, data=data, method=method)
        req.add_header('x-api-key', self.api_key)
        req.add_header('Accept', 'application/json')
        if body:
            req.add_header('Content-Type', 'application/json')

        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                if r.status == 204:
                    return None
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            err_body = e.read().decode(errors='replace')
            raise BuilderTrendError(f"BuilderTrend {method} {path} → HTTP {e.code}: {err_body[:500]}") from e

    def health(self):
        """Check if BuilderTrend API is reachable."""
        if not self.api_key:
            return {'connected': False, 'error': 'Not configured — set BT_API_KEY env var'}
        try:
            self._api('GET', '/jobs', params={'per_page': '1'})
            return {'connected': True}
        except BuilderTrendError as e:
            return {'connected': False, 'error': str(e)[:200]}

    # ─── 1. Jobs/Projects ──────────────────────────────────────

    def list_jobs(self, status=None):
        """GET /v2/jobs — List all jobs/projects."""
        params = {'per_page': '100'}
        if status:
            params['status'] = status
        return self._api('GET', '/jobs', params=params)

    def get_job(self, job_id):
        """GET /v2/jobs/{id}"""
        return self._api('GET', f'/jobs/{job_id}')

    def list_active_jobs(self, api_key):
        """GET /api/v1/jobs — list active jobs using v1 endpoint with a specific API key.

        Used for testing connectivity with a user-provided key.
        """
        url = 'https://api.buildertrend.com/api/v1/jobs'
        req = urllib.request.Request(url, method='GET')
        req.add_header('x-api-key', api_key)
        req.add_header('Accept', 'application/json')
        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            err_body = e.read().decode(errors='replace')
            raise BuilderTrendError(f"BuilderTrend GET /api/v1/jobs → HTTP {e.code}: {err_body[:500]}") from e

    # ─── 2. To-Dos ─────────────────────────────────────────────

    def list_todos(self, job_id=None):
        """GET /v2/todos"""
        params = {'per_page': '100'}
        if job_id:
            params['job_id'] = job_id
        return self._api('GET', '/todos', params=params)

    def create_todo(self, name, job_id=None, assigned=None, due_date=None, notes=''):
        """POST /v2/todos"""
        body = {'name': name, 'notes': notes}
        if job_id:
            body['job_id'] = job_id
        if assigned:
            body['assigned_to'] = assigned
        if due_date:
            body['due_date'] = due_date
        return self._api('POST', '/todos', body=body)

    def complete_todo(self, todo_id):
        """PATCH /v2/todos/{id} — Mark as complete."""
        return self._api('PATCH', f'/todos/{todo_id}', body={'completed': True})

    # ─── 3. Daily Logs ─────────────────────────────────────────

    def list_daily_logs(self, job_id, date=None):
        """GET /v2/daily_logs"""
        params = {'job_id': job_id, 'per_page': '50'}
        if date:
            params['date'] = date
        return self._api('GET', '/daily_logs', params=params)

    def create_daily_log(self, job_id, date, notes='', weather='', manpower=''):
        """POST /v2/daily_logs"""
        body = {
            'job_id': job_id,
            'date': date,
            'notes': notes,
            'weather': weather,
            'manpower': manpower,
        }
        return self._api('POST', '/daily_logs', body=body)

    # ─── 4. Documents ──────────────────────────────────────────

    def list_documents(self, job_id=None):
        """GET /v2/documents"""
        params = {'per_page': '100'}
        if job_id:
            params['job_id'] = job_id
        return self._api('GET', '/documents', params=params)

    # ─── 5. Photos ─────────────────────────────────────────────

    def list_photos(self, job_id=None):
        """GET /v2/photos"""
        params = {'per_page': '100'}
        if job_id:
            params['job_id'] = job_id
        return self._api('GET', '/photos', params=params)

    def upload_photo(self, job_id, filepath, caption=''):
        """POST /v2/photos — Upload photo from file path."""
        import uuid
        boundary = f'----ProBotBT{uuid.uuid4().hex[:16]}'

        with open(filepath, 'rb') as f:
            file_data = f.read()

        filename = os.path.basename(filepath)
        body = (
            f'--{boundary}\r\n'
            f'Content-Disposition: form-data; name="job_id"\r\n\r\n'
            f'{job_id}\r\n'
            f'--{boundary}\r\n'
            f'Content-Disposition: form-data; name="caption"\r\n\r\n'
            f'{caption}\r\n'
            f'--{boundary}\r\n'
            f'Content-Disposition: form-data; name="file"; filename="{filename}"\r\n'
            f'Content-Type: application/octet-stream\r\n\r\n'
        ).encode() + file_data + f'\r\n--{boundary}--\r\n'.encode()

        url = f"{BT_BASE}/photos"
        req = urllib.request.Request(url, data=body, method='POST')
        req.add_header('x-api-key', self.api_key)
        req.add_header('Content-Type', f'multipart/form-data; boundary={boundary}')

        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            err_body = e.read().decode(errors='replace')
            raise BuilderTrendError(f"Photo upload failed: {err_body[:500]}") from e

    # ─── 6. Schedules ──────────────────────────────────────────

    def list_schedule_items(self, job_id):
        """GET /v2/schedule_items"""
        return self._api('GET', '/schedule_items', params={'job_id': job_id, 'per_page': '100'})

    def update_schedule_item(self, item_id, updates):
        """PATCH /v2/schedule_items/{id}"""
        return self._api('PATCH', f'/schedule_items/{item_id}', body=updates)

    # ─── 7. Time Clock ─────────────────────────────────────────

    def list_time_entries(self, job_id=None, date=None):
        """GET /v2/time_entries"""
        params = {'per_page': '100'}
        if job_id:
            params['job_id'] = job_id
        if date:
            params['date'] = date
        return self._api('GET', '/time_entries', params=params)

    # ─── 8. Change Orders ──────────────────────────────────────

    def list_change_orders(self, job_id):
        """GET /v2/change_orders"""
        return self._api('GET', '/change_orders', params={'job_id': job_id, 'per_page': '100'})

    def create_change_order(self, job_id, title, amount, description=''):
        """POST /v2/change_orders"""
        body = {
            'job_id': job_id,
            'title': title,
            'amount': amount,
            'description': description,
        }
        return self._api('POST', '/change_orders', body=body)


class BuilderTrendError(Exception):
    """BuilderTrend API error."""
    pass


# ─── CLI test ────────────────────────────────────────────────────
if __name__ == '__main__':
    import sys
    bt = BuilderTrendClient()
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'health'

    if cmd == 'health':
        print(json.dumps(bt.health(), indent=2))
    elif cmd == 'jobs':
        try:
            jobs = bt.list_jobs()
            # Summary only — just names and IDs
            summary = [{'id': j.get('id'), 'name': j.get('name', j.get('project_name', 'N/A'))}
                       for j in (jobs if isinstance(jobs, list) else (jobs or {}).get('data', (jobs or {}).get('results', [])))]
            print(json.dumps(summary, indent=2))
        except Exception as e:
            print(json.dumps({'error': str(e)}))
    elif cmd == 'todos' and len(sys.argv) > 2:
        todos = bt.list_todos(job_id=int(sys.argv[2]))
        print(json.dumps(todos, indent=2)[:2000])
    else:
        print(f"Usage: python3 buildertrend_client.py [health|jobs|todos JOB_ID]")