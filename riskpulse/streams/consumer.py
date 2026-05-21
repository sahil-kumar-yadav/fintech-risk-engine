import asyncio
import logging
from typing import Optional

import redis.asyncio as redis

from ..core.config import get_settings

settings = get_settings()
STREAM_KEY = "market:ticks"

logger = logging.getLogger("riskpulse.streams.consumer")
logging.basicConfig(level=logging.INFO)


async def consume(start_id: str = "$", block_ms: int = 1000):
    r = redis.from_url(settings.REDIS_URL, decode_responses=True)
    last_id = start_id
    try:
        while True:
            # XREAD BLOCK
            resp = await r.xread({STREAM_KEY: last_id}, block=block_ms, count=100)
            if not resp:
                continue
            for stream, messages in resp:
                for msg_id, fields in messages:
                    # fields is dict of bytes/strings
                    logger.info("tick %s %s %s", msg_id, fields.get("symbol"), fields.get("price"))
                    last_id = msg_id
    finally:
        await r.close()


async def run_default():
    # start reading new messages
    await consume(start_id="$", block_ms=2000)


if __name__ == "__main__":
    asyncio.run(run_default())
