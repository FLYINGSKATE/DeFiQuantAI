export interface MarketData {
  prices: Array<{ timestamp: string; price: number }>
  currentPrice: number
  change24h: number
  volume24h: number
}

export interface Strategy {
  id: number
  name: string
  description: string
  performance: {
    total_return: number
    sharpe_ratio: number
    max_drawdown: number
    win_rate: number
  }
  status: 'active' | 'inactive'
}

export interface Portfolio {
  total_value: number
  total_pnl: number
  total_pnl_percent: number
  positions: Position[]
  allocation: Record<string, number>
}

export interface Position {
  symbol: string
  quantity: number
  avg_price: number
  current_price: number
  pnl: number
  pnl_percent: number
}

export interface User {
  id: number
  username: string
  email: string
}