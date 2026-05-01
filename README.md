# WealthTerm — Personal Bloomberg-Lite Dashboard

> A localhost-first, scalable wealth management platform for Indian equity investors.
> Track your portfolio, monitor watchlists, and analyse stocks with technical + fundamental tools.

---

## Quick Start (5 minutes)

### Prerequisites
- Python 3.11+
- Node.js 20+
- Git

### 1. Clone & Setup

```bash
git clone <your-repo>
cd wealthterm
```

### 2. Backend

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Seed sample data (8 positions + watchlist + events)
python seed.py

# Start the API server
uvicorn app.main:app --reload --port 8000
```

API is now live at: **http://localhost:8000**
Interactive docs: **http://localhost:8000/docs**

### 3. Frontend

```bash
cd frontend

# Install dependencies
npm install

# Start dev server
npm run dev
```

Frontend is now live at: **http://localhost:5173**

---

## Architecture

```
wealthterm/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app, CORS, lifespan
│   │   ├── database.py          # SQLAlchemy async engine (SQLite → PostgreSQL)
│   │   ├── models.py            # ORM models (Position, Watchlist, Events, Alerts)
│   │   ├── schemas.py           # Pydantic request/response schemas
│   │   ├── routers/
│   │   │   ├── portfolio.py     # GET/POST/PATCH/DELETE positions
│   │   │   ├── watchlist.py     # Watchlist CRUD
│   │   │   ├── stocks.py        # Quotes, history, technicals
│   │   │   ├── events.py        # Fundamental events timeline
│   │   │   └── analytics.py     # Portfolio summary, export
│   │   └── services/
│   │       └── stock_service.py # yfinance wrapper + technical indicators
│   ├── seed.py                  # Sample data seeder
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── App.tsx              # Root component, layout
│   │   ├── store/
│   │   │   └── portfolioStore.ts # Zustand global state
│   │   ├── utils/
│   │   │   └── api.ts           # Axios API client + TypeScript types
│   │   ├── components/
│   │   │   ├── layout/          # Navbar, SummaryBar
│   │   │   ├── portfolio/       # HoldingsTable, AddPositionModal
│   │   │   ├── watchlist/       # WatchlistPanel, WatchCard
│   │   │   ├── chart/           # StockDetailDrawer (Lightweight Charts)
│   │   │   └── analytics/       # RSIGauge, EventsTimeline, SectorPie
│   │   └── styles/
│   │       └── globals.css      # Bloomberg dark terminal theme
│   ├── package.json
│   └── vite.config.ts
```

---

## Key Features

### Portfolio Management
- Add up to 50 stocks (configurable via `MAX_POSITIONS` in `portfolio.py`)
- Track: ticker, name, exchange, sector, quantity, buy price, buy date
- Real-time P&L: absolute and percentage, per-position and portfolio-level
- Tags: `long`, `swing`, `track` for categorization

### Technical Indicators
All computed server-side from yfinance historical data:
- **RSI** (14-period) — with overbought/oversold signals
- **Moving Averages** — 20, 50, 200 DMA (simple) + EMA 12/26
- **MACD** — line + signal
- **Bollinger Bands** — 20-period, 2σ
- **Support & Resistance** — dynamic from 30-day high/low

### Charts
- **Candlestick charts** via [Lightweight Charts](https://tradingview.github.io/lightweight-charts/) (TradingView's free library)
- Timeframes: 1M, 3M, 1Y, 2Y
- Overlays: Moving averages, support/resistance lines, volume histogram

### Fundamental Events
Timeline-based per-stock events:
- Earnings results, CapEx, Guidance changes, Management changes, Dividends, Buybacks
- Manual input via UI or API

### Data Source
- **Indian stocks** (NSE): `{TICKER}.NS` via yfinance
- **Indian stocks** (BSE): `{TICKER}.BO` via yfinance
- **International**: native ticker symbol via yfinance
- **Cache TTL**: 5 minutes for quotes, 6 hours for historical data

---

## API Reference

```
GET    /api/portfolio/              → List all positions with live P&L
POST   /api/portfolio/              → Add new position
PATCH  /api/portfolio/{id}          → Update position
DELETE /api/portfolio/{id}          → Soft-delete position

GET    /api/watchlist/              → List watchlist with live prices
POST   /api/watchlist/              → Add to watchlist
DELETE /api/watchlist/{id}          → Remove from watchlist

GET    /api/stocks/quote/{ticker}   → Live quote
GET    /api/stocks/history/{ticker} → OHLCV bars (period, interval params)
GET    /api/stocks/technicals/{ticker} → RSI, MAs, MACD, BB, S&R
GET    /api/stocks/search?q=REL    → Ticker search

GET    /api/events/{ticker}         → Fundamental events for a stock
POST   /api/events/                 → Add event
DELETE /api/events/{id}             → Delete event

GET    /api/analytics/summary       → Portfolio-level metrics
GET    /api/analytics/export        → Full JSON export
```

Full interactive docs: **http://localhost:8000/docs**

---

## Upgrading to PostgreSQL

1. Install: `pip install asyncpg`
2. Create database: `createdb wealthterm`
3. Set env var:
   ```bash
   export DATABASE_URL="postgresql+asyncpg://user:pass@localhost/wealthterm"
   ```
4. Run migrations: `alembic upgrade head`

The codebase is PostgreSQL-ready — SQLAlchemy async handles both transparently.

---

## Adding More Asset Classes

The architecture is modular. To add mutual funds / ETFs:
1. Add a new model in `models.py` (e.g., `MutualFundPosition`)
2. Add corresponding schema in `schemas.py`
3. Create a new router in `routers/`
4. Add to `main.py`

---

## Environment Variables

| Variable | Default | Description |
|---|---|---|
| `DATABASE_URL` | `sqlite+aiosqlite:///./wealthterm.db` | Database connection string |
| `VITE_API_URL` | `http://localhost:8000/api` | Backend API base URL |

---

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React 18, TypeScript, Vite |
| State | Zustand + TanStack Query |
| Charts | Lightweight Charts (TradingView) + Recharts |
| Backend | FastAPI, Python 3.11+ |
| ORM | SQLAlchemy 2.0 async |
| Database | SQLite (dev) / PostgreSQL (prod) |
| Market Data | yfinance (Yahoo Finance) |
| Styling | Custom CSS — Bloomberg dark terminal theme |

---

## Roadmap

- [ ] Price alerts (above/below threshold, RSI-based)
- [ ] XIRR calculation for accurate returns
- [ ] CSV import/export
- [ ] Alembic migrations for schema versioning
- [ ] Docker Compose deployment
- [ ] Mobile-responsive layout
- [ ] News feed per stock (RSS/scraping)
- [ ] Local authentication (optional)

---

## License
MIT — Personal use. Not financial advice.
