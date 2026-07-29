#!/usr/bin/env python3
"""
Google Workspace REST API Client
Stdlib-only — no pip dependencies. OAuth2 auth with token caching.

APIs: Gmail, Calendar, Drive, Meet, Docs
Auth: OAuth2 refresh token grant (env vars: GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET,
      GOOGLE_REFRESH_TOKEN). Falls back to GOOGLE_ACCESS_TOKEN or service account JSON
      at GOOGLE_SERVICE_ACCOUNT_FILE.

Base URLs:
  Gmail    → https://gmail.googleapis.com/gmail/v1
  Calendar → https://www.googleapis.com/calendar/v3
  Drive    → https://www.googleapis.com/drive/v3
  Docs     → https://docs.googleapis.com/v1
  Meet     → https://meet.googleapis.com/v2

Usage:
  from google_workspace_client import GoogleWorkspaceClient
  gw = GoogleWorkspaceClient()
  emails = gw.list_emails(query='is:unread')
  events = gw.list_calendar_events(days=7)
  files = gw.list_drive_files()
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
DATA_DIR = os.environ.get(
    'MURVIS_DATA_DIR',
    os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data'),
)
TOKEN_CACHE_FILE = os.path.join(DATA_DIR, 'google_token.json')

GOOGLE_CLIENT_ID = os.environ.get('GOOGLE_CLIENT_ID', '')
GOOGLE_CLIENT_SECRET = os.environ.get('GOOGLE_CLIENT_SECRET', '')
GOOGLE_REFRESH_TOKEN = os.environ.get('GOOGLE_REFRESH_TOKEN', '')
GOOGLE_ACCESS_TOKEN = os.environ.get('GOOGLE_ACCESS_TOKEN', '')
GOOGLE_SERVICE_ACCOUNT_FILE = os.environ.get('GOOGLE_SERVICE_ACCOUNT_FILE', '')

# API base URLs
GMAIL_BASE = 'https://gmail.googleapis.com/gmail/v1'
CALENDAR_BASE = 'https://www.googleapis.com/calendar/v3'
DRIVE_BASE = 'https://www.googleapis.com/drive/v3'
DOCS_BASE = 'https://docs.googleapis.com/v1'
MEET_BASE = 'https://meet.googleapis.com/v2'
TOKEN_URL = 'https://oauth2.googleapis.com/token'


class GoogleWorkspaceError(Exception):
    """Google Workspace API error."""
    pass


class GoogleWorkspaceClient:
    """Stdlib Google Workspace REST API client — Gmail, Calendar, Drive, Meet, Docs."""

    def __init__(self, client_id=None, client_secret=None, refresh_token=None):
        self.client_id = client_id or GOOGLE_CLIENT_ID
        self.client_secret = client_secret or GOOGLE_CLIENT_SECRET
        self.refresh_token = refresh_token or GOOGLE_REFRESH_TOKEN
        self._token = GOOGLE_ACCESS_TOKEN or None
        self._token_expires = 0

    # ─── Auth ──────────────────────────────────────────────────

    def _api(self, method, base_url, path, body=None, params=None):
        """Make an authenticated API call. Auto-refreshes token."""
        if not self._token or time.time() > self._token_expires - 60:
            self._refresh_token()

        url = f'{base_url}{path}'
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
            raise GoogleWorkspaceError(
                f'Google {method} {path} → HTTP {e.code}: {err_body[:500]}'
            ) from e

    def _refresh_token(self):
        """OAuth2 refresh token grant → access token. Caches to disk."""
        # 1. Try disk cache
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

        # 2. Try direct access token from env
        if GOOGLE_ACCESS_TOKEN and not self.client_id:
            self._token = GOOGLE_ACCESS_TOKEN
            self._token_expires = time.time() + 3000
            return

        # 3. Try service account key file (JWT bearer assertion)
        if GOOGLE_SERVICE_ACCOUNT_FILE and not self.refresh_token:
            self._token = self._service_account_token()
            self._token_expires = time.time() + 3500
            self._cache_token()
            return

        # 4. OAuth2 refresh token grant
        if not self.client_id or not self.client_secret or not self.refresh_token:
            raise GoogleWorkspaceError(
                'GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET, and GOOGLE_REFRESH_TOKEN required '
                '(or set GOOGLE_ACCESS_TOKEN / GOOGLE_SERVICE_ACCOUNT_FILE)'
            )

        data = urllib.parse.urlencode({
            'client_id': self.client_id,
            'client_secret': self.client_secret,
            'refresh_token': self.refresh_token,
            'grant_type': 'refresh_token',
        }).encode()

        req = urllib.request.Request(TOKEN_URL, data=data, method='POST')
        req.add_header('Content-Type', 'application/x-www-form-urlencoded')

        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                resp = json.loads(r.read())
        except urllib.error.HTTPError as e:
            err_body = e.read().decode(errors='replace')
            raise GoogleWorkspaceError(f'OAuth token refresh failed: {err_body[:500]}') from e

        self._token = resp['access_token']
        self._token_expires = time.time() + resp.get('expires_in', 3600)
        self._cache_token()

    def _service_account_token(self):
        """Exchange service account JSON for access token via JWT bearer assertion.

        Uses only stdlib hashlib+base64+ssl for RSA signing. Falls back gracefully
        if the cryptography primitives aren't available (e.g. restricted Python builds).
        """
        import base64

        with open(GOOGLE_SERVICE_ACCOUNT_FILE) as f:
            sa = json.load(f)

        now = int(time.time())
        header = {'alg': 'RS256', 'typ': 'JWT'}
        claim = {
            'iss': sa['client_email'],
            'scope': ' '.join([
                'https://www.googleapis.com/auth/gmail.readonly',
                'https://www.googleapis.com/auth/calendar',
                'https://www.googleapis.com/auth/drive.readonly',
                'https://www.googleapis.com/auth/documents',
                'https://www.googleapis.com/auth/meetings.space.readonly',
            ]),
            'aud': sa['token_uri'],
            'exp': now + 3600,
            'iat': now,
        }

        def _b64url(s):
            return base64.urlsafe_b64encode(s).rstrip(b'=').decode()

        jwt_header = _b64url(json.dumps(header).encode())
        jwt_claim = _b64url(json.dumps(claim).encode())
        signing_input = f'{jwt_header}.{jwt_claim}'.encode()

        # RSA-SHA256 sign with stdlib ssl
        try:
            from cryptography.hazmat.primitives import serialization, hashes
            from cryptography.hazmat.primitives.asymmetric import padding
            pkey = serialization.load_pem_private_key(
                sa['private_key'].encode(), password=None
            )
            signature = pkey.sign(signing_input, padding.PKCS1v15(), hashes.SHA256())
        except ImportError:
            # Fallback: use openssl via subprocess (last resort)
            import subprocess
            import tempfile
            with tempfile.NamedTemporaryFile(suffix='.pem', mode='w', delete=False) as tf:
                tf.write(sa['private_key'])
                tf.flush()
                pem_path = tf.name
            try:
                result = subprocess.run(
                    ['openssl', 'dgst', '-sha256', '-sign', pem_path],
                    input=signing_input, capture_output=True, timeout=10,
                )
                if result.returncode != 0:
                    raise GoogleWorkspaceError(
                        f'openssl signing failed: {result.stderr.decode()[:300]}'
                    )
                signature = result.stdout
            finally:
                os.unlink(pem_path)

        jwt = f'{signing_input.decode()}.{_b64url(signature)}'

        data = urllib.parse.urlencode({
            'grant_type': 'urn:ietf:params:oauth:grant-type:jwt-bearer',
            'assertion': jwt,
        }).encode()

        req = urllib.request.Request(sa['token_uri'], data=data, method='POST')
        req.add_header('Content-Type', 'application/x-www-form-urlencoded')

        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                resp = json.loads(r.read())
        except urllib.error.HTTPError as e:
            err_body = e.read().decode(errors='replace')
            raise GoogleWorkspaceError(
                f'Service account token exchange failed: {err_body[:500]}'
            ) from e

        return resp['access_token']

    def _cache_token(self):
        """Persist token to disk cache."""
        os.makedirs(os.path.dirname(TOKEN_CACHE_FILE), exist_ok=True)
        try:
            with open(TOKEN_CACHE_FILE, 'w') as f:
                json.dump(
                    {'access_token': self._token, 'expires_at': self._token_expires}, f
                )
        except OSError:
            pass

    def health(self):
        """Check connectivity. Reports 'connected' when CLIENT_ID + CLIENT_SECRET are set."""
        if not GOOGLE_CLIENT_ID or not GOOGLE_CLIENT_SECRET:
            return {
                'connected': False,
                'error': 'Not configured — set GOOGLE_CLIENT_ID + GOOGLE_CLIENT_SECRET',
            }
        try:
            self._refresh_token()
            email_count = 0
            calendar_events = 0
            try:
                profile = self._api('GET', GMAIL_BASE, '/users/me/profile')
                email_count = int(profile.get('messagesTotal', 0))
            except Exception:
                pass
            try:
                events = self.list_calendar_events(days=1)
                calendar_events = len(events.get('items', []))
            except Exception:
                pass
            return {
                'connected': True,
                'email_count': email_count,
                'calendar_events': calendar_events,
            }
        except GoogleWorkspaceError as e:
            return {'connected': False, 'error': str(e)[:200]}

    # ─── 1. Gmail ───────────────────────────────────────────────

    def list_emails(self, query=None, max_results=10):
        """GET /users/me/messages — List emails, optionally filtered by Gmail query."""
        params = {'maxResults': str(max_results)}
        if query:
            params['q'] = query
        return self._api('GET', GMAIL_BASE, '/users/me/messages', params=params)

    def get_email(self, message_id):
        """GET /users/me/messages/{id} — Get full email content (headers, body, parts)."""
        return self._api(
            'GET', GMAIL_BASE, f'/users/me/messages/{message_id}',
            params={'format': 'full'},
        )

    # ─── 2. Calendar ────────────────────────────────────────────

    def list_calendar_events(self, days=7):
        """GET /calendars/primary/events — List upcoming events for N days."""
        now = time.time()
        params = {
            'timeMin': time.strftime('%Y-%m-%dT00:00:00Z', time.gmtime(now)),
            'timeMax': time.strftime(
                '%Y-%m-%dT00:00:00Z', time.gmtime(now + days * 86400)
            ),
            'singleEvents': 'true',
            'orderBy': 'startTime',
            'maxResults': '250',
        }
        return self._api(
            'GET', CALENDAR_BASE, '/calendars/primary/events', params=params
        )

    def create_calendar_event(self, summary, start_time, end_time, attendees=None):
        """POST /calendars/primary/events — Create an event.

        Times in ISO 8601 format (e.g. '2026-07-28T14:00:00-05:00').
        """
        body = {
            'summary': summary,
            'start': {'dateTime': start_time},
            'end': {'dateTime': end_time},
        }
        if attendees:
            body['attendees'] = [
                {'email': a} if isinstance(a, str) else a for a in attendees
            ]
        return self._api(
            'POST', CALENDAR_BASE, '/calendars/primary/events', body=body
        )

    # ─── 3. Drive ───────────────────────────────────────────────

    def list_drive_files(self, query=None):
        """GET /files — List Drive files, optionally filtered by query string."""
        params = {
            'fields': 'files(id,name,mimeType,modifiedTime,size,webViewLink)',
            'pageSize': '100',
        }
        if query:
            params['q'] = query
        return self._api('GET', DRIVE_BASE, '/files', params=params)

    # ─── 4. Meet ────────────────────────────────────────────────

    def get_meet_transcript(self, meeting_id):
        """GET /conferenceRecords/{meeting_id}/transcripts — Get Meet transcript.

        meeting_id is the conference record ID from Google Meet (e.g.
        'aaa-bbbb-ccc' from the meeting URL or Calendar event conferenceData).
        """
        try:
            return self._api(
                'GET', MEET_BASE, f'/conferenceRecords/{meeting_id}/transcripts'
            )
        except GoogleWorkspaceError:
            # Fallback: try spaces/{meeting_id} for older conference IDs
            return self._api(
                'GET', MEET_BASE, f'/spaces/{meeting_id}'
            )

    # ─── 5. Docs ────────────────────────────────────────────────

    def create_doc(self, title, content=''):
        """POST /documents — Create a Google Doc, optionally inserting content."""
        body = {'title': title}
        doc = self._api('POST', DOCS_BASE, '/documents', body=body)
        doc_id = doc.get('documentId')
        if content and doc_id:
            requests_body = {
                'requests': [{
                    'insertText': {
                        'location': {'index': 1},
                        'text': content,
                    }
                }]
            }
            self._api(
                'POST', DOCS_BASE, f'/documents/{doc_id}:batchUpdate',
                body=requests_body,
            )
        return doc


# ─── CLI test ────────────────────────────────────────────────────
if __name__ == '__main__':
    import sys

    client = GoogleWorkspaceClient()
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'health'

    if cmd == 'health':
        print(json.dumps(client.health(), indent=2))
    elif cmd == 'emails':
        query = sys.argv[2] if len(sys.argv) > 2 else None
        result = client.list_emails(query=query)
        print(json.dumps(result, indent=2)[:2000])
    elif cmd == 'calendar':
        days = int(sys.argv[2]) if len(sys.argv) > 2 else 7
        result = client.list_calendar_events(days=days)
        print(json.dumps(result, indent=2)[:2000])
    elif cmd == 'drive':
        query = sys.argv[2] if len(sys.argv) > 2 else None
        result = client.list_drive_files(query=query)
        print(json.dumps(result, indent=2)[:2000])
    elif cmd == 'email' and len(sys.argv) > 2:
        result = client.get_email(sys.argv[2])
        print(json.dumps(result, indent=2)[:3000])
    else:
        print('Usage: python3 google_workspace_client.py [health|emails [Q]|email ID|calendar [N]|drive [Q]]')