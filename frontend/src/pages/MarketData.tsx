import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, CandlestickChart } from 'recharts'
import { useMarketData } from '../hooks/useMarketData'
import PredictionPanel from '../components/PredictionPanel'

const MarketDataDashboard = () => {
  const [selectedSymbol, setSelectedSymbol] = useState('BTCUSDT')
  const [interval, setInterval] = useState('1h')
  const [chartType, setChartType] = useState('line')
  
  const { data, loading, error } = useMarketData(selectedSymbol, interval)

  const symbols = ['BTCUSDT', 'ETHUSDT', 'ADAUSDT', 'SOLUSDT', 'DOTUSDT', 'LINKUSDT']
  const intervals = ['1m', '5m', '15m', '1h', '4h', '1d']

  if (loading) return <div className="text-center py-8">Loading market data...</div>
  if (error) return <div className="text-center py-8 text-red-500">Error loading data</div>

  return (
    <div className="p-6 space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-bold">Market Data & AI Analysis</h1>
        <div className="flex space-x-4">
          <select
            value={selectedSymbol}
            onChange={(e) => setSelectedSymbol(e.target.value)}
            className="bg-gray-800 border border-gray-600 rounded px-3 py-2"
          >
            {symbols.map(symbol => (
              <option key={symbol} value={symbol}>{symbol}</option>
            ))}
          </select>
          <select
            value={interval}
            onChange={(e) => setInterval(e.target.value)}
            className="bg-gray-800 border border-gray-600 rounded px-3 py-2"
          >
            {intervals.map(int => (
              <option key={int} value={int}>{int}</option>
            ))}
          </select>
          <select
            value={chartType}
            onChange={(e) => setChartType(e.target.value)}
            className="bg-gray-800 border border-gray-600 rounded px-3 py-2"
          >
            <option value="line">Line Chart</option>
            <option value="candlestick">Candlestick</option>
          </select>
        </div>
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-4 gap-6">
        <div className="xl:col-span-3 space-y-6">
          {/* Price Chart */}
          <div className="bg-gray-800 rounded-lg p-6">
            <h2 className="text-xl font-semibold mb-4">Price Chart - {selectedSymbol}</h2>
            <ResponsiveContainer width="100%" height={400}>
              <LineChart data={data?.prices || []}>
                <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
                <XAxis 
                  dataKey="timestamp" 
                  stroke="#9CA3AF"
                  tickFormatter={(value) => new Date(value).toLocaleTimeString()}
                />
                <YAxis stroke="#9CA3AF" />
                <Tooltip 
                  contentStyle={{ 
                    backgroundColor: '#1F2937', 
                    border: '1px solid #374151',
                    borderRadius: '8px'
                  }}
                  labelFormatter={(value) => new Date(value).toLocaleString()}
                  formatter={(value: number) => [`$${value.toFixed(2)}`, 'Price']}
                />
                <Line 
                  type="monotone" 
                  dataKey="close" 
                  stroke="#3B82F6" 
                  strokeWidth={2}
                  dot={false}
                  name="Close Price"
                />
                {chartType === 'candlestick' && (
                  <>
                    <Line 
                      type="monotone" 
                      dataKey="high" 
                      stroke="#10B981" 
                      strokeWidth={1}
                      dot={false}
                      name="High"
                    />
                    <Line 
                      type="monotone" 
                      dataKey="low" 
                      stroke="#EF4444" 
                      strokeWidth={1}
                      dot={false}
                      name="Low"
                    />
                  </>
                )}
              </LineChart>
            </ResponsiveContainer>
          </div>

          {/* Market Stats */}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div className="bg-gray-800 rounded-lg p-4">
              <h3 className="text-sm text-gray-400 mb-1">Current Price</h3>
              <p className="text-xl font-bold text-primary-500">
                ${data?.currentPrice?.toFixed(2) || '0.00'}
              </p>
            </div>
            
            <div className="bg-gray-800 rounded-lg p-4">
              <h3 className="text-sm text-gray-400 mb-1">24h Change</h3>
              <p className={`text-xl font-bold ${
                (data?.change24h || 0) >= 0 ? 'text-green-500' : 'text-red-500'
              }`}>
                {data?.change24h?.toFixed(2) || '0.00'}%
              </p>
            </div>

            <div className="bg-gray-800 rounded-lg p-4">
              <h3 className="text-sm text-gray-400 mb-1">24h High</h3>
              <p className="text-xl font-bold">
                ${data?.high24h?.toFixed(2) || '0.00'}
              </p>
            </div>

            <div className="bg-gray-800 rounded-lg p-4">
              <h3 className="text-sm text-gray-400 mb-1">24h Low</h3>
              <p className="text-xl font-bold">
                ${data?.low24h?.toFixed(2) || '0.00'}
              </p>
            </div>
          </div>

          {/* Volume Chart */}
          <div className="bg-gray-800 rounded-lg p-6">
            <h2 className="text-xl font-semibold mb-4">Volume</h2>
            <ResponsiveContainer width="100%" height={200}>
              <LineChart data={data?.prices || []}>
                <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
                <XAxis 
                  dataKey="timestamp" 
                  stroke="#9CA3AF"
                  tickFormatter={(value) => new Date(value).toLocaleTimeString()}
                />
                <YAxis stroke="#9CA3AF" />
                <Tooltip 
                  contentStyle={{ 
                    backgroundColor: '#1F2937', 
                    border: '1px solid #374151',
                    borderRadius: '8px'
                  }}
                  formatter={(value: number) => [value.toLocaleString(), 'Volume']}
                />
                <Line 
                  type="monotone" 
                  dataKey="volume" 
                  stroke="#F59E0B" 
                  strokeWidth={2}
                  dot={false}
                  name="Volume"
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* AI Predictions Panel */}
        <div className="xl:col-span-1">
          <PredictionPanel symbol={selectedSymbol} />
        </div>
      </div>
    </div>
  )
}

export default MarketDataDashboard