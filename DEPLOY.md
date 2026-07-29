# MURVIS Factory — Hostinger Docker Backup Deployment

This is the **permanent backup** for your Mission Control. The live one runs on
this server (kept alive by `watchdog.py` + Cloudflare tunnel). If the server
ever dies, this Docker deploy on Hostinger brings it back with a permanent URL.

## What's in the container
- `factory_server.py` — the Factory + Mission Control HUD
- `murvis-command.html/.js` — the HUD frontend
- `murvis-brain/` — Master MURVIS brain vault (seeded into /app/data on first run)
- `factory_agents.json` — deployed-agent registry (seeded on first run)
- `requirements.txt` — PyYAML + aiohttp

## Persistence (CRITICAL)
All runtime data — created agents, brains, tenant memory, conversations, Hermes
profiles — lives under **`/app/data`** inside the container. The
`docker-compose.yml` mounts a named volume `factory-data` there. **Back up that
volume** (Hostinger → Docker → Volumes → download) before any destructive action.

Without the volume, a container restart wipes created agents. With it, they
survive forever.

## Deploy (2 steps)

### Step 1 — Push to GitHub
From this repo:
```bash
./deploy_hostinger.sh
# or manually:
git add -A && git commit -m "Factory backup" && git push -u origin master
```
(Needs a GitHub token for `aligngracenow-design/murvis.fun`. Set `GH_TOKEN`
env var, or run `gh auth login` first.)

### Step 2 — Hostinger Docker Manager
1. Hostinger → **Docker Manager**.
2. **Deploy from Git** → repo `aligngracenow-design/murvis.fun`, branch `master`.
3. Build uses the root `Dockerfile` → image `agentforce/murvis-factory`.
4. **Port:** `3100` → `3100` (public).
5. **Volume:** mount named volume at `/app/data`.
6. Start. Verify: `GET /api/health` → `{"status":"online"}`.

Optional: point `factory.murvis.fun` DNS at the container IP:3100, then swap the
iframe URL in your `murvis.fun` WordPress (code is in your inbox).

## Local test (optional, needs Docker daemon)
```bash
docker compose up --build
curl http://localhost:3100/api/health
```
