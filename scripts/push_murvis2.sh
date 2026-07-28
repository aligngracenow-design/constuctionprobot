#!/bin/bash
set -e
cd /tmp
rm -rf murvis_push2
git clone -q "https://$1@github.com/aligngracenow-design/murvis.fun.git" murvis_push2
cd murvis_push2

# Sync the restructured MURVIS app (Master/Business tenant separation)
cp /opt/data/agentforce/factory_server.py .
cp /opt/data/agentforce/murvis-command.html .
cp /opt/data/agentforce/murvis-command.js .
cp /opt/data/agentforce/factory_agents.json .
cp /opt/data/agentforce/requirements.txt .
cp /opt/data/agentforce/Dockerfile .
cp /opt/data/agentforce/docker-compose.yml .
rm -rf murvis-brain
cp -r /opt/data/agentforce/murvis-brain ./murvis-brain
rm -rf murvis-brain/.git

# Ship the tenants scaffold (README + gitkeep) — NO customer data
mkdir -p tenants
cp /opt/data/agentforce/tenants/README.md tenants/README.md
touch tenants/.gitkeep

git config user.email "contact@agentforce.works"
git config user.name "MurvisAi Deploy"
git add -A
git commit -q -F - <<'MSG'
refactor(murvis): Master Murvis / Business Murvis tenant separation

- MASTER MURVIS identity: ecosystem hierarchy + 6 Founder Modes (founder,
  venture, architecture, acquisition, research, ceo)
- Tenant isolation infra: TENANTS_DIR, per-customer isolated brain
  (tenant_brain_dir, load_tenant_brain_pages, get_tenant_brain_context,
  write_tenant_brain_page)
- create_agent_profile now seeds an isolated Business DNA brain per customer
- handle_agent_chat injects ONLY that customer's brain — zero cross-contamination
- /api/founder/mode: MASTER-ONLY endpoint (session-gated), full master brain access
- Master brain index documents the canonical hierarchy; tenants/README explains isolation
MSG
echo "=== committed ==="; git log --oneline -1
git push origin main 2>&1 | tail -3
echo "=== PUSH DONE ==="
