#!/bin/bash
set -e
cd /tmp/murvis_push2
git push "https://$1@github.com/aligngracenow-design/murvis.fun.git" main 2>&1 | tail -4
echo "=== PUSH DONE ==="
