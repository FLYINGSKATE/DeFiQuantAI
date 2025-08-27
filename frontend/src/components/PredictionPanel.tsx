import { useState, useEffect } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Brain, TrendingUp, TrendingDown, AlertCircle, RefreshCw } from 'lucide-react'
import api from '../utils/api'

interface Prediction {
  prediction: number
  lower_bound: number
  upper_bound: number
  confidence: number
}

interface PredictionData {
  symbol: string
  model_type: string
  current_price: number
  predictions: Prediction[]
  timestamp: string
}

interface PredictionPanelProps {
  symbol: string
}

const PredictionPanel = ({ symbol }: PredictionPanelProps) => {
  const [selectedModel, setSelectedModel] = useState('lstm')
  const [stepsAhead, setStepsAhead] = useState(1)

  const { data: prediction, isLoading, error, refetch } = useQuery({
    queryKey: ['prediction', symbol, selectedModel, stepsAhead],
    queryFn: async (): Promise<PredictionData> => {
      const response = await api.get(`/api/predictions/${symbol}`, {
        params: {
          model_type: selectedModel,
          steps_ahead: stepsAhead
        }
      })
      return response.data
    },
    refetchInterval: 60000, // Refetch every minute
  })

  const { data: signal } = useQuery({
    queryKey: ['signal', symbol],
    queryFn: async () => {
      const response = await api.get(`/api/predictions/${symbol}/signal`)
      return response.data
    },
    refetchInterval: 30000, // Refetch every 30 seconds
  })

  const { data: sentiment } = useQuery({
    queryKey: ['sentiment', symbol],
    queryFn: async () => {
      const response = await api.get(`/api/predictions/sentiment/${symbol}`)
      return response.data
    },
    refetchInterval: 300000, // Refetch every 5 minutes
  })

  const getSignalColor = (signal: string) => {
    switch (signal) {
      case 'buy': return 'text-green-500'
      case 'sell': return 'text-red-500'
      default: return 'text-yellow-500'
    }
  }

  const getSentimentColor = (sentiment: string) => {
    switch (sentiment) {
      case 'bullish': return 'text-green-500'
      case 'bearish': return 'text-red-500'
      default: return 'text-gray-400'
    }
  }

  const formatPrice = (price: number) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
      minimumFractionDigits: 2,
      maximumFractionDigits: 6
    }).format(price)
  }

  if (isLoading) {
    return (
      <div className="bg-gray-800 rounded-lg p-6">
        <div className="flex items-center justify-center h-32">
          <RefreshCw className="w-6 h-6 animate-spin text-primary-500" />
          <span className="ml-2">Loading AI predictions...</span>
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="bg-gray-800 rounded-lg p-6">
        <div className="flex items-center text-red-500">
          <AlertCircle className="w-5 h-5 mr-2" />
          <span>Failed to load predictions</span>
        </div>
      </div>
    )
  }

  return (
    <div className="bg-gray-800 rounded-lg p-6 space-y-6">
      <div className="flex items-center justify-between">
        <div className="flex items-center">
          <Brain className="w-6 h-6 text-primary-500 mr-2" />
          <h3 className="text-xl font-semibold">AI Predictions</h3>
        </div>
        <button
          onClick={() => refetch()}
          className="p-2 text-gray-400 hover:text-white transition-colors"
        >
          <RefreshCw className="w-4 h-4" />
        </button>
      </div>

      {/* Model Selection */}
      <div className="flex space-x-4">
        <div>
          <label className="block text-sm text-gray-400 mb-1">Model</label>
          <select
            value={selectedModel}
            onChange={(e) => setSelectedModel(e.target.value)}
            className="bg-gray-700 border border-gray-600 rounded px-3 py-2 text-sm"
          >
            <option value="lstm">LSTM Neural Network</option>
            <option value="transformer">Transformer</option>
            <option value="rl">Reinforcement Learning</option>
          </select>
        </div>
        <div>
          <label className="block text-sm text-gray-400 mb-1">Steps Ahead</label>
          <select
            value={stepsAhead}
            onChange={(e) => setStepsAhead(Number(e.target.value))}
            className="bg-gray-700 border border-gray-600 rounded px-3 py-2 text-sm"
          >
            <option value={1}>1 Hour</option>
            <option value={4}>4 Hours</option>
            <option value={24}>1 Day</option>
          </select>
        </div>
      </div>

      {/* Current Price */}
      {prediction && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div className="bg-gray-700 rounded-lg p-4">
            <h4 className="text-sm text-gray-400 mb-1">Current Price</h4>
            <p className="text-2xl font-bold">{formatPrice(prediction.current_price)}</p>
          </div>

          {/* Prediction */}
          <div className="bg-gray-700 rounded-lg p-4">
            <h4 className="text-sm text-gray-400 mb-1">
              Predicted Price ({stepsAhead}h)
            </h4>
            {prediction.predictions[0] && (
              <div>
                <p className="text-2xl font-bold text-primary-500">
                  {formatPrice(prediction.predictions[0].prediction)}
                </p>
                <div className="flex items-center mt-1">
                  {prediction.predictions[0].prediction > prediction.current_price ? (
                    <TrendingUp className="w-4 h-4 text-green-500 mr-1" />
                  ) : (
                    <TrendingDown className="w-4 h-4 text-red-500 mr-1" />
                  )}
                  <span className="text-sm text-gray-400">
                    {((prediction.predictions[0].prediction - prediction.current_price) / prediction.current_price * 100).toFixed(2)}%
                  </span>
                </div>
                <div className="mt-2">
                  <div className="flex justify-between text-xs text-gray-400">
                    <span>Range: {formatPrice(prediction.predictions[0].lower_bound)}</span>
                    <span>{formatPrice(prediction.predictions[0].upper_bound)}</span>
                  </div>
                  <div className="w-full bg-gray-600 rounded-full h-2 mt-1">
                    <div
                      className="bg-primary-500 h-2 rounded-full"
                      style={{ width: `${prediction.predictions[0].confidence * 100}%` }}
                    ></div>
                  </div>
                  <p className="text-xs text-gray-400 mt-1">
                    Confidence: {(prediction.predictions[0].confidence * 100).toFixed(1)}%
                  </p>
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Trading Signal */}
      {signal && (
        <div className="bg-gray-700 rounded-lg p-4">
          <h4 className="text-sm text-gray-400 mb-2">AI Trading Signal</h4>
          <div className="flex items-center justify-between">
            <div className="flex items-center">
              <span className={`text-lg font-bold uppercase ${getSignalColor(signal.signal)}`}>
                {signal.signal}
              </span>
              <span className="ml-2 text-sm text-gray-400">
                ({(signal.confidence * 100).toFixed(1)}% confidence)
              </span>
            </div>
            <div className="text-xs text-gray-400">
              {new Date(signal.timestamp).toLocaleTimeString()}
            </div>
          </div>
          {signal.reasoning && (
            <p className="text-sm text-gray-400 mt-2">{signal.reasoning}</p>
          )}
        </div>
      )}

      {/* Market Sentiment */}
      {sentiment && (
        <div className="bg-gray-700 rounded-lg p-4">
          <h4 className="text-sm text-gray-400 mb-2">Market Sentiment</h4>
          <div className="flex items-center justify-between">
            <div className="flex items-center">
              <span className={`text-lg font-bold capitalize ${getSentimentColor(sentiment.sentiment)}`}>
                {sentiment.sentiment}
              </span>
              <span className="ml-2 text-sm text-gray-400">
                Score: {sentiment.sentiment_score.toFixed(2)}
              </span>
            </div>
          </div>
          
          {sentiment.sources && (
            <div className="mt-3 space-y-1">
              <div className="flex justify-between text-sm">
                <span className="text-gray-400">News:</span>
                <span className={sentiment.sources.news > 0 ? 'text-green-500' : 'text-red-500'}>
                  {sentiment.sources.news.toFixed(2)}
                </span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-gray-400">Social Media:</span>
                <span className={sentiment.sources.social_media > 0 ? 'text-green-500' : 'text-red-500'}>
                  {sentiment.sources.social_media.toFixed(2)}
                </span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-gray-400">Technical:</span>
                <span className={sentiment.sources.technical > 0 ? 'text-green-500' : 'text-red-500'}>
                  {sentiment.sources.technical.toFixed(2)}
                </span>
              </div>
            </div>
          )}
        </div>
      )}

      <div className="text-xs text-gray-500 text-center">
        Last updated: {prediction ? new Date(prediction.timestamp).toLocaleString() : 'Never'}
      </div>
    </div>
  )
}

export default PredictionPanel