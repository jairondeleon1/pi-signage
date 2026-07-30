# Pi Signage — Phase 1 + Phase 2

A custom digital signage system (Yodeck-style): a cloud-hosted backend/portal
manages playlists of images and data-driven PowerPoint slides, and Raspberry
Pi devices poll for their assigned playlist, cache it locally, and display
it fullscreen via a Chromium kiosk.

Phase 1 (static images, Django Admin as the portal, manual device setup) and
Phase 2 (PowerPoint template upload + placeholder merge/render, pluggable
menu-data API integration) are both built. A custom React portal and fleet
management (Phase 3) come later.

## Layout

- `backend/` — Django + Django REST Framework project. Django Admin is the
  portal for now (create Locations, Devices, MediaItems, Playlists there).
- `pi-player/` — everything that runs on the Raspberry Pi: `player_agent.py`
  (polls the backend, caches assets, serves them locally), `static/index.html`
  (the on-screen slideshow), systemd unit files, and `setup.sh` to provision
  a fresh Pi.

## Running the backend locally

```powershell
cd backend
..\venv\Scripts\python.exe manage.py migrate
..\venv\Scripts\python.exe manage.py createsuperuser
..\venv\Scripts\python.exe manage.py runserver 127.0.0.1:8877
```

Port 8000 is blocked by a Windows reserved-port range on this machine —
use 8877 (or any other free port) instead.

Open `http://127.0.0.1:8877/admin/` and:
1. Add a **Location**.
2. Add a **MediaItem** (upload an image).
3. Add a **Playlist**, and add the MediaItem as a **PlaylistItem** inside it.
4. Add a **Device**, assign it the Location and Playlist. Copy its
   auto-generated **token** — the Pi needs this.

### Adding a PowerPoint menu slide (Phase 2)

1. In PowerPoint, build a slide with placeholder tokens typed directly into
   the text, e.g. `[[ITEM_1_NAME]]`, `[[ITEM_1_PRICE]]`. Use a fixed number
   of item slots (e.g. 8) — the merge step fills however many items exist
   and leaves the rest blank; it doesn't clone rows dynamically.
2. In Admin, add a **Template**, upload that `.pptx`. Its `detected_tokens`
   field fills in automatically so you can confirm every placeholder was
   found.
3. Add a **DataSourceConnection**. Until a real vendor API is wired up, use
   provider `manual_json` and paste menu items into `config.json_data`, e.g.
   `[{"name": "Cheeseburger", "price": "9.99"}]`.
4. Add a **TemplateBinding** connecting the Template + DataSourceConnection,
   and fill in `field_mapping`: token → dotted path into the data, e.g.
   `{"[[ITEM_1_NAME]]": "items.0.name", "[[ITEM_1_PRICE]]": "items.0.price"}`.
5. Once a Celery worker + beat are running (see below) against a real
   vendor/manual data source, the binding renders on its own schedule.
   Add a **PlaylistItem** with type `templated_slide` pointing at the
   binding — it appears in the manifest exactly like a static image, mixed
   in with any other items in the same playlist.

### Running Celery (background rendering)

Rendering PPTX → image happens in a Celery worker so it doesn't block a web
request. This needs Redis and (for the render step itself) LibreOffice —
neither is required just to browse/edit things in Admin.

```powershell
cd backend
..\venv\Scripts\celery.exe -A signage_backend worker --loglevel=info --pool=solo
..\venv\Scripts\celery.exe -A signage_backend beat --loglevel=info
```

LibreOffice isn't installed on this dev machine (needs admin rights we
don't have here) — the merge step (`templates_app/services/pptx_merge.py`,
which fills in the placeholder tokens) is fully tested, but the final
PPTX-to-image render (`templates_app/services/render.py`) will get its
first real test once the backend is deployed somewhere LibreOffice can be
installed normally (e.g. an `apt-get install libreoffice` step in a Render/
Railway Docker deploy).

## Setting up a Raspberry Pi

1. Flash Raspberry Pi OS Lite with Raspberry Pi Imager. In the imager's
   advanced options (gear icon), set hostname, enable SSH, and pre-fill
   Wi-Fi credentials.
2. Boot the Pi, `ssh pi@<hostname>.local`.
3. Copy the `pi-player/` folder onto the Pi (e.g. `scp -r pi-player pi@<host>:~/`).
4. On the Pi: `cd pi-player && chmod +x setup.sh && ./setup.sh`.
5. Edit `/etc/signage/config.json`: set `backend_url` to your backend's
   public URL and `device_token` to the token copied from Django Admin.
6. `sudo systemctl restart signage-agent signage-kiosk`.

The screen should show the playlist within one poll cycle (~90s). Logs:
`journalctl -u signage-agent -f` and `journalctl -u signage-kiosk -f`.

## Testing the offline-resilience behavior

Unplug the Pi's network (or stop the backend). The screen should keep
looping whatever it last successfully cached — never blank, never a broken
image. This was verified locally: with the Django dev server stopped, the
agent's `/current.json` kept serving the last-known-good playlist correctly.

## What's next (see the approved plan)

- Finish Phase 2: verify the LibreOffice render step for real once deployed;
  start the custom React portal.
- Phase 3: migrate device provisioning/fleet management to balenaCloud,
  scale hardening for 100+ screens.
- Phase 4: polish, monitoring, RBAC.

The full architecture rationale (why polling over push, why Chromium kiosk,
why balena for fleet management, PPTX rendering approach, etc.) lives in
the plan this repo was built from.
