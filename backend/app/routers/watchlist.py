"""watchlist.py — Watchlist CRUD router"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models import WatchlistItem
from app.schemas import WatchlistCreate, WatchlistResponse
from app.services.stock_service import get_bulk_quotes

router = APIRouter()


@router.get("/", response_model=list[WatchlistResponse])
async def list_watchlist(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(WatchlistItem).order_by(WatchlistItem.sort_order))
    items = result.scalars().all()
    tickers = [(i.ticker, i.exchange) for i in items]
    quotes = get_bulk_quotes(tickers) if tickers else {}

    enriched = []
    for item in items:
        resp = WatchlistResponse.model_validate(item)
        q = quotes.get(item.ticker)
        if q:
            resp.cmp = q["price"]
            resp.day_change = q.get("day_change")
            resp.day_change_pct = q.get("day_change_pct")
        enriched.append(resp)
    return enriched


@router.post("/", response_model=WatchlistResponse, status_code=status.HTTP_201_CREATED)
async def add_to_watchlist(data: WatchlistCreate, db: AsyncSession = Depends(get_db)):
    item = WatchlistItem(**data.model_dump())
    db.add(item)
    await db.commit()
    await db.refresh(item)
    return WatchlistResponse.model_validate(item)


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_from_watchlist(item_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(WatchlistItem).where(WatchlistItem.id == item_id))
    item = result.scalar_one_or_none()
    if not item:
        raise HTTPException(status_code=404, detail="Watchlist item not found")
    await db.delete(item)
    await db.commit()
