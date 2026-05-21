from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import asyncio
from ..core.config import Settings, get_settings
import json
import redis.asyncio as redis

settings: Settings = get_settings()

app = FastAPI(title="RiskPulse", version=settings.APP_VERSION)

# Configure CORS from env
_origins = settings.ALLOWED_ORIGINS or "*"
if _origins.strip() == "*":
    allow_origins = ["*"]
else:
    allow_origins = [o.strip() for o in _origins.split(",") if o.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allow_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


PUB_CHANNEL = "market:pubsub"


async def websocket_sender(ws: WebSocket):
    # subscribe to Redis pubsub and forward messages to the connected ws
    r = redis.from_url(settings.REDIS_URL, decode_responses=True)
    pubsub = r.pubsub()
    await pubsub.subscribe(PUB_CHANNEL)
    try:
        async for message in pubsub.listen():
            if message is None:
                continue
            if message.get("type") != "message":
                continue
            data = message.get("data")
            try:
                payload = json.loads(data)
            except Exception:
                payload = {"data": data}
            await ws.send_json({"type": "tick", "payload": payload})
    finally:
        await pubsub.unsubscribe(PUB_CHANNEL)
        await pubsub.close()
        await r.close()


@app.get("/health")
async def health():
    return JSONResponse({"status": "ok", "app": settings.APP_NAME, "version": settings.APP_VERSION})


@app.websocket("/ws/market")
async def market_ws(ws: WebSocket):
    await ws.accept()
    # spawn a redis pubsub listener for this websocket
    send_task = asyncio.create_task(websocket_sender(ws))
    try:
        # keep connection open until client disconnects
        while True:
            await ws.receive_text()
    except WebSocketDisconnect:
        send_task.cancel()
        try:
            await send_task
        except asyncio.CancelledError:
            pass
        return
