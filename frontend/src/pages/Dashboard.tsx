import { TrendingUp, TrendingDown, DollarSign, Activity } from 'lucide-react'

const Dashboard = () => {
  const stats = [
    { name: 'Total Portfolio Value', value: '$124,532', change: '+12.5%', icon: DollarSign, positive: true },
    { name: 'Active Strategies', value: '8', change: '+2', icon: Activity, positive: true },
    { name: 'Monthly Return', value: '18.2%', change: '+3.1%', icon: TrendingUp, positive: true },
    { name: 'Win Rate', value: '73%', change: '-2%', icon: TrendingDown, positive: false },
  ]

  return (
    <div className="p-6 space-y-6">
      <h1 className="text-3xl font-bold">Dashboard</h1>
      
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {stats.map((stat) => {
          const Icon = stat.icon
          return (
            <div key={stat.name} className="bg-gray-800 rounded-lg p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-400">{stat.name}</p>
                  <p className="text-2xl font-bold">{stat.value}</p>
                  <p className={`text-sm ${stat.positive ? 'text-green-500' : 'text-red-500'}`}>
                    {stat.change}
                  </p>
                </div>
                <Icon className="w-8 h-8 text-primary-500" />
              </div>
            </div>
          )
        })}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-gray-800 rounded-lg p-6">
          <h2 className="text-xl font-semibold mb-4">Recent Trades</h2>
          <div className="space-y-3">
            {[1, 2, 3, 4, 5].map((i) => (
              <div key={i} className="flex justify-between items-center py-2 border-b border-gray-700">
                <div>
                  <p className="font-medium">BTC/USDT</p>
                  <p className="text-sm text-gray-400">Long • 0.5 BTC</p>
                </div>
                <div className="text-right">
                  <p className="text-green-500">+$1,234</p>
                  <p className="text-sm text-gray-400">2h ago</p>
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="bg-gray-800 rounded-lg p-6">
          <h2 className="text-xl font-semibold mb-4">AI Predictions</h2>
          <div className="space-y-4">
            {[
              { symbol: 'BTC', prediction: 'Bullish', confidence: 85, target: '$45,000' },
              { symbol: 'ETH', prediction: 'Neutral', confidence: 62, target: '$2,800' },
              { symbol: 'SOL', prediction: 'Bearish', confidence: 78, target: '$95' },
            ].map((pred) => (
              <div key={pred.symbol} className="flex justify-between items-center">
                <div>
                  <p className="font-medium">{pred.symbol}</p>
                  <p className="text-sm text-gray-400">{pred.prediction}</p>
                </div>
                <div className="text-right">
                  <p className="text-primary-500">{pred.confidence}%</p>
                  <p className="text-sm text-gray-400">{pred.target}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}

export default Dashboard