#!/usr/bin/env bash
set -euo pipefail
if [ "$(uname)" != Darwin ]; then echo "This script is for macOS only."; exit 1; fi
# launchd calendar uses the Mac's local timezone. For exact IST reminders, set macOS timezone to India.
mkdir -p "$HOME/Library/LaunchAgents"
plist="$HOME/Library/LaunchAgents/com.fdeacademy.reminder.plist"
cat > "$plist" <<'PLIST'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
<key>Label</key><string>com.fdeacademy.reminder</string>
<key>ProgramArguments</key><array><string>/usr/bin/osascript</string><string>-e</string><string>display notification "Open FDE Academy and confirm your availability before learning." with title "FDE Academy"</string></array>
<key>StartCalendarInterval</key><dict><key>Hour</key><integer>8</integer><key>Minute</key><integer>45</integer></dict>
</dict></plist>
PLIST
plutil -lint "$plist"
launchctl bootout "gui/$(id -u)" "$plist" 2>/dev/null || true
launchctl bootstrap "gui/$(id -u)" "$plist"
echo "Reminder installed for 8:45 AM Mac local time. Keep timezone set to India for IST."
echo "Allow notifications from Script Editor/osascript if prompted. No reminder while logged out or powered off."
