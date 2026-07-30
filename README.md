# Pi Signage

A custom digital signage system (Yodeck-style): a portal manages playlists
of images (and eventually data-driven menu slides), and Raspberry Pi
devices poll for their assigned playlist, cache it locally, and display it
fullscreen via a Chromium kiosk.

**Active backend: ScreenStream**, an existing Base44 app (app ID
`6a6b945fbf9fcba65c3237eb`). It already provides the portal UI (Workspaces,
Screens, Playlists, MediaItems, Schedules, Templates) and three custom
backend functions that let a Pi pair with it and poll for content:
`base44/functions/pairDevice`, `deviceManifest`, and `deviceHeartbeat`. The
recipe/menu-data integration and live-data template rendering are being
built separately.

An earlier Django + React implementation of the same idea also lives in
this repo (`backend/`, `portal/`) but is no longer the active path — see
[Legacy: Django backend](#legacy-django-backend-inactive) below.

## Layout

- `pi-player/` — everything that runs on the Raspberry Pi: `player_agent.py`
  (pairs with ScreenStream, polls for its playlist, caches assets, serves
  them locally), `static/index.html` (the on-screen slideshow), systemd
  unit files, and `setup.sh` to provision a fresh Pi.
- `backend/`, `portal/` — the earlier Django/React system. Inactive; kept
  for reference.

## Setting up a Raspberry Pi

1. Flash Raspberry Pi OS Lite with Raspberry Pi Imager. In the imager's
   advanced options (gear icon), set hostname, **username `pi`** (the
   systemd services run as this user), enable SSH, and pre-fill Wi-Fi
   credentials.
2. Boot the Pi, `ssh pi@<hostname>.local`.
3. In ScreenStream, create (or open) a **Screen** and note its **pairing
   code** on the screen's detail page.
4. Copy the `pi-player/` folder onto the Pi (e.g.
   `scp -r pi-player pi@<hostname>.local:~/`).
5. On the Pi: `cd pi-player && chmod +x setup.sh && ./setup.sh`.
6. Edit `/etc/signage/config.json`: set `base44_app_id` (already defaulted
   to ScreenStream's app ID in `config.example.json`) and `pairing_code` to
   the code from step 3.
7. `sudo systemctl restart signage-agent signage-kiosk`.

On its first poll, the agent exchanges the pairing code for a permanent
`device_token` (via `pairDevice`) and writes it back into
`/etc/signage/config.json` — pairing only happens once. From then on it
polls `deviceManifest` for the assigned playlist and calls `deviceHeartbeat`
after every successful sync, which is also how the portal's **Reboot** /
**Push Update** screen commands get relayed back to the device.

The screen should show its playlist within one poll cycle (~90s). Logs:
`journalctl -u signage-agent -f` and `journalctl -u signage-kiosk -f`.

## Testing the offline-resilience behavior

Unplug the Pi's network. The screen should keep looping whatever it last
successfully cached — never blank, never a broken image. (Verified locally
against the Django backend during Phase 1; the underlying caching logic in
`player_agent.py` is unchanged by the Base44 switch, since it was always
backend-agnostic by design.)

## Current limitations (known, not yet built)

- Only `image`-type playlist items are guaranteed to render on the kiosk
  today. `video`/`youtube`/`google_slides`/widget items pass through in the
  manifest but `static/index.html` doesn't render them yet.
- No screenshot capture from the Pi (`Screen.screenshot_url` exists and is
  shown in the portal's live preview, but nothing populates it yet).
- A Screen's `status` only ever gets set to `online` (via heartbeat) —
  nothing flips it back to `offline` if a Pi goes silent.
- Pairing codes are static/non-expiring; anyone who sees one can pair a
  device to that screen slot.

## Legacy: Django backend (inactive)

The original Phase 1/2 build: Django + DRF backend, a React admin portal,
and a PowerPoint template merge/render pipeline (`backend/templates_app/`).
Fully functional and tested at the time, but superseded by ScreenStream.
See git history / earlier conversation context if reviving any of it is
useful — the PPTX merge logic in particular
(`backend/templates_app/services/pptx_merge.py`) may be a useful reference
if the Base44-side template rendering needs the same run-level text
replacement approach.
