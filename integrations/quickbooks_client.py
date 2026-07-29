#!/usr/bin/env python3
"""
QuickBooks Online REST API Client
Stdlib-only — no pip dependencies. OAuth2 auth with token caching.

QuickBooks Base URL: https://quickbooks.api.intuit.com/v3/company/{company_id}
Sandbox URL:        https://sandbox-quickbooks.api.intuit.com/v3/company/{company_id}
Auth: OAuth2 (Refresh Token grant)
Rate Limit: 500 requests/min per app, 40 concurrent

Usage:
  from quickbooks_client import QuickBooksClient
  qb = QuickBooksClient()
  customers = qb.list_customers()
  invoice = qb.create_invoice(customer_id=1, line_items=[...])
"""

import base64
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request

# ═══════════════════════════════════════════════════════════════
# CONFIG — loaded from env vars or passed directly
# ═══════════════════════════════════════════════════════════════
QUICKBOOKS_CLIENT_ID = os.environ.get('QUICKBOOKS_CLIENT_ID', '')
QUICKBOOKS_CLIENT_SECRET = os.environ.get('QUICKBOOKS_CLIENT_SECRET', '')
QUICKBOOKS_REFRESH_TOKEN = os.environ.get('QUICKBOOKS_REFRESH_TOKEN', '')
QUICKBOOKS_REALM_ID = os.environ.get('QUICKBOOKS_REALM_ID', '')
QUICKBOOKS_SANDBOX = os.environ.get('QUICKBOOKS_SANDBOX', 'true').lower() == 'true'

TOKEN_ENDPOINT = 'https://oauth.platform.intuit.com/oauth2/v1/tokens/bearer'
PROD_BASE = 'https://quickbooks.api.intuit.com/v3/company'
SANDBOX_BASE = 'https://sandbox-quickbooks.api.intuit.com/v3/company'
MINOR_VERSION = '70'

