#!/usr/bin/env python3
"""
exec_dashboard.py — Executive Risk & Money View

Standalone Python script (stdlib only — no external dependencies).
Queries the AgentForce Factory API for all ops data, computes per-project
risk scores and money-at-risk estimates, and renders a dark-themed HTML
dashboard page at /opt/data/agentforce/exec.html.

Usage:
    python3 exec_dashboard.py          # generates exec.html

The generated page can be served by the factory server at /exec
(after adding a 3-line route to factory_server.py's do_GET) or simply by
accessing /exec.html via SimpleHTTPRequestHandler.
"""

import json
import os
import time
import urllib.request
import urllib.error

# ═══════════════════════════════════════════════════════════════
# CONFIG
# ═══════════════════════════════════════════════════════════════

FACTORY_URL = os.environ.get('FACTORY_URL', 'http://localhost:3100')
OUTPUT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'exec.html')

# Collections to query for risk analysis
COLLECTIONS = [
    'punch',       # punch list items
    'rfis',        # requests for information
    'cos',         # change orders
    'blocks',      # blocked items / impediments
    'incidents',   # safety / site incidents
    'issues',      # photo-created issues (from bot_photo_intel)
    'tasks',       # assigned tasks
    'risks',       # explicit risk items (if any)
]

# Per-item dollar estimate for overdue items without an explicit CO value
OVERDUE_COST_ESTIMATE = 500

# ═══════════════════════════════════════════════════════════════
# DATA FETCHING
# ═══════════════════════════════════════════════════════════════

def _api_get(path: str) -> dict:
    """GET from factory server. Returns parsed JSON dict or {} on error."""
    try:
        r = urllib.request.urlopen(f'{FACTORY_URL}{path}', timeout=15)
        return json.loads(r.read())
    except Exception:
        return {}


def fetch_all_ops() -> dict:
    """Fetch every known ops collection from the factory server.

    Returns a dict of ``{collection_name: [item, ...]}``.
    """
    data: dict[str, list] = {}
    # Fetch each collection individually so we don't rely on the all-in-one
    # endpoint which may not exist.
    for coll in COLLECTIONS:
        resp = _api_get(f'/api/ops?collection={coll}')
        items = resp.get('items', [])
        data[coll] = items
    return data


# ═══════════════════════════════════════════════════════════════
# RISK COMPUTATION
# ═══════════════════════════════════════════════════════════════

def _is_overdue(item: dict) -> bool:
    """Return True if the item has a due_date in the past."""
    due = item.get('due_date') or item.get('due') or ''
    if not due:
        return False
    try:
        # Accept YYYY-MM-DD or YYYY-MM-DD HH:MM
        due_ts = time.mktime(time.strptime(due[:10], '%Y-%m-%d'))
        return due_ts < time.time()
    except Exception:
        return False


def _is_active(item: dict) -> bool:
    """Return True if the item is not closed/done/resolved."""
    status = str(item.get('status', '')).lower()
    closed_states = {'closed', 'done', 'resolved', 'complete', 'completed',
                     'approved', 'archived', 'canceled', 'cancelled'}
    return status not in closed_states or (status == '' and not closed_states)


def compute_risk(ops_data: dict) -> tuple[list[dict], int, int]:
    """Compute per-project risk scores and money-at-risk.

    Parameters
    ----------
    ops_data : dict
        Output of ``fetch_all_ops()`` — ``{collection: [items]}``.

    Returns
    -------
    (projects, total_risk_score, total_money_at_risk)
        ``projects`` is a list of per-project dicts sorted by risk descending.
    """
    # Aggregate by project name
    projects: dict[str, dict] = {}

    for coll_name, items in ops_data.items():
        for item in items:
            proj = (item.get('project') or item.get('project_name') or 'Uncategorized').strip()
            if not proj:
                proj = 'Uncategorized'
            if proj not in projects:
                projects[proj] = {
                    'name': proj,
                    'open_issues': 0,
                    'overdue_count': 0,
                    'active_incidents': 0,
                    'open_punch': 0,
                    'open_rfis': 0,
                    'open_tasks': 0,
                    'open_blocks': 0,
                    'open_risks': 0,
                    'pending_co_sum': 0.0,   # sum of CO amounts that aren't approved
                    'money_at_risk': 0.0,
                    'risk_score': 0.0,
                }
            p = projects[proj]

            # Count open / active items by collection
            is_active = _is_active(item)

            if coll_name == 'issues':
                if is_active:
                    p['open_issues'] += 1
            elif coll_name == 'incidents':
                if is_active:
                    p['active_incidents'] += 1
            elif coll_name == 'punch':
                if is_active:
                    p['open_punch'] += 1
            elif coll_name == 'rfis':
                if is_active:
                    p['open_rfis'] += 1
            elif coll_name == 'tasks':
                if is_active:
                    p['open_tasks'] += 1
            elif coll_name == 'blocks':
                if is_active:
                    p['open_blocks'] += 1
            elif coll_name == 'risks':
                if is_active:
                    p['open_risks'] += 1
            elif coll_name == 'cos':
                if is_active:
                    # Try to get the CO amount; fall back to 0
                    try:
                        amt = float(item.get('amount') or item.get('cost') or 0)
                    except (ValueError, TypeError):
                        amt = 0.0
                    p['pending_co_sum'] += amt

            # Count overdue items (any collection, any status)
            if _is_overdue(item):
                p['overdue_count'] += 1

    # Compute risk score (0-100) per project
    for proj_name, p in projects.items():
        base = 0.0

        # Each active incident = 15 points
        base += min(p['active_incidents'] * 15, 40)

        # Each open issue = 8 points
        base += min(p['open_issues'] * 8, 40)

        # Each overdue item = 5 points
        base += min(p['overdue_count'] * 5, 25)

        # Each open block = 5 points
        base += min(p['open_blocks'] * 5, 15)

        # Open risks = 10 points each
        base += min(p['open_risks'] * 10, 20)

        # Pending COs — $1 = 0.0005 risk points (cap at 25)
        base += min(p['pending_co_sum'] * 0.0005, 25)

        p['risk_score'] = round(min(base, 100.0))

        # Money at risk = pending COs + (overdue items * $500 estimate)
        p['money_at_risk'] = round(p['pending_co_sum'] + p['overdue_count'] * OVERDUE_COST_ESTIMATE)

    # Sort by risk score descending
    proj_list = sorted(projects.values(), key=lambda x: x['risk_score'], reverse=True)

    # Portfolio totals
    total_risk = round(
        sum(p['risk_score'] for p in proj_list) / max(len(proj_list), 1)
    )
    total_money = sum(p['money_at_risk'] for p in proj_list)

    return proj_list, total_risk, total_money


