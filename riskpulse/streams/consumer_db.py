import asyncio
import json
import logging

import redis.asyncio as redis
from sqlalchemy.exc import IntegrityError

from ..core.config import get_settings
from ..db.session import AsyncSessionLocal, init_models
from ..models.market import MarketTick

settings = get_settings()
STREAM_KEY = "market:ticks"
PUB_CHANNEL = "market:pubsub"

logger = logging.getLogger("riskpulse.streams.consumer_db")
logging.basicConfig(level=logging.INFO)


async def process_message(session, msg_id, fields):
    try:
        tick = MarketTick(
            msg_id=msg_id,
            symbol=fields.get("symbol"),
            price=float(fields.get("price")),
            bid=float(fields.get("bid")) if fields.get("bid") else None,
            ask=float(fields.get("ask")) if fields.get("ask") else None,
            volume=int(fields.get("volume")) if fields.get("volume") else None,
            ts=float(fields.get("ts")) if fields.get("ts") else None,
            raw=json.dumps(fields),
        )
        session.add(tick)
    except Exception as e:
        logger.exception("failed to construct MarketTick: %s", e)


async def consume_to_db(start_id: str = "$"):
    r = redis.from_url(settings.REDIS_URL, decode_responses=True)
    await init_models()
    last_id = start_id
    async with AsyncSessionLocal() as session:
        while True:
            resp = await r.xread({STREAM_KEY: last_id}, block=2000, count=100)
            if not resp:
                await asyncio.sleep(0.1)
                continue
            for stream, messages in resp:
                for msg_id, fields in messages:
                    await process_message(session, msg_id, fields)
                    # publish to pubsub for websocket streaming
                    try:
                        await r.publish(PUB_CHANNEL, json.dumps({"id": msg_id, **fields}))
                    except Exception:
                        logger.exception("publish failed")
                try:
                    await session.commit()
                except IntegrityError:
                    await session.rollback()
                last_id = messages[-1][0]


async def run_default():
    await consume_to_db(start_id="$")


if __name__ == "__main__":
    asyncio.run(run_default())
