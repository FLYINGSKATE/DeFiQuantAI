from fastapi import APIRouter, HTTPException, Depends
from typing import List, Dict, Any
from datetime import datetime, timedelta
from pydantic import BaseModel
import numpy as np
from app.services.market_data_service import market_data_service
from app.services.portfolio_service import portfolio_service

router = APIRouter()

class RebalanceRequest(BaseModel):
    target_allocation: Dict[str, float]

class TradeRequest(BaseModel):
    symbol: str
    side: str  # 'buy' or 'sell'
    quantity: float
    order_type: str = 'market'  # 'market' or 'limit'
    price: float = None

@router.get("/")
async def get_portfolio():
    """Get current portfolio overview"""
    try:
        # Get mock portfolio data with real market prices
        symbols = ['BTCUSDT', 'ETHUSDT', 'SOLUSDT', 'ADAUSDT']
        tickers = await market_data_service.get_multiple_tickers(symbols)
        
        positions = []
        total_value = 0
        
        # Mock positions with real prices
        mock_positions = [
            {"symbol": "BTCUSDT", "quantity": 0.25, "avg_price": 41200},
            {"symbol": "ETHUSDT", "quantity": 8.0, "avg_price": 2650},
            {"symbol": "SOLUSDT", "quantity": 150.0, "avg_price": 95},
            {"symbol": "ADAUSDT", "quantity": 5000.0, "avg_price": 0.48}
        ]
        
        for pos in mock_positions:
            symbol = pos["symbol"]
            current_price = tickers.get(symbol, {}).get('last_price', pos['avg_price'])
            
            market_value = pos['quantity'] * current_price
            pnl = (current_price - pos['avg_price']) * pos['quantity']
            pnl_percent = ((current_price - pos['avg_price']) / pos['avg_price']) * 100
            
            positions.append({
                "symbol": symbol.replace('USDT', ''),
                "quantity": pos['quantity'],
                "avg_price": pos['avg_price'],
                "current_price": current_price,
                "market_value": market_value,
                "pnl": pnl,
                "pnl_percent": pnl_percent
            })
            
            total_value += market_value
        
        # Calculate total P&L
        total_cost = sum(pos['quantity'] * pos['avg_price'] for pos in mock_positions)
        total_pnl = total_value - total_cost
        total_pnl_percent = (total_pnl / total_cost) * 100 if total_cost > 0 else 0
        
        # Calculate allocation
        allocation = {}
        for pos in positions:
            allocation[pos['symbol']] = pos['market_value'] / total_value if total_value > 0 else 0
        
        # Add cash allocation
        cash_balance = 5000  # Mock cash balance
        total_portfolio_value = total_value + cash_balance
        allocation['CASH'] = cash_balance / total_portfolio_value
        
        # Normalize allocations
        for key in allocation:
            allocation[key] = allocation[key] * (total_value / total_portfolio_value)
        
        return {
            "total_value": total_portfolio_value,
            "total_pnl": total_pnl,
            "total_pnl_percent": total_pnl_percent,
            "cash_balance": cash_balance,
            "positions": positions,
            "allocation": allocation,
            "last_updated": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get portfolio: {str(e)}")

@router.get("/performance")
async def get_portfolio_performance():
    """Get portfolio performance metrics"""
    try:
        # Mock historical performance data
        end_date = datetime.now()
        start_date = end_date - timedelta(days=365)
        
        # Generate mock daily returns
        np.random.seed(42)
        daily_returns = np.random.normal(0.001, 0.02, 365)  # 0.1% daily return, 2% volatility
        
        # Calculate cumulative returns
        cumulative_returns = np.cumprod(1 + daily_returns) - 1
        
        # Calculate metrics
        total_return = cumulative_returns[-1] * 100
        volatility = np.std(daily_returns) * np.sqrt(252) * 100  # Annualized
        sharpe_ratio = np.mean(daily_returns) / np.std(daily_returns) * np.sqrt(252)
        
        # Max drawdown
        cumulative_wealth = np.cumprod(1 + daily_returns)
        running_max = np.maximum.accumulate(cumulative_wealth)
        drawdown = (cumulative_wealth - running_max) / running_max
        max_drawdown = np.min(drawdown) * 100
        
        # Monthly returns for chart
        monthly_returns = []
        for i in range(12):
            month_start = i * 30
            month_end = min((i + 1) * 30, len(daily_returns))
            if month_start < len(daily_returns):
                month_return = (np.prod(1 + daily_returns[month_start:month_end]) - 1) * 100
                monthly_returns.append({
                    "month": (start_date + timedelta(days=month_start)).strftime("%Y-%m"),
                    "return": month_return
                })
        
        return {
            "total_return": total_return,
            "volatility": volatility,
            "sharpe_ratio": sharpe_ratio,
            "max_drawdown": max_drawdown,
            "monthly_returns": monthly_returns,
            "benchmark_comparison": {
                "portfolio": total_return,
                "btc": 45.2,  # Mock BTC return
                "sp500": 12.8  # Mock S&P 500 return
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get performance: {str(e)}")

@router.get("/optimization")
async def get_portfolio_optimization():
    """Get portfolio optimization suggestions using Modern Portfolio Theory"""
    try:
        # Mock optimization results
        current_portfolio = await get_portfolio()
        current_allocation = current_portfolio["allocation"]
        
        # Mock optimal allocation using mean-variance optimization
        optimal_allocation = {
            "BTC": 0.35,
            "ETH": 0.25,
            "SOL": 0.20,
            "ADA": 0.10,
            "CASH": 0.10
        }
        
        # Calculate expected metrics
        expected_return = 18.5  # Mock expected annual return
        expected_volatility = 24.0  # Mock expected volatility
        sharpe_ratio = expected_return / expected_volatility
        
        # Calculate rebalancing trades needed
        current_total_value = current_portfolio["total_value"]
        rebalancing_trades = []
        
        for symbol, target_weight in optimal_allocation.items():
            if symbol == 'CASH':
                continue
                
            current_weight = current_allocation.get(symbol, 0)
            weight_diff = target_weight - current_weight
            
            if abs(weight_diff) > 0.01:  # Only rebalance if difference > 1%
                trade_value = weight_diff * current_total_value
                
                # Find current position
                current_position = None
                for pos in current_portfolio["positions"]:
                    if pos["symbol"] == symbol:
                        current_position = pos
                        break
                
                if current_position:
                    quantity_change = trade_value / current_position["current_price"]
                    
                    rebalancing_trades.append({
                        "symbol": symbol,
                        "action": "buy" if quantity_change > 0 else "sell",
                        "quantity": abs(quantity_change),
                        "estimated_price": current_position["current_price"],
                        "estimated_value": abs(trade_value)
                    })
        
        return {
            "current_allocation": current_allocation,
            "optimal_allocation": optimal_allocation,
            "expected_return": expected_return,
            "expected_volatility": expected_volatility,
            "sharpe_ratio": sharpe_ratio,
            "rebalancing_trades": rebalancing_trades,
            "improvement_metrics": {
                "return_improvement": 3.2,  # Mock improvement
                "risk_reduction": -2.1,
                "sharpe_improvement": 0.15
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to optimize portfolio: {str(e)}")

@router.post("/rebalance")
async def rebalance_portfolio(request: RebalanceRequest):
    """Execute portfolio rebalancing"""
    try:
        # Validate allocation sums to 1
        total_allocation = sum(request.target_allocation.values())
        if abs(total_allocation - 1.0) > 0.01:
            raise HTTPException(status_code=400, detail="Target allocation must sum to 1.0")
        
        # Generate rebalancing plan
        rebalance_id = f"rb_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Mock rebalancing execution
        return {
            "rebalance_id": rebalance_id,
            "status": "completed",
            "target_allocation": request.target_allocation,
            "execution_summary": {
                "total_trades": 4,
                "total_fees": 12.50,
                "execution_time": "2.3 seconds",
                "slippage": 0.02
            },
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Rebalancing failed: {str(e)}")

@router.post("/trade")
async def execute_trade(request: TradeRequest):
    """Execute a manual trade"""
    try:
        # Get current market price
        ticker = await market_data_service.get_ticker_24hr(request.symbol)
        current_price = ticker["last_price"]
        
        # Calculate trade value
        if request.order_type == "market":
            execution_price = current_price
        else:
            execution_price = request.price or current_price
        
        trade_value = request.quantity * execution_price
        
        # Mock trade execution
        trade_id = f"trade_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        return {
            "trade_id": trade_id,
            "status": "filled",
            "symbol": request.symbol,
            "side": request.side,
            "quantity": request.quantity,
            "execution_price": execution_price,
            "trade_value": trade_value,
            "fees": trade_value * 0.001,  # 0.1% fee
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Trade execution failed: {str(e)}")

@router.get("/risk-metrics")
async def get_risk_metrics():
    """Get portfolio risk analysis"""
    try:
        # Mock risk metrics
        return {
            "value_at_risk": {
                "1_day_95": -2850.50,  # 95% VaR for 1 day
                "1_day_99": -4125.75,  # 99% VaR for 1 day
                "1_week_95": -6750.25,
                "1_month_95": -13500.50
            },
            "expected_shortfall": {
                "1_day_95": -3500.00,
                "1_day_99": -5200.00
            },
            "correlation_matrix": {
                "BTC": {"BTC": 1.0, "ETH": 0.75, "SOL": 0.65, "ADA": 0.60},
                "ETH": {"BTC": 0.75, "ETH": 1.0, "SOL": 0.70, "ADA": 0.65},
                "SOL": {"BTC": 0.65, "ETH": 0.70, "SOL": 1.0, "ADA": 0.55},
                "ADA": {"BTC": 0.60, "ETH": 0.65, "SOL": 0.55, "ADA": 1.0}
            },
            "concentration_risk": {
                "max_position_weight": 0.35,
                "herfindahl_index": 0.28,
                "effective_positions": 3.6
            },
            "stress_test_scenarios": [
                {"scenario": "Market Crash (-30%)", "portfolio_impact": -28500},
                {"scenario": "Crypto Winter (-50%)", "portfolio_impact": -47500},
                {"scenario": "Black Swan (-70%)", "portfolio_impact": -66500}
            ]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get risk metrics: {str(e)}")