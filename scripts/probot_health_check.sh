#!/bin/bash
# ProBot Health Check — runs hourly
STATUS=$(curl -s --max-time 5 http://localhost:3100/api/health 2>/dev/null)
echo "$STATUS" | python3 -c "
import sys,json
try:
    d=json.load(sys.stdin)
    if d.get('status')=='online':
        print(f'ProBot Healthy - {d.get(\"agents_online\",0)} agents, {d.get(\"uptime_h\",0):.1f}h uptime')
    else:
        print(f'ProBot Status: {d.get(\"status\",\"unknown\")}')
except:
    print('ALERT: ProBot server is DOWN')
"