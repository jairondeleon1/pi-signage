#!/bin/bash -e
# Runs INSIDE the target rootfs as root (pi-gen chroots in automatically
# for *-run-chroot.sh files). Packages from 00-packages/00-packages are
# already installed by this point.

python3 -m venv /opt/signage/pi-player/venv
/opt/signage/pi-player/venv/bin/pip install --upgrade pip
/opt/signage/pi-player/venv/bin/pip install -r /opt/signage/pi-player/requirements.txt

chmod +x /opt/signage/pi-player/start-kiosk.sh

# pi-player runs as user "pi" -- the default first-boot user on this image
# (see pi-gen-config: FIRST_USER_NAME). If that's changed, also update
# pi-player/systemd/*.service (User=pi) to match.
chown -R pi:pi /opt/signage /etc/signage

mkdir -p /var/lib/signage/cache
chown -R pi:pi /var/lib/signage

echo "pi ALL=(ALL) NOPASSWD: /usr/bin/systemctl reboot" > /etc/sudoers.d/signage-reboot
chmod 440 /etc/sudoers.d/signage-reboot

systemctl enable signage-agent.service
systemctl enable signage-kiosk.service
