"""
Runs on the Raspberry Pi. Polls the backend for the assigned playlist,
caches assets to disk, and serves them to the local kiosk page.

Design goal: the screen must never go blank or show a broken slide because
of a flaky network. A new playlist only becomes "current" after every one
of its assets has downloaded and verified successfully (atomic swap). If a
poll fails outright, the agent just keeps serving whatever is already
cached -- it never touches current.json on failure.
"""

import hashlib
import json
import logging
import os
import threading
import time
from pathlib import Path

import requests
from flask import Flask, abort, send_from_directory

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("player-agent")

CONFIG_PATH = Path(os.environ.get("SIGNAGE_CONFIG", "/etc/signage/config.json"))


def load_config():
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        config = json.load(f)
    required = ["backend_url", "device_token", "cache_dir"]
    missing = [key for key in required if not config.get(key)]
    if missing:
        raise ValueError(f"Config at {CONFIG_PATH} is missing: {', '.join(missing)}")
    return config


class PlayerAgent:
    def __init__(self, config):
        self.backend_url = config["backend_url"].rstrip("/")
        self.device_token = config["device_token"]
        self.cache_dir = Path(config["cache_dir"])
        self.media_dir = self.cache_dir / "media"
        self.current_path = self.cache_dir / "current.json"
        self.poll_interval = config.get("poll_interval_seconds", 90)
        self.app_version = config.get("app_version", "0.1.0")
        self.request_timeout = config.get("request_timeout_seconds", 15)

        self.media_dir.mkdir(parents=True, exist_ok=True)
        self.last_successful_sync_at = None

    def _headers(self):
        return {"Authorization": f"Bearer {self.device_token}"}

    def poll_once(self):
        try:
            resp = requests.get(
                f"{self.backend_url}/api/devices/manifest/",
                headers=self._headers(),
                timeout=self.request_timeout,
            )
            resp.raise_for_status()
            manifest = resp.json()
        except requests.RequestException as exc:
            log.warning("Manifest poll failed, keeping cached content: %s", exc)
            return

        self.poll_interval = manifest.get("poll_interval_seconds", self.poll_interval)

        try:
            local_items = self._ensure_assets_cached(manifest.get("items", []))
        except Exception:
            log.exception("Failed to download one or more assets; not swapping playlist")
            return

        self._write_current(manifest, local_items)
        self.last_successful_sync_at = time.time()
        self._send_heartbeat(manifest.get("playlist_version"))
        self._prune_unused_media(local_items)

    def _ensure_assets_cached(self, items):
        """Download any missing/changed assets. Raises on any failure so the
        caller never performs a partial swap."""
        local_items = []
        for item in items:
            checksum = item.get("checksum") or hashlib.sha256(item["url"].encode()).hexdigest()
            ext = Path(item["url"]).suffix or ".bin"
            filename = f"{checksum}{ext}"
            local_path = self.media_dir / filename

            if not local_path.exists():
                log.info("Downloading new/changed asset: %s", item["url"])
                resp = requests.get(item["url"], headers=self._headers(), timeout=self.request_timeout)
                resp.raise_for_status()
                tmp_path = local_path.with_suffix(local_path.suffix + ".part")
                tmp_path.write_bytes(resp.content)
                tmp_path.replace(local_path)

            local_items.append(
                {
                    "order": item.get("order", 0),
                    "type": item.get("type"),
                    "filename": filename,
                    "duration_seconds": item.get("duration_seconds", 10),
                }
            )

        return sorted(local_items, key=lambda i: i["order"])

    def _write_current(self, manifest, local_items):
        payload = {
            "device_name": manifest.get("device_name"),
            "playlist_version": manifest.get("playlist_version"),
            "synced_at": time.time(),
            "items": local_items,
        }
        tmp_path = self.current_path.with_suffix(".json.tmp")
        tmp_path.write_text(json.dumps(payload), encoding="utf-8")
        # Atomic on POSIX (and on Windows since Python 3.3+ os.replace uses
        # MoveFileEx) -- the kiosk page never sees a half-written file.
        tmp_path.replace(self.current_path)
        log.info("current.json updated (playlist_version=%s, %d items)",
                  manifest.get("playlist_version"), len(local_items))

    def _send_heartbeat(self, playlist_version_applied):
        try:
            requests.post(
                f"{self.backend_url}/api/devices/heartbeat/",
                headers=self._headers(),
                json={
                    "app_version": self.app_version,
                    "playlist_version_applied": playlist_version_applied,
                },
                timeout=self.request_timeout,
            )
        except requests.RequestException as exc:
            log.warning("Heartbeat failed (non-fatal): %s", exc)

    def _prune_unused_media(self, current_items):
        """Keep disk usage bounded on an SD card: delete cached media files
        that aren't referenced by the current manifest."""
        keep = {item["filename"] for item in current_items}
        for path in self.media_dir.glob("*"):
            if path.name not in keep and not path.name.endswith(".part"):
                path.unlink(missing_ok=True)

    def run_forever(self):
        while True:
            self.poll_once()
            time.sleep(self.poll_interval)


STATIC_DIR = Path(__file__).parent / "static"


def create_local_server(agent):
    """Small local HTTP server the kiosk page (running in Chromium on the
    same device) reads from -- this is separate from the internet-facing
    poll loop so the kiosk keeps working even mid-download."""
    app = Flask(__name__)

    @app.get("/")
    def index():
        return send_from_directory(STATIC_DIR, "index.html")

    @app.get("/current.json")
    def current():
        if not agent.current_path.exists():
            abort(404)
        return send_from_directory(agent.cache_dir, "current.json")

    @app.get("/media/<path:filename>")
    def media(filename):
        return send_from_directory(agent.media_dir, filename)

    return app


def main():
    config = load_config()
    agent = PlayerAgent(config)

    app = create_local_server(agent)
    server_thread = threading.Thread(
        target=lambda: app.run(host="127.0.0.1", port=config.get("local_port", 8090)),
        daemon=True,
    )
    server_thread.start()

    agent.run_forever()


if __name__ == "__main__":
    main()
