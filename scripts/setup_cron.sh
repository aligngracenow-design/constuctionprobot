#!/bin/bash
# setup_cron.sh — Register all probot_*.sh scripts in the user's crontab
# Preserves existing cron jobs (uses crontab -l | cat pattern)
set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
TMP_CRON=$(mktemp)

# Preserve existing crontab (empty if none)
crontab -l 2>/dev/null | cat > "$TMP_CRON"

# Only add each entry if not already present
add_entry() {
    local entry="$1"
    if ! grep -Fxq "$entry" "$TMP_CRON" 2>/dev/null; then
        echo "$entry" >> "$TMP_CRON"
    fi
}

add_entry "# ProBot cron jobs — managed by setup_cron.sh"
add_entry "0 7 * * * $SCRIPT_DIR/probot_daily_brief.sh"
add_entry "0 17 * * * $SCRIPT_DIR/probot_eod_summary.sh"
add_entry "*/30 * * * * $SCRIPT_DIR/probot_health_check.sh"
add_entry "*/15 * * * * $SCRIPT_DIR/probot_tunnel_check.sh"
add_entry "0 2 * * * $SCRIPT_DIR/probot_nightly_backup.sh"
add_entry "0 8 * * 1 $SCRIPT_DIR/probot_weekly_report.sh"
# Watchdog — every 5 minutes
add_entry "*/5 * * * * $SCRIPT_DIR/watchdog.sh"
add_entry "# End ProBot cron jobs"

# Install the merged crontab
crontab "$TMP_CRON"
rm -f "$TMP_CRON"

echo "✅ Crontab updated successfully."
echo "   Existing cron entries preserved."
echo "   ProBot scripts registered:"
echo "     - daily_brief       →  7am daily"
echo "     - eod_summary       →  5pm daily"
echo "     - health_check      →  every 30 min"
echo "     - tunnel_check      →  every 15 min"
echo "     - nightly_backup    →  2am daily"
echo "     - weekly_report     →  8am Mon"
echo "     - watchdog          →  every 5 min"