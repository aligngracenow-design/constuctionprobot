#!/bin/bash
# ProBot Daily Brief — runs at 8am, delivers to Telegram
curl -s --max-time 5 http://localhost:3100/api/dashboard/live 2>/dev/null | python3 -c "
import sys,json
try:
    d=json.load(sys.stdin)
    risk=d.get('risk_score',0)
    items=d.get('open_items',{})
    overdue=items.get('overdue',0)
    events=d.get('recent_events',[])
    acct=d.get('accountability',{})
    people=acct.get('people',[]) if acct else []
    print('=== PROBOT DAILY BRIEF ===')
    print(f'Risk Score: {risk}')
    print(f'Overdue Items: {overdue}')
    print(f'Open Items: Punch={items.get(\"punch\",0)} RFIs={items.get(\"rfis\",0)} Issues={items.get(\"issues\",0)}')
    print('---')
    for p in people:
        print(f'{p[\"name\"]}: {p[\"open\"]} open, {p[\"overdue\"]} overdue, {p[\"completed\"]} done')
    if events:
        print('---Recent---')
        for e in events[:3]:
            print(f'  {e.get(\"title\",\"\")[:80]}')
except: print('ProBot Daily Brief — data unavailable')
"
