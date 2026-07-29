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

TOKEN="8939592822:AAG7cfIc97FUwWjYBm6U5bytnUVYQ6YNZ5g"
BOT_USERNAME = "ConstructionProbot"
FACTORY = "http://localhost:3100"
TUNNEL = _read_tunnel_url()
