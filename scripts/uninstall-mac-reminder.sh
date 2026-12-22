#!/usr/bin/env bash
set -euo pipefail
plist="$HOME/Library/LaunchAgents/com.fdeacademy.reminder.plist"
launchctl bootout "gui/$(id -u)" "$plist" 2>/dev/null || true
rm -f "$plist"
echo "Reminder removed."
