#!/bin/bash
set -e
cd /tmp
rm -rf murvis_push
# token passed as $1
git clone -q "https://$1@github.com/aligngracenow-design/murvis.fun.git" murvis_push
cd murvis_push
echo "=== repo before ==="; ls -1

# Copy the full MURVIS app from the live agentforce dir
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

echo "=== repo after ==="; ls -1
echo "brain pages: $(find murvis-brain -name '*.md' | wc -l)"

git config user.email "contact@agentforce.works"
git config user.name "MurvisAi Deploy"
git add -A
echo "=== staged ==="; git status -s
