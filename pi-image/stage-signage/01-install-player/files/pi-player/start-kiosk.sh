#!/bin/bash
# Launched by signage-kiosk.service inside a bare X session (via xinit).
set -e

xset -dpms
xset s off
xset s noblank

CHROMIUM_BIN="$(command -v chromium-browser || command -v chromium)"

exec "$CHROMIUM_BIN" \
  --kiosk \
  --noerrdialogs \
  --disable-infobars \
  --incognito \
  --autoplay-policy=no-user-gesture-required \
  --check-for-update-interval=31536000 \
  "http://127.0.0.1:8090/"
