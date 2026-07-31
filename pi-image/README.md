# Building a custom signage Pi image with pi-gen

This produces a `.img` file you can flash directly with Raspberry Pi
Imager -- fully preinstalled (Chromium, the player agent, systemd
services), so setting up a new screen is just: flash, boot, SSH in once to
set the pairing code, done. No more copying `pi-player/` or running
`setup.sh` by hand.

**This is the fragile, harder path** we specifically avoided for the first
build (see the project's original architecture plan) -- it needs Docker,
and `pi-gen` is known for being easy to misconfigure into a build that
fails or produces a non-booting image. Expect to iterate on real error
output; the stage scripts here are a careful best-effort, not
pre-verified against an actual build.

## Prerequisites

- Docker Desktop installed and working (`docker run hello-world` succeeds).
- This repo cloned somewhere with a few GB of free disk space (the build
  needs room for a full rootfs + the final compressed image).

## Steps

1. Clone `pi-gen` as a **sibling** directory to this repo (not inside it):

   ```powershell
   cd ..
   git clone https://github.com/RPi-Distro/pi-gen.git
   ```

2. Copy our custom stage and config into it:

   ```powershell
   Copy-Item -Path .\pi-signage\pi-image\stage-signage -Destination .\pi-gen\stage-signage -Recurse
   Copy-Item -Path .\pi-signage\pi-image\pi-gen-config -Destination .\pi-gen\config
   ```

3. Run the build (this takes a while -- it's building a full OS image):

   ```powershell
   cd pi-gen
   .\build-docker.sh
   ```

   (If `build-docker.sh` won't run directly on Windows, try
   `bash build-docker.sh` from a shell that has bash -- Docker Desktop's
   installer typically adds one, or use Git Bash.)

4. If it fails, **send me the full output**, especially the last ~30 lines
   and anything mentioning `stage-signage`. Likely first-try issues:
   - The `chromium` package name may need to be `chromium-browser`
     depending on the exact Debian release pi-gen targets -- edit
     `stage-signage/00-packages/00-packages` if apt can't find it.
   - `EXPORT_IMAGE` or `STAGE_LIST` syntax may need adjusting for the
     pi-gen version you cloned (these conventions have shifted across
     pi-gen releases).

5. On success, the image is in `pi-gen/deploy/*.img.xz`. Decompress it
   (7-Zip or `xz -d` handle `.xz`), then flash the resulting `.img` with
   Raspberry Pi Imager same as before -- pick **"Use custom"** instead of
   selecting an OS from the list, and still use the gear-icon OS
   customization to set a unique hostname, password, and Wi-Fi per device.

## After flashing

Every device still needs one manual step: SSH in and set its unique
pairing code (a shared image can't have a per-device secret baked in):

```bash
ssh pi@<hostname>.local
sudo nano /etc/signage/config.json   # set pairing_code
sudo systemctl restart signage-agent signage-kiosk
```

## What's in `stage-signage/`

- `00-packages/00-packages` -- apt packages (Python, X11, Chromium).
- `01-install-player/00-run.sh` -- copies `pi-player/` (from
  `01-install-player/files/pi-player/`, a snapshot taken when this stage
  was written) into the image at `/opt/signage/pi-player`, plus the
  systemd unit files and a default `/etc/signage/config.json`.
- `01-install-player/01-run-chroot.sh` -- creates the Python venv, installs
  dependencies, sets ownership, adds the scoped sudoers rule for the
  reboot command, and enables both systemd services.
- `EXPORT_IMAGE` -- tells pi-gen to export this stage as the final image.

If you change `pi-player/` in the main repo later, re-copy it into
`stage-signage/01-install-player/files/pi-player/` before rebuilding --
this stage works from a snapshot, not a live reference.
