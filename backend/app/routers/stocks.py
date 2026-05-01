from fastapi import APIRouter, Query
from app.services.stock_service import get_quote, get_history, get_technicals, _yf_ticker
import yfinance as yf

router = APIRouter()

NSE_STOCKS = [
    ("RELIANCE", "Reliance Industries", "Energy"),
    ("TCS", "Tata Consultancy Services", "IT"),
    ("HDFCBANK", "HDFC Bank", "Finance"),
    ("INFY", "Infosys", "IT"),
    ("ICICIBANK", "ICICI Bank", "Finance"),
    ("HINDUNILVR", "Hindustan Unilever", "FMCG"),
    ("ITC", "ITC Ltd", "FMCG"),
    ("SBIN", "State Bank of India", "Finance"),
    ("BAJFINANCE", "Bajaj Finance", "Finance"),
    ("BHARTIARTL", "Bharti Airtel", "Telecom"),
    ("KOTAKBANK", "Kotak Mahindra Bank", "Finance"),
    ("LT", "Larsen & Toubro", "Infrastructure"),
    ("AXISBANK", "Axis Bank", "Finance"),
    ("ASIANPAINT", "Asian Paints", "Consumer"),
    ("MARUTI", "Maruti Suzuki", "Auto"),
    ("WIPRO", "Wipro Ltd", "IT"),
    ("SUNPHARMA", "Sun Pharmaceutical", "Pharma"),
    ("ULTRACEMCO", "UltraTech Cement", "Materials"),
    ("TITAN", "Titan Company", "Consumer"),
    ("NESTLEIND", "Nestle India", "FMCG"),
    ("TATAMOTORS", "Tata Motors", "Auto"),
    ("ADANIENT", "Adani Enterprises", "Conglomerate"),
    ("ADANIPORTS", "Adani Ports", "Infrastructure"),
    ("NTPC", "NTPC Ltd", "Energy"),
    ("POWERGRID", "Power Grid Corp", "Energy"),
    ("ONGC", "Oil & Natural Gas Corp", "Energy"),
    ("COALINDIA", "Coal India", "Energy"),
    ("LTIMINDTREE", "LTIMindtree", "IT"),
    ("HCLTECH", "HCL Technologies", "IT"),
    ("TECHM", "Tech Mahindra", "IT"),
    ("BAJAJFINSV", "Bajaj Finserv", "Finance"),
    ("JSWSTEEL", "JSW Steel", "Materials"),
    ("TATASTEEL", "Tata Steel", "Materials"),
    ("HINDALCO", "Hindalco Industries", "Materials"),
    ("CIPLA", "Cipla", "Pharma"),
    ("DRREDDY", "Dr Reddy's Labs", "Pharma"),
    ("DIVISLAB", "Divi's Laboratories", "Pharma"),
    ("APOLLOHOSP", "Apollo Hospitals", "Healthcare"),
    ("EICHERMOT", "Eicher Motors", "Auto"),
    ("BAJAJ-AUTO", "Bajaj Auto", "Auto"),
    ("HEROMOTOCO", "Hero MotoCorp", "Auto"),
    ("M&M", "Mahindra & Mahindra", "Auto"),
    ("TATACONSUM", "Tata Consumer", "FMCG"),
    ("BRITANNIA", "Britannia Industries", "FMCG"),
    ("GRASIM", "Grasim Industries", "Materials"),
    ("INDUSINDBK", "IndusInd Bank", "Finance"),
    ("BPCL", "Bharat Petroleum", "Energy"),
    ("IOC", "Indian Oil Corp", "Energy"),
    ("VEDL", "Vedanta Ltd", "Materials"),
    ("PIDILITIND", "Pidilite Industries", "Consumer"),
    ("HAVELLS", "Havells India", "Consumer"),
    ("SIEMENS", "Siemens India", "Industrial"),
    ("ABB", "ABB India", "Industrial"),
    ("IRCTC", "IRCTC", "Consumer"),
    ("DMART", "Avenue Supermarts", "Retail"),
    ("ZOMATO", "Zomato", "Consumer"),
    ("PAYTM", "One97 Communications", "Finance"),
    ("NYKAA", "FSN E-Commerce", "Retail"),
    ("POLICYBZR", "PB Fintech", "Finance"),
    ("MUTHOOTFIN", "Muthoot Finance", "Finance"),
    ("CHOLAFIN", "Cholamandalam Finance", "Finance"),
]


@router.get("/search")
async def search_stocks(q: str = Query(..., min_length=1)):
    q_lower = q.lower()
    matches = [
        {"ticker": t, "name": n, "sector": s, "exchange": "NSE"}
        for t, n, s in NSE_STOCKS
        if q_lower in t.lower() or q_lower in n.lower()
    ]
    return {"results": matches[:8]}


@router.get("/quote/{ticker}")
async def quote(ticker: str, exchange: str = Query(default="NSE")):
    data = get_quote(ticker.upper(), exchange)
    if not data:
        return {"error": f"Could not fetch quote for {ticker}"}
    return data


@router.get("/history/{ticker}")
async def history(
    ticker: str,
    exchange: str = Query(default="NSE"),
    period: str = Query(default="1y"),
    interval: str = Query(default="1d"),
):
    bars = get_history(ticker.upper(), exchange, period, interval)
    return {"ticker": ticker, "exchange": exchange, "period": period, "bars": bars}


@router.get("/technicals/{ticker}")
async def technicals(ticker: str, exchange: str = Query(default="NSE")):
    data = get_technicals(ticker.upper(), exchange)
    if not data:
        return {"error": f"Could not compute technicals for {ticker}"}
    return {"ticker": ticker, **data}


@router.get("/info/{ticker}")
async def stock_info(ticker: str, exchange: str = Query(default="NSE")):
    symbol = _yf_ticker(ticker.upper(), exchange)
    try:
        t = yf.Ticker(symbol)
        info = t.info
        if not info or "shortName" not in info and "longName" not in info:
            return {"error": "Stock not found. Check ticker symbol."}
        return {
            "ticker": ticker.upper(),
            "name": info.get("longName") or info.get("shortName") or "",
            "sector": info.get("sector") or "",
            "industry": info.get("industry") or "",
            "exchange": exchange,
            "market_cap": info.get("marketCap"),
            "currency": info.get("currency", "INR"),
            "country": info.get("country", "India"),
            "website": info.get("website"),
            "description": (info.get("longBusinessSummary") or "")[:300],
            "pe_ratio": info.get("trailingPE"),
            "52w_high": info.get("fiftyTwoWeekHigh"),
            "52w_low": info.get("fiftyTwoWeekLow"),
            "cmp": info.get("currentPrice") or info.get("regularMarketPrice"),
        }
    except Exception as e:
        return {"error": f"Failed to fetch: {str(e)}"}
