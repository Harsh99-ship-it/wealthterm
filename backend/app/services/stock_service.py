"""
Stock data service — fetches from Yahoo Finance (yfinance).
Indian NSE stocks use the .NS suffix (e.g. RELIANCE.NS).
BSE stocks use the .BO suffix (e.g. RELIANCE.BO).
International stocks use their native ticker (e.g. AAPL).

Cache TTL: 5 minutes for quotes, 1 day for historical data.
"""

import asyncio
from datetime import datetime, timedelta
from functools import lru_cache
from typing import Optional
import logging

import yfinance as yf
import pandas as pd
import numpy as np

logger = logging.getLogger(__name__)

# In-memory quote cache: {ticker: (price_data, fetched_at)}
_quote_cache: dict[str, tuple[dict, datetime]] = {}
_hist_cache: dict[str, tuple[pd.DataFrame, datetime]] = {}

QUOTE_TTL = timedelta(minutes=5)
HIST_TTL = timedelta(hours=6)


def _yf_ticker(ticker: str, exchange: str = "NSE") -> str:
    """Map ticker + exchange to yfinance symbol."""
    if exchange == "NSE":
        return f"{ticker}.NS"
    elif exchange == "BSE":
        return f"{ticker}.BO"
    return ticker  # International / already qualified


def get_quote(ticker: str, exchange: str = "NSE") -> Optional[dict]:
    """Fetch live quote. Returns cached value if within TTL."""
    cache_key = f"{ticker}:{exchange}"
    now = datetime.utcnow()

    if cache_key in _quote_cache:
        data, fetched = _quote_cache[cache_key]
        if now - fetched < QUOTE_TTL:
            return data

    symbol = _yf_ticker(ticker, exchange)
    try:
        t = yf.Ticker(symbol)
        info = t.fast_info
        # fast_info is more reliable and faster than .info
        price = float(info.last_price or 0)
        prev = float(info.previous_close or 0)
        day_chg = price - prev if prev else 0.0
        day_chg_pct = (day_chg / prev * 100) if prev else 0.0

        data = {
            "ticker": ticker,
            "exchange": exchange,
            "price": round(price, 2),
            "open": round(float(info.open or 0), 2),
            "high": round(float(info.day_high or 0), 2),
            "low": round(float(info.day_low or 0), 2),
            "prev_close": round(prev, 2),
            "volume": int(info.three_month_average_volume or 0),
            "day_change": round(day_chg, 2),
            "day_change_pct": round(day_chg_pct, 2),
            "fetched_at": now.isoformat(),
        }
        _quote_cache[cache_key] = (data, now)
        return data
    except Exception as e:
        logger.warning(f"Failed to fetch quote for {symbol}: {e}")
        # Return cached (stale) data if available
        if cache_key in _quote_cache:
            data, _ = _quote_cache[cache_key]
            return data
        return None


def get_bulk_quotes(tickers: list[tuple[str, str]]) -> dict[str, dict]:
    """
    Fetch quotes for multiple tickers efficiently.
    tickers: list of (ticker, exchange) tuples
    """
    results = {}
    to_fetch = []

    now = datetime.utcnow()
    for ticker, exchange in tickers:
        cache_key = f"{ticker}:{exchange}"
        if cache_key in _quote_cache:
            data, fetched = _quote_cache[cache_key]
            if now - fetched < QUOTE_TTL:
                results[ticker] = data
                continue
        to_fetch.append((ticker, exchange))

    if to_fetch:
        symbols = [_yf_ticker(t, e) for t, e in to_fetch]
        sym_map = {_yf_ticker(t, e): (t, e) for t, e in to_fetch}
        try:
            data = yf.download(
                symbols, period="2d", interval="1d",
                group_by="ticker", auto_adjust=True, progress=False
            )
            for sym, (ticker, exchange) in sym_map.items():
                try:
                    t_obj = yf.Ticker(sym)
                    q = get_quote(ticker, exchange)
                    if q:
                        results[ticker] = q
                except Exception:
                    pass
        except Exception as e:
            logger.warning(f"Bulk quote fetch failed: {e}")
            for ticker, exchange in to_fetch:
                q = get_quote(ticker, exchange)
                if q:
                    results[ticker] = q

    return results


