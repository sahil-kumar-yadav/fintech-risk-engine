import asyncio
import random
import time
from typing import List

from ..core.config import get_settings
import redis.asyncio as redis

settings = get_settings()

STREAM_KEY = "market:ticks"


class Instrument:
    def __init__(self, symbol: str, price: float):
        self.symbol = symbol
        self.price = price

    def step(self):
        # small random walk with occasional spikes
        if random.random() < 0.001:
            # crash or spike
            self.price *= random.uniform(0.5, 1.6)
        else:
            self.price += random.gauss(0, self.price * 0.001)
        if self.price <= 0:
            self.price = abs(self.price) + 1.0


async def publish_tick(r: redis.Redis, instr: Instrument):
    ts = time.time()
    bid = round(instr.price * (1 - random.uniform(0, 0.0005)), 4)
    ask = round(instr.price * (1 + random.uniform(0, 0.0005)), 4)
    price = round(instr.price, 4)
    vol = random.randint(1, 1000)
    fields = {
        "symbol": instr.symbol,
        "bid": str(bid),
        "ask": str(ask),
        "price": str(price),
        "volume": str(vol),
        "ts": str(ts),
    }
    await r.xadd(STREAM_KEY, fields)


async def producer_loop(instruments: List[Instrument], hz: int = 10):
    r = redis.from_url(settings.REDIS_URL, decode_responses=True)
    await r.ping()
    interval = 1.0 / hz
    try:
        while True:
            start = time.time()
            # publish a tick per instrument
            tasks = []
            for ins in instruments:
                ins.step()
                tasks.append(publish_tick(r, ins))
            await asyncio.gather(*tasks)
            elapsed = time.time() - start
            await asyncio.sleep(max(0, interval - elapsed))
    finally:
        await r.close()


async def run_default():
    # default set of instruments for simulation
    syms = ["AAPL", "MSFT", "SPY", "EURUSD", "BTCUSD"]
    instruments = [Instrument(s, random.uniform(50, 500)) for s in syms]
    await producer_loop(instruments, hz=5)


if __name__ == "__main__":
    asyncio.run(run_default())
