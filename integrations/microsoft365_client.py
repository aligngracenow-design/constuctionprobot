#!/usr/bin/env python3
"""
Microsoft 365 / Microsoft Graph REST API Client
Stdlib-only — no pip dependencies. OAuth2 auth, auto-refresh tokens.

Base URL: https://graph.microsoft.com/v1.0
Auth: OAuth2 (Client Credentials grant)
Token endpoint: https://login.microsoftonline.com/{tenant_id}/oauth2/v2.0/token

Services: Outlook Mail, Calendar, Teams, SharePoint, OneDrive, Microsoft Search

Usage:
  from microsoft365_client import Microsoft365Client
  ms = Microsoft365Client(client_id='...', client_secret='...', tenant_id='...')
  emails = ms.list_emails()
  ms.send_email(user_id='me', to=['bob@acme.com'], subject='Hi', body='Hello!')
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
MS_BASE = os.environ.get('MS_GRAPH_BASE_URL', 'https://graph.microsoft.com/v1.0')
MS_CLIENT_ID = os.environ.get('MS_CLIENT_ID', '')
MS_CLIENT_SECRET = os.environ.get('MS_CLIENT_SECRET', '')
MS_TENANT_ID = os.environ.get('MS_TENANT_ID', '')
TOKEN_CACHE_FILE = os.path.join(
    os.environ.get('MURVIS_DATA_DIR', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')),
    'ms365_token.json'
)
MS_TOKEN_URL = 'https://login.microsoftonline.com/{}/oauth2/v2.0/token'
MS_SCOPE = 'https://graph.microsoft.com/.default'


class Microsoft365Client:
    """Stdlib Microsoft Graph REST API client."""

    def __init__(self, client_id=None, client_secret=None, tenant_id=None):
        self.client_id = client_id or MS_CLIENT_ID
        self.client_secret = client_secret or MS_CLIENT_SECRET
        self.tenant_id = tenant_id or MS_TENANT_ID
        self._token = None
        self._token_expires = 0

    # ─── Auth ──────────────────────────────────────────────────

    def _api(self, method, path, body=None, params=None):
        """Make an authenticated API call. Auto-refreshes token."""
        if not self._token or time.time() > self._token_expires - 60:
            self._refresh_token()

        url = path if path.startswith('http') else f"{MS_BASE}{path}"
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
            raise Microsoft365Error(
                f"Microsoft Graph {method} {path} → HTTP {e.code}: {err_body[:500]}"
            ) from e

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

        if not self.client_id or not self.client_secret or not self.tenant_id:
            raise Microsoft365Error(
                "MS_CLIENT_ID, MS_CLIENT_SECRET, and MS_TENANT_ID required"
            )

        data = urllib.parse.urlencode({
            'grant_type': 'client_credentials',
            'client_id': self.client_id,
            'client_secret': self.client_secret,
            'scope': MS_SCOPE,
        }).encode()

        token_url = MS_TOKEN_URL.format(self.tenant_id)
        req = urllib.request.Request(token_url, data=data, method='POST')
        req.add_header('Content-Type', 'application/x-www-form-urlencoded')

        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                resp = json.loads(r.read())
        except urllib.error.HTTPError as e:
            err_body = e.read().decode(errors='replace')
            raise Microsoft365Error(f"OAuth token refresh failed: {err_body[:500]}") from e

        self._token = resp['access_token']
        self._token_expires = time.time() + resp.get('expires_in', 3600)

        # Cache token
        os.makedirs(os.path.dirname(TOKEN_CACHE_FILE), exist_ok=True)
        try:
            with open(TOKEN_CACHE_FILE, 'w') as f:
                json.dump(
                    {'access_token': self._token, 'expires_at': self._token_expires}, f
                )
        except OSError:
            pass

    def health(self):
        """Check if Microsoft Graph is reachable with current credentials."""
        if not self.client_id or not self.client_secret or not self.tenant_id:
            return {
                'connected': False,
                'error': 'Not configured — set MS_CLIENT_ID + MS_CLIENT_SECRET + MS_TENANT_ID',
            }
        try:
            self._refresh_token()
            return {'connected': True, 'tenant_id': self.tenant_id}
        except Microsoft365Error as e:
            return {'connected': False, 'error': str(e)[:200]}

    # ─── 1. Outlook Mail ───────────────────────────────────────

    def list_emails(self, user_id='me', folder='inbox', top=10):
        """GET /users/{user_id}/mailFolders/{folder}/messages — List emails."""
        path = f'/users/{user_id}/mailFolders/{folder}/messages'
        return self._api('GET', path, params={'$top': str(top)})

    def get_email(self, user_id, message_id):
        """GET /users/{user_id}/messages/{message_id} — Get single email."""
        return self._api('GET', f'/users/{user_id}/messages/{message_id}')

    def send_email(self, user_id, to, subject, body):
        """POST /users/{user_id}/sendMail — Send email.

        Args:
            user_id: User principal name or 'me'
            to: Recipient email address (str) or list of addresses
            subject: Email subject
            body: Email body (plain text)
        """
        if isinstance(to, str):
            to = [to]
        payload = {
            'message': {
                'subject': subject,
                'body': {'contentType': 'Text', 'content': body},
                'toRecipients': [
                    {'emailAddress': {'address': addr}} for addr in to
                ],
            },
            'saveToSentItems': 'true',
        }
        return self._api('POST', f'/users/{user_id}/sendMail', body=payload)

    # ─── 2. Outlook Calendar ───────────────────────────────────

    def list_calendar_events(self, user_id='me', days=7):
        """GET /users/{user_id}/calendar/calendarView — List events.

        Uses calendarView with startDateTime=now and endDateTime=now+days.
        """
        import datetime

        now = datetime.datetime.utcnow()
        start = now.isoformat() + 'Z'
        end = (now + datetime.timedelta(days=days)).isoformat() + 'Z'

        return self._api(
            'GET',
            f'/users/{user_id}/calendar/calendarView',
            params={'startDateTime': start, 'endDateTime': end},
        )

    def create_calendar_event(self, user_id, subject, start, end, attendees=None):
        """POST /users/{user_id}/calendar/events — Create calendar event.

        Args:
            user_id: User principal name or 'me'
            subject: Event subject
            start: ISO 8601 start datetime (e.g. '2026-07-28T14:00:00')
            end: ISO 8601 end datetime
            attendees: List of email addresses
        """
        payload = {
            'subject': subject,
            'start': {'dateTime': start, 'timeZone': 'UTC'},
            'end': {'dateTime': end, 'timeZone': 'UTC'},
        }
        if attendees:
            payload['attendees'] = [
                {
                    'emailAddress': {'address': addr},
                    'type': 'required',
                }
                for addr in attendees
            ]
        return self._api('POST', f'/users/{user_id}/calendar/events', body=payload)

    # ─── 3. Teams ──────────────────────────────────────────────

    def list_teams(self):
        """GET /me/joinedTeams — List teams the current user has joined."""
        return self._api('GET', '/me/joinedTeams')

    def list_team_channels(self, team_id):
        """GET /teams/{team_id}/channels — List channels in a team."""
        return self._api('GET', f'/teams/{team_id}/channels')

    def get_channel_messages(self, team_id, channel_id, top=20):
        """GET /teams/{team_id}/channels/{channel_id}/messages — List messages."""
        return self._api(
            'GET',
            f'/teams/{team_id}/channels/{channel_id}/messages',
            params={'$top': str(top)},
        )

    # ─── 4. SharePoint ─────────────────────────────────────────

    def list_sharepoint_files(self, site_id, drive_id=None):
        """GET /sites/{site_id}/drive/root/children — List files in SharePoint.

        Args:
            site_id: SharePoint site ID
            drive_id: Optional drive ID (if omitted, uses default document library)
        """
        if drive_id:
            path = f'/sites/{site_id}/drives/{drive_id}/root/children'
        else:
            path = f'/sites/{site_id}/drive/root/children'
        return self._api('GET', path)

    # ─── 5. OneDrive ───────────────────────────────────────────

    def list_onedrive_files(self, user_id='me'):
        """GET /users/{user_id}/drive/root/children — List OneDrive files."""
        return self._api('GET', f'/users/{user_id}/drive/root/children')

    # ─── 6. Microsoft Search ───────────────────────────────────

    def search(self, query, entity_types=None):
        """GET /search/query — Microsoft Search across the tenant.

        Args:
            query: Search query string
            entity_types: Optional list of entity types
                (e.g. ['driveItem', 'message', 'event', 'listItem', 'site'])
        """
        if entity_types is None:
            entity_types = ['driveItem', 'message', 'event']

        body = {
            'requests': [
                {
                    'entityTypes': entity_types,
                    'query': {'queryString': query},
                }
            ]
        }
        return self._api('POST', '/search/query', body=body)


class Microsoft365Error(Exception):
    """Microsoft Graph API error."""
    pass


# ─── CLI test ────────────────────────────────────────────────────
if __name__ == '__main__':
    import sys

    ms = Microsoft365Client()
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'health'

    if cmd == 'health':
        print(json.dumps(ms.health(), indent=2))
    elif cmd == 'emails':
        emails = ms.list_emails()
        print(json.dumps(emails, indent=2)[:2000])
    elif cmd == 'teams':
        teams = ms.list_teams()
        print(json.dumps(teams, indent=2)[:2000])
    elif cmd == 'calendar':
        events = ms.list_calendar_events()
        print(json.dumps(events, indent=2)[:2000])
    elif cmd == 'onedrive':
        files = ms.list_onedrive_files()
        print(json.dumps(files, indent=2)[:2000])
    elif cmd == 'search' and len(sys.argv) > 2:
        results = ms.search(sys.argv[2])
        print(json.dumps(results, indent=2)[:2000])
    else:
        print(
            "Usage: python3 microsoft365_client.py "
            "[health|emails|teams|calendar|onedrive|search QUERY]"
        )