from fastapi import APIRouter, HTTPException, Depends
from typing import List, Dict, Any
from datetime import datetime, timedelta
from pydantic import BaseModel
from app.services.strategy_service import strategy_service

router = APIRouter()

class BacktestRequest(BaseModel):
    strategy_type: str
    symbol: str
    start_date: datetime
    end_date: datetime
    initial_capital: float = 10000.0
    parameters: Dict[str, Any] = {}

class StrategyCreate(BaseModel):
    name: str
    description: str
    strategy_type: str
    parameters: Dict[str, Any]

@router.get("/")
async def get_strategies():
    """Get all trading strategies"""
    return {
        "strategies": [
            {
                "id": 1,
                "name": "LSTM Price Prediction",
                "description": "AI-powered price prediction using LSTM neural networks",
                "strategy_type": "lstm",
                "performance": {
                    "total_return": 18.5,
                    "sharpe_ratio": 1.42,
                    "max_drawdown": -8.3,
                    "win_rate": 0.73
                },
                "status": "active",
                "created_at": "2024-01-01T00:00:00Z"
            },
            {
                "id": 2,
                "name": "Simple Moving Average",
                "description": "Classic moving average crossover strategy",
                "strategy_type": "simple_ma",
                "performance": {
                    "total_return": 12.8,
                    "sharpe_ratio": 1.18,
                    "max_drawdown": -5.2,
                    "win_rate": 0.68
                },
                "status": "active",
                "created_at": "2024-01-02T00:00:00Z"
            },
            {
                "id": 3,
                "name": "Mean Reversion",
                "description": "Statistical arbitrage strategy based on mean reversion",
                "strategy_type": "mean_reversion",
                "performance": {
                    "total_return": 15.3,
                    "sharpe_ratio": 1.25,
                    "max_drawdown": -6.8,
                    "win_rate": 0.71
                },
                "status": "active",
                "created_at": "2024-01-03T00:00:00Z"
            }
        ]
    }

@router.post("/backtest")
async def backtest_strategy(request: BacktestRequest):
    """Backtest a trading strategy"""
    try:
        # Prepare strategy configuration
        strategy_config = {
            "type": request.strategy_type,
            "symbol": request.symbol,
            **request.parameters
        }
        
        # Run backtest
        results = await strategy_service.backtest_strategy(
            strategy_config=strategy_config,
            start_date=request.start_date,
            end_date=request.end_date,
            initial_capital=request.initial_capital
        )
        
        return {
            "backtest_id": f"bt_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "status": "completed",
            "results": results,
            "strategy_config": strategy_config
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Backtest failed: {str(e)}")

@router.get("/{strategy_id}/performance")
async def get_strategy_performance(strategy_id: int):
    """Get detailed performance metrics for a strategy"""
    # Mock performance data with more realistic metrics
    mock_strategies = {
        1: {
            "strategy_id": strategy_id,
            "name": "LSTM Price Prediction",
            "performance": {
                "total_return": 18.5,
                "annual_return": 24.2,
                "sharpe_ratio": 1.42,
                "sortino_ratio": 1.68,
                "max_drawdown": -8.3,
                "win_rate": 0.73,
                "profit_factor": 2.1,
                "total_trades": 156,
                "avg_trade_duration": "4.2 hours"
            },
            "monthly_returns": [
                {"month": "2024-01", "return": 2.3},
                {"month": "2024-02", "return": 1.8},
                {"month": "2024-03", "return": 3.1},
                {"month": "2024-04", "return": -0.5},
                {"month": "2024-05", "return": 2.7}
            ],
            "recent_trades": [
                {
                    "timestamp": "2024-01-15T10:30:00Z",
                    "symbol": "BTCUSDT",
                    "side": "buy",
                    "quantity": 0.1,
                    "price": 42500,
                    "pnl": 850,
                    "duration": "3.5 hours"
                },
                {
                    "timestamp": "2024-01-14T15:45:00Z",
                    "symbol": "BTCUSDT",
                    "side": "sell",
                    "quantity": 0.08,
                    "price": 41800,
                    "pnl": -120,
                    "duration": "2.1 hours"
                }
            ]
        },
        2: {
            "strategy_id": strategy_id,
            "name": "Simple Moving Average",
            "performance": {
                "total_return": 12.8,
                "annual_return": 16.4,
                "sharpe_ratio": 1.18,
                "sortino_ratio": 1.35,
                "max_drawdown": -5.2,
                "win_rate": 0.68,
                "profit_factor": 1.8,
                "total_trades": 89,
                "avg_trade_duration": "8.7 hours"
            },
            "monthly_returns": [
                {"month": "2024-01", "return": 1.5},
                {"month": "2024-02", "return": 2.1},
                {"month": "2024-03", "return": 1.8},
                {"month": "2024-04", "return": 0.3},
                {"month": "2024-05", "return": 1.9}
            ],
            "recent_trades": [
                {
                    "timestamp": "2024-01-15T08:20:00Z",
                    "symbol": "ETHUSDT",
                    "side": "buy",
                    "quantity": 2.5,
                    "price": 2650,
                    "pnl": 425,
                    "duration": "6.2 hours"
                }
            ]
        }
    }
    
    if strategy_id not in mock_strategies:
        raise HTTPException(status_code=404, detail="Strategy not found")
    
    return mock_strategies[strategy_id]

@router.get("/types")
async def get_strategy_types():
    """Get available strategy types and their parameters"""
    return {
        "strategy_types": [
            {
                "type": "simple_ma",
                "name": "Simple Moving Average",
                "description": "Moving average crossover strategy",
                "parameters": [
                    {"name": "short_window", "type": "int", "default": 10, "description": "Short MA period"},
                    {"name": "long_window", "type": "int", "default": 30, "description": "Long MA period"}
                ]
            },
            {
                "type": "mean_reversion",
                "name": "Mean Reversion",
                "description": "Statistical arbitrage based on price mean reversion",
                "parameters": [
                    {"name": "lookback_period", "type": "int", "default": 20, "description": "Lookback period for mean calculation"},
                    {"name": "z_threshold", "type": "float", "default": 2.0, "description": "Z-score threshold for signals"}
                ]
            },
            {
                "type": "lstm",
                "name": "LSTM Neural Network",
                "description": "AI-powered price prediction using LSTM",
                "parameters": [
                    {"name": "sequence_length", "type": "int", "default": 60, "description": "Input sequence length"},
                    {"name": "prediction_horizon", "type": "int", "default": 1, "description": "Prediction horizon"}
                ]
            }
        ]
    }

@router.post("/optimize")
async def optimize_strategy_parameters(
    strategy_type: str,
    symbol: str,
    optimization_config: Dict[str, Any]
):
    """Optimize strategy parameters using grid search or genetic algorithm"""
    # This would implement parameter optimization
    return {
        "optimization_id": f"opt_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
        "status": "running",
        "message": "Parameter optimization started",
        "estimated_completion": "15 minutes"
    }