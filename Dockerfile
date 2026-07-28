FROM python:3.11-slim

WORKDIR /app

# Copy requirements first for better layer caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# MURVIS app: server + HUD frontend + agent DB + brain vault
COPY requirements.txt .
COPY factory_server.py .
COPY murvis-command.html .
COPY murvis-command.js .
COPY factory_agents.json .
COPY murvis-brain ./murvis-brain

# Runtime data (conversations, missions, agents, brains, profiles) lives in
# /app/data — mount a volume here so container restarts don't lose anything.
ENV MURVIS_PORT=3100 \
    PYTHONUNBUFFERED=1 \
    MURVIS_DATA_DIR=/app/data \
    BRAIN_DIR=/app/data/murvis-brain \
    PROFILES_DIR=/app/data/profiles

VOLUME ["/app/data"]

EXPOSE 3100

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD python -c "import urllib.request,sys; urllib.request.urlopen('http://localhost:3100/api/health', timeout=4); sys.exit(0)" || exit 1

CMD ["python", "factory_server.py"]
