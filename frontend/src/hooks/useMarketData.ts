import { useQuery } from '@tanstack/react-query'
import axios from 'axios'

interface MarketDataResponse {
  prices: Array<{ timestamp: string; price: number }>
  currentPrice: number
  change24h: number
  volume24h: number
}

export const useMarketData = (symbol: string, interval: string = '1h') => {
  const { data, isLoading, error } = useQuery({
    queryKey: ['marketData', symbol, interval],
    queryFn: async (): Promise<MarketDataResponse> => {
      const response = await axios.get(`/api/market-data/${symbol}?interval=${interval}`)
      return response.data
    },
    refetchInterval: 30000, // Refetch every 30 seconds
  })

  return {
    data,
    loading: isLoading,
    error,
  }
}