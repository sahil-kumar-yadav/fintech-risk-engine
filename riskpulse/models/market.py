from sqlalchemy import Column, Integer, String, Float, TIMESTAMP, Text
from ..db.session import Base


class MarketTick(Base):
    __tablename__ = "market_ticks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    msg_id = Column(String(50), nullable=False, index=True)
    symbol = Column(String(32), nullable=False, index=True)
    price = Column(Float, nullable=False)
    bid = Column(Float, nullable=True)
    ask = Column(Float, nullable=True)
    volume = Column(Integer, nullable=True)
    ts = Column(Float, nullable=False)
    raw = Column(Text, nullable=True)
