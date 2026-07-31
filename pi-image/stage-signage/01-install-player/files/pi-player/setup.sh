#!/bin/bash
# Run this once on a freshly-flashed Raspberry Pi OS Lite device (after SSH
# access is working). Installs everything needed to run the signage player
# and registers the systemd services. Safe to re-run.
set -euo pipefail

INSTALL_DIR="/opt/signage/pi-player"
CONFIG_DIR="/etc/signage"
CACHE_DIR="/var/lib/signage/cache"

echo "== Installing system packages =="
sudo apt-get update
sudo apt-get install -y \
  python3 python3-venv python3-pip \
  xserver-xorg xinit x11-xserver-utils \
  chromium-browser || sudo apt-get install -y chromium

echo "== Copying player files to $INSTALL_DIR =="
sudo mkdir -p "$INSTALL_DIR"
sudo cp -r ./* "$INSTALL_DIR/"
sudo chown -R pi:pi "$INSTALL_DIR"
sudo chmod +x "$INSTALL_DIR/start-kiosk.sh"

echo "== Setting up Python virtual environment =="
python3 -m venv "$INSTALL_DIR/venv"
"$INSTALL_DIR/venv/bin/pip" install --upgrade pip
"$INSTALL_DIR/venv/bin/pip" install -r "$INSTALL_DIR/requirements.txt"

echo "== Setting up config and cache directories =="
sudo mkdir -p "$CONFIG_DIR" "$CACHE_DIR"
sudo chown -R pi:pi "$CACHE_DIR"

if [ ! -f "$CONFIG_DIR/config.json" ]; then
  sudo cp "$INSTALL_DIR/config.example.json" "$CONFIG_DIR/config.json"
  echo ""
  echo ">>> Edit $CONFIG_DIR/config.json now: set base44_app_id and pairing_code"
  echo ">>> (find the pairing code on the screen's detail page in ScreenStream)"
  echo ""
fi

echo "== Allowing the signage user to reboot without a password =="
# Needed so deviceHeartbeat's "reboot" command (queued from the portal) can
# actually run -- see PlayerAgent._reboot() in player_agent.py.
echo "pi ALL=(ALL) NOPASSWD: /usr/bin/systemctl reboot" | sudo tee /etc/sudoers.d/signage-reboot >/dev/null
sudo chmod 440 /etc/sudoers.d/signage-reboot

echo "== Installing systemd services =="
sudo cp "$INSTALL_DIR/systemd/signage-agent.service" /etc/systemd/system/
sudo cp "$INSTALL_DIR/systemd/signage-kiosk.service" /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable signage-agent.service signage-kiosk.service
sudo systemctl restart signage-agent.service signage-kiosk.service

echo "== Done =="
echo "Check status with: sudo systemctl status signage-agent signage-kiosk"
echo "Tail logs with:    journalctl -u signage-agent -f"
