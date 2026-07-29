#!/usr/bin/env python3
"""
Procore REST API Client
Stdlib-only — no pip dependencies. OAuth2 auth, auto-refresh tokens.

Procore Base URL: https://api.procore.com
Auth: OAuth2 (Client Credentials grant)
Rate Limit: 3,600 requests/hour

Usage:
  from procore_client import ProcoreClient
  pc = ProcoreClient(client_id='...', client_secret='...', company_id=123)
  projects = pc.list_projects()
  rfi = pc.create_rfi(project_id=456, title='Water damage north wall', ...)
"""

import json
import os
import time
import urllib.request
import urllib.error
import urllib.parse

# ═══════════════════════════════════════════════════════════════
# CONFIG — loaded from env vars or passed directly
# ═══════════════════════════════════════════════════════════════
PROCORE_BASE = os.environ.get('PROCORE_BASE_URL', 'https://api.procore.com')
PROCORE_CLIENT_ID = os.environ.get('PROCORE_CLIENT_ID', '')
PROCORE_CLIENT_SECRET = os.environ.get('PROCORE_CLIENT_SECRET', '')
PROCORE_COMPANY_ID = int(os.environ.get('PROCORE_COMPANY_ID', '0'))
TOKEN_CACHE_FILE = os.path.join(
    os.environ.get('MURVIS_DATA_DIR', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')),
    'procore_token.json'
)


class ProcoreClient:
    """Stdlib Procore REST API client."""

    def __init__(self, client_id=None, client_secret=None, company_id=None):
        self.client_id = client_id or PROCORE_CLIENT_ID
        self.client_secret = client_secret or PROCORE_CLIENT_SECRET
        self.company_id = company_id or PROCORE_COMPANY_ID
        self._token = None
        self._token_expires = 0

    # ─── Auth ──────────────────────────────────────────────────

    def _api(self, method, path, body=None, params=None):
        """Make an authenticated API call. Auto-refreshes token."""
        if not self._token or time.time() > self._token_expires - 60:
            self._refresh_token()

        url = f"{PROCORE_BASE}{path}"
        if params:
            url += '?' + urllib.parse.urlencode(params)

        data = json.dumps(body).encode() if body else None
        req = urllib.request.Request(url, data=data, method=method)
        req.add_header('Authorization', f'Bearer {self._token}')
        req.add_header('Procore-Company-Id', str(self.company_id))
        if body:
            req.add_header('Content-Type', 'application/json')
        req.add_header('Accept', 'application/json')

        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                return json.loads(r.read()) if r.status != 204 else None
        except urllib.error.HTTPError as e:
            err_body = e.read().decode(errors='replace')
            raise ProcoreError(f"Procore {method} {path} → HTTP {e.code}: {err_body[:500]}") from e

    def _refresh_token(self):
        """OAuth2 Client Credentials grant → access token."""
        # Check cache first
        if os.path.exists(TOKEN_CACHE_FILE):
            try:
                with open(TOKEN_CACHE_FILE) as f:
                    cached = json.load(f)
                if cached.get('expires_at', 0) > time.time() + 60:
                    self._token = cached['access_token']
                    self._token_expires = cached['expires_at']
                    return
            except Exception:
                pass

        if not self.client_id or not self.client_secret:
            raise ProcoreError("PROCORE_CLIENT_ID and PROCORE_CLIENT_SECRET required")

        data = urllib.parse.urlencode({
            'grant_type': 'client_credentials',
            'client_id': self.client_id,
            'client_secret': self.client_secret,
        }).encode()

        req = urllib.request.Request(
            f"{PROCORE_BASE}/oauth/token",
            data=data, method='POST'
        )
        req.add_header('Content-Type', 'application/x-www-form-urlencoded')

        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                resp = json.loads(r.read())
        except urllib.error.HTTPError as e:
            err_body = e.read().decode(errors='replace')
            raise ProcoreError(f"OAuth token refresh failed: {err_body[:500]}") from e

        self._token = resp['access_token']
        self._token_expires = time.time() + resp.get('expires_in', 3600)

        # Cache token
        os.makedirs(os.path.dirname(TOKEN_CACHE_FILE), exist_ok=True)
        try:
            with open(TOKEN_CACHE_FILE, 'w') as f:
                json.dump({'access_token': self._token, 'expires_at': self._token_expires}, f)
        except OSError:
            pass

    def health(self):
        """Check if Procore API is reachable with current credentials."""
        if not self.client_id or not self.client_secret:
            return {'connected': False, 'error': 'Not configured — set PROCORE_CLIENT_ID + PROCORE_CLIENT_SECRET'}
        try:
            self._refresh_token()
            # Try listing one project to verify company access
            self._api('GET', '/rest/v1.0/projects', params={'per_page': '1'})
            return {'connected': True, 'company_id': self.company_id}
        except ProcoreError as e:
            return {'connected': False, 'error': str(e)[:200]}

    # ─── 1. Projects ───────────────────────────────────────────

    def list_projects(self, status=None):
        """GET /rest/v1.0/projects — List all projects."""
        params = {'company_id': self.company_id, 'per_page': '100'}
        if status:
            params['filters[status]'] = status
        return self._api('GET', '/rest/v1.0/projects', params=params)

    def get_project(self, project_id):
        """GET /rest/v1.0/projects/{id} — Get single project."""
        return self._api('GET', f'/rest/v1.0/projects/{project_id}')

    # ─── 2. RFIs ───────────────────────────────────────────────

    def list_rfis(self, project_id, status=None):
        """GET /rest/v1.0/projects/{project_id}/rfis"""
        params = {'per_page': '100'}
        if status:
            params['filters[status]'] = status
        return self._api('GET', f'/rest/v1.0/projects/{project_id}/rfis', params=params)

    def create_rfi(self, project_id, subject, question, assignee_id=None, due_date=None):
        """POST /rest/v1.0/projects/{project_id}/rfis"""
        body = {
            'rfi': {
                'subject': subject,
                'question': {'body': question},
            }
        }
        if assignee_id:
            body['rfi']['assignee_id'] = assignee_id
        if due_date:
            body['rfi']['due_date'] = due_date
        return self._api('POST', f'/rest/v1.0/projects/{project_id}/rfis', body=body)

    def get_rfi(self, project_id, rfi_id):
        """GET /rest/v1.0/projects/{project_id}/rfis/{id}"""
        return self._api('GET', f'/rest/v1.0/projects/{project_id}/rfis/{rfi_id}')

    # ─── 3. Submittals ─────────────────────────────────────────

    def list_submittals(self, project_id, status=None):
        """GET /rest/v1.0/projects/{project_id}/submittals"""
        params = {'per_page': '100'}
        if status:
            params['filters[status]'] = status
        return self._api('GET', f'/rest/v1.0/projects/{project_id}/submittals', params=params)

    def create_submittal(self, project_id, title, submittal_type='Other'):
        """POST /rest/v1.0/projects/{project_id}/submittals — Create draft submittal."""
        body = {
            'submittal': {
                'title': title,
                'type': submittal_type,
            }
        }
        return self._api('POST', f'/rest/v1.0/projects/{project_id}/submittals', body=body)

    # ─── 4. Punch Items ────────────────────────────────────────

    def list_punch_items(self, project_id, status=None):
        """GET /rest/v1.0/projects/{project_id}/punch_items"""
        params = {'per_page': '100'}
        if status:
            params['filters[status]'] = status
        return self._api('GET', f'/rest/v1.0/projects/{project_id}/punch_list/punch_items', params=params)

    def create_punch_item(self, project_id, name, description='', assigned_id=None, due_date=None):
        """POST /rest/v1.0/projects/{project_id}/punch_items"""
        body = {
            'punch_item': {
                'name': name,
                'description': description,
            }
        }
        if assigned_id:
            body['punch_item']['assigned_id'] = assigned_id
        if due_date:
            body['punch_item']['due_date'] = due_date
        return self._api('POST', f'/rest/v1.0/projects/{project_id}/punch_list/punch_items', body=body)

    def update_punch_item(self, project_id, punch_id, updates):
        """PATCH /rest/v1.0/projects/{project_id}/punch_items/{id}"""
        body = {'punch_item': updates}
        return self._api('PATCH', f'/rest/v1.0/projects/{project_id}/punch_list/punch_items/{punch_id}', body=body)

    # ─── 5. Daily Logs ─────────────────────────────────────────

    def list_daily_logs(self, project_id, date=None):
        """GET /rest/v1.0/projects/{project_id}/daily_logs"""
        params = {'per_page': '50'}
        if date:
            params['filters[date]'] = date
        return self._api('GET', f'/rest/v1.0/projects/{project_id}/daily_logs', params=params)

    def create_daily_log(self, project_id, date, notes='', weather=''):
        """POST /rest/v1.0/projects/{project_id}/daily_logs"""
        body = {
            'daily_log': {
                'date': date,
                'notes': notes,
            }
        }
        if weather:
            body['daily_log']['weather'] = weather
        return self._api('POST', f'/rest/v1.0/projects/{project_id}/daily_logs', body=body)

    # ─── 6. Drawings ───────────────────────────────────────────

    def list_drawings(self, project_id):
        """GET /rest/v1.0/projects/{project_id}/drawings"""
        return self._api('GET', f'/rest/v1.0/projects/{project_id}/drawings', params={'per_page': '100'})

    # ─── 7. Documents ──────────────────────────────────────────

    def list_documents(self, project_id):
        """GET /rest/v1.0/projects/{project_id}/documents"""
        return self._api('GET', f'/rest/v1.0/projects/{project_id}/documents', params={'per_page': '100'})

    # ─── 8. Schedules ──────────────────────────────────────────

    def get_schedule(self, project_id):
        """GET /rest/v1.0/projects/{project_id}/schedule"""
        return self._api('GET', f'/rest/v1.0/projects/{project_id}/schedule')

    def update_schedule_task(self, project_id, task_id, updates):
        """PATCH /rest/v1.0/projects/{project_id}/schedule/tasks/{task_id}"""
        return self._api('PATCH', f'/rest/v1.0/projects/{project_id}/schedule/tasks/{task_id}', body=updates)

    # ─── 9. Photos (Images) ────────────────────────────────────

    def list_images(self, project_id):
        """GET /rest/v1.0/projects/{project_id}/images"""
        return self._api('GET', f'/rest/v1.0/projects/{project_id}/images', params={'per_page': '100'})

    def upload_image(self, project_id, filepath, description=''):
        """POST /rest/v1.0/projects/{project_id}/images — Upload photo from file path."""
        import uuid
        boundary = f'----ProBotProcore{uuid.uuid4().hex[:16]}'

        with open(filepath, 'rb') as f:
            file_data = f.read()

        filename = os.path.basename(filepath)
        body = (
            f'--{boundary}\r\n'
            f'Content-Disposition: form-data; name="image[description]"\r\n\r\n'
            f'{description}\r\n'
            f'--{boundary}\r\n'
            f'Content-Disposition: form-data; name="image[data]"; filename="{filename}"\r\n'
            f'Content-Type: application/octet-stream\r\n\r\n'
        ).encode() + file_data + f'\r\n--{boundary}--\r\n'.encode()

        # Use low-level request for multipart
        url = f"{PROCORE_BASE}/rest/v1.0/projects/{project_id}/images"
        req = urllib.request.Request(url, data=body, method='POST')
        req.add_header('Authorization', f'Bearer {self._token}')
        req.add_header('Procore-Company-Id', str(self.company_id))
        req.add_header('Content-Type', f'multipart/form-data; boundary={boundary}')

        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            err_body = e.read().decode(errors='replace')
            raise ProcoreError(f"Image upload failed: {err_body[:500]}") from e

    # ─── 10. Meetings ──────────────────────────────────────────

    def list_meetings(self, project_id):
        """GET /rest/v1.0/projects/{project_id}/meetings"""
        return self._api('GET', f'/rest/v1.0/projects/{project_id}/meetings', params={'per_page': '50'})

    def get_meeting(self, project_id, meeting_id):
        """GET /rest/v1.0/projects/{project_id}/meetings/{id}"""
        return self._api('GET', f'/rest/v1.0/projects/{project_id}/meetings/{meeting_id}')

    # ─── 11. Companies/Subs ────────────────────────────────────

    def list_companies(self):
        """GET /rest/v1.0/companies — List subcontractors and vendors."""
        return self._api('GET', '/rest/v1.0/companies', params={'company_id': self.company_id, 'per_page': '100'})


class ProcoreError(Exception):
    """Procore API error."""
    pass


# ─── CLI test ────────────────────────────────────────────────────
if __name__ == '__main__':
    import sys
    pc = ProcoreClient()
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'health'

    if cmd == 'health':
        print(json.dumps(pc.health(), indent=2))
    elif cmd == 'projects':
        projects = pc.list_projects()
        print(json.dumps(projects, indent=2)[:2000])
    elif cmd == 'rfis' and len(sys.argv) > 2:
        rfis = pc.list_rfis(int(sys.argv[2]))
        print(json.dumps(rfis, indent=2)[:2000])
    else:
        print(f"Usage: python3 procore_client.py [health|projects|rfis PROJECT_ID]")