# ═══════════════════════════════════════════════════════════════
# HTML RENDERING
# ═══════════════════════════════════════════════════════════════

_RISK_COLOR = {
    'green':  '#2ecc71',
    'yellow': '#f1c40f',
    'red':    '#e74c3c',
}


def _risk_bar(score: int) -> tuple[str, str]:
    """Return (color, label) for a risk score."""
    if score >= 60:
        return _RISK_COLOR['red'], 'CRITICAL'
    elif score >= 30:
        return _RISK_COLOR['yellow'], 'ELEVATED'
    else:
        return _RISK_COLOR['green'], 'LOW'


def _fmt_money(amount: float) -> str:
    """Format a dollar amount compactly."""
    if abs(amount) >= 1_000_000:
        return f'${amount / 1_000_000:.1f}M'
    elif abs(amount) >= 1_000:
        return f'${amount / 1_000:.0f}K'
    else:
        return f'${amount:.0f}'


def render_html(projects: list[dict], total_risk: int, total_money: int) -> str:
    """Render the dark-themed exec dashboard HTML page."""
    now_str = time.strftime('%Y-%m-%d %H:%M:%S')
    portfolio_color, portfolio_label = _risk_bar(total_risk)

    # Build project cards
    cards_html = ''
    for p in projects:
        color, label = _risk_bar(p['risk_score'])
        cards_html += f'''
        <div class="card">
            <div class="card-header">
                <span class="project-name">{_html_escape(p['name'])}</span>
                <span class="risk-label" style="color:{color}">{label}</span>
            </div>
            <div class="risk-bar-bg">
                <div class="risk-bar-fill" style="width:{p['risk_score']}%;background:{color}"></div>
            </div>
            <div class="risk-score">{p['risk_score']}/100</div>
            <div class="money-at-risk">💰 Money at Risk: <strong>{_fmt_money(p['money_at_risk'])}</strong></div>
            <div class="counts">
                <span class="count" title="Open Issues">🐛 {p['open_issues']}</span>
                <span class="count" title="Active Incidents">🚨 {p['active_incidents']}</span>
                <span class="count" title="Overdue Items">⏰ {p['overdue_count']}</span>
                <span class="count" title="Open Punch Items">📋 {p['open_punch']}</span>
                <span class="count" title="Open RFIs">❓ {p['open_rfis']}</span>
                <span class="count" title="Open Tasks">📝 {p['open_tasks']}</span>
                <span class="count" title="Blocked Items">🚧 {p['open_blocks']}</span>
                <span class="count" title="Open Risks">⚠️ {p['open_risks']}</span>
            </div>
            <div class="co-sum">Pending COs: {_fmt_money(p['pending_co_sum'])}</div>
        </div>'''

    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Exec Dashboard — Green Touch Builders</title>
