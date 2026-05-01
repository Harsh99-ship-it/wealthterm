"""events.py — Fundamental events (earnings, CapEx, etc.) router"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models import FundamentalEvent
from app.schemas import EventCreate, EventResponse

router = APIRouter()


@router.get("/{ticker}", response_model=list[EventResponse])
async def get_events(ticker: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(FundamentalEvent)
        .where(FundamentalEvent.ticker == ticker.upper())
        .order_by(FundamentalEvent.event_date.desc())
    )
    return result.scalars().all()


@router.post("/", response_model=EventResponse, status_code=status.HTTP_201_CREATED)
async def create_event(data: EventCreate, db: AsyncSession = Depends(get_db)):
    event = FundamentalEvent(**data.model_dump())
    db.add(event)
    await db.commit()
    await db.refresh(event)
    return event


@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_event(event_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(FundamentalEvent).where(FundamentalEvent.id == event_id))
    event = result.scalar_one_or_none()
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    await db.delete(event)
    await db.commit()