TOKEN_CACHE_FILE = os.path.join(
    os.environ.get('MURVIS_DATA_DIR', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')),
    'quickbooks_token.json'
)


class QuickBooksClient:
    """Stdlib QuickBooks Online REST API client."""

    def __init__(self, client_id=None, client_secret=None, refresh_token=None,
                 realm_id=None, sandbox=None):
        self.client_id = client_id or QUICKBOOKS_CLIENT_ID
        self.client_secret = client_secret or QUICKBOOKS_CLIENT_SECRET
        self._refresh_token = refresh_token or QUICKBOOKS_REFRESH_TOKEN
        self.realm_id = realm_id or QUICKBOOKS_REALM_ID
        self.sandbox = sandbox if sandbox is not None else QUICKBOOKS_SANDBOX
        self._access_token = None
        self._token_expires = 0

    @property
    def _base_url(self):
        base = SANDBOX_BASE if self.sandbox else PROD_BASE
        return f'{base}/{self.realm_id}'

    # ─── Auth ──────────────────────────────────────────────────

    def _auth_header(self):
        """Build Basic auth header from client_id:client_secret."""
        creds = f'{self.client_id}:{self.client_secret}'
        return 'Basic ' + base64.b64encode(creds.encode()).decode()

    def _api(self, method, path, body=None, params=None):
        """Make an authenticated API call. Auto-refreshes token."""
        if not self._access_token or time.time() > self._token_expires - 60:
            self._refresh_access_token()

        url = f'{self._base_url}{path}'
        if params:
            url += '?' + urllib.parse.urlencode(params)

        data = json.dumps(body).encode() if body else None
        req = urllib.request.Request(url, data=data, method=method)
        req.add_header('Authorization', f'Bearer {self._access_token}')
        req.add_header('quickbooks-minor-version', MINOR_VERSION)
        req.add_header('Accept', 'application/json')
        if body:
            req.add_header('Content-Type', 'application/json')

        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read()) if r.status != 204 else None
        except urllib.error.HTTPError as e:
            err_body = e.read().decode(errors='replace')
            raise QuickBooksError(
                f'QuickBooks {method} {path} → HTTP {e.code}: {err_body[:500]}'
            ) from e

    def _refresh_access_token(self):
        """OAuth2 Refresh Token grant → new access token.

        QuickBooks access tokens live 1 hour. Refresh tokens live 100 days.
        On each refresh, Intuit may return a new refresh token — cache it.
        """
        # Check disk cache first
        if os.path.exists(TOKEN_CACHE_FILE):
            try:
                with open(TOKEN_CACHE_FILE) as f:
                    cached = json.load(f)
                if cached.get('expires_at', 0) > time.time() + 60:
                    self._access_token = cached['access_token']
                    self._token_expires = cached['expires_at']
                    if cached.get('refresh_token'):
                        self._refresh_token = cached['refresh_token']
                    return
            except Exception:
                pass

        if not self.client_id or not self._refresh_token:
            raise QuickBooksError(
                'QUICKBOOKS_CLIENT_ID and QUICKBOOKS_REFRESH_TOKEN required'
            )

        data = urllib.parse.urlencode({
            'grant_type': 'refresh_token',
            'refresh_token': self._refresh_token,
        }).encode()

        req = urllib.request.Request(TOKEN_ENDPOINT, data=data, method='POST')
        req.add_header('Authorization', self._auth_header())
        req.add_header('Content-Type', 'application/x-www-form-urlencoded')

        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                resp = json.loads(r.read())
        except urllib.error.HTTPError as e:
            err_body = e.read().decode(errors='replace')
            raise QuickBooksError(f'OAuth token refresh failed: {err_body[:500]}') from e

        self._access_token = resp['access_token']
        self._token_expires = time.time() + resp.get('expires_in', 3600)

        # Intuit may return a new refresh token — keep it
        if resp.get('refresh_token'):
            self._refresh_token = resp['refresh_token']

        # Cache token
        os.makedirs(os.path.dirname(TOKEN_CACHE_FILE), exist_ok=True)
        try:
            with open(TOKEN_CACHE_FILE, 'w') as f:
                json.dump({
                    'access_token': self._access_token,
                    'expires_at': self._token_expires,
                    'refresh_token': self._refresh_token,
                }, f)
        except OSError:
            pass

    def health(self):
        """Check if QuickBooks API is reachable with current credentials."""
        if not self.client_id or not self._refresh_token or not self.realm_id:
            return {
                'connected': False,
                'error': 'Not configured — set QUICKBOOKS_CLIENT_ID + '
                         'QUICKBOOKS_REFRESH_TOKEN + QUICKBOOKS_REALM_ID',
            }
        try:
            self._refresh_access_token()
            # Query one customer to verify access
            self._api('GET', '/query', params={'query': 'SELECT * FROM Customer MAXRESULTS 1'})
            return {
                'connected': True,
                'company_id': self.realm_id,
                'sandbox': self.sandbox,
            }
        except QuickBooksError as e:
            return {'connected': False, 'error': str(e)[:200]}

    # ─── Query helpers ─────────────────────────────────────────

    def _query(self, select, maxresults=100):
        """Run a QuickBooks SQL-like query. Returns QueryResponse dict."""
        q = f'{select} MAXRESULTS {maxresults}'
        return self._api('GET', '/query', params={'query': q})

    # ─── 1. Customers ──────────────────────────────────────────

    def list_customers(self):
        """GET /query?query=SELECT * FROM Customer — List all customers."""
        return self._query('SELECT * FROM Customer', maxresults=100)

    def get_customer_balance(self, customer_id):
        """Query open invoices for a customer and compute outstanding balance."""
        q = (
            f"SELECT * FROM Invoice "
            f"WHERE CustomerRef = '{customer_id}' "
            f"AND Balance > '0'"
        )
        result = self._api('GET', '/query', params={'query': q + ' MAXRESULTS 100'})
        if result is None:
            return {'customer_id': customer_id, 'open_invoices': 0, 'total_balance': 0.0, 'invoices': []}
        invoices = result.get('QueryResponse', {}).get('Invoice', [])
        if not isinstance(invoices, list):
            invoices = [invoices] if invoices else []
        total_balance = sum(float(inv.get('Balance', 0)) for inv in invoices)
        return {
            'customer_id': customer_id,
            'open_invoices': len(invoices),
            'total_balance': total_balance,
            'invoices': invoices,
        }

    # ─── 2. Vendors ────────────────────────────────────────────

    def list_vendors(self):
        """GET /query?query=SELECT * FROM Vendor — List all vendors."""
        return self._query('SELECT * FROM Vendor', maxresults=100)

    # ─── 3. Invoices ───────────────────────────────────────────

    def list_invoices(self):
        """GET /query?query=SELECT * FROM Invoice — List all invoices."""
        return self._query('SELECT * FROM Invoice', maxresults=100)

    def create_invoice(self, customer_id, line_items):
        """POST /invoice — Create a new invoice.

        line_items should be a list of dicts with at least:
          [{'DetailType': 'SalesItemLineDetail', 'Amount': 100.00,
            'SalesItemLineDetail': {'ItemRef': {'value': '1'}}}]
        """
        body = {
            'CustomerRef': {'value': str(customer_id)},
            'Line': line_items,
        }
        return self._api('POST', '/invoice', body=body)

    # ─── 4. Estimates ──────────────────────────────────────────

    def list_estimates(self):
        """GET /query?query=SELECT * FROM Estimate — List all estimates."""
        return self._query('SELECT * FROM Estimate', maxresults=100)

    def create_estimate(self, customer_id, line_items):
        """POST /estimate — Create a new estimate (quote).

        line_items same format as create_invoice.
        """
        body = {
            'CustomerRef': {'value': str(customer_id)},
            'Line': line_items,
        }
        return self._api('POST', '/estimate', body=body)

    # ─── 5. Items ──────────────────────────────────────────────

    def list_items(self):
        """GET /query?query=SELECT * FROM Item — List all items (max 200)."""
        return self._query('SELECT * FROM Item', maxresults=200)

    # ─── 6. Expenses / Purchases ───────────────────────────────

    def list_expenses(self):
        """GET /query?query=SELECT * FROM Purchase — List all expenses/purchases."""
        return self._query('SELECT * FROM Purchase', maxresults=100)

    # ─── 7. Reports ────────────────────────────────────────────

    def get_account_balances(self):
        """GET /reports/ProfitAndLoss — Profit & Loss report (account balances)."""
        return self._api('GET', '/reports/ProfitAndLoss')


