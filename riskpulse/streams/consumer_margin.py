import asyncio
import json
import logging

import redis.asyncio as redis
from sqlalchemy import select

from ..core.config import get_settings
from ..db.session import AsyncSessionLocal, init_models
from ..models.position import Position
from ..models.margin import MarginSnapshot
from ..services.margin_engine import DEFAULT_MODEL, snapshot_for_position

settings = get_settings()
PUB_CHANNEL = "market:pubsub"

logger = logging.getLogger("riskpulse.streams.consumer_margin")
logging.basicConfig(level=logging.INFO)


async def handle_tick(msg: dict):
    # msg contains symbol, price, etc.
    symbol = msg.get("symbol")
    if symbol is None:
        return
    price = float(msg.get("price"))
    # find positions for this symbol
    async with AsyncSessionLocal() as session:
        q = select(Position).where(Position.symbol == symbol)
        res = await session.execute(q)
        positions = res.scalars().all()
        if not positions:
            return
        # compute snapshot per position
        for pos in positions:
            pos_dict = {"client_id": pos.client_id, "symbol": pos.symbol, "qty": pos.qty}
            snap = snapshot_for_position(DEFAULT_MODEL, price, pos_dict)
            ms = MarginSnapshot(
                client_id=snap["client_id"],
                symbol=snap["symbol"],
                mtm=snap["mtm"],
                required_margin=snap["required_margin"],
                details=json.dumps(snap),
            )
            session.add(ms)
        await session.commit()


async def run_default():
    # ensure tables
    await init_models()
    r = redis.from_url(settings.REDIS_URL, decode_responses=True)
    pubsub = r.pubsub()
    await pubsub.subscribe(PUB_CHANNEL)
    try:
        async for message in pubsub.listen():
            if not message:
                continue
            if message.get("type") != "message":
                continue
            data = message.get("data")
            try:
                payload = json.loads(data)
            except Exception:
                continue
            await handle_tick(payload)
    finally:
        await pubsub.unsubscribe(PUB_CHANNEL)
        await pubsub.close()
        await r.close()


if __name__ == "__main__":
    asyncio.run(run_default())
