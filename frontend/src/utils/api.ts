import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000/api',
  timeout: 15000,
})

// ─── Types ────────────────────────────────────────────────────────────────────
export interface Position {
  id: number
  ticker: string
  name: string
  exchange: string
  sector?: string
  quantity: number
  buy_price: number
  buy_date?: string
  tag: 'long' | 'swing' | 'track'
  notes?: string
  thesis?: string
  is_active: boolean
  // Enriched
  cmp?: number
  day_change?: number
  day_change_pct?: number
  invested_value?: number
  current_value?: number
  pnl?: number
  pnl_pct?: number
}

export interface WatchlistItem {
  id: number
  ticker: string
  name: string
  exchange: string
  sector?: string
  tag: string
  cmp?: number
  day_change?: number
  day_change_pct?: number
}

export interface OHLCBar {
  date: string
  open: number
  high: number
  low: number
  close: number
  volume: number
}

export interface Technicals {
  rsi: number
  ma20?: number
  ma50?: number
  ma200?: number
  ema12?: number
  ema26?: number
  macd?: number
  macd_signal?: number
  bb_upper?: number
  bb_lower?: number
  support: number
  resistance: number
}

export interface PortfolioSummary {
  total_invested: number
  total_current_value: number
  total_pnl: number
  total_pnl_pct: number
  day_pnl: number
  day_pnl_pct: number
  num_positions: number
  num_profitable: number
  sector_allocation: Record<string, number>
  top_gainer?: string
  top_loser?: string
}

export interface FundamentalEvent {
  id: number
  ticker: string
  event_type: string
  event_date: string
  title: string
  description?: string
  source_url?: string
}

// ─── Portfolio ─────────────────────────────────────────────────────────────────
export const portfolioApi = {
  list: () => api.get<Position[]>('/portfolio/').then((r) => r.data),
  add: (data: Omit<Position, 'id' | 'is_active' | 'cmp' | 'pnl' | 'pnl_pct' | 'day_change' | 'day_change_pct' | 'invested_value' | 'current_value'>) =>
    api.post<Position>('/portfolio/', data).then((r) => r.data),
  update: (id: number, data: Partial<Position>) =>
    api.patch<Position>(`/portfolio/${id}`, data).then((r) => r.data),
  remove: (id: number) => api.delete(`/portfolio/${id}`),
}

// ─── Watchlist ─────────────────────────────────────────────────────────────────
export const watchlistApi = {
  list: () => api.get<WatchlistItem[]>('/watchlist/').then((r) => r.data),
  add: (data: Omit<WatchlistItem, 'id' | 'cmp' | 'day_change' | 'day_change_pct'>) =>
    api.post<WatchlistItem>('/watchlist/', data).then((r) => r.data),
  remove: (id: number) => api.delete(`/watchlist/${id}`),
}

// ─── Stocks / Market Data ──────────────────────────────────────────────────────
export const stockApi = {
  quote: (ticker: string, exchange = 'NSE') =>
    api.get(`/stocks/quote/${ticker}?exchange=${exchange}`).then((r) => r.data),
  history: (ticker: string, exchange = 'NSE', period = '1y', interval = '1d') =>
    api.get<{ bars: OHLCBar[] }>(
      `/stocks/history/${ticker}?exchange=${exchange}&period=${period}&interval=${interval}`
    ).then((r) => r.data.bars),
  technicals: (ticker: string, exchange = 'NSE') =>
    api.get<Technicals>(`/stocks/technicals/${ticker}?exchange=${exchange}`).then((r) => r.data),
  search: (q: string) =>
    api.get<{ results: Array<{ ticker: string; name: string; sector: string; exchange: string }> }>(
      `/stocks/search?q=${q}`
    ).then((r) => r.data.results),
}

// ─── Analytics ─────────────────────────────────────────────────────────────────
export const analyticsApi = {
  summary: () => api.get<PortfolioSummary>('/analytics/summary').then((r) => r.data),
  export: () => api.get('/analytics/export').then((r) => r.data),
}

// ─── Events ────────────────────────────────────────────────────────────────────
export const eventsApi = {
  list: (ticker: string) =>
    api.get<FundamentalEvent[]>(`/events/${ticker}`).then((r) => r.data),
  add: (data: Omit<FundamentalEvent, 'id'> & { position_id: number }) =>
    api.post<FundamentalEvent>('/events/', data).then((r) => r.data),
  remove: (id: number) => api.delete(`/events/${id}`),
}

export default api
