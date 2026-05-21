from sqlalchemy import Column, Integer, String, Float, TIMESTAMP
from sqlalchemy.sql import func
from ..db.session import Base


class Position(Base):
    __tablename__ = "positions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    client_id = Column(String(64), nullable=False, index=True)
    symbol = Column(String(32), nullable=False, index=True)
    qty = Column(Float, nullable=False)
    entry_price = Column(Float, nullable=True)
    side = Column(String(10), nullable=False, default="LONG")
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
