"""
Seed script — populates the database with sample portfolio data for testing.
Run: python seed.py  (from the backend/ directory)
"""
import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from app.database import init_db, AsyncSessionLocal
from app.models import Position, WatchlistItem, FundamentalEvent
from datetime import date


SAMPLE_POSITIONS = [
    dict(ticker="RELIANCE", name="Reliance Industries", exchange="NSE", sector="Energy",
         quantity=10, buy_price=2350.00, buy_date=date(2023, 6, 15), tag="long",
         thesis="Jio + Retail dual-engine growth. New Energy is a 5-year optionality play.",
         notes="Add more below ₹2,700. Watch Jio ARPU trajectory."),
    dict(ticker="TCS", name="Tata Consultancy Services", exchange="NSE", sector="IT",
         quantity=8, buy_price=3100.00, buy_date=date(2023, 4, 10), tag="long",
         thesis="Best-in-class IT franchise. AI Services tailwind. Hold for 3-5 years.",
         notes="Add on corrections near 200 DMA. Deal TCV is the key metric."),
    dict(ticker="HDFCBANK", name="HDFC Bank", exchange="NSE", sector="Finance",
         quantity=15, buy_price=1450.00, buy_date=date(2023, 9, 1), tag="long",
         thesis="Post-merger consolidation phase. NIM recovery + deposit franchise = re-rating.",
         notes="Accumulate zone: ₹1,500-1,600. CD ratio normalisation is the catalyst."),
    dict(ticker="INFY", name="Infosys", exchange="NSE", sector="IT",
         quantity=12, buy_price=1600.00, buy_date=date(2024, 1, 20), tag="swing",
         thesis="Guidance upgrade cycle. AI + Cloud services gaining traction.",
         notes="Target ₹2,000. SL at ₹1,520."),
    dict(ticker="ITC", name="ITC Ltd", exchange="NSE", sector="FMCG",
         quantity=25, buy_price=380.00, buy_date=date(2022, 11, 5), tag="long",
         thesis="Hotel demerger unlocks value. FMCG margin expansion + high dividend yield.",
         notes="Demerger timeline is key. Hold for yield + capital appreciation."),
    dict(ticker="BAJFINANCE", name="Bajaj Finance", exchange="NSE", sector="Finance",
         quantity=5, buy_price=6500.00, buy_date=date(2024, 3, 15), tag="swing",
         thesis="Consumer lending dominance. AUM growth + tech moat.",
         notes="Volatile stock. Position sizing conservative."),
    dict(ticker="WIPRO", name="Wipro Ltd", exchange="NSE", sector="IT",
         quantity=20, buy_price=480.00, buy_date=date(2024, 5, 1), tag="track",
         thesis="Monitoring management execution. Underperformer — watching for turnaround signs.",
         notes="Will add if revenue growth shows 2 consecutive quarters of improvement."),
    dict(ticker="SUNPHARMA", name="Sun Pharmaceutical", exchange="NSE", sector="Pharma",
         quantity=18, buy_price=1120.00, buy_date=date(2023, 7, 20), tag="long",
         thesis="US specialty pharma + India branded generics. Consistent compounder.",
         notes="Core holding. Add on pharma sector corrections."),
]

SAMPLE_WATCHLIST = [
    dict(ticker="ADANIENT", name="Adani Enterprises", exchange="NSE", sector="Conglomerate", tag="swing"),
    dict(ticker="TATAMOTORS", name="Tata Motors", exchange="NSE", sector="Auto", tag="swing"),
    dict(ticker="LTIMINDTREE", name="LTIMindtree", exchange="NSE", sector="IT", tag="track"),
    dict(ticker="ONGC", name="Oil & Natural Gas Corp", exchange="NSE", sector="Energy", tag="track"),
    dict(ticker="COALINDIA", name="Coal India", exchange="NSE", sector="Energy", tag="track"),
    dict(ticker="NESTLEIND", name="Nestle India", exchange="NSE", sector="FMCG", tag="long"),
]

SAMPLE_EVENTS = [
    dict(ticker="RELIANCE", position_ticker="RELIANCE", event_type="Earnings",
         event_date=date(2024, 10, 18),
         title="Q2 FY25 Results — PAT ₹16,563 Cr (+9.4% YoY)",
         description="Jio ARPU at ₹195.1, Retail revenue ₹76,302 Cr. O2C segment weak due to margins."),
    dict(ticker="RELIANCE", position_ticker="RELIANCE", event_type="CapEx",
         event_date=date(2024, 12, 5),
         title="₹75,000 Cr Green Energy Capex Announced",
         description="Investment over 3 years in solar, hydrogen, and battery storage. Positive long-term signal."),
    dict(ticker="TCS", position_ticker="TCS", event_type="Earnings",
         event_date=date(2025, 1, 9),
         title="Q3 FY25 Revenue $7.5B, Deal TCV $10.2B",
         description="Beat estimates. BFSI vertical recovery visible. AI-led deal wins accelerating."),
    dict(ticker="INFY", position_ticker="INFY", event_type="Guidance",
         event_date=date(2025, 1, 16),
         title="FY25 Guidance Raised to 4.5-5% CC Growth",
         description="Strong Q3 performance. Management confident on deal pipeline conversion."),
    dict(ticker="HDFCBANK", position_ticker="HDFCBANK", event_type="Earnings",
         event_date=date(2025, 1, 22),
         title="Q3 PAT ₹16,736 Cr, NIM at 3.43%",
         description="Loan growth 5.4% QoQ. Deposit mobilisation improving. CD ratio at 98%."),
]


async def seed():
    await init_db()
    async with AsyncSessionLocal() as db:
        # Clear existing
        from sqlalchemy import delete
        await db.execute(delete(FundamentalEvent))
        await db.execute(delete(WatchlistItem))
        await db.execute(delete(Position))
        await db.commit()
        print("Cleared existing data.")

        # Seed positions
        ticker_to_id = {}
        for p_data in SAMPLE_POSITIONS:
            p = Position(**p_data)
            db.add(p)
            await db.flush()
            ticker_to_id[p_data["ticker"]] = p.id
            print(f"  Added position: {p_data['ticker']}")

        # Seed watchlist
        for w_data in SAMPLE_WATCHLIST:
            w = WatchlistItem(**w_data)
            db.add(w)
            print(f"  Added watchlist: {w_data['ticker']}")

        await db.commit()

        # Seed events
        async with AsyncSessionLocal() as db2:
            for e_data in SAMPLE_EVENTS:
                pos_ticker = e_data.pop("position_ticker")
                pid = ticker_to_id.get(pos_ticker)
                if pid:
                    event = FundamentalEvent(position_id=pid, **e_data)
                    db2.add(event)
                    print(f"  Added event: {e_data['ticker']} — {e_data['event_type']}")
            await db2.commit()

    print("\nSeed complete! Run the backend with: uvicorn app.main:app --reload")


if __name__ == "__main__":
    asyncio.run(seed())
