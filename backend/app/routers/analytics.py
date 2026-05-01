"""analytics.py — Portfolio-level metrics and performance analytics"""
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import date
import json

from app.database import get_db
from app.models import Position
from app.services.stock_service import get_bulk_quotes
from app.schemas import PortfolioSummary

router = APIRouter()


@router.get("/summary", response_model=PortfolioSummary)
async def portfolio_summary(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Position).where(Position.is_active == True))
    positions = result.scalars().all()

    tickers = [(p.ticker, p.exchange) for p in positions]
    quotes = get_bulk_quotes(tickers) if tickers else {}

    total_inv = 0.0
    total_cur = 0.0
    day_pnl = 0.0
    sector_alloc: dict[str, float] = {}
    pnl_map: dict[str, float] = {}
    num_profitable = 0

    for p in positions:
        inv = p.quantity * p.buy_price
        total_inv += inv
        q = quotes.get(p.ticker)
        if q:
            cmp = q["price"]
            cur = p.quantity * cmp
            total_cur += cur
            day_pnl += p.quantity * (q.get("day_change") or 0)
            sector = p.sector or "Unknown"
            sector_alloc[sector] = sector_alloc.get(sector, 0) + cur
            pnl_pct = (cmp - p.buy_price) / p.buy_price * 100
            pnl_map[p.ticker] = pnl_pct
            if cmp > p.buy_price:
                num_profitable += 1
        else:
            total_cur += inv

    total_pnl = total_cur - total_inv
    total_pnl_pct = (total_pnl / total_inv * 100) if total_inv else 0

    # Normalise sector to percentages
    sector_pct = {
        s: round(v / total_cur * 100, 1) if total_cur else 0
        for s, v in sector_alloc.items()
    }

    top_gainer = max(pnl_map, key=pnl_map.get) if pnl_map else None
    top_loser = min(pnl_map, key=pnl_map.get) if pnl_map else None

    return PortfolioSummary(
        total_invested=round(total_inv, 2),
        total_current_value=round(total_cur, 2),
        total_pnl=round(total_pnl, 2),
        total_pnl_pct=round(total_pnl_pct, 2),
        day_pnl=round(day_pnl, 2),
        day_pnl_pct=round(day_pnl / total_cur * 100, 2) if total_cur else 0,
        num_positions=len(positions),
        num_profitable=num_profitable,
        sector_allocation=sector_pct,
        top_gainer=top_gainer,
        top_loser=top_loser,
    )


@router.get("/export")
async def export_portfolio(db: AsyncSession = Depends(get_db)):
    """Export full portfolio as JSON for backup."""
    result = await db.execute(select(Position))
    positions = result.scalars().all()
    data = [
        {
            "ticker": p.ticker,
            "name": p.name,
            "exchange": p.exchange,
            "sector": p.sector,
            "quantity": p.quantity,
            "buy_price": p.buy_price,
            "buy_date": p.buy_date.isoformat() if p.buy_date else None,
            "tag": p.tag,
            "notes": p.notes,
            "thesis": p.thesis,
        }
        for p in positions
    ]
    return {"positions": data, "exported_at": date.today().isoformat()}
