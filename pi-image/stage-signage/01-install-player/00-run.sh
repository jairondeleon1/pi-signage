#!/bin/bash -e
# Runs on the HOST (not chrooted) -- this substep only needs filesystem
# access to copy files into $ROOTFS_DIR. Actual setup that must happen
# inside the target OS (venv creation, systemctl enable, etc.) is in
# 01-run-chroot.sh, which pi-gen runs after this file.

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

install -d "${ROOTFS_DIR}/opt/signage"
cp -r "${SCRIPT_DIR}/files/pi-player" "${ROOTFS_DIR}/opt/signage/pi-player"

install -d "${ROOTFS_DIR}/etc/signage"
cp "${ROOTFS_DIR}/opt/signage/pi-player/config.example.json" "${ROOTFS_DIR}/etc/signage/config.json"

install -d "${ROOTFS_DIR}/etc/systemd/system"
cp "${ROOTFS_DIR}/opt/signage/pi-player/systemd/signage-agent.service" "${ROOTFS_DIR}/etc/systemd/system/"
cp "${ROOTFS_DIR}/opt/signage/pi-player/systemd/signage-kiosk.service" "${ROOTFS_DIR}/etc/systemd/system/"
