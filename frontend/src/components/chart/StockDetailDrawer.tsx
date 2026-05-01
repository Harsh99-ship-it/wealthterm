import React, { useEffect, useRef, useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { createChart, ColorType, CandlestickSeries, LineSeries, HistogramSeries } from 'lightweight-charts'
import { X, TrendingUp, BarChart2, FileText, Bell } from 'lucide-react'

import { stockApi, eventsApi, Position, Technicals, OHLCBar } from '../../utils/api'
import RSIGauge from '../analytics/RSIGauge'
import EventsTimeline from '../analytics/EventsTimeline'

type Tab = 'chart' | 'technicals' | 'fundamentals' | 'notes'
type Period = '1mo' | '3mo' | '1y' | '2y'

interface Props {
  ticker: string
  position?: Position
  onClose: () => void
}

export default function StockDetailDrawer({ ticker, position, onClose }: Props) {
  const [tab, setTab] = useState<Tab>('chart')
  const [period, setPeriod] = useState<Period>('1y')
  const chartRef = useRef<HTMLDivElement>(null)
  const exchange = position?.exchange || 'NSE'

  const { data: bars = [] } = useQuery({
    queryKey: ['history', ticker, period],
    queryFn: () => stockApi.history(ticker, exchange, period),
  })

  const { data: tech } = useQuery<Technicals>({
    queryKey: ['technicals', ticker],
    queryFn: () => stockApi.technicals(ticker, exchange),
  })

  const { data: events = [] } = useQuery({
    queryKey: ['events', ticker],
    queryFn: () => eventsApi.list(ticker),
    enabled: tab === 'fundamentals',
  })

  // ─── Lightweight Charts candlestick ─────────────────────────────────────────
  useEffect(() => {
    if (!chartRef.current || !bars.length || tab !== 'chart') return

    const chart = createChart(chartRef.current, {
      layout: {
        background: { type: ColorType.Solid, color: '#13161b' },
        textColor: '#6b7280',
      },
      grid: { vertLines: { color: '#1f2937' }, horzLines: { color: '#1f2937' } },
      crosshair: { mode: 1 },
      rightPriceScale: { borderColor: '#1f2937' },
      timeScale: { borderColor: '#1f2937', timeVisible: true },
      width: chartRef.current.clientWidth,
      height: 280,
    })

    // Candlesticks
    const candleSeries = chart.addSeries(CandlestickSeries, {
      upColor: '#10b981',
      downColor: '#ef4444',
      borderUpColor: '#10b981',
      borderDownColor: '#ef4444',
      wickUpColor: '#10b981',
      wickDownColor: '#ef4444',
    })
    candleSeries.setData(
      bars.map((b) => ({
        time: b.date as any,
        open: b.open, high: b.high, low: b.low, close: b.close,
      }))
    )

    // Moving average overlays
    const closes = bars.map((b) => b.close)
    if (tech?.ma20) {
      const ma20Series = chart.addSeries(LineSeries, {
        color: '#3b82f6', lineWidth: 1, title: 'MA20',
      })
      ma20Series.setData(
        bars.slice(-20).map((b, i) => ({
          time: b.date as any,
          value: closes.slice(-(20 - i) - 1, closes.length - i || undefined)
            .slice(0, 20).reduce((a, x) => a + x, 0) / 20,
        }))
      )
    }

    // Volume histogram
    const volSeries = chart.addSeries(HistogramSeries, {
      color: '#374151', priceFormat: { type: 'volume' },
      priceScaleId: 'volume',
    })
    chart.priceScale('volume').applyOptions({ scaleMargins: { top: 0.8, bottom: 0 } })
    volSeries.setData(
      bars.map((b) => ({
        time: b.date as any,
        value: b.volume,
        color: b.close >= b.open ? 'rgba(16,185,129,0.3)' : 'rgba(239,68,68,0.3)',
      }))
    )

    // S&R lines
    if (tech?.support) {
      candleSeries.createPriceLine({
        price: tech.support, color: '#10b981', lineWidth: 1,
        lineStyle: 2, title: 'Support',
      })
    }
    if (tech?.resistance) {
      candleSeries.createPriceLine({
        price: tech.resistance, color: '#ef4444', lineWidth: 1,
        lineStyle: 2, title: 'Resistance',
      })
    }

    chart.timeScale().fitContent()
    const ro = new ResizeObserver(() => chart.applyOptions({ width: chartRef.current!.clientWidth }))
    ro.observe(chartRef.current)

    return () => { chart.remove(); ro.disconnect() }
  }, [bars, tech, tab])

  const cmp = position?.cmp || 0
  const pnl = position?.pnl || 0
  const pnlPct = position?.pnl_pct || 0

  const TABS: { id: Tab; label: string; icon: React.ReactNode }[] = [
    { id: 'chart', label: 'Chart', icon: <BarChart2 size={13} /> },
    { id: 'technicals', label: 'Technicals', icon: <TrendingUp size={13} /> },
    { id: 'fundamentals', label: 'Fundamentals', icon: <FileText size={13} /> },
    { id: 'notes', label: 'Notes', icon: <Bell size={13} /> },
  ]

  return (
    <div className="detail-drawer">
      {/* Header */}
      <div className="detail-header">
        <div className="detail-ticker-block">
          <span className="detail-ticker">{ticker}</span>
          {cmp > 0 && (
            <span className="detail-cmp">₹{cmp.toLocaleString('en-IN', { minimumFractionDigits: 2 })}</span>
          )}
          {pnl !== 0 && (
            <span className={`detail-pnl ${pnl > 0 ? 'pos' : 'neg'}`}>
              {pnl > 0 ? '+' : ''}{pnlPct.toFixed(2)}%
            </span>
          )}
        </div>
        <button onClick={onClose} className="close-btn"><X size={16} /></button>
      </div>

      {/* Tab bar */}
      <div className="tab-bar">
        {TABS.map((t) => (
          <button
            key={t.id}
            className={`tab-btn ${tab === t.id ? 'active' : ''}`}
            onClick={() => setTab(t.id)}
          >
            {t.icon} {t.label}
          </button>
        ))}
      </div>

      {/* Content */}
      <div className="detail-content">
        {tab === 'chart' && (
          <>
            <div className="period-selector">
              {(['1mo', '3mo', '1y', '2y'] as Period[]).map((p) => (
                <button key={p} className={`period-btn ${period === p ? 'active' : ''}`} onClick={() => setPeriod(p)}>
                  {p.toUpperCase()}
                </button>
              ))}
            </div>
            <div ref={chartRef} className="chart-container" />
            {tech && (
              <div className="sr-grid">
                <div className="sr-card support">
                  <div className="sr-label">Support</div>
                  <div className="sr-value">₹{tech.support?.toLocaleString('en-IN')}</div>
                </div>
                <div className="sr-card resistance">
                  <div className="sr-label">Resistance</div>
                  <div className="sr-value">₹{tech.resistance?.toLocaleString('en-IN')}</div>
                </div>
              </div>
            )}
          </>
        )}

        {tab === 'technicals' && tech && (
          <div className="tech-panel">
            <div className="tech-top">
              <RSIGauge value={tech.rsi} />
              <div className="ma-table">
                {[['MA 20', tech.ma20], ['MA 50', tech.ma50], ['MA 200', tech.ma200]].map(([label, val]) => (
                  <div key={label as string} className="ma-row">
                    <span className="ma-label">{label as string}</span>
                    <span className="ma-val">₹{(val as number)?.toLocaleString('en-IN', { minimumFractionDigits: 2 })}</span>
                    <span className={`ma-signal ${cmp > (val as number) ? 'pos' : 'neg'}`}>
                      {cmp > (val as number) ? '▲ Above' : '▼ Below'}
                    </span>
                  </div>
                ))}
              </div>
            </div>
            {tech.macd !== undefined && (
              <div className="macd-row">
                <span>MACD</span>
                <span className={tech.macd >= 0 ? 'pos' : 'neg'}>{tech.macd?.toFixed(2)}</span>
                <span className="muted">Signal: {tech.macd_signal?.toFixed(2)}</span>
              </div>
            )}
            {tech.bb_upper && (
              <div className="bb-row">
                <span>Bollinger</span>
                <span className="neg">{tech.bb_upper.toFixed(2)}</span>
                <span className="muted">/</span>
                <span className="pos">{tech.bb_lower?.toFixed(2)}</span>
              </div>
            )}
          </div>
        )}

        {tab === 'fundamentals' && (
          <EventsTimeline events={events} ticker={ticker} positionId={position?.id} />
        )}

        {tab === 'notes' && (
          <div className="notes-panel">
            <textarea
              className="thesis-input"
              defaultValue={position?.thesis || ''}
              placeholder="Write your investment thesis here..."
              rows={6}
            />
            <textarea
              className="notes-input"
              defaultValue={position?.notes || ''}
              placeholder="Quick notes, levels, reminders..."
              rows={4}
            />
          </div>
        )}
      </div>
    </div>
  )
}
