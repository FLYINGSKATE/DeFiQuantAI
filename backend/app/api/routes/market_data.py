from fastapi import APIRouter, HTTPException, Query
from typing import List, Dict, Any, Optional
from app.services.market_data_service import market_data_service

router = APIRouter()

@router.get("/{symbol}")
async def get_market_data(
    symbol: str, 
    interval: str = Query("1h", description="Kline interval"),
    limit: int = Query(100, description="Number of data points")
):
    """Get market data for a specific symbol"""
    try:
        # Get klines data
        klines = await market_data_service.get_klines(symbol, interval, limit)
        
        # Get 24hr ticker data
        ticker = await market_data_service.get_ticker_24hr(symbol)
        
        # Format response
        prices = []
        for kline in klines:
            prices.append({
                "timestamp": kline["timestamp"],
                "open": kline["open"],
                "high": kline["high"],
                "low": kline["low"],
                "close": kline["close"],
                "volume": kline["volume"]
            })
        
        return {
            "symbol": symbol,
            "prices": prices,
            "currentPrice": ticker["last_price"],
            "change24h": ticker["price_change_percent"],
            "volume24h": ticker["volume"],
            "high24h": ticker["high_price"],
            "low24h": ticker["low_price"]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching market data: {str(e)}")

@router.get("/symbols/list")
async def get_available_symbols():
    """Get list of available trading symbols"""
    try:
        exchange_info = await market_data_service.get_exchange_info()
        symbols = [
            {
                "symbol": s["symbol"],
                "baseAsset": s["baseAsset"],
                "quoteAsset": s["quoteAsset"],
                "status": s["status"]
            }
            for s in exchange_info["symbols"] 
            if s["status"] == "TRADING" and s["quoteAsset"] == "USDT"
        ]
        
        return {"symbols": symbols[:100]}  # Return first 100 USDT pairs
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching symbols: {str(e)}")

@router.get("/ticker/multiple")
async def get_multiple_tickers(symbols: str = Query(..., description="Comma-separated list of symbols")):
    """Get ticker data for multiple symbols"""
    try:
        symbol_list = [s.strip().upper() for s in symbols.split(",")]
        ticker_data = await market_data_service.get_multiple_tickers(symbol_list)
        
        return {"tickers": ticker_data}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching tickers: {str(e)}")

@router.get("/{symbol}/historical")
async def get_historical_data(
    symbol: str,
    days: int = Query(30, description="Number of days of historical data")
):
    """Get historical price data"""
    try:
        historical_data = await market_data_service.get_historical_prices(symbol, days)
        
        return {
            "symbol": symbol,
            "days": days,
            "data": historical_data
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching historical data: {str(e)}")

@router.get("/{symbol}/ohlcv")
async def get_ohlcv_data(
    symbol: str,
    interval: str = Query("1h", description="Kline interval"),
    limit: int = Query(500, description="Number of data points")
):
    """Get OHLCV candlestick data"""
    try:
        klines = await market_data_service.get_klines(symbol, interval, limit)
        
        ohlcv_data = []
        for kline in klines:
            ohlcv_data.append({
                "timestamp": kline["timestamp"],
                "open": kline["open"],
                "high": kline["high"],
                "low": kline["low"],
                "close": kline["close"],
                "volume": kline["volume"]
            })
        
        return {
            "symbol": symbol,
            "interval": interval,
            "data": ohlcv_data
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching OHLCV data: {str(e)}")