<meta http-equiv="refresh" content="60">
<style>
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{
    background: #0d1117;
    color: #c9d1d9;
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, sans-serif;
    min-height: 100vh;
    padding: 24px;
}}
.container {{ max-width:1400px; margin:0 auto; }}
h1 {{
    font-size: 1.8rem;
    font-weight: 700;
    color: #f0f6fc;
    margin-bottom: 4px;
}}
.subtitle {{ color: #8b949e; font-size: 0.85rem; margin-bottom: 24px; }}
.summary {{
    display: flex;
    gap: 24px;
    margin-bottom: 32px;
    flex-wrap: wrap;
}}
.summary-card {{
    background: #161b22;
    border: 1px solid #30363d;
    border-radius: 12px;
    padding: 20px 28px;
    flex: 1;
    min-width: 280px;
}}
.summary-card .label {{ font-size: 0.8rem; text-transform: uppercase; color: #8b949e; letter-spacing: 0.05em; }}
.summary-card .value {{ font-size: 2rem; font-weight: 700; color: #f0f6fc; margin-top: 4px; }}
.summary-card .sub {{ font-size: 0.78rem; color: {portfolio_color}; margin-top: 2px; }}
.grid {{
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(340px, 1fr));
    gap: 20px;
}}
.card {{
    background: #161b22;
    border: 1px solid #30363d;
    border-radius: 12px;
    padding: 20px;
    transition: border-color 0.2s;
}}
.card:hover {{ border-color: #58a6ff; }}
.card-header {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 10px;
}}
.project-name {{
    font-weight: 600;
    font-size: 1.05rem;
    color: #f0f6fc;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}}
.risk-label {{
    font-size: 0.72rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    white-space: nowrap;
    margin-left: 8px;
}}
.risk-bar-bg {{
    height: 8px;
    background: #21262d;
    border-radius: 4px;
    overflow: hidden;
    margin-bottom: 6px;
}}
.risk-bar-fill {{
    height: 100%;
    border-radius: 4px;
    transition: width 0.4s ease;
}}
.risk-score {{
    font-size: 0.75rem;
    color: #8b949e;
    margin-bottom: 8px;
}}
.money-at-risk {{
    font-size: 0.92rem;
    color: #c9d1d9;
    margin-bottom: 12px;
}}
.money-at-risk strong {{ color: #f0f6fc; }}
.counts {{
    display: flex;
    flex-wrap: wrap;
    gap: 6px 12px;
    margin-bottom: 8px;
}}
.count {{
    font-size: 0.78rem;
    color: #8b949e;
    cursor: help;
}}
.co-sum {{
    font-size: 0.75rem;
    color: #6e7681;
    border-top: 1px solid #21262d;
    padding-top: 8px;
    margin-top: 4px;
}}
.footer {{
    margin-top: 32px;
    text-align: center;
    color: #484f58;
    font-size: 0.72rem;
}}
.empty-state {{
    text-align: center;
    padding: 60px 20px;
    color: #8b949e;
}}
.empty-state .icon {{ font-size: 3rem; margin-bottom: 12px; }}
</style>
</head>
<body>
<div class="container">
    <h1>🏗️ Executive Risk & Money Dashboard</h1>
    <div class="subtitle">Auto-refreshes every 60s · Generated {now_str}</div>

    <div class="summary">
        <div class="summary-card">
            <div class="label">Portfolio Risk Score</div>
            <div class="value">{total_risk}/100</div>
            <div class="sub" style="color:{portfolio_color}">{portfolio_label}</div>
        </div>
        <div class="summary-card">
            <div class="label">Total Money at Risk</div>
            <div class="value">{_fmt_money(total_money)}</div>
            <div class="sub">{len(projects)} active project{'s' if len(projects) != 1 else ''}</div>
        </div>
    </div>

    {'' if projects else '<div class="empty-state"><div class="icon">📊</div><p>No project data available.<br>Run <code>python3 exec_dashboard.py</code> when ops data is populated.</p></div>'}

    <div class="grid">
        {cards_html}
    </div>

    <div class="footer">
        Green Touch Builders · Executive Dashboard · {now_str}
    </div>
</div>
</body>
</html>'''


def _html_escape(text: str) -> str:
    """Minimal HTML entity escaping."""
    return (text
            .replace('&', '&amp;')
            .replace('<', '&lt;')
            .replace('>', '&gt;')
            .replace('"', '&quot;'))


# ═══════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════

def main() -> None:
    """Fetch ops data, compute risk, and write exec.html."""
    print(f"📊 Exec Dashboard — querying {FACTORY_URL} …")

    ops_data = fetch_all_ops()
    total_items = sum(len(v) for v in ops_data.values())
    print(f"   Fetched {total_items} items across {len(COLLECTIONS)} collections.")

    projects, total_risk, total_money = compute_risk(ops_data)
    print(f"   {len(projects)} projects  |  Portfolio risk: {total_risk}/100  |  "
          f"Money at risk: {_fmt_money(total_money)}")

    html = render_html(projects, total_risk, total_money)

    with open(OUTPUT_PATH, 'w', encoding='utf-8') as f:
        f.write(html)

    size_kb = os.path.getsize(OUTPUT_PATH) / 1024
    print(f"✅ Written {OUTPUT_PATH} ({size_kb:.1f} KB)")
    print(f"   View at: {FACTORY_URL.replace(':3100', '')}:3100/exec.html")


if __name__ == '__main__':
    main()