#!/bin/sh
set -eu
# Use PiDisplay1's eero-reserved Ethernet address, preserving the page origin.
exec /usr/bin/chromium \
 --user-data-dir="$HOME/.config/office-display-chromium" \
 --host-resolver-rules="MAP pidisplay1.local 192.168.4.42" \
 --kiosk --disable-pinch --no-first-run --no-default-browser-check --disable-session-crashed-bubble \
 --disable-extensions --password-store=basic --noerrdialogs \
 --app=http://pidisplay1.local:8780/
