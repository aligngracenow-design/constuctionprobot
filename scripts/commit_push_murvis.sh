#!/bin/bash
set -e
cd /tmp/murvis_push
git commit -q -F - <<'MSG'
feat(murvis): deploy full MURVIS AI OS — HUD + brain + agents + factory

- factory_server.py: 8-view mission control, 37 API endpoints, brain-wired chat
- murvis-command.html + .js: Iron Man HUD frontend (8 views)
- murvis-brain: 10-page Obsidian knowledge vault (bundled into image)
- factory_agents.json: 22 agent templates
- Dockerfile: copies full app + brain, BRAIN_DIR=/app/murvis-brain
MSG
echo "=== committed ==="; git log --oneline -1
git push origin main 2>&1 | tail -5
echo "=== push done ==="
