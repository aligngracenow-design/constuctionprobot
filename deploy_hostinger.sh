#!/usr/bin/env bash
# AgentForce MURVIS Factory -> Hostinger Docker deployment
# Run this ONCE from your machine (or any box with git + gh) after adding the
# GitHub remote. It (1) pushes the Factory to the public repo and (2) prints the
# exact Hostinger Docker Manager steps.
#
# USAGE:
#   ./deploy_hostinger.sh
#
# Prereqs:
#   - git remote "origin" = github.com/aligngracenow-design/murvis.fun
#   - authenticated push (GH_TOKEN env var OR `gh auth login`)
set -e

REPO="aligngracenow-design/murvis.fun"
BRANCH="master"

echo "== 1. Commit any pending Factory changes =="
git add -A
git commit -m "MURVIS Factory: persistent volume + Docker/Hostinger backup" || echo "(nothing to commit)"

echo "== 2. Push to GitHub (Hostinger will pull from here) =="
if [ -n "$GH_TOKEN" ]; then
  echo "Using GH_TOKEN from environment."
  git -c credential.helper="" \
      -c "url.https://x-access-token:${GH_TOKEN}@github.com/.insteadOf=https://github.com/" \
      push -u origin "$BRANCH"
else
  echo "No GH_TOKEN set — using stored/gh credentials."
  git push -u origin "$BRANCH"
fi

echo ""
echo "==================================================================="
echo "PUSH DONE. Now finish in Hostinger Docker Manager:"
echo "==================================================================="
echo "1. Log into Hostinger -> 'Docker Manager' (or VPS)."
echo "2. Create a new container / 'Deploy from Git':"
echo "     Repository: ${REPO}"
echo "     Branch:     ${BRANCH}"
echo "     Dockerfile: (root) -> builds agentforce/murvis-factory"
echo "3. Map port: 3100 -> 3100 (public)."
echo "4. Add a Named Volume mounted at:  /app/data   (THIS PERSISTS ALL DATA)"
echo "5. (Optional) Point a subdomain, e.g. factory.murvis.fun, at the container IP:3100."
echo "6. Start it. Health check:  GET /api/health  -> {\"status\":\"online\"}"
echo ""
echo "Your Mission Control backup URL will be:  http://<hostinger-ip>:3100/"
echo "Embed in murvis.fun WordPress with the iframe code already emailed to you."
echo "==================================================================="
