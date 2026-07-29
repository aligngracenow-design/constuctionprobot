import os

def _read_tunnel_url():
    """Read tunnel URL from tunnel_url.txt at runtime.
    This auto-syncs when the tunnel watchdog restarts the tunnel."""
    try:
        tunnel_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tunnel_url.txt')
        with open(tunnel_path) as f:
            url = f.read().strip()
            if url and url.startswith('https://'):
                return url
    except Exception:
        pass
    return ""

# ── ProBot Telegram Bots ──
# @ProbotAiBot — AI assistant: dashboard, brain chat, proposals, office commands
AI_TOKEN = "8271843146:AAHJui_yhl64PQnSXyL87YpRx4O81Im0lVk"
AI_BOT_USERNAME = "ProbotAiBot"

# @WorkerProbot — Field ops: punch, RFI, clockin, toolbox, daily reports
WORKER_TOKEN = "8832173196:AAESWy-XJXZmHHnxtaSRX9ccTslWeOgouFs"
WORKER_BOT_USERNAME = "WorkerProbot"

# Legacy (deprecated — remove after migration)
TOKEN = AI_TOKEN
BOT_USERNAME = "ConstructionProbot"

FACTORY = "http://localhost:3100"
TUNNEL = _read_tunnel_url()