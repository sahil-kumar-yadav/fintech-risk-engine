from sqlalchemy import Column, Integer, String, Float, TIMESTAMP, Text
from sqlalchemy.sql import func
from ..db.session import Base


class MarginSnapshot(Base):
    __tablename__ = "margin_snapshots"

    id = Column(Integer, primary_key=True, autoincrement=True)
    client_id = Column(String(64), nullable=False, index=True)
    symbol = Column(String(32), nullable=False, index=True)
    mtm = Column(Float, nullable=False)
    required_margin = Column(Float, nullable=False)
    timestamp = Column(TIMESTAMP, server_default=func.now(), index=True)
    details = Column(Text, nullable=True)
