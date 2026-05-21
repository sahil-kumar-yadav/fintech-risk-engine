"""Run the margin consumer that computes margin snapshots from market ticks."""
import asyncio
from riskpulse.streams.consumer_margin import run_default


def main():
    asyncio.run(run_default())


if __name__ == "__main__":
    main()
