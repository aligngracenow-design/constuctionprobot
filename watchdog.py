#!/usr/bin/env python3
"""Watchdog: keeps MURVIS Factory + Cloudflare tunnel + Telegram bot alive 24/7."""
import os, time, subprocess, urllib.request, re

FACTORY_DIR = '/opt/data/agentforce'
FACTORY_PORT = 3100
CLOUDFLARED = os.path.join(FACTORY_DIR, 'cloudflared')
TUNNEL_URL_FILE = os.path.join(FACTORY_DIR, 'tunnel_url.txt')
VENV_PYTHON = '/opt/data/green-touch-pro/venv/bin/python'

def is_up(url, timeout=5):
    try:
        urllib.request.urlopen(url, timeout=timeout)
        return True
    except Exception:
        return False

def kill(pattern):
    subprocess.run(f"pkill -f '{pattern}'", shell=True)

def start_factory():
    kill("factory_server.py")
    time.sleep(1)
    subprocess.Popen(
        ["python3", "factory_server.py"],
        cwd=FACTORY_DIR,
        stdout=open(f"{FACTORY_DIR}/factory.log", "a"),
        stderr=subprocess.STDOUT
    )

def start_bot():
    """ponytail: restart the telegram bot so it picks up the new tunnel URL."""
    kill("telegram_bot.py")
    time.sleep(1)
    env = os.environ.copy()
    env.pop('TELEGRAM_BOT_KEY', None)
    env.pop('TELEGRAM_BOT_TOKEN', None)
    subprocess.Popen(
        [VENV_PYTHON, "telegram_bot.py"],
        cwd=FACTORY_DIR,
        stdout=open(f"{FACTORY_DIR}/factory.log", "a"),
        stderr=subprocess.STDOUT,
        env=env
    )
    print(f"[{time.strftime('%H:%M:%S')}] Bot restarted with fresh tunnel URL", flush=True)

def start_tunnel():
    kill("cloudflared tunnel")
    time.sleep(1)
    proc = subprocess.Popen(
        [CLOUDFLARED, "tunnel", "--url", f"http://localhost:{FACTORY_PORT}", "--no-autoupdate"],
        cwd=FACTORY_DIR,
        stdout=open(f"{FACTORY_DIR}/tunnel.log", "a"),
        stderr=subprocess.STDOUT
    )
    # Wait for tunnel URL to appear in log
    time.sleep(10)
    try:
        with open(f"{FACTORY_DIR}/tunnel.log") as f:
            lines = f.readlines()
        for line in reversed(lines):
            line = line.strip()
            if "trycloudflare.com" in line and "https://" in line:
                match = re.search(r'https://[a-z0-9\-]+\.trycloudflare\.com', line)
                if match:
                    url = match.group(0)
                    with open(TUNNEL_URL_FILE, "w") as u:
                        u.write(url)
                    print(f"[{time.strftime('%H:%M:%S')}] Tunnel URL: {url}", flush=True)
                    # Restart bot so it picks up the new tunnel URL
                    start_bot()
                    break
    except Exception as e:
        print(f"[{time.strftime('%H:%M:%S')}] Tunnel URL read error: {e}", flush=True)

print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Watchdog starting", flush=True)
start_factory()
start_tunnel()

while True:
    time.sleep(45)
    if not is_up(f"http://localhost:{FACTORY_PORT}/api/health"):
        print(f"[{time.strftime('%H:%M:%S')}] Factory down - restarting", flush=True)
        start_factory()
    # Read current tunnel URL from file
    try:
        with open(TUNNEL_URL_FILE) as f:
            tunnel_url = f.read().strip()
    except:
        tunnel_url = ""
    if tunnel_url and not is_up(f"{tunnel_url}/api/health"):
        print(f"[{time.strftime('%H:%M:%S')}] Tunnel down - restarting", flush=True)
        time.sleep(3)
        start_tunnel()
