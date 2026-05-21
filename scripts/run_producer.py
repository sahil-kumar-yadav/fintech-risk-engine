"""CLI entry to run market data producer."""
import asyncio
from riskpulse.streams.producer import run_default


def main():
    asyncio.run(run_default())


if __name__ == "__main__":
    main()
