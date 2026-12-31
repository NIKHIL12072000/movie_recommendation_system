"""Start a password-protected local preview and Cloudflare Quick Tunnel on Windows."""
from pathlib import Path
import os
import secrets
import subprocess
import sys
import time
import urllib.request
import re

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
password_file = ROOT / ".preview-password"
if not password_file.exists():
    password_file.write_text(secrets.token_urlsafe(20), encoding="utf-8")
password = password_file.read_text(encoding="utf-8").strip()
tunnel = ROOT / ".cache/cloudflared/cloudflared.exe"
if not tunnel.exists():
    raise SystemExit("Cloudflare binary not found at " + str(tunnel))
flags = subprocess.CREATE_NO_WINDOW | subprocess.DETACHED_PROCESS
env = os.environ.copy()
env.update(APP_PASSWORD=password, REQUIRE_APP_PASSWORD="true", CINESIGNAL_PUBLIC_DEMO="1")
with open(ROOT / ".preview-server.log", "w", encoding="utf-8") as log:
    server = subprocess.Popen([sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8765"],
                              env=env, stdout=log, stderr=subprocess.STDOUT, creationflags=flags)
for _ in range(40):
    if server.poll() is not None:
        raise SystemExit("Server failed. See .preview-server.log")
    try:
        with urllib.request.urlopen("http://127.0.0.1:8765/healthz", timeout=1):
            break
    except OSError:
        time.sleep(.5)
else:
    server.terminate()
    raise SystemExit("Server did not start.")
with open(ROOT / ".preview-tunnel.log", "w", encoding="utf-8") as log:
    child = subprocess.Popen([str(tunnel), "tunnel", "--url", "http://127.0.0.1:8765", "--no-autoupdate"],
                             stdout=log, stderr=subprocess.STDOUT, creationflags=flags)
for _ in range(80):
    text = (ROOT / ".preview-tunnel.log").read_text(encoding="utf-8", errors="replace")
    url = re.search(r"https://[a-z0-9-]+\.trycloudflare\.com", text)
    if url:
        (ROOT / ".preview-url").write_text(url.group(0), encoding="utf-8")
        (ROOT / ".preview-pids").write_text(f"{server.pid}\n{child.pid}", encoding="utf-8")
        print("Preview started. URL and password are in .preview-url and .preview-password.")
        break
    if child.poll() is not None:
        server.terminate()
        raise SystemExit("Tunnel failed. See .preview-tunnel.log")
    time.sleep(.5)
else:
    child.terminate()
    server.terminate()
    raise SystemExit("Tunnel timed out. See .preview-tunnel.log")
