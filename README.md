# RiskPulse — FinTech Risk Engine

This repository is an incremental, production-oriented Python project scaffold for "RiskPulse": a real-time exchange risk and margin management engine.

Phase 1 scaffolding in this repo includes:

- FastAPI skeleton with health and WebSocket endpoints
- Dockerfile and docker-compose for `app`, `postgres`, and `redis`
- `requirements.txt`, `.env.example`, and basic config

Quickstart
---------

Start services via Docker Compose:

```bash
cd docker
docker compose up --build
```

Smoke test endpoints once the app is up:

```bash
curl http://localhost:8000/health
# or connect to websocket ws://localhost:8000/ws/market
```

Files of interest
- [riskpulse/api/main.py](riskpulse/api/main.py)
- [riskpulse/core/config.py](riskpulse/core/config.py)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [requirements.txt](requirements.txt)

Market data simulator (Phase 3)
--------------------------------

Run the producer to publish simulated ticks to Redis Streams (`market:ticks`):

```bash
python3 scripts/run_producer.py
```

Run the consumer to read and log ticks:

```bash
python3 scripts/run_consumer.py
```

The producer and consumer use the `REDIS_URL` from `.env` (or `.env.example`).

Stream-to-DB consumer and WebSocket pubsub
-----------------------------------------

Run the DB consumer which stores ticks in Postgres and publishes to Redis pubsub:

```bash
python3 riskpulse/streams/consumer_db.py
```

The FastAPI WebSocket at `/ws/market` now forwards messages published to Redis pubsub.

Margin engine (Phase 5 minimal)
-------------------------------

This adds a simplified margin engine that computes per-position MTM and a required margin snapshot.

Setup:

1. Create or seed some positions in Postgres. For quick testing you can open a Python REPL and insert rows using SQLAlchemy session from `riskpulse.db.session.AsyncSessionLocal`.

2. Run the margin consumer which listens to market pubsub and writes `margin_snapshots`:

```bash
python3 scripts/run_margin_consumer.py
```

Snapshots are written to the `margin_snapshots` table.


# fintech-risk-engine