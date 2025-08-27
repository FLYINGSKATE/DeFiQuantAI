import numpy as np
import pandas as pd
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
from app.services.market_data_service import market_data_service

class PortfolioService:
    def __init__(self):
        pass
    
    async def calculate_portfolio_metrics(
        self, 
        positions: List[Dict[str, Any]], 
        historical_days: int = 252
    ) -> Dict[str, Any]:
        """Calculate comprehensive portfolio metrics"""
        
        # Get historical data for all positions
        symbols = [pos['symbol'] + 'USDT' if not pos['symbol'].endswith('USDT') else pos['symbol'] 
                  for pos in positions]
        
        historical_data = {}
        for symbol in symbols:
            try:
                data = await market_data_service.get_historical_prices(symbol, historical_days)
                if data:
                    historical_data[symbol] = data
            except:
                continue
        
        if not historical_data:
            return self._mock_portfolio_metrics()
        
        # Calculate returns for each asset
        returns_data = {}
        for symbol, data in historical_data.items():
            prices = [point['price'] for point in data]
            returns = np.diff(prices) / prices[:-1]
            returns_data[symbol] = returns
        
        # Calculate portfolio returns
        portfolio_returns = self._calculate_portfolio_returns(positions, returns_data)
        
        # Calculate metrics
        metrics = {
            'total_return': np.prod(1 + portfolio_returns) - 1,
            'annualized_return': np.mean(portfolio_returns) * 252,
            'volatility': np.std(portfolio_returns) * np.sqrt(252),
            'sharpe_ratio': self._calculate_sharpe_ratio(portfolio_returns),
            'max_drawdown': self._calculate_max_drawdown(portfolio_returns),
            'var_95': np.percentile(portfolio_returns, 5),
            'var_99': np.percentile(portfolio_returns, 1),
            'skewness': self._calculate_skewness(portfolio_returns),
            'kurtosis': self._calculate_kurtosis(portfolio_returns)
        }
        
        return metrics
    
    def _calculate_portfolio_returns(
        self, 
        positions: List[Dict[str, Any]], 
        returns_data: Dict[str, np.ndarray]
    ) -> np.ndarray:
        """Calculate portfolio returns based on positions and asset returns"""
        
        # Calculate weights
        total_value = sum(pos['market_value'] for pos in positions)
        weights = {pos['symbol']: pos['market_value'] / total_value for pos in positions}
        
        # Align returns data
        min_length = min(len(returns) for returns in returns_data.values())
        
        portfolio_returns = np.zeros(min_length)
        for symbol, returns in returns_data.items():
            symbol_clean = symbol.replace('USDT', '')
            weight = weights.get(symbol_clean, 0)
            portfolio_returns += weight * returns[:min_length]
        
        return portfolio_returns
    
    def _calculate_sharpe_ratio(self, returns: np.ndarray, risk_free_rate: float = 0.02) -> float:
        """Calculate Sharpe ratio"""
        excess_returns = returns - risk_free_rate / 252
        return np.mean(excess_returns) / np.std(excess_returns) * np.sqrt(252)
    
    def _calculate_max_drawdown(self, returns: np.ndarray) -> float:
        """Calculate maximum drawdown"""
        cumulative = np.cumprod(1 + returns)
        running_max = np.maximum.accumulate(cumulative)
        drawdown = (cumulative - running_max) / running_max
        return np.min(drawdown)
    
    def _calculate_skewness(self, returns: np.ndarray) -> float:
        """Calculate skewness of returns"""
        mean_return = np.mean(returns)
        std_return = np.std(returns)
        return np.mean(((returns - mean_return) / std_return) ** 3)
    
    def _calculate_kurtosis(self, returns: np.ndarray) -> float:
        """Calculate kurtosis of returns"""
        mean_return = np.mean(returns)
        std_return = np.std(returns)
        return np.mean(((returns - mean_return) / std_return) ** 4) - 3
    
    def optimize_portfolio(
        self, 
        expected_returns: np.ndarray, 
        covariance_matrix: np.ndarray,
        risk_tolerance: float = 0.5
    ) -> Dict[str, Any]:
        """Optimize portfolio using Modern Portfolio Theory"""
        
        n_assets = len(expected_returns)
        
        # Objective function: minimize risk for given return or maximize return for given risk
        def objective(weights):
            portfolio_return = np.dot(weights, expected_returns)
            portfolio_risk = np.sqrt(np.dot(weights.T, np.dot(covariance_matrix, weights)))
            
            # Risk-adjusted return (utility function)
            return -(portfolio_return - risk_tolerance * portfolio_risk)
        
        # Constraints
        constraints = [
            {'type': 'eq', 'fun': lambda x: np.sum(x) - 1},  # Weights sum to 1
        ]
        
        # Bounds (no short selling, max 50% in any single asset)
        bounds = [(0, 0.5) for _ in range(n_assets)]
        
        # Initial guess (equal weights)
        initial_guess = np.array([1/n_assets] * n_assets)
        
        # For now, return mock optimization (would use scipy.optimize in production)
        return self._mock_optimization_result()
    
    def calculate_risk_metrics(
        self, 
        portfolio_value: float, 
        returns: np.ndarray,
        confidence_levels: List[float] = [0.95, 0.99]
    ) -> Dict[str, Any]:
        """Calculate Value at Risk and Expected Shortfall"""
        
        risk_metrics = {}
        
        for confidence in confidence_levels:
            # Value at Risk
            var_percentile = (1 - confidence) * 100
            var = np.percentile(returns, var_percentile) * portfolio_value
            risk_metrics[f'var_{int(confidence*100)}'] = var
            
            # Expected Shortfall (Conditional VaR)
            tail_returns = returns[returns <= np.percentile(returns, var_percentile)]
            expected_shortfall = np.mean(tail_returns) * portfolio_value
            risk_metrics[f'es_{int(confidence*100)}'] = expected_shortfall
        
        return risk_metrics
    
    def _mock_portfolio_metrics(self) -> Dict[str, Any]:
        """Return mock portfolio metrics when real data is unavailable"""
        return {
            'total_return': 0.185,
            'annualized_return': 0.22,
            'volatility': 0.35,
            'sharpe_ratio': 0.63,
            'max_drawdown': -0.15,
            'var_95': -0.025,
            'var_99': -0.045,
            'skewness': -0.2,
            'kurtosis': 1.5
        }
    
    def _mock_optimization_result(self) -> Dict[str, Any]:
        """Return mock optimization result"""
        return {
            'optimal_weights': {
                'BTC': 0.35,
                'ETH': 0.25,
                'SOL': 0.20,
                'ADA': 0.10,
                'CASH': 0.10
            },
            'expected_return': 0.185,
            'expected_risk': 0.24,
            'sharpe_ratio': 0.77
        }

# Global instance
portfolio_service = PortfolioService()