import aiohttp
import json
import asyncio
from typing import List, Dict, Any, Optional
import redis.asyncio as redis
from datetime import datetime, timedelta
from app.core.config import settings

class MarketDataService:
    def __init__(self):
        self.redis_client = redis.from_url(settings.redis_url)
        self.binance_base_url = settings.binance_api_url
        self.coingecko_base_url = settings.coingecko_api_url

    async def get_klines(self, symbol: str, interval: str = "1h", limit: int = 100) -> List[Dict]:
        """Get candlestick data from Binance"""
        cache_key = f"klines:{symbol}:{interval}:{limit}"
        
        # Try cache first
        cached_data = await self.redis_client.get(cache_key)
        if cached_data:
            return json.loads(cached_data)

        async with aiohttp.ClientSession() as session:
            url = f"{self.binance_base_url}/klines"
            params = {
                "symbol": symbol,
                "interval": interval,
                "limit": limit
            }
            
            async with session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    
                    # Process klines data
                    processed_data = []
                    for kline in data:
                        processed_data.append({
                            "timestamp": int(kline[0]),
                            "open": float(kline[1]),
                            "high": float(kline[2]),
                            "low": float(kline[3]),
                            "close": float(kline[4]),
                            "volume": float(kline[5])
                        })
                    
                    # Cache for 1 minute
                    await self.redis_client.setex(cache_key, 60, json.dumps(processed_data))
                    return processed_data
                else:
                    raise Exception(f"Failed to fetch klines: {response.status}")

    async def get_ticker_24hr(self, symbol: str) -> Dict[str, Any]:
        """Get 24hr ticker statistics"""
        cache_key = f"ticker_24hr:{symbol}"
        
        cached_data = await self.redis_client.get(cache_key)
        if cached_data:
            return json.loads(cached_data)

        async with aiohttp.ClientSession() as session:
            url = f"{self.binance_base_url}/ticker/24hr"
            params = {"symbol": symbol}
            
            async with session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    
                    processed_data = {
                        "symbol": data["symbol"],
                        "price_change": float(data["priceChange"]),
                        "price_change_percent": float(data["priceChangePercent"]),
                        "last_price": float(data["lastPrice"]),
                        "volume": float(data["volume"]),
                        "high_price": float(data["highPrice"]),
                        "low_price": float(data["lowPrice"])
                    }
                    
                    # Cache for 30 seconds
                    await self.redis_client.setex(cache_key, 30, json.dumps(processed_data))
                    return processed_data
                else:
                    raise Exception(f"Failed to fetch ticker: {response.status}")

    async def get_multiple_tickers(self, symbols: List[str]) -> Dict[str, Dict]:
        """Get ticker data for multiple symbols"""
        tasks = [self.get_ticker_24hr(symbol) for symbol in symbols]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        ticker_data = {}
        for i, result in enumerate(results):
            if not isinstance(result, Exception):
                ticker_data[symbols[i]] = result
        
        return ticker_data

    async def get_exchange_info(self) -> Dict[str, Any]:
        """Get exchange trading rules and symbol information"""
        cache_key = "exchange_info"
        
        cached_data = await self.redis_client.get(cache_key)
        if cached_data:
            return json.loads(cached_data)

        async with aiohttp.ClientSession() as session:
            url = f"{self.binance_base_url}/exchangeInfo"
            
            async with session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    
                    # Cache for 1 hour
                    await self.redis_client.setex(cache_key, 3600, json.dumps(data))
                    return data
                else:
                    raise Exception(f"Failed to fetch exchange info: {response.status}")

    async def get_historical_prices(self, symbol: str, days: int = 30) -> List[Dict]:
        """Get historical price data from CoinGecko"""
        cache_key = f"historical:{symbol}:{days}"
        
        cached_data = await self.redis_client.get(cache_key)
        if cached_data:
            return json.loads(cached_data)

        # Convert Binance symbol to CoinGecko ID (simplified mapping)
        coin_id_map = {
            "BTCUSDT": "bitcoin",
            "ETHUSDT": "ethereum",
            "ADAUSDT": "cardano",
            "SOLUSDT": "solana",
            "DOTUSDT": "polkadot",
            "LINKUSDT": "chainlink"
        }
        
        coin_id = coin_id_map.get(symbol, symbol.lower().replace("usdt", ""))

        async with aiohttp.ClientSession() as session:
            url = f"{self.coingecko_base_url}/coins/{coin_id}/market_chart"
            params = {
                "vs_currency": "usd",
                "days": days,
                "interval": "hourly" if days <= 7 else "daily"
            }
            
            async with session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    
                    prices = []
                    for price_point in data.get("prices", []):
                        prices.append({
                            "timestamp": int(price_point[0]),
                            "price": float(price_point[1])
                        })
                    
                    # Cache for 5 minutes
                    await self.redis_client.setex(cache_key, 300, json.dumps(prices))
                    return prices
                else:
                    return []

    async def close(self):
        """Close Redis connection"""
        await self.redis_client.close()

# Global instance
market_data_service = MarketDataService()