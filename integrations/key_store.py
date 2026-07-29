#!/usr/bin/env python3
"""
Shared key store for integration clients.

Each client imports `get_key(platform, key_name)` which reads:
  1. Environment variable (highest priority — for server-side config)
  2. Integration key store JSON file (customer self-service via UI)
  3. Default empty string (not configured)

The key store is managed by factory_server.py via:
  POST /api/integrations/keys  (save)
  GET  /api/integrations/keys  (list, masked)
"""

import json
import os

# ── Path resolution ────────────────────────────────────────────────
_HERE = os.path.dirname(os.path.abspath(__file__))
_DATA_DIR = os.environ.get(
    'MURVIS_DATA_DIR',
    os.path.join(os.path.dirname(_HERE), 'data')
)
_KEY_STORE_FILE = os.path.join(_DATA_DIR, 'integration_keys.json')


def load_key_store():
    """Load the full key store dict. Returns {} if file missing or corrupt."""
    if os.path.exists(_KEY_STORE_FILE):
        try:
            with open(_KEY_STORE_FILE) as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            pass
    return {}


def get_key(platform, key_name):
    """
    Get an API key value for a platform.

    Priority:
      1. Environment variable (e.g. BT_API_KEY, PROCORE_CLIENT_ID)
      2. Integration key store file
      3. Empty string
    """
    # Map common env var names
    env_map = {
        ('buildertrend', 'bt_api_key'): 'BT_API_KEY',
        ('procore', 'client_id'): 'PROCORE_CLIENT_ID',
        ('procore', 'client_secret'): 'PROCORE_CLIENT_SECRET',
        ('procore', 'company_id'): 'PROCORE_COMPANY_ID',
        ('google', 'client_id'): 'GOOGLE_CLIENT_ID',
        ('google', 'client_secret'): 'GOOGLE_CLIENT_SECRET',
        ('google', 'refresh_token'): 'GOOGLE_REFRESH_TOKEN',
        ('microsoft', 'client_id'): 'MS_CLIENT_ID',
        ('microsoft', 'client_secret'): 'MS_CLIENT_SECRET',
        ('microsoft', 'tenant_id'): 'MS_TENANT_ID',
        ('quickbooks', 'client_id'): 'QUICKBOOKS_CLIENT_ID',
        ('quickbooks', 'client_secret'): 'QUICKBOOKS_CLIENT_SECRET',
        ('quickbooks', 'refresh_token'): 'QUICKBOOKS_REFRESH_TOKEN',
        ('quickbooks', 'realm_id'): 'QUICKBOOKS_REALM_ID',
        ('bluebeam', 'client_id'): 'BLUEBEAM_CLIENT_ID',
        ('bluebeam', 'client_secret'): 'BLUEBEAM_CLIENT_SECRET',
        ('autodesk', 'client_id'): 'AUTODESK_CLIENT_ID',
        ('autodesk', 'client_secret'): 'AUTODESK_CLIENT_SECRET',
        ('autodesk', 'account_id'): 'AUTODESK_ACCOUNT_ID',
        ('monday', 'api_key'): 'MONDAY_API_KEY',
    }

    # 1. Check environment variable
    env_var = env_map.get((platform, key_name))
    if env_var:
        val = os.environ.get(env_var, '')
        if val:
            return val

    # 2. Check key store file
    store = load_key_store()
    platform_keys = store.get(platform, {})
    val = platform_keys.get(key_name, '')
    if val:
        return val

    return ''