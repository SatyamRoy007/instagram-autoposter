"""
Public Image Host Helper for Instagram Graph API
------------------------------------------------
Instagram Graph API requires publicly reachable HTTPS image URLs.
Supports:
  1. cloudflared (default, zero-config): Serves local images/ over an ephemeral
     Cloudflare Quick Tunnel during publishing and shuts down cleanly after.
  2. cloudinary: Uploads images to Cloudinary and returns secure HTTPS URLs.
  3. imgbb: Uploads images to ImgBB and returns direct HTTPS URLs.
  4. custom_base_url: Maps relative paths onto a user-provided public HTTPS base URL.
"""

import base64
import functools
import http.server
import os
import re
import shutil
import socketserver
import subprocess
import threading
import time
import requests

DIR = os.path.dirname(os.path.abspath(__file__))

CLOUDFLARED_CANDIDATES = [
    "cloudflared",
    r"C:\Program Files (x86)\cloudflared\cloudflared.exe",
    r"C:\Program Files\cloudflared\cloudflared.exe",
]


class _QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


class _ReusableTCPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True


def _find_cloudflared() -> str | None:
    for c in CLOUDFLARED_CANDIDATES:
        if os.path.isabs(c) and os.path.exists(c):
            return c
        found = shutil.which(c)
        if found:
            return found
    return None


class PublicImageSession:
    def __init__(self, creds: dict | None = None):
        self.creds = creds or {}
        self.mode = self.creds.get("image_host", "cloudflared").lower()
        self._httpd = None
        self._server_thread = None
        self._proc = None
        self._base_url = None

    def __enter__(self):
        if self.mode == "cloudflared":
            self._start_cloudflared()
        elif self.mode == "custom_base_url":
            self._base_url = self.creds.get("custom_base_url", "").rstrip("/")
            if not self._base_url:
                raise RuntimeError("image_host='custom_base_url' requires 'custom_base_url' in credentials.json")
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self._proc:
            try:
                self._proc.terminate()
                self._proc.wait(timeout=5)
            except Exception:
                try:
                    self._proc.kill()
                except Exception:
                    pass
            self._proc = None
        if self._httpd:
            try:
                self._httpd.shutdown()
                self._httpd.server_close()
            except Exception:
                pass
            self._httpd = None

    def _start_cloudflared(self):
        cf_bin = _find_cloudflared()
        if not cf_bin:
            raise RuntimeError(
                "cloudflared.exe not found. Install cloudflared or set image_host to 'cloudinary' or 'imgbb' in credentials.json."
            )

        handler = functools.partial(_QuietHandler, directory=DIR)
        self._httpd = _ReusableTCPServer(("127.0.0.1", 0), handler)
        port = self._httpd.server_address[1]
        self._server_thread = threading.Thread(target=self._httpd.serve_forever, daemon=True)
        self._server_thread.start()

        self._proc = subprocess.Popen(
            [cf_bin, "tunnel", "--url", f"http://127.0.0.1:{port}", "--no-autoupdate"],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
        )

        pattern = re.compile(r"https://[a-zA-Z0-9-]+\.trycloudflare\.com")
        deadline = time.time() + 25
        while time.time() < deadline:
            line = self._proc.stdout.readline()
            if not line:
                if self._proc.poll() is not None:
                    break
                time.sleep(0.1)
                continue
            match = pattern.search(line)
            if match:
                self._base_url = match.group(0).rstrip("/")
                # Actively wait until the trycloudflare hostname resolves and serves HTTP 200
                probe_url = f"{self._base_url}/requirements.txt"
                probe_deadline = time.time() + 20
                while time.time() < probe_deadline:
                    try:
                        pr = requests.get(probe_url, timeout=4)
                        if pr.status_code == 200:
                            return
                    except Exception:
                        pass
                    time.sleep(1.0)
                return

        raise RuntimeError("Timed out waiting for cloudflared Quick Tunnel public URL.")

    def get_url(self, local_path: str) -> str:
        abs_path = os.path.abspath(local_path)
        if not os.path.exists(abs_path):
            raise FileNotFoundError(f"Image not found: {abs_path}")

        if self.mode in ("cloudflared", "custom_base_url"):
            rel = os.path.relpath(abs_path, DIR).replace("\\", "/")
            url = f"{self._base_url}/{rel}"
            # Verify image URL serves valid image bytes before sending to Meta
            for _ in range(3):
                try:
                    chk = requests.head(url, timeout=8)
                    if chk.status_code == 200 and chk.headers.get("content-type", "").startswith("image/"):
                        return url
                except Exception:
                    pass
                time.sleep(1.0)
            return url

        if self.mode == "cloudinary":
            cloud_name = self.creds.get("cloudinary_cloud_name")
            upload_preset = self.creds.get("cloudinary_upload_preset")
            if not cloud_name or not upload_preset:
                raise RuntimeError("Cloudinary mode requires cloudinary_cloud_name and cloudinary_upload_preset in credentials.json")
            url = f"https://api.cloudinary.com/v1_1/{cloud_name}/image/upload"
            with open(abs_path, "rb") as f:
                resp = requests.post(url, data={"upload_preset": upload_preset}, files={"file": f}, timeout=45)
            resp.raise_for_status()
            return resp.json()["secure_url"]

        if self.mode == "imgbb":
            api_key = self.creds.get("imgbb_api_key")
            if not api_key:
                raise RuntimeError("ImgBB mode requires imgbb_api_key in credentials.json")
            with open(abs_path, "rb") as f:
                b64 = base64.b64encode(f.read()).decode("ascii")
            resp = requests.post(
                "https://api.imgbb.com/1/upload",
                data={"key": api_key, "image": b64, "expiration": 3600},
                timeout=45,
            )
            resp.raise_for_status()
            return resp.json()["data"]["url"]

        raise ValueError(f"Unsupported image_host mode: {self.mode}")
