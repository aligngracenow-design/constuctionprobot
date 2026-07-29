#!/usr/bin/env python3
"""
Bluebeam Studio REST API Client
Stdlib-only — no pip dependencies. OAuth2 auth, auto-refresh tokens.

Bluebeam Studio Base URL: https://studio-api.bluebeam.com/v1
Auth: OAuth2 (Client Credentials grant)

Usage:
  from bluebeam_client import BluebeamClient
  bb = BluebeamClient(client_id='...', client_secret='...')
  projects = bb.list_projects()
  comments = bb.extract_markup_comments(project_id='abc', doc_id='xyz')
"""

import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request

# ═══════════════════════════════════════════════════════════════
# CONFIG — loaded from env vars or passed directly
# ═══════════════════════════════════════════════════════════════
BLUEBEAM_STUDIO_BASE = os.environ.get(
    'BLUEBEAM_STUDIO_BASE_URL', 'https://studio-api.bluebeam.com/v1'
)
BLUEBEAM_TOKEN_URL = os.environ.get(
    'BLUEBEAM_TOKEN_URL', 'https://studio-api.bluebeam.com/oauth2/token'
)
BLUEBEAM_CLIENT_ID = os.environ.get('BLUEBEAM_CLIENT_ID', '')
BLUEBEAM_CLIENT_SECRET = os.environ.get('BLUEBEAM_CLIENT_SECRET', '')
TOKEN_CACHE_FILE = os.path.join(
    os.environ.get(
        'MURVIS_DATA_DIR',
        os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data'),
    ),
    'bluebeam_token.json',
)


class BluebeamError(Exception):
    """Bluebeam API error."""
    pass


