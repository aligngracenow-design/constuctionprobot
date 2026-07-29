#!/usr/bin/env python3
"""
Autodesk Construction Cloud / APS (Forge) REST API Client
Stdlib-only — no pip dependencies. OAuth2 2-legged auth, token caching.

Base URL: https://developer.api.autodesk.com
Auth: OAuth2 (Client Credentials grant, 2-legged)
Scope: data:read data:write account:read

Usage:
  from autodesk_construction_cloud_client import AutodeskConstructionCloudClient
  acc = AutodeskConstructionCloudClient(client_id='...', client_secret='...')
  projects = acc.list_projects()
  issues = acc.list_issues(project_id='b.XXXX')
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
APS_BASE = os.environ.get('AUTODESK_BASE_URL', 'https://developer.api.autodesk.com')
AUTODESK_CLIENT_ID = os.environ.get('AUTODESK_CLIENT_ID', '')
AUTODESK_CLIENT_SECRET = os.environ.get('AUTODESK_CLIENT_SECRET', '')
AUTODESK_ACCOUNT_ID = os.environ.get('AUTODESK_ACCOUNT_ID', '')
TOKEN_SCOPE = 'data:read data:write account:read'
TOKEN_CACHE_FILE = os.path.join(
    os.environ.get('MURVIS_DATA_DIR', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')),
    'autodesk_token.json'
)


class AutodeskConstructionCloudClient:
    """Stdlib Autodesk Construction Cloud / APS REST API client."""

    def __init__(self, client_id=None, client_secret=None, account_id=None):
        self.client_id = client_id or AUTODESK_CLIENT_ID
        self.client_secret = client_secret or AUTODESK_CLIENT_SECRET
        self.account_id = account_id or AUTODESK_ACCOUNT_ID
        self._token = None
        self._token_expires = 0

    # ─── Auth ──────────────────────────────────────────────────

    def _api(self, method, path, body=None, params=None):
        """Make an authenticated API call. Auto-refreshes token."""
        if not self._token or time.time() > self._token_expires - 60:
            self._refresh_token()

        url = f"{APS_BASE}{path}"
        if params:
            url += '?' + urllib.parse.urlencode(params)

        data = json.dumps(body).encode() if body else None
        req = urllib.request.Request(url, data=data, method=method)
        req.add_header('Authorization', f'Bearer {self._token}')
        if body:
            req.add_header('Content-Type', 'application/json')
        req.add_header('Accept', 'application/json')

        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                return json.loads(r.read()) if r.status != 204 else None
        except urllib.error.HTTPError as e:
            err_body = e.read().decode(errors='replace')
            raise AutodeskCCError(f"APS {method} {path} → HTTP {e.code}: {err_body[:500]}") from e

    def _refresh_token(self):
        """OAuth2 2-legged (Client Credentials) → access token."""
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
            raise AutodeskCCError(
                "AUTODESK_CLIENT_ID and AUTODESK_CLIENT_SECRET required"
            )

        data = urllib.parse.urlencode({
            'grant_type': 'client_credentials',
            'client_id': self.client_id,
            'client_secret': self.client_secret,
            'scope': TOKEN_SCOPE,
        }).encode()

        req = urllib.request.Request(
            f"{APS_BASE}/authentication/v2/token",
            data=data, method='POST'
        )
        req.add_header('Content-Type', 'application/x-www-form-urlencoded')

        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                resp = json.loads(r.read())
        except urllib.error.HTTPError as e:
            err_body = e.read().decode(errors='replace')
            raise AutodeskCCError(f"OAuth token refresh failed: {err_body[:500]}") from e

        self._token = resp['access_token']
        self._token_expires = time.time() + resp.get('expires_in', 3600)

        # Cache token
        os.makedirs(os.path.dirname(TOKEN_CACHE_FILE), exist_ok=True)
        try:
            with open(TOKEN_CACHE_FILE, 'w') as f:
                json.dump({
                    'access_token': self._token,
                    'expires_at': self._token_expires,
                }, f)
        except OSError:
            pass

    def health(self):
        """Check if Autodesk API is reachable with current credentials."""
        if not self.client_id or not self.client_secret:
            return {
                'connected': False,
                'error': 'Not configured — set AUTODESK_CLIENT_ID + AUTODESK_CLIENT_SECRET',
            }
        try:
            self._refresh_token()
            # Verify by listing one project if account_id is set
            if self.account_id:
                self._api(
                    'GET',
                    f'/construction/admin/v1/accounts/{self.account_id}/projects',
                    params={'limit': '1'},
                )
            return {'connected': True, 'account_id': self.account_id or None}
        except AutodeskCCError as e:
            return {'connected': False, 'error': str(e)[:200]}

    def _require_account(self):
        """Ensure account_id is set before calling account-scoped endpoints."""
        if not self.account_id:
            raise AutodeskCCError(
                "AUTODESK_ACCOUNT_ID required — set env var or pass account_id"
            )

    # ─── 1. Projects ───────────────────────────────────────────

    def list_projects(self):
        """GET /construction/admin/v1/accounts/{account_id}/projects — ACC/BIM 360 projects."""
        self._require_account()
        params = {'limit': '100'}
        return self._api(
            'GET',
            f'/construction/admin/v1/accounts/{self.account_id}/projects',
            params=params,
        )

    def get_project(self, project_id):
        """GET /construction/admin/v1/projects/{project_id} — Get single project."""
        return self._api('GET', f'/construction/admin/v1/projects/{project_id}')

    # ─── 2. Issues (ACC Issues = RFIs/punch equivalent) ────────

    def list_issues(self, project_id, status=None):
        """GET /construction/issues/v1/projects/{project_id}/issues"""
        params = {'limit': '100'}
        if status:
            params['filter[status]'] = status
        return self._api(
            'GET',
            f'/construction/issues/v1/projects/{project_id}/issues',
            params=params,
        )

    def create_issue(self, project_id, title, description, assigned_to=None):
        """POST /construction/issues/v1/projects/{project_id}/issues"""
        body = {
            'title': title,
            'description': description,
        }
        if assigned_to:
            body['assignedTo'] = assigned_to
        return self._api(
            'POST',
            f'/construction/issues/v1/projects/{project_id}/issues',
            body=body,
        )

    # ─── 3. RFIs ───────────────────────────────────────────────

    def list_rfis(self, project_id, status=None):
        """GET /construction/rfis/v1/projects/{project_id}/rfis"""
        params = {'limit': '100'}
        if status:
            params['filter[status]'] = status
        return self._api(
            'GET',
            f'/construction/rfis/v1/projects/{project_id}/rfis',
            params=params,
        )

    # ─── 4. Checklists ─────────────────────────────────────────

    def list_checklists(self, project_id, status=None):
        """GET /construction/checklists/v1/projects/{project_id}/checklists"""
        params = {'limit': '100'}
        if status:
            params['filter[status]'] = status
        return self._api(
            'GET',
            f'/construction/checklists/v1/projects/{project_id}/checklists',
            params=params,
        )

    # ─── 5. Documents (BIM 360 Docs) ───────────────────────────

    def list_documents(self, project_id, folder_id=None):
        """GET /bim360/docs/v1/projects/{project_id}/folders/{folder_id}/contents"""
        fid = folder_id or 'root'
        params = {'limit': '100'}
        return self._api(
            'GET',
            f'/bim360/docs/v1/projects/{project_id}/folders/{fid}/contents',
            params=params,
        )

    def get_document_versions(self, project_id, item_id):
        """GET /data/v1/projects/{project_id}/items/{item_id}/versions"""
        params = {'limit': '50'}
        return self._api(
            'GET',
            f'/data/v1/projects/{project_id}/items/{item_id}/versions',
            params=params,
        )

    # ─── 6. Assets ─────────────────────────────────────────────

    def list_assets(self, project_id, status=None):
        """GET /construction/assets/v1/projects/{project_id}/assets"""
        params = {'limit': '100'}
        if status:
            params['filter[status]'] = status
        return self._api(
            'GET',
            f'/construction/assets/v1/projects/{project_id}/assets',
            params=params,
        )

    # ─── 7. Daily Logs ─────────────────────────────────────────

    def list_daily_logs(self, project_id, date=None):
        """GET /construction/dailylogs/v1/projects/{project_id}/daily-logs"""
        params = {'limit': '50'}
        if date:
            params['filter[date]'] = date
        return self._api(
            'GET',
            f'/construction/dailylogs/v1/projects/{project_id}/daily-logs',
            params=params,
        )


class AutodeskCCError(Exception):
    """Autodesk Construction Cloud API error."""
    pass


# ─── CLI test ────────────────────────────────────────────────────
if __name__ == '__main__':
    import sys
    acc = AutodeskConstructionCloudClient()
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'health'

    if cmd == 'health':
        print(json.dumps(acc.health(), indent=2))
    elif cmd == 'projects':
        projects = acc.list_projects()
        print(json.dumps(projects, indent=2)[:2000])
    elif cmd == 'issues' and len(sys.argv) > 2:
        issues = acc.list_issues(sys.argv[2])
        print(json.dumps(issues, indent=2)[:2000])
    elif cmd == 'rfis' and len(sys.argv) > 2:
        rfis = acc.list_rfis(sys.argv[2])
        print(json.dumps(rfis, indent=2)[:2000])
    elif cmd == 'docs' and len(sys.argv) > 2:
        docs = acc.list_documents(sys.argv[2])
        print(json.dumps(docs, indent=2)[:2000])
    else:
        print(
            "Usage: python3 autodesk_construction_cloud_client.py "
            "[health|projects|issues PROJECT_ID|rfis PROJECT_ID|docs PROJECT_ID]"
        )
