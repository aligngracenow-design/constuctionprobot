#!/bin/bash
# ProBot EOD Summary — runs at 6pm, delivers to Telegram
curl -s --max-time 5 http://localhost:3100/api/stats 2>/dev/null | python3 -c "
import sys,json
try:
    d=json.load(sys.stdin)
    print('=== PROBOT EOD SUMMARY ===')
    print(f'Agents: {d.get(\"agents_online\",0)}/{d.get(\"agents_total\",0)} online')
    print(f'Active Projects: {d.get(\"projects_active\",0)}')
    print(f'Tasks Overdue: {d.get(\"tasks_overdue\",0)}')
    print(f'Uptime: {d.get(\"uptime_h\",0)}h')
    print(f'API Cost Today: \${d.get(\"api_cost\",0):.4f}')
except: print('ProBot EOD Summary — data unavailable')
"