import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'
import { Play, Settings, TrendingUp, BarChart3, Brain, RefreshCw } from 'lucide-react'
import api from '../utils/api'

interface Strategy {
  id: number
  name: string
  description: string
  strategy_type: string
  performance: {
    total_return: number
    sharpe_ratio: number
    max_drawdown: number
    win_rate: number
  }
  status: string
  created_at: string
}

interface BacktestRequest {
  strategy_type: string
  symbol: string
  start_date: string
  end_date: string
  initial_capital: number
  parameters: Record<string, any>
}

const Strategies = () => {
  const [selectedStrategy, setSelectedStrategy] = useState<Strategy | null>(null)
  const [showBacktestModal, setShowBacktestModal] = useState(false)
  const [backtestParams, setBacktestParams] = useState<BacktestRequest>({
    strategy_type: 'simple_ma',
    symbol: 'BTCUSDT',
    start_date: new Date(Date.now() - 30 * 24 * 60 * 60 * 1000).toISOString().split('T')[0],
    end_date: new Date().toISOString().split('T')[0],
    initial_capital: 10000,
    parameters: {
      short_window: 10,
      long_window: 30
    }
  })

  const queryClient = useQueryClient()

  const { data: strategies, isLoading } = useQuery({
    queryKey: ['strategies'],
    queryFn: async () => {
      const response = await api.get('/api/strategies/')
      return response.data.strategies
    }
  })

  const { data: strategyTypes } = useQuery({
    queryKey: ['strategy-types'],
    queryFn: async () => {
      const response = await api.get('/api/strategies/types')
      return response.data.strategy_types
    }
  })

  const backtestMutation = useMutation({
    mutationFn: async (params: BacktestRequest) => {
      const response = await api.post('/api/strategies/backtest', {
        ...params,
        start_date: new Date(params.start_date).toISOString(),
        end_date: new Date(params.end_date).toISOString()
      })
      return response.data
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['strategies'] })
      setShowBacktestModal(false)
    }
  })

  const { data: strategyPerformance } = useQuery({
    queryKey: ['strategy-performance', selectedStrategy?.id],
    queryFn: async () => {
      if (!selectedStrategy) return null
      const response = await api.get(`/api/strategies/${selectedStrategy.id}/performance`)
      return response.data
    },
    enabled: !!selectedStrategy
  })

  const handleBacktest = () => {
    backtestMutation.mutate(backtestParams)
  }

  const formatCurrency = (value: number) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD'
    }).format(value)
  }

  const formatPercentage = (value: number) => {
    return `${value.toFixed(2)}%`
  }

  if (isLoading) {
    return (
      <div className="p-6">
        <div className="flex items-center justify-center h-64">
          <RefreshCw className="w-8 h-8 animate-spin text-primary-500" />
          <span className="ml-2 text-lg">Loading strategies...</span>
        </div>
      </div>
    )
  }

  return (
    <div className="p-6 space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-bold">Trading Strategies</h1>
        <button
          onClick={() => setShowBacktestModal(true)}
          className="bg-primary-600 hover:bg-primary-700 px-4 py-2 rounded-lg flex items-center"
        >
          <Play className="w-4 h-4 mr-2" />
          Run Backtest
        </button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Strategy List */}
        <div className="lg:col-span-1">
          <div className="bg-gray-800 rounded-lg p-6">
            <h2 className="text-xl font-semibold mb-4">Available Strategies</h2>
            <div className="space-y-3">
              {strategies?.map((strategy: Strategy) => (
                <div
                  key={strategy.id}
                  onClick={() => setSelectedStrategy(strategy)}
                  className={`p-4 rounded-lg cursor-pointer transition-colors ${
                    selectedStrategy?.id === strategy.id
                      ? 'bg-primary-600'
                      : 'bg-gray-700 hover:bg-gray-600'
                  }`}
                >
                  <div className="flex items-center justify-between mb-2">
                    <h3 className="font-semibold">{strategy.name}</h3>
                    <span className={`px-2 py-1 rounded text-xs ${
                      strategy.status === 'active' ? 'bg-green-600' : 'bg-gray-600'
                    }`}>
                      {strategy.status}
                    </span>
                  </div>
                  <p className="text-sm text-gray-400 mb-2">{strategy.description}</p>
                  <div className="grid grid-cols-2 gap-2 text-xs">
                    <div>
                      <span className="text-gray-400">Return:</span>
                      <span className={`ml-1 ${
                        strategy.performance.total_return >= 0 ? 'text-green-500' : 'text-red-500'
                      }`}>
                        {formatPercentage(strategy.performance.total_return)}
                      </span>
                    </div>
                    <div>
                      <span className="text-gray-400">Sharpe:</span>
                      <span className="ml-1">{strategy.performance.sharpe_ratio.toFixed(2)}</span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Strategy Details */}
        <div className="lg:col-span-2">
          {selectedStrategy ? (
            <div className="space-y-6">
              {/* Performance Metrics */}
              <div className="bg-gray-800 rounded-lg p-6">
                <div className="flex items-center justify-between mb-4">
                  <h2 className="text-xl font-semibold">{selectedStrategy.name}</h2>
                  <div className="flex items-center space-x-2">
                    <Brain className="w-5 h-5 text-primary-500" />
                    <span className="text-sm text-gray-400">{selectedStrategy.strategy_type}</span>
                  </div>
                </div>

                <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
                  <div className="bg-gray-700 rounded-lg p-4">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-sm text-gray-400">Total Return</p>
                        <p className={`text-xl font-bold ${
                          selectedStrategy.performance.total_return >= 0 ? 'text-green-500' : 'text-red-500'
                        }`}>
                          {formatPercentage(selectedStrategy.performance.total_return)}
                        </p>
                      </div>
                      <TrendingUp className="w-6 h-6 text-primary-500" />
                    </div>
                  </div>

                  <div className="bg-gray-700 rounded-lg p-4">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-sm text-gray-400">Sharpe Ratio</p>
                        <p className="text-xl font-bold">{selectedStrategy.performance.sharpe_ratio.toFixed(2)}</p>
                      </div>
                      <BarChart3 className="w-6 h-6 text-primary-500" />
                    </div>
                  </div>

                  <div className="bg-gray-700 rounded-lg p-4">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-sm text-gray-400">Max Drawdown</p>
                        <p className="text-xl font-bold text-red-500">
                          {formatPercentage(selectedStrategy.performance.max_drawdown)}
                        </p>
                      </div>
                      <TrendingUp className="w-6 h-6 text-red-500 transform rotate-180" />
                    </div>
                  </div>

                  <div className="bg-gray-700 rounded-lg p-4">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-sm text-gray-400">Win Rate</p>
                        <p className="text-xl font-bold text-green-500">
                          {formatPercentage(selectedStrategy.performance.win_rate * 100)}
                        </p>
                      </div>
                      <Settings className="w-6 h-6 text-primary-500" />
                    </div>
                  </div>
                </div>

                {/* Performance Chart */}
                {strategyPerformance?.monthly_returns && (
                  <div>
                    <h3 className="text-lg font-semibold mb-4">Monthly Returns</h3>
                    <ResponsiveContainer width="100%" height={300}>
                      <LineChart data={strategyPerformance.monthly_returns}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
                        <XAxis dataKey="month" stroke="#9CA3AF" />
                        <YAxis stroke="#9CA3AF" />
                        <Tooltip 
                          contentStyle={{ 
                            backgroundColor: '#1F2937', 
                            border: '1px solid #374151',
                            borderRadius: '8px'
                          }}
                          formatter={(value: number) => [`${value.toFixed(2)}%`, 'Return']}
                        />
                        <Line 
                          type="monotone" 
                          dataKey="return" 
                          stroke="#3B82F6" 
                          strokeWidth={2}
                          dot={{ fill: '#3B82F6', strokeWidth: 2, r: 4 }}
                        />
                      </LineChart>
                    </ResponsiveContainer>
                  </div>
                )}
              </div>

              {/* Recent Trades */}
              {strategyPerformance?.recent_trades && (
                <div className="bg-gray-800 rounded-lg p-6">
                  <h3 className="text-lg font-semibold mb-4">Recent Trades</h3>
                  <div className="overflow-x-auto">
                    <table className="w-full text-sm">
                      <thead>
                        <tr className="border-b border-gray-700">
                          <th className="text-left py-2">Date</th>
                          <th className="text-left py-2">Symbol</th>
                          <th className="text-left py-2">Side</th>
                          <th className="text-left py-2">Quantity</th>
                          <th className="text-left py-2">Price</th>
                          <th className="text-left py-2">P&L</th>
                          <th className="text-left py-2">Duration</th>
                        </tr>
                      </thead>
                      <tbody>
                        {strategyPerformance.recent_trades.map((trade: any, index: number) => (
                          <tr key={index} className="border-b border-gray-700">
                            <td className="py-2">{new Date(trade.timestamp).toLocaleDateString()}</td>
                            <td className="py-2">{trade.symbol}</td>
                            <td className="py-2">
                              <span className={`px-2 py-1 rounded text-xs ${
                                trade.side === 'buy' ? 'bg-green-600' : 'bg-red-600'
                              }`}>
                                {trade.side.toUpperCase()}
                              </span>
                            </td>
                            <td className="py-2">{trade.quantity}</td>
                            <td className="py-2">{formatCurrency(trade.price)}</td>
                            <td className={`py-2 ${trade.pnl >= 0 ? 'text-green-500' : 'text-red-500'}`}>
                              {formatCurrency(trade.pnl)}
                            </td>
                            <td className="py-2 text-gray-400">{trade.duration}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>
              )}
            </div>
          ) : (
            <div className="bg-gray-800 rounded-lg p-6">
              <div className="text-center py-12">
                <BarChart3 className="w-16 h-16 text-gray-600 mx-auto mb-4" />
                <h3 className="text-xl font-semibold mb-2">Select a Strategy</h3>
                <p className="text-gray-400">Choose a strategy from the list to view detailed performance metrics and recent trades.</p>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Backtest Modal */}
      {showBacktestModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-gray-800 rounded-lg p-6 w-full max-w-md">
            <h2 className="text-xl font-semibold mb-4">Run Strategy Backtest</h2>
            
            <div className="space-y-4">
              <div>
                <label className="block text-sm text-gray-400 mb-1">Strategy Type</label>
                <select
                  value={backtestParams.strategy_type}
                  onChange={(e) => setBacktestParams({...backtestParams, strategy_type: e.target.value})}
                  className="w-full bg-gray-700 border border-gray-600 rounded px-3 py-2"
                >
                  {strategyTypes?.map((type: any) => (
                    <option key={type.type} value={type.type}>{type.name}</option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block text-sm text-gray-400 mb-1">Symbol</label>
                <select
                  value={backtestParams.symbol}
                  onChange={(e) => setBacktestParams({...backtestParams, symbol: e.target.value})}
                  className="w-full bg-gray-700 border border-gray-600 rounded px-3 py-2"
                >
                  <option value="BTCUSDT">BTC/USDT</option>
                  <option value="ETHUSDT">ETH/USDT</option>
                  <option value="ADAUSDT">ADA/USDT</option>
                </select>
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm text-gray-400 mb-1">Start Date</label>
                  <input
                    type="date"
                    value={backtestParams.start_date}
                    onChange={(e) => setBacktestParams({...backtestParams, start_date: e.target.value})}
                    className="w-full bg-gray-700 border border-gray-600 rounded px-3 py-2"
                  />
                </div>
                <div>
                  <label className="block text-sm text-gray-400 mb-1">End Date</label>
                  <input
                    type="date"
                    value={backtestParams.end_date}
                    onChange={(e) => setBacktestParams({...backtestParams, end_date: e.target.value})}
                    className="w-full bg-gray-700 border border-gray-600 rounded px-3 py-2"
                  />
                </div>
              </div>

              <div>
                <label className="block text-sm text-gray-400 mb-1">Initial Capital</label>
                <input
                  type="number"
                  value={backtestParams.initial_capital}
                  onChange={(e) => setBacktestParams({...backtestParams, initial_capital: Number(e.target.value)})}
                  className="w-full bg-gray-700 border border-gray-600 rounded px-3 py-2"
                />
              </div>

              {backtestParams.strategy_type === 'simple_ma' && (
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm text-gray-400 mb-1">Short Window</label>
                    <input
                      type="number"
                      value={backtestParams.parameters.short_window}
                      onChange={(e) => setBacktestParams({
                        ...backtestParams,
                        parameters: {...backtestParams.parameters, short_window: Number(e.target.value)}
                      })}
                      className="w-full bg-gray-700 border border-gray-600 rounded px-3 py-2"
                    />
                  </div>
                  <div>
                    <label className="block text-sm text-gray-400 mb-1">Long Window</label>
                    <input
                      type="number"
                      value={backtestParams.parameters.long_window}
                      onChange={(e) => setBacktestParams({
                        ...backtestParams,
                        parameters: {...backtestParams.parameters, long_window: Number(e.target.value)}
                      })}
                      className="w-full bg-gray-700 border border-gray-600 rounded px-3 py-2"
                    />
                  </div>
                </div>
              )}
            </div>

            <div className="flex justify-end space-x-4 mt-6">
              <button
                onClick={() => setShowBacktestModal(false)}
                className="px-4 py-2 text-gray-400 hover:text-white"
              >
                Cancel
              </button>
              <button
                onClick={handleBacktest}
                disabled={backtestMutation.isPending}
                className="bg-primary-600 hover:bg-primary-700 px-4 py-2 rounded-lg flex items-center disabled:opacity-50"
              >
                {backtestMutation.isPending ? (
                  <RefreshCw className="w-4 h-4 mr-2 animate-spin" />
                ) : (
                  <Play className="w-4 h-4 mr-2" />
                )}
                {backtestMutation.isPending ? 'Running...' : 'Run Backtest'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default Strategies