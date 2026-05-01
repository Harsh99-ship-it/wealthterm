from datetime import datetime, date
from typing import Optional
from sqlalchemy import (
    Integer, String, Float, Date, DateTime, Boolean,
    ForeignKey, Text, Enum
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
import enum

from app.database import Base


class TagEnum(str, enum.Enum):
    long = "long"
    swing = "swing"
    track = "track"


class ExchangeEnum(str, enum.Enum):
    NSE = "NSE"
    BSE = "BSE"
    NYSE = "NYSE"
    NASDAQ = "NASDAQ"
    OTHER = "OTHER"


# ─── Portfolio Position ────────────────────────────────────────────────────────
class Position(Base):
    __tablename__ = "positions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    ticker: Mapped[str] = mapped_column(String(20), index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    exchange: Mapped[str] = mapped_column(String(10), default="NSE")
    sector: Mapped[Optional[str]] = mapped_column(String(60))
    quantity: Mapped[float] = mapped_column(Float, nullable=False)
    buy_price: Mapped[float] = mapped_column(Float, nullable=False)
    buy_date: Mapped[Optional[date]] = mapped_column(Date)
    tag: Mapped[str] = mapped_column(String(10), default="long")
    notes: Mapped[Optional[str]] = mapped_column(Text)
    thesis: Mapped[Optional[str]] = mapped_column(Text)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    events: Mapped[list["FundamentalEvent"]] = relationship(back_populates="position")
    alerts: Mapped[list["PriceAlert"]] = relationship(back_populates="position")


# ─── Watchlist ─────────────────────────────────────────────────────────────────
class WatchlistItem(Base):
    __tablename__ = "watchlist"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    ticker: Mapped[str] = mapped_column(String(20), index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    exchange: Mapped[str] = mapped_column(String(10), default="NSE")
    sector: Mapped[Optional[str]] = mapped_column(String(60))
    tag: Mapped[str] = mapped_column(String(10), default="track")
    sort_order: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


# ─── Price Cache ───────────────────────────────────────────────────────────────
class PriceCache(Base):
    __tablename__ = "price_cache"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    ticker: Mapped[str] = mapped_column(String(20), index=True)
    exchange: Mapped[str] = mapped_column(String(10), default="NSE")
    price: Mapped[float] = mapped_column(Float)
    open: Mapped[Optional[float]] = mapped_column(Float)
    high: Mapped[Optional[float]] = mapped_column(Float)
    low: Mapped[Optional[float]] = mapped_column(Float)
    prev_close: Mapped[Optional[float]] = mapped_column(Float)
    volume: Mapped[Optional[int]] = mapped_column(Integer)
    fetched_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


# ─── Fundamental Events ────────────────────────────────────────────────────────
class EventTypeEnum(str, enum.Enum):
    earnings = "Earnings"
    capex = "CapEx"
    guidance = "Guidance"
    management = "Management"
    dividend = "Dividend"
    buyback = "Buyback"
    other = "Other"


class FundamentalEvent(Base):
    __tablename__ = "fundamental_events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    position_id: Mapped[int] = mapped_column(ForeignKey("positions.id"))
    ticker: Mapped[str] = mapped_column(String(20), index=True)
    event_type: Mapped[str] = mapped_column(String(20))
    event_date: Mapped[date] = mapped_column(Date, nullable=False)
    title: Mapped[str] = mapped_column(String(200))
    description: Mapped[Optional[str]] = mapped_column(Text)
    source_url: Mapped[Optional[str]] = mapped_column(String(500))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    position: Mapped["Position"] = relationship(back_populates="events")


# ─── Price Alerts ──────────────────────────────────────────────────────────────
class AlertTypeEnum(str, enum.Enum):
    above = "above"
    below = "below"
    rsi_overbought = "rsi_overbought"
    rsi_oversold = "rsi_oversold"


class PriceAlert(Base):
    __tablename__ = "price_alerts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    position_id: Mapped[int] = mapped_column(ForeignKey("positions.id"))
    ticker: Mapped[str] = mapped_column(String(20))
    alert_type: Mapped[str] = mapped_column(String(30))
    threshold: Mapped[float] = mapped_column(Float)
    is_triggered: Mapped[bool] = mapped_column(Boolean, default=False)
    triggered_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    message: Mapped[Optional[str]] = mapped_column(String(300))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    position: Mapped["Position"] = relationship(back_populates="alerts")
