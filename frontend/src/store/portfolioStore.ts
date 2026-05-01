import { create } from 'zustand'

interface PortfolioStore {
  selectedTicker: string | null
  selectedExchange: string
  setSelectedTicker: (ticker: string | null, exchange?: string) => void

  addPositionOpen: boolean
  setAddPositionOpen: (open: boolean) => void
}

export const usePortfolioStore = create<PortfolioStore>((set) => ({
  selectedTicker: null,
  selectedExchange: 'NSE',
  setSelectedTicker: (ticker, exchange = 'NSE') =>
    set({ selectedTicker: ticker, selectedExchange: exchange }),

  addPositionOpen: false,
  setAddPositionOpen: (open) => set({ addPositionOpen: open }),
}))
