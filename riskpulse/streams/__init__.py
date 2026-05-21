"""Market data streams (Redis Streams) for RiskPulse.

Producer publishes ticks to Redis stream `market:ticks`.
Consumer reads from the same stream for downstream processing.
"""

__all__ = ["producer", "consumer"]
