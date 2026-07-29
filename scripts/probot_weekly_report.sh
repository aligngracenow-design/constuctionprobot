#!/bin/bash
# ProBot Weekly Report — runs Friday 9am
curl -s --max-time 5 http://localhost:3100/api/stats 2>/dev/null | python3 -c "
import sys,json
try:
    d=json.load(sys.stdin)
    print('=== PROBOT WEEKLY REPORT ===')
    print(f'Agents: {d.get(\"agents_online\",0)}/{d.get(\"agents_total\",0)}')
    print(f'Projects: {d.get(\"projects_active\",0)} active')
    print(f'Overdue Tasks: {d.get(\"tasks_overdue\",0)}')
    print(f'Uptime: {d.get(\"uptime_h\",0):.1f}h')
    print(f'API Cost: \${d.get(\"api_cost\",0):.4f}')
except: print('Weekly report unavailable')
"