class QuickBooksError(Exception):
    """QuickBooks API error."""
    pass


# ─── CLI test ────────────────────────────────────────────────────
if __name__ == '__main__':
    import sys
    qb = QuickBooksClient()
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'health'

    if cmd == 'health':
        print(json.dumps(qb.health(), indent=2))
    elif cmd == 'customers':
        customers = qb.list_customers()
        print(json.dumps(customers, indent=2)[:3000])
    elif cmd == 'vendors':
        vendors = qb.list_vendors()
        print(json.dumps(vendors, indent=2)[:3000])
    elif cmd == 'invoices':
        invoices = qb.list_invoices()
        print(json.dumps(invoices, indent=2)[:3000])
    elif cmd == 'estimates':
        estimates = qb.list_estimates()
        print(json.dumps(estimates, indent=2)[:3000])
    elif cmd == 'items':
        items = qb.list_items()
        print(json.dumps(items, indent=2)[:3000])
    elif cmd == 'expenses':
        expenses = qb.list_expenses()
        print(json.dumps(expenses, indent=2)[:3000])
    elif cmd == 'balances':
        report = qb.get_account_balances()
        print(json.dumps(report, indent=2)[:3000])
    elif cmd == 'balance' and len(sys.argv) > 2:
        bal = qb.get_customer_balance(sys.argv[2])
        print(json.dumps(bal, indent=2))
    else:
        print(__doc__)
        print('Commands: health customers vendors invoices estimates items expenses balances [balance CUST_ID]')
