from pydantic import BaseModel, Field
from datetime import date, datetime
from typing import Optional


# ─── Position Schemas ──────────────────────────────────────────────────────────
class PositionCreate(BaseModel):
    ticker: str = Field(..., min_length=1, max_length=20)
    name: str = Field(..., min_length=1, max_length=120)
    exchange: str = Field(default="NSE", max_length=10)
    sector: Optional[str] = None
    quantity: float = Field(..., gt=0)
    buy_price: float = Field(..., gt=0)
    buy_date: Optional[date] = None
    tag: str = Field(default="long", pattern="^(long|swing|track)$")
    notes: Optional[str] = None
    thesis: Optional[str] = None


class PositionUpdate(BaseModel):
    quantity: Optional[float] = Field(None, gt=0)
    buy_price: Optional[float] = Field(None, gt=0)
    buy_date: Optional[date] = None
    tag: Optional[str] = Field(None, pattern="^(long|swing|track)$")
    notes: Optional[str] = None
    thesis: Optional[str] = None
    sector: Optional[str] = None


class PositionResponse(BaseModel):
    id: int
    ticker: str
    name: str
    exchange: str
    sector: Optional[str]
    quantity: float
    buy_price: float
    buy_date: Optional[date]
    tag: str
    notes: Optional[str]
    thesis: Optional[str]
    is_active: bool
    created_at: datetime

    # Enriched fields (added by service layer)
    cmp: Optional[float] = None
    day_change: Optional[float] = None
    day_change_pct: Optional[float] = None
    invested_value: Optional[float] = None
    current_value: Optional[float] = None
    pnl: Optional[float] = None
    pnl_pct: Optional[float] = None

    class Config:
        from_attributes = True


# ─── Watchlist Schemas ─────────────────────────────────────────────────────────
class WatchlistCreate(BaseModel):
    ticker: str = Field(..., min_length=1, max_length=20)
    name: str = Field(..., min_length=1, max_length=120)
    exchange: str = Field(default="NSE", max_length=10)
    sector: Optional[str] = None
    tag: str = Field(default="track", pattern="^(long|swing|track)$")


class WatchlistResponse(BaseModel):
    id: int
    ticker: str
    name: str
    exchange: str
    sector: Optional[str]
    tag: str
    cmp: Optional[float] = None
    day_change: Optional[float] = None
    day_change_pct: Optional[float] = None
    created_at: datetime

    class Config:
        from_attributes = True


# ─── Fundamental Event Schemas ─────────────────────────────────────────────────
class EventCreate(BaseModel):
    position_id: int
    ticker: str
    event_type: str = Field(..., pattern="^(Earnings|CapEx|Guidance|Management|Dividend|Buyback|Other)$")
    event_date: date
    title: str = Field(..., max_length=200)
    description: Optional[str] = None
    source_url: Optional[str] = None


class EventResponse(BaseModel):
    id: int
    position_id: int
    ticker: str
    event_type: str
    event_date: date
    title: str
    description: Optional[str]
    source_url: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


# ─── Alert Schemas ─────────────────────────────────────────────────────────────
class AlertCreate(BaseModel):
    position_id: int
    ticker: str
    alert_type: str = Field(..., pattern="^(above|below|rsi_overbought|rsi_oversold)$")
    threshold: float
    message: Optional[str] = None


class AlertResponse(BaseModel):
    id: int
    position_id: int
    ticker: str
    alert_type: str
    threshold: float
    is_triggered: bool
    is_active: bool
    message: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


# ─── Stock Data Schemas ────────────────────────────────────────────────────────
class OHLCBar(BaseModel):
    date: str
    open: float
    high: float
    low: float
    close: float
    volume: int


class TechnicalIndicators(BaseModel):
    rsi: float
    ma20: float
    ma50: float
    ma200: float
    support: float
    resistance: float
    macd: Optional[float] = None
    macd_signal: Optional[float] = None
    bb_upper: Optional[float] = None
    bb_lower: Optional[float] = None


class StockQuote(BaseModel):
    ticker: str
    exchange: str
    price: float
    open: Optional[float]
    high: Optional[float]
    low: Optional[float]
    prev_close: Optional[float]
    volume: Optional[int]
    day_change: Optional[float]
    day_change_pct: Optional[float]
    fetched_at: datetime


# ─── Analytics Schemas ─────────────────────────────────────────────────────────
class PortfolioSummary(BaseModel):
    total_invested: float
    total_current_value: float
    total_pnl: float
    total_pnl_pct: float
    day_pnl: float
    day_pnl_pct: float
    num_positions: int
    num_profitable: int
    sector_allocation: dict[str, float]
    top_gainer: Optional[str]
    top_loser: Optional[str]