class BluebeamClient:
    """Stdlib Bluebeam Studio REST API client."""

    def __init__(self, client_id=None, client_secret=None):
        self.client_id = client_id or BLUEBEAM_CLIENT_ID
        self.client_secret = client_secret or BLUEBEAM_CLIENT_SECRET
        self._token = None
        self._token_expires = 0

    # ─── Auth ──────────────────────────────────────────────────

    def _api(self, method, path, body=None, params=None):
        """Make an authenticated API call. Auto-refreshes token."""
        if not self._token or time.time() > self._token_expires - 60:
            self._refresh_token()

        url = f"{BLUEBEAM_STUDIO_BASE}{path}"
        if params:
            url += '?' + urllib.parse.urlencode(params)

        data = json.dumps(body).encode() if body else None
        req = urllib.request.Request(url, data=data, method=method)
        req.add_header('Authorization', f'Bearer {self._token}')
        if body:
            req.add_header('Content-Type', 'application/json')
        req.add_header('Accept', 'application/json')

        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read()) if r.status != 204 else None
        except urllib.error.HTTPError as e:
            err_body = e.read().decode(errors='replace')
            raise BluebeamError(
                f"Bluebeam {method} {path} → HTTP {e.code}: {err_body[:500]}"
            ) from e

    def _refresh_token(self):
        """OAuth2 Client Credentials grant → access token with file cache."""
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
            raise BluebeamError(
                "BLUEBEAM_CLIENT_ID and BLUEBEAM_CLIENT_SECRET required"
            )

        data = urllib.parse.urlencode({
            'grant_type': 'client_credentials',
            'client_id': self.client_id,
            'client_secret': self.client_secret,
        }).encode()

        req = urllib.request.Request(
            BLUEBEAM_TOKEN_URL, data=data, method='POST'
        )
        req.add_header('Content-Type', 'application/x-www-form-urlencoded')

        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                resp = json.loads(r.read())
        except urllib.error.HTTPError as e:
            err_body = e.read().decode(errors='replace')
            raise BluebeamError(
                f"OAuth token refresh failed: {err_body[:500]}"
            ) from e

        self._token = resp['access_token']
        self._token_expires = time.time() + resp.get('expires_in', 3600)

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
        """Check if Bluebeam Studio API is reachable with current credentials.

        Returns dict with connected status and studio_access flag.
        """
        if not self.client_id or not self.client_secret:
            return {
                'connected': False,
                'studio_access': False,
                'error': 'Not configured — set BLUEBEAM_CLIENT_ID + BLUEBEAM_CLIENT_SECRET',
            }
        try:
            self._refresh_token()
            self._api('GET', '/projects')
            return {'connected': True, 'studio_access': True}
        except BluebeamError as e:
            return {
                'connected': False,
                'studio_access': False,
                'error': str(e)[:200],
            }

    # ─── Projects ───────────────────────────────────────────────

    def list_projects(self):
        """GET /projects — List all Studio projects."""
        return self._api('GET', '/projects')

    def get_project(self, project_id):
        """GET /projects/{project_id} — Get single project details."""
        return self._api('GET', f'/projects/{project_id}')

    # ─── Sessions ───────────────────────────────────────────────

    def list_sessions(self, project_id):
        """GET /projects/{project_id}/sessions — List Studio Sessions."""
        return self._api('GET', f'/projects/{project_id}/sessions')

    # ─── Documents ──────────────────────────────────────────────

    def list_documents(self, project_id):
        """GET /projects/{project_id}/documents — List all documents."""
        return self._api('GET', f'/projects/{project_id}/documents')

    def get_document_metadata(self, project_id, doc_id):
        """GET /projects/{project_id}/documents/{doc_id} — Document metadata."""
        return self._api(
            'GET', f'/projects/{project_id}/documents/{doc_id}'
        )

    def search_documents(self, project_id, query):
        """GET /projects/{project_id}/documents?search={query} — Search docs."""
        return self._api(
            'GET', f'/projects/{project_id}/documents',
            params={'search': query},
        )

    # ─── Markups ────────────────────────────────────────────────

    def list_markups(self, project_id, doc_id):
        """GET /projects/{project_id}/documents/{doc_id}/markups."""
        return self._api(
            'GET', f'/projects/{project_id}/documents/{doc_id}/markups'
        )

    def get_markup_details(self, project_id, doc_id, markup_id):
        """GET /projects/{project_id}/documents/{doc_id}/markups/{markup_id}."""
        return self._api(
            'GET',
            f'/projects/{project_id}/documents/{doc_id}/markups/{markup_id}',
        )

    def extract_markup_comments(self, project_id, doc_id):
        """Pull all markups and extract text comments via regex.

        Returns list of dicts: {author, comment, page, type, status}
        This is the killer feature enabling AI to read punch notes,
        redline comments, and RFI annotations directly from Bluebeam
        markups and auto-create items in Procore, BuilderTrend, etc.
        """
        raw = self.list_markups(project_id, doc_id)

        # Bluebeam API wraps results in array or {data: [...]}
        if isinstance(raw, list):
            markups = raw
        elif isinstance(raw, dict):
            markups = raw.get('data', [])
        else:
            markups = []
        if isinstance(markups, dict):
            markups = markups.get('items', markups.get('results', []))

        def _str(v):
            return str(v).strip() if v is not None else ''

        def _safe_get(d, *keys):
            for k in keys:
                v = d.get(k) if isinstance(d, dict) else None
                if v not in (None, ''):
                    return _str(v)
            return ''

        # Regex patterns for extracting meaningful text from markup fields
        COMMENT_FIELDS = re.compile(
            r'(?:comment|text|note|content|body|reply|remark)s?',
            re.IGNORECASE,
        )

        results = []
        for m in markups:
            if not isinstance(m, dict):
                continue

            author = _safe_get(m, 'author', 'createdBy', 'creator', 'user', 'owner')
            page = _safe_get(m, 'page', 'pageNumber', 'page_number', 'sheet')

            # Extract comment text: try known comment fields, fall back to
            # any key matching a comment-like pattern
            comment = _safe_get(
                m, 'comment', 'text', 'content', 'note', 'body', 'reply',
            )
            if not comment:
                for key, val in m.items():
                    if COMMENT_FIELDS.search(key) and val:
                        comment = _str(val)
                        break

            # Try nested fields: replies[0].text, annotations[0].comment, etc.
            if not comment:
                for nested_key in ('replies', 'annotations', 'responses', 'notes'):
                    nested = m.get(nested_key, [])
                    if isinstance(nested, list) and nested:
                        first = nested[0]
                        if isinstance(first, dict):
                            comment = _safe_get(
                                first, 'text', 'comment', 'body', 'content',
                            )
                            if not author:
                                author = _safe_get(
                                    first, 'author', 'createdBy', 'user',
                                )
                            if comment:
                                break

            # Only include markups that have actual text content
            if not comment:
                # Check top-level description/name as last resort
                comment = _safe_get(m, 'description', 'name', 'label', 'title')

            mtype = _safe_get(
                m, 'type', 'markupType', 'markup_type', 'tool',
            )
            status = _safe_get(m, 'status', 'state', 'reviewStatus')

            if comment:
                results.append({
                    'author': author or 'unknown',
                    'comment': comment,
                    'page': page or '',
                    'type': mtype or 'unknown',
                    'status': status or 'open',
                })

        return results


# ─── CLI test ────────────────────────────────────────────────────
if __name__ == '__main__':
    import sys

    bb = BluebeamClient()
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'health'

    if cmd == 'health':
        print(json.dumps(bb.health(), indent=2))
    elif cmd == 'projects':
        projects = bb.list_projects()
        print(json.dumps(projects, indent=2)[:2000])
    elif cmd == 'sessions' and len(sys.argv) > 2:
        sessions = bb.list_sessions(sys.argv[2])
        print(json.dumps(sessions, indent=2)[:2000])
    elif cmd == 'documents' and len(sys.argv) > 2:
        docs = bb.list_documents(sys.argv[2])
        print(json.dumps(docs, indent=2)[:2000])
    elif cmd == 'markups' and len(sys.argv) > 3:
        markups = bb.list_markups(sys.argv[2], sys.argv[3])
        print(json.dumps(markups, indent=2)[:2000])
    elif cmd == 'comments' and len(sys.argv) > 3:
        comments = bb.extract_markup_comments(sys.argv[2], sys.argv[3])
        print(json.dumps(comments, indent=2))
    elif cmd == 'search' and len(sys.argv) > 3:
        results = bb.search_documents(sys.argv[2], sys.argv[3])
        print(json.dumps(results, indent=2)[:2000])
    else:
        print(
            "Usage: python3 bluebeam_client.py "
            "[health|projects|sessions PID|documents PID|markups PID DID|"
            "comments PID DID|search PID QUERY]"
        )
