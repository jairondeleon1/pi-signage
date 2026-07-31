"""
Runs on the Raspberry Pi. Pairs itself with ScreenStream (Base44) using a
one-time pairing code, then polls for its assigned playlist, caches assets
to disk, and serves them to the local kiosk page.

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
import subprocess
import threading
import time
from pathlib import Path

import requests
from flask import Flask, abort, send_from_directory

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("player-agent")

CONFIG_PATH = Path(os.environ.get("SIGNAGE_CONFIG", "/etc/signage/config.json"))

# Matches the default `serverUrl` the @base44/sdk uses -- see
# base44/functions/*/entry.ts in the ScreenStream app for the server-side
# half of this contract.
BASE44_SERVER_URL = "https://base44.app"

# Used when a media URL has no file extension of its own (common for
# Base44/third-party CDN URLs like Unsplash), so cached files still get a
# sensible extension for the browser to content-sniff against.
TYPE_EXTENSIONS = {"image": ".jpg", "video": ".mp4"}


def load_config():
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        config = json.load(f)

    required = ["base44_app_id", "cache_dir"]
    missing = [key for key in required if not config.get(key)]
    if missing:
        raise ValueError(f"Config at {CONFIG_PATH} is missing: {', '.join(missing)}")

    if not config.get("device_token") and not config.get("pairing_code"):
        raise ValueError(
            f"Config at {CONFIG_PATH} needs either a device_token (already paired) "
            "or a pairing_code (to pair on first run)."
        )

    return config


class PlayerAgent:
    def __init__(self, config):
        self.functions_base_url = f"{BASE44_SERVER_URL}/api/apps/{config['base44_app_id']}/functions"
        self.device_token = config.get("device_token") or None
        self.pairing_code = config.get("pairing_code")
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

    def _try_pair(self):
        """Exchange the one-time pairing_code for a device_token, and
        persist it so pairing only ever happens once. Returns False (and
        logs, doesn't raise) on any failure, so a network hiccup at first
        boot just gets retried next poll cycle like everything else here.
        """
        if not self.pairing_code:
            log.error("No device_token and no pairing_code configured -- cannot pair.")
            return False

        try:
            resp = requests.post(
                f"{self.functions_base_url}/pairDevice",
                json={"pairing_code": self.pairing_code},
                timeout=self.request_timeout,
            )
            resp.raise_for_status()
            data = resp.json()
        except requests.RequestException as exc:
            log.warning("Pairing failed, will retry next cycle: %s", exc)
            return False

        self.device_token = data["device_token"]
        self._persist_device_token()
        log.info("Paired successfully (screen_id=%s)", data.get("screen_id"))
        return True

    def _persist_device_token(self):
        try:
            config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
            config["device_token"] = self.device_token
            CONFIG_PATH.write_text(json.dumps(config, indent=2), encoding="utf-8")
        except OSError:
            log.exception("Failed to persist device_token to %s -- will re-pair next restart", CONFIG_PATH)

    def poll_once(self):
        if not self.device_token:
            if not self._try_pair():
                return

        try:
            resp = requests.get(
                f"{self.functions_base_url}/deviceManifest",
                headers=self._headers(),
                timeout=self.request_timeout,
            )
            if resp.status_code == 401:
                log.warning("Device token rejected by backend -- clearing it so we re-pair next cycle")
                self.device_token = None
                self._persist_device_token()
                return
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
        self._send_heartbeat()
        self._prune_unused_media(local_items)

    def _ensure_assets_cached(self, items):
        """Download any missing/changed assets. Raises on any failure so the
        caller never performs a partial swap."""
        local_items = []
        for item in items:
            checksum = item.get("checksum") or hashlib.sha256(item["url"].encode()).hexdigest()
            url_ext = Path(item["url"].split("?")[0]).suffix
            ext = url_ext or TYPE_EXTENSIONS.get(item.get("type"), ".bin")
            filename = f"{checksum}{ext}"
            local_path = self.media_dir / filename

            if not local_path.exists():
                log.info("Downloading new/changed asset: %s", item["url"])
                # Media URLs point at Base44 storage or third-party hosts,
                # not our own function endpoints -- no device Bearer token
                # belongs on this request.
                resp = requests.get(item["url"], timeout=self.request_timeout)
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

    def _send_heartbeat(self):
        try:
            resp = requests.post(
                f"{self.functions_base_url}/deviceHeartbeat",
                headers=self._headers(),
                json={"app_version": self.app_version},
                timeout=self.request_timeout,
            )
            resp.raise_for_status()
            data = resp.json()
        except requests.RequestException as exc:
            log.warning("Heartbeat failed (non-fatal): %s", exc)
            return

        command = data.get("command", "none")
        if command == "reboot":
            log.info("Reboot command received from backend -- rebooting now")
            self._reboot()
        elif command == "push_update":
            # Nothing extra to do -- this cycle's poll_once() already fetched
            # and applied the latest manifest before the heartbeat was sent.
            log.info("Push-update command received -- already up to date this cycle")

    @staticmethod
    def _reboot():
        # Requires a scoped sudoers rule allowing the signage user to run
        # this one command without a password -- see pi-player/setup.sh.
        # Full path matches the sudoers rule exactly.
        try:
            subprocess.run(["sudo", "/usr/bin/systemctl", "reboot"], check=True)
        except Exception:
            log.exception("Failed to execute reboot command")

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
