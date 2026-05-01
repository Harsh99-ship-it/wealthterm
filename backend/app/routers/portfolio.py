from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models import Position
from app.schemas import PositionCreate, PositionUpdate, PositionResponse
from app.services.stock_service import get_bulk_quotes

router = APIRouter()

MAX_POSITIONS = 50  # Soft limit — easily raised


@router.get("/", response_model=list[PositionResponse])
async def list_positions(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Position).where(Position.is_active == True).order_by(Position.created_at)
    )
    positions = result.scalars().all()

    # Batch fetch live prices
    tickers = [(p.ticker, p.exchange) for p in positions]
    quotes = get_bulk_quotes(tickers) if tickers else {}

    enriched = []
    for p in positions:
        resp = PositionResponse.model_validate(p)
        q = quotes.get(p.ticker)
        if q:
            cmp = q["price"]
            inv = p.quantity * p.buy_price
            cur = p.quantity * cmp
            resp.cmp = cmp
            resp.day_change = q.get("day_change")
            resp.day_change_pct = q.get("day_change_pct")
            resp.invested_value = round(inv, 2)
            resp.current_value = round(cur, 2)
            resp.pnl = round(cur - inv, 2)
            resp.pnl_pct = round((cmp - p.buy_price) / p.buy_price * 100, 2)
        enriched.append(resp)

    return enriched


@router.post("/", response_model=PositionResponse, status_code=status.HTTP_201_CREATED)
async def add_position(data: PositionCreate, db: AsyncSession = Depends(get_db)):
    # Check soft limit
    count_result = await db.execute(
        select(Position).where(Position.is_active == True)
    )
    if len(count_result.scalars().all()) >= MAX_POSITIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Portfolio limit of {MAX_POSITIONS} positions reached. Update MAX_POSITIONS to increase."
        )

    position = Position(**data.model_dump())
    db.add(position)
    await db.commit()
    await db.refresh(position)
    return PositionResponse.model_validate(position)


@router.get("/{position_id}", response_model=PositionResponse)
async def get_position(position_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Position).where(Position.id == position_id))
    p = result.scalar_one_or_none()
    if not p:
        raise HTTPException(status_code=404, detail="Position not found")

    from app.services.stock_service import get_quote
    q = get_quote(p.ticker, p.exchange)
    resp = PositionResponse.model_validate(p)
    if q:
        cmp = q["price"]
        inv = p.quantity * p.buy_price
        cur = p.quantity * cmp
        resp.cmp = cmp
        resp.day_change = q.get("day_change")
        resp.day_change_pct = q.get("day_change_pct")
        resp.invested_value = round(inv, 2)
        resp.current_value = round(cur, 2)
        resp.pnl = round(cur - inv, 2)
        resp.pnl_pct = round((cmp - p.buy_price) / p.buy_price * 100, 2)
    return resp


@router.patch("/{position_id}", response_model=PositionResponse)
async def update_position(
    position_id: int, data: PositionUpdate, db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Position).where(Position.id == position_id))
    p = result.scalar_one_or_none()
    if not p:
        raise HTTPException(status_code=404, detail="Position not found")

    for field, value in data.model_dump(exclude_none=True).items():
        setattr(p, field, value)

    await db.commit()
    await db.refresh(p)
    return PositionResponse.model_validate(p)


@router.delete("/{position_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_position(position_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Position).where(Position.id == position_id))
    p = result.scalar_one_or_none()
    if not p:
        raise HTTPException(status_code=404, detail="Position not found")
    p.is_active = False  # Soft delete — preserve history
    await db.commit()
