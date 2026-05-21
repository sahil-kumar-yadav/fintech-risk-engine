"""CLI entry to run market data consumer."""
import asyncio
from riskpulse.streams.consumer import run_default


def main():
    asyncio.run(run_default())


if __name__ == "__main__":
    main()
