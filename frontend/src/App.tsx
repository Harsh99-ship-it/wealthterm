import { useState, useEffect, useRef } from 'react'

const API = 'http://localhost:8000/api'
const fmt = (n: number, d = 2) => n?.toLocaleString('en-IN', { minimumFractionDigits: d, maximumFractionDigits: d }) ?? '—'
const fmtCr = (n: number) => n >= 1e7 ? '₹' + (n / 1e7).toFixed(2) + 'Cr' : n >= 1e5 ? '₹' + (n / 1e5).toFixed(2) + 'L' : '₹' + fmt(n)

export default function App() {
  const [positions, setPositions] = useState<any[]>([])
  const [watchlist, setWatchlist] = useState<any[]>([])
  const [selected, setSelected] = useState<any>(null)
  const [summary, setSummary] = useState<any>(null)
  const [loading, setLoading] = useState(true)
  const [showAdd, setShowAdd] = useState(false)
  const [form, setForm] = useState({ ticker: '', name: '', exchange: 'NSE', sector: '', quantity: '', buy_price: '', buy_date: '', tag: 'long' })
  const [fetching, setFetching] = useState(false)
  const [fetchedInfo, setFetchedInfo] = useState<any>(null)
  const [fetchError, setFetchError] = useState('')
  const [suggestions, setSuggestions] = useState<any[]>([])
  const [showSuggestions, setShowSuggestions] = useState(false)
  const tickerRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    Promise.all([
      fetch(`${API}/portfolio/`).then(r => r.json()),
      fetch(`${API}/watchlist/`).then(r => r.json()),
      fetch(`${API}/analytics/summary`).then(r => r.json()),
    ]).then(([p, w, s]) => { setPositions(p); setWatchlist(w); setSummary(s); setLoading(false) })
      .catch(() => setLoading(false))
  }, [])

  // Close dropdown on outside click
  useEffect(() => {
    const handler = (e: MouseEvent) => {
      if (tickerRef.current && !tickerRef.current.contains(e.target as Node)) {
        setShowSuggestions(false)
      }
    }
    document.addEventListener('mousedown', handler)
    return () => document.removeEventListener('mousedown', handler)
  }, [])

  // Search as user types
  const onTickerChange = async (val: string) => {
    setForm(f => ({ ...f, ticker: val.toUpperCase() }))
    setFetchedInfo(null)
    setFetchError('')
    if (val.length < 1) { setSuggestions([]); setShowSuggestions(false); return }
    try {
      const res = await fetch(`${API}/stocks/search?q=${val}`)
      const data = await res.json()
      setSuggestions(data.results || [])
      setShowSuggestions(true)
    } catch { setSuggestions([]) }
  }

  const selectSuggestion = (s: any) => {
    setForm(f => ({ ...f, ticker: s.ticker, name: s.name, sector: s.sector, exchange: s.exchange }))
    setSuggestions([])
    setShowSuggestions(false)
  }

  const fetchStockInfo = async () => {
    if (!form.ticker) return
    setFetching(true); setFetchError(''); setFetchedInfo(null)
    try {
      const res = await fetch(`${API}/stocks/info/${form.ticker}?exchange=${form.exchange}`)
      const data = await res.json()
      if (data.error) { setFetchError(data.error); setFetching(false); return }
      setFetchedInfo(data)
      setForm(f => ({ ...f, name: data.name || f.name, sector: data.sector || f.sector, buy_price: data.cmp ? String(Math.round(data.cmp * 100) / 100) : f.buy_price }))
    } catch { setFetchError('Network error — check that backend is running at http://localhost:8000') }
    setFetching(false)
  }

  const addPosition = async () => {
    const res = await fetch(`${API}/portfolio/`, {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ ...form, quantity: +form.quantity, buy_price: +form.buy_price }),
    })
    if (res.ok) {
      const pos = await res.json()
      setPositions(p => [...p, pos])
      setShowAdd(false); setFetchedInfo(null); setFetchError('')
      setForm({ ticker: '', name: '', exchange: 'NSE', sector: '', quantity: '', buy_price: '', buy_date: '', tag: 'long' })
    }
  }

  const removePosition = async (id: number) => {
    await fetch(`${API}/portfolio/${id}`, { method: 'DELETE' })
    setPositions(p => p.filter(x => x.id !== id))
    if (selected?.id === id) setSelected(null)
  }

  const S: any = {
    app: { fontFamily: "'Segoe UI',sans-serif", background: '#0d0f12', color: '#e5e7eb', minHeight: '100vh', fontSize: 13 },
    nav: { display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '0 20px', height: 44, background: '#0d0f12', borderBottom: '1px solid #1f2937' },
    brand: { fontWeight: 700, fontSize: 14, letterSpacing: 1, color: '#d97706' },
    bar: { display: 'grid', gridTemplateColumns: 'repeat(4,1fr)', borderBottom: '1px solid #1f2937' },
    cell: { padding: '10px 16px', borderRight: '1px solid #1f2937' },
    lbl: { fontSize: 9, color: '#6b7280', letterSpacing: .8, marginBottom: 4, textTransform: 'uppercase' as const },
    val: { fontFamily: 'monospace', fontSize: 15, fontWeight: 600 },
    sub: { fontFamily: 'monospace', fontSize: 10, color: '#6b7280', marginTop: 2 },
    grid: { display: 'grid', gridTemplateColumns: selected ? '1fr 380px' : '1fr 320px', height: 'calc(100vh - 100px)' },
    panel: { overflowY: 'auto' as const },
    side: { borderLeft: '1px solid #1f2937', overflowY: 'auto' as const, background: '#13161b' },
    th: { padding: '6px 12px', fontSize: 9, color: '#6b7280', textAlign: 'right' as const, letterSpacing: .7, fontWeight: 600, textTransform: 'uppercase' as const, borderBottom: '1px solid #1f2937', background: '#0d0f12', position: 'sticky' as const, top: 41 },
    td: { padding: '10px 12px', fontFamily: 'monospace', fontSize: 12, textAlign: 'right' as const, borderBottom: '1px solid #13161b' },
    tag: (t: string) => ({ display: 'inline-block', padding: '2px 6px', borderRadius: 3, fontSize: 9, fontWeight: 600, letterSpacing: .5, fontFamily: 'monospace', background: t === 'long' ? 'rgba(16,185,129,.15)' : t === 'swing' ? 'rgba(59,130,246,.15)' : 'rgba(107,114,128,.15)', color: t === 'long' ? '#34d399' : t === 'swing' ? '#60a5fa' : '#9ca3af' }),
    inp: { background: '#1a1e26', border: '1px solid #374151', borderRadius: 5, padding: '7px 10px', color: '#e5e7eb', fontSize: 12, width: '100%', fontFamily: 'inherit' },
  }

  if (loading) return <div style={{ ...S.app, display: 'flex', alignItems: 'center', justifyContent: 'center', height: '100vh' }}><div style={{ color: '#d97706', fontFamily: 'monospace' }}>Loading WealthTerm...</div></div>

  return (
    <div style={S.app}>
      <div style={S.nav}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
          <div style={{ width: 6, height: 6, borderRadius: '50%', background: '#d97706' }} />
          <span style={S.brand}>WEALTHTERM</span>
          <span style={{ fontSize: 10, color: '#374151', fontFamily: 'monospace', marginLeft: 4 }}>v0.1 · NSE/BSE</span>
        </div>
        <span style={{ fontSize: 10, color: '#6b7280', fontFamily: 'monospace' }}>{new Date().toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit' })} IST</span>
      </div>

      {summary && (
        <div style={S.bar}>
          {[
            { label: 'Portfolio Value', val: '₹' + fmt(summary.total_current_value, 0), sub: fmtCr(summary.total_current_value), col: '#e5e7eb' },
            { label: 'Total P&L', val: (summary.total_pnl >= 0 ? '+' : '') + fmtCr(summary.total_pnl), sub: (summary.total_pnl_pct >= 0 ? '+' : '') + summary.total_pnl_pct?.toFixed(2) + '%', col: summary.total_pnl >= 0 ? '#10b981' : '#ef4444' },
            { label: "Today's P&L", val: (summary.day_pnl >= 0 ? '+' : '') + fmtCr(summary.day_pnl), sub: (summary.day_pnl_pct >= 0 ? '+' : '') + summary.day_pnl_pct?.toFixed(2) + '%', col: summary.day_pnl >= 0 ? '#10b981' : '#ef4444' },
            { label: 'Invested', val: '₹' + fmt(summary.total_invested, 0), sub: summary.num_positions + ' positions', col: '#9ca3af' },
          ].map(c => (
            <div key={c.label} style={S.cell}>
              <div style={S.lbl}>{c.label}</div>
              <div style={{ ...S.val, color: c.col }}>{c.val}</div>
              <div style={{ ...S.sub, color: c.col }}>{c.sub}</div>
            </div>
          ))}
        </div>
      )}

      <div style={S.grid}>
        <div style={S.panel}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '10px 14px', borderBottom: '1px solid #1f2937', position: 'sticky', top: 0, background: '#0d0f12', zIndex: 10 }}>
            <span style={S.lbl}>Holdings ({positions.length})</span>
            <button onClick={() => { setShowAdd(true); setFetchedInfo(null); setFetchError('') }}
              style={{ fontSize: 11, color: '#d97706', padding: '4px 10px', border: '1px solid #374151', borderRadius: 4, background: 'none', cursor: 'pointer' }}>+ Add Stock</button>
          </div>

          {showAdd && (
            <div style={{ padding: 16, background: '#13161b', borderBottom: '1px solid #1f2937' }}>
              <div style={{ fontSize: 9, color: '#d97706', letterSpacing: .8, marginBottom: 10, textTransform: 'uppercase' as const }}>Step 1 — Search & Fetch Stock Details</div>

              <div style={{ display: 'flex', gap: 8, marginBottom: 12, alignItems: 'flex-end' }}>
                {/* Ticker with autocomplete */}
                <div style={{ flex: 1, position: 'relative' as const }} ref={tickerRef}>
                  <div style={{ fontSize: 9, color: '#6b7280', marginBottom: 4 }}>Ticker / Company Name</div>
                  <input
                    style={{ ...S.inp, textTransform: 'uppercase' as const }}
                    placeholder="Type e.g. REL, TCS, HDFC..."
                    value={form.ticker}
                    onChange={e => onTickerChange(e.target.value)}
                    onFocus={() => suggestions.length > 0 && setShowSuggestions(true)}
                    autoComplete="off"
                  />
                  {showSuggestions && suggestions.length > 0 && (
                    <div style={{ position: 'absolute' as const, top: '100%', left: 0, right: 0, background: '#1a1e26', border: '1px solid #374151', borderRadius: 5, zIndex: 100, marginTop: 2, boxShadow: '0 8px 24px rgba(0,0,0,.5)' }}>
                      {suggestions.map((s: any) => (
                        <div key={s.ticker} onMouseDown={() => selectSuggestion(s)}
                          style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '9px 12px', cursor: 'pointer', borderBottom: '1px solid #0d0f12', transition: 'background .1s' }}
                          onMouseEnter={e => (e.currentTarget.style.background = '#222736')}
                          onMouseLeave={e => (e.currentTarget.style.background = 'transparent')}>
                          <div>
                            <div style={{ fontFamily: 'monospace', fontWeight: 600, fontSize: 12, color: '#f59e0b' }}>{s.ticker}</div>
                            <div style={{ fontSize: 11, color: '#9ca3af', marginTop: 1 }}>{s.name}</div>
                          </div>
                          <div style={{ fontSize: 10, color: '#6b7280', background: '#0d0f12', padding: '2px 6px', borderRadius: 3 }}>{s.sector}</div>
                        </div>
                      ))}
                    </div>
                  )}
                </div>

                <div style={{ width: 110 }}>
                  <div style={{ fontSize: 9, color: '#6b7280', marginBottom: 4 }}>Exchange</div>
                  <select style={S.inp} value={form.exchange} onChange={e => setForm(f => ({ ...f, exchange: e.target.value }))}>
                    <option value="NSE">NSE</option>
                    <option value="BSE">BSE</option>
                    <option value="NYSE">NYSE</option>
                    <option value="NASDAQ">NASDAQ</option>
                  </select>
                </div>

                <button onClick={fetchStockInfo} disabled={!form.ticker || fetching}
                  style={{ padding: '7px 14px', background: fetching ? '#374151' : '#d97706', color: fetching ? '#9ca3af' : '#000', border: 'none', borderRadius: 5, fontSize: 12, fontWeight: 600, cursor: fetching ? 'not-allowed' : 'pointer', whiteSpace: 'nowrap' as const, height: 34, flexShrink: 0 }}>
                  {fetching ? 'Fetching...' : 'Fetch Details ↓'}
                </button>
              </div>

              {fetchError && (
                <div style={{ background: 'rgba(239,68,68,.1)', border: '1px solid rgba(239,68,68,.3)', borderRadius: 5, padding: '8px 12px', fontSize: 12, color: '#ef4444', marginBottom: 12 }}>
                  {fetchError}
                </div>
              )}

              {fetchedInfo && !fetchedInfo.error && (
                <div style={{ background: '#0d0f12', border: '1px solid #d97706', borderRadius: 6, padding: 12, marginBottom: 14 }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: 10 }}>
                    <div>
                      <div style={{ fontWeight: 700, fontSize: 15, color: '#f59e0b' }}>{fetchedInfo.ticker}</div>
                      <div style={{ fontSize: 13, color: '#e5e7eb', marginTop: 2 }}>{fetchedInfo.name}</div>
                      <div style={{ fontSize: 10, color: '#6b7280', marginTop: 2 }}>{fetchedInfo.sector}{fetchedInfo.industry ? ' · ' + fetchedInfo.industry : ''}</div>
                    </div>
                    <div style={{ textAlign: 'right' as const }}>
                      {fetchedInfo.cmp && <div style={{ fontFamily: 'monospace', fontSize: 20, color: '#e5e7eb' }}>₹{fmt(fetchedInfo.cmp)}</div>}
                      <div style={{ fontSize: 10, color: '#6b7280' }}>{fetchedInfo.exchange} · {fetchedInfo.currency}</div>
                    </div>
                  </div>
                  <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3,1fr)', gap: 6, marginBottom: 8 }}>
                    {[
                      ['52W High', fetchedInfo['52w_high'] ? '₹' + fmt(fetchedInfo['52w_high']) : '—'],
                      ['52W Low', fetchedInfo['52w_low'] ? '₹' + fmt(fetchedInfo['52w_low']) : '—'],
                      ['P/E Ratio', fetchedInfo.pe_ratio ? fetchedInfo.pe_ratio.toFixed(1) + 'x' : '—'],
                    ].map(([k, v]) => (
                      <div key={k as string} style={{ background: '#13161b', borderRadius: 4, padding: '6px 8px' }}>
                        <div style={{ fontSize: 9, color: '#6b7280', marginBottom: 2 }}>{k}</div>
                        <div style={{ fontFamily: 'monospace', fontSize: 12, color: '#e5e7eb' }}>{v}</div>
                      </div>
                    ))}
                  </div>
                  {fetchedInfo.description && <div style={{ fontSize: 11, color: '#6b7280', lineHeight: 1.5 }}>{fetchedInfo.description}...</div>}
                  <div style={{ fontSize: 10, color: '#10b981', marginTop: 8 }}>✓ Name, sector and CMP auto-filled below</div>
                </div>
              )}

              <div style={{ fontSize: 9, color: '#d97706', letterSpacing: .8, marginBottom: 10, textTransform: 'uppercase' as const }}>Step 2 — Your Purchase Details</div>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: 8, marginBottom: 8 }}>
                {[['Company Name', 'name', 'text'], ['Sector', 'sector', 'text'], ['Quantity', 'quantity', 'number'], ['Buy Price ₹', 'buy_price', 'number'], ['Buy Date', 'buy_date', 'date']].map(([label, key, type]) => (
                  <div key={key as string}>
                    <div style={{ fontSize: 9, color: '#6b7280', marginBottom: 4 }}>{label}</div>
                    <input style={S.inp} type={type as string} placeholder={label as string} value={(form as any)[key as string]} onChange={e => setForm(f => ({ ...f, [key as string]: e.target.value }))} />
                  </div>
                ))}
                <div>
                  <div style={{ fontSize: 9, color: '#6b7280', marginBottom: 4 }}>Tag</div>
                  <select style={S.inp} value={form.tag} onChange={e => setForm(f => ({ ...f, tag: e.target.value }))}>
                    <option value="long">Long Term</option>
                    <option value="swing">Swing Trade</option>
                    <option value="track">Tracking</option>
                  </select>
                </div>
              </div>
              <div style={{ display: 'flex', gap: 8, marginTop: 12 }}>
                <button onClick={addPosition} disabled={!form.ticker || !form.quantity || !form.buy_price}
                  style={{ background: (!form.ticker || !form.quantity || !form.buy_price) ? '#374151' : '#d97706', color: (!form.ticker || !form.quantity || !form.buy_price) ? '#6b7280' : '#000', border: 'none', borderRadius: 4, padding: '8px 20px', fontSize: 12, fontWeight: 600, cursor: 'pointer' }}>
                  Add to Portfolio
                </button>
                <button onClick={() => { setShowAdd(false); setFetchedInfo(null); setFetchError('') }}
                  style={{ background: 'none', border: '1px solid #374151', color: '#9ca3af', borderRadius: 4, padding: '8px 16px', fontSize: 12, cursor: 'pointer' }}>Cancel</button>
              </div>
            </div>
          )}

          <table style={{ width: '100%', borderCollapse: 'collapse' }}>
            <thead>
              <tr>{['Stock', 'CMP', 'P&L', 'Invested', 'Value', 'Type', ''].map((h, i) => <th key={i} style={{ ...S.th, textAlign: i === 0 ? 'left' : 'right' }}>{h}</th>)}</tr>
            </thead>
            <tbody>
              {positions.map((p: any) => {
                const pl = p.pnl ?? 0; const plp = p.pnl_pct ?? 0; const isSel = selected?.id === p.id
                return (
                  <tr key={p.id} onClick={() => setSelected(isSel ? null : p)} style={{ cursor: 'pointer', background: isSel ? 'rgba(217,119,6,.09)' : 'transparent' }}>
                    <td style={{ ...S.td, textAlign: 'left' }}>
                      <div style={{ fontWeight: 600, fontSize: 13, color: '#e5e7eb' }}>{p.ticker}</div>
                      <div style={{ fontSize: 10, color: '#6b7280' }}>{p.name?.substring(0, 18)}</div>
                    </td>
                    <td style={S.td}>{p.cmp ? '₹' + fmt(p.cmp) : '—'}</td>
                    <td style={S.td}>
                      <div style={{ color: pl >= 0 ? '#10b981' : '#ef4444' }}>{pl >= 0 ? '+' : ''}{plp.toFixed(2)}%</div>
                      <div style={{ fontSize: 10, color: '#6b7280' }}>{pl >= 0 ? '+' : ''}₹{(Math.abs(pl) / 1000).toFixed(1)}K</div>
                    </td>
                    <td style={S.td}>{p.invested_value ? fmtCr(p.invested_value) : fmtCr(p.quantity * p.buy_price)}</td>
                    <td style={S.td}>{p.current_value ? fmtCr(p.current_value) : '—'}</td>
                    <td style={S.td}><span style={S.tag(p.tag)}>{p.tag?.toUpperCase()}</span></td>
                    <td style={S.td}><button onClick={e => { e.stopPropagation(); removePosition(p.id) }} style={{ background: 'none', border: 'none', color: '#6b7280', cursor: 'pointer', fontSize: 14 }}>×</button></td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>

        <div style={S.side}>
          {selected ? (
            <div style={{ padding: 16 }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}>
                <div>
                  <span style={{ fontFamily: 'monospace', fontWeight: 700, fontSize: 18, color: '#f59e0b' }}>{selected.ticker}</span>
                  {selected.cmp && <span style={{ fontFamily: 'monospace', fontSize: 20, color: '#e5e7eb', marginLeft: 10 }}>₹{fmt(selected.cmp)}</span>}
                </div>
                <button onClick={() => setSelected(null)} style={{ background: 'none', border: 'none', color: '#6b7280', cursor: 'pointer', fontSize: 18 }}>✕</button>
              </div>
              {[['Company', selected.name], ['Exchange', selected.exchange], ['Sector', selected.sector || '—'], ['Quantity', selected.quantity + ' shares'], ['Buy Price', '₹' + fmt(selected.buy_price)], ['Buy Date', selected.buy_date || '—'], ['Invested', fmtCr(selected.quantity * selected.buy_price)], ['Current Value', selected.current_value ? fmtCr(selected.current_value) : '—'], ['P&L', selected.pnl != null ? ((selected.pnl >= 0 ? '+' : '') + fmtCr(selected.pnl)) : '—'], ['P&L %', selected.pnl_pct != null ? ((selected.pnl_pct >= 0 ? '+' : '') + selected.pnl_pct?.toFixed(2) + '%') : '—']].map(([k, v]) => (
                <div key={k as string} style={{ display: 'flex', justifyContent: 'space-between', padding: '7px 0', borderBottom: '1px solid #1f2937', fontSize: 12 }}>
                  <span style={{ color: '#6b7280' }}>{k}</span>
                  <span style={{ fontFamily: 'monospace', color: (k === 'P&L' || k === 'P&L %') ? (selected.pnl >= 0 ? '#10b981' : '#ef4444') : '#e5e7eb' }}>{v}</span>
                </div>
              ))}
              {selected.thesis && <div style={{ marginTop: 14, background: '#1a1e26', borderRadius: 6, padding: 12 }}>
                <div style={{ fontSize: 9, color: '#6b7280', marginBottom: 6 }}>INVESTMENT THESIS</div>
                <p style={{ fontSize: 12, color: '#d1d5db', lineHeight: 1.6 }}>{selected.thesis}</p>
              </div>}
            </div>
          ) : (
            <div>
              <div style={{ padding: '10px 14px', borderBottom: '1px solid #1f2937' }}><span style={S.lbl}>Watchlist</span></div>
              {watchlist.map((w: any) => (
                <div key={w.id} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '10px 14px', borderBottom: '1px solid #1a1e26' }}>
                  <div>
                    <div style={{ fontWeight: 600, fontSize: 12, color: '#e5e7eb' }}>{w.ticker}</div>
                    <div style={{ fontSize: 10, color: '#6b7280' }}>{w.name?.substring(0, 16)}</div>
                  </div>
                  <div style={{ textAlign: 'right' as const }}>
                    <div style={{ fontFamily: 'monospace', fontSize: 12, color: '#e5e7eb' }}>{w.cmp ? '₹' + fmt(w.cmp) : '—'}</div>
                    {w.day_change_pct != null && <div style={{ fontFamily: 'monospace', fontSize: 10, color: w.day_change_pct >= 0 ? '#10b981' : '#ef4444' }}>{w.day_change_pct >= 0 ? '+' : ''}{w.day_change_pct?.toFixed(2)}%</div>}
                  </div>
                </div>
              ))}
              {summary && (
                <div style={{ padding: 14 }}>
                  <div style={{ fontSize: 9, color: '#6b7280', letterSpacing: .6, marginBottom: 10 }}>SECTOR ALLOCATION</div>
                  {Object.entries(summary.sector_allocation || {}).map(([sector, pct]: any) => (
                    <div key={sector} style={{ marginBottom: 8 }}>
                      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 3, fontSize: 11 }}>
                        <span style={{ color: '#9ca3af' }}>{sector}</span>
                        <span style={{ fontFamily: 'monospace', color: '#e5e7eb' }}>{pct?.toFixed(1)}%</span>
                      </div>
                      <div style={{ background: '#1f2937', borderRadius: 2, height: 4 }}>
                        <div style={{ background: '#d97706', borderRadius: 2, height: 4, width: pct + '%' }} />
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
