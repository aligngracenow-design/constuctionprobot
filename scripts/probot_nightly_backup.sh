#!/bin/bash
# ProBot Nightly Backup — runs at 2am
BACKUP_FILE="/tmp/probot-backup-$(date +%F).tar.gz"
tar -czf "$BACKUP_FILE" /opt/data/agentforce/data/ 2>/dev/null
SIZE=$(du -h "$BACKUP_FILE" 2>/dev/null | cut -f1)
echo "Backup complete: $BACKUP_FILE ($SIZE)"