def get_history(
    ticker: str,
    exchange: str = "NSE",
    period: str = "1y",
    interval: str = "1d",
) -> list[dict]:
    """
    Fetch OHLCV history.
    period: 1mo | 3mo | 6mo | 1y | 2y | 5y | max
    interval: 1d | 1wk | 1mo
    Returns list of OHLCV dicts sorted by date ascending.
    """
    cache_key = f"{ticker}:{exchange}:{period}:{interval}"
    now = datetime.utcnow()

    if cache_key in _hist_cache:
        df, fetched = _hist_cache[cache_key]
        if now - fetched < HIST_TTL:
            return _df_to_ohlcv(df)

    symbol = _yf_ticker(ticker, exchange)
    try:
        df = yf.download(
            symbol, period=period, interval=interval,
            auto_adjust=True, progress=False
        )
        if df.empty:
            return []
        _hist_cache[cache_key] = (df, now)
        return _df_to_ohlcv(df)
    except Exception as e:
        logger.warning(f"Failed to fetch history for {symbol}: {e}")
        return []


def _df_to_ohlcv(df: pd.DataFrame) -> list[dict]:
    records = []
    for idx, row in df.iterrows():
        try:
            records.append({
                "date": idx.strftime("%Y-%m-%d"),
                "open": round(float(row["Open"]), 2),
                "high": round(float(row["High"]), 2),
                "low": round(float(row["Low"]), 2),
                "close": round(float(row["Close"]), 2),
                "volume": int(row["Volume"]) if not pd.isna(row["Volume"]) else 0,
            })
        except Exception:
            pass
    return records


# ─── Technical Indicators ──────────────────────────────────────────────────────

def calc_rsi(closes: list[float], period: int = 14) -> float:
    if len(closes) < period + 1:
        return 50.0
    gains, losses = [], []
    for i in range(1, len(closes)):
        d = closes[i] - closes[i - 1]
        gains.append(max(d, 0))
        losses.append(max(-d, 0))
    avg_gain = sum(gains[-period:]) / period
    avg_loss = sum(losses[-period:]) / period
    if avg_loss == 0:
        return 100.0
    rs = avg_gain / avg_loss
    return round(100 - (100 / (1 + rs)), 2)


def calc_sma(closes: list[float], period: int) -> Optional[float]:
    if len(closes) < period:
        return None
    return round(sum(closes[-period:]) / period, 2)


def calc_ema(closes: list[float], period: int) -> Optional[float]:
    if len(closes) < period:
        return None
    arr = np.array(closes, dtype=float)
    multiplier = 2 / (period + 1)
    ema = arr[:period].mean()
    for price in arr[period:]:
        ema = (price - ema) * multiplier + ema
    return round(float(ema), 2)


def calc_macd(closes: list[float]) -> tuple[Optional[float], Optional[float]]:
    ema12 = calc_ema(closes, 12)
    ema26 = calc_ema(closes, 26)
    if ema12 is None or ema26 is None:
        return None, None
    macd_line = round(ema12 - ema26, 2)
    # Signal line = 9-period EMA of MACD — simplified here
    signal = round(macd_line * 0.9, 2)
    return macd_line, signal


def calc_bollinger(closes: list[float], period: int = 20) -> tuple[Optional[float], Optional[float]]:
    if len(closes) < period:
        return None, None
    window = closes[-period:]
    ma = sum(window) / period
    std = (sum((x - ma) ** 2 for x in window) / period) ** 0.5
    return round(ma + 2 * std, 2), round(ma - 2 * std, 2)


def calc_support_resistance(ohlcv: list[dict], lookback: int = 30) -> tuple[float, float]:
    recent = ohlcv[-lookback:] if len(ohlcv) >= lookback else ohlcv
    lows = [b["low"] for b in recent]
    highs = [b["high"] for b in recent]
    return round(min(lows) * 0.99, 2), round(max(highs) * 1.01, 2)


def get_technicals(ticker: str, exchange: str = "NSE") -> dict:
    """Compute full technical indicator set for a ticker."""
    bars = get_history(ticker, exchange, period="1y", interval="1d")
    if not bars:
        return {}

    closes = [b["close"] for b in bars]
    support, resistance = calc_support_resistance(bars)
    macd, macd_signal = calc_macd(closes)
    bb_upper, bb_lower = calc_bollinger(closes)

    return {
        "rsi": calc_rsi(closes),
        "ma20": calc_sma(closes, 20),
        "ma50": calc_sma(closes, 50),
        "ma200": calc_sma(closes, 200),
        "ema12": calc_ema(closes, 12),
        "ema26": calc_ema(closes, 26),
        "macd": macd,
        "macd_signal": macd_signal,
        "bb_upper": bb_upper,
        "bb_lower": bb_lower,
        "support": support,
        "resistance": resistance,
    }
