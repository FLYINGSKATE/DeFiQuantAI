import numpy as np
import pandas as pd
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.models.strategy import Strategy, Trade, Backtest
from app.services.market_data_service import market_data_service
import asyncio

class StrategyService:
    def __init__(self):
        pass

    async def backtest_strategy(
        self, 
        strategy_config: Dict[str, Any], 
        start_date: datetime, 
        end_date: datetime,
        initial_capital: float = 10000.0
    ) -> Dict[str, Any]:
        """Run backtest for a trading strategy"""
        
        symbol = strategy_config.get("symbol", "BTCUSDT")
        strategy_type = strategy_config.get("type", "simple_ma")
        
        # Get historical data
        days = (end_date - start_date).days
        historical_data = await market_data_service.get_historical_prices(symbol, days)
        
        if not historical_data:
            raise ValueError("No historical data available")
        
        # Convert to DataFrame
        df = pd.DataFrame(historical_data)
        df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
        df = df.set_index('timestamp')
        
        # Apply strategy logic
        if strategy_type == "simple_ma":
            return await self._backtest_simple_ma(df, strategy_config, initial_capital)
        elif strategy_type == "mean_reversion":
            return await self._backtest_mean_reversion(df, strategy_config, initial_capital)
        else:
            raise ValueError(f"Unknown strategy type: {strategy_type}")

    async def _backtest_simple_ma(
        self, 
        df: pd.DataFrame, 
        config: Dict[str, Any], 
        initial_capital: float
    ) -> Dict[str, Any]:
        """Backtest simple moving average strategy"""
        
        short_window = config.get("short_window", 10)
        long_window = config.get("long_window", 30)
        
        # Calculate moving averages
        df['ma_short'] = df['price'].rolling(window=short_window).mean()
        df['ma_long'] = df['price'].rolling(window=long_window).mean()
        
        # Generate signals
        df['signal'] = 0
        df['signal'][short_window:] = np.where(
            df['ma_short'][short_window:] > df['ma_long'][short_window:], 1, 0
        )
        df['position'] = df['signal'].diff()
        
        # Calculate returns
        capital = initial_capital
        position = 0
        trades = []
        equity_curve = []
        
        for i, row in df.iterrows():
            if row['position'] == 1:  # Buy signal
                if position == 0:
                    position = capital / row['price']
                    capital = 0
                    trades.append({
                        'timestamp': i,
                        'action': 'buy',
                        'price': row['price'],
                        'quantity': position
                    })
            elif row['position'] == -1:  # Sell signal
                if position > 0:
                    capital = position * row['price']
                    trades.append({
                        'timestamp': i,
                        'action': 'sell',
                        'price': row['price'],
                        'quantity': position,
                        'pnl': capital - initial_capital
                    })
                    position = 0
            
            # Calculate current equity
            current_equity = capital + (position * row['price'])
            equity_curve.append({
                'timestamp': i,
                'equity': current_equity
            })
        
        # Final equity
        final_equity = capital + (position * df['price'].iloc[-1])
        
        # Calculate metrics
        total_return = (final_equity - initial_capital) / initial_capital * 100
        
        # Calculate Sharpe ratio (simplified)
        returns = pd.Series([eq['equity'] for eq in equity_curve]).pct_change().dropna()
        sharpe_ratio = returns.mean() / returns.std() * np.sqrt(252) if returns.std() > 0 else 0
        
        # Calculate max drawdown
        equity_series = pd.Series([eq['equity'] for eq in equity_curve])
        rolling_max = equity_series.expanding().max()
        drawdown = (equity_series - rolling_max) / rolling_max
        max_drawdown = drawdown.min() * 100
        
        # Calculate win rate
        winning_trades = [t for t in trades if t.get('pnl', 0) > 0]
        win_rate = len(winning_trades) / len(trades) if trades else 0
        
        return {
            "initial_capital": initial_capital,
            "final_capital": final_equity,
            "total_return": total_return,
            "sharpe_ratio": sharpe_ratio,
            "max_drawdown": max_drawdown,
            "win_rate": win_rate,
            "total_trades": len(trades),
            "trades": trades[-10:],  # Last 10 trades
            "equity_curve": equity_curve[-100:]  # Last 100 points
        }

    async def _backtest_mean_reversion(
        self, 
        df: pd.DataFrame, 
        config: Dict[str, Any], 
        initial_capital: float
    ) -> Dict[str, Any]:
        """Backtest mean reversion strategy"""
        
        lookback_period = config.get("lookback_period", 20)
        z_threshold = config.get("z_threshold", 2.0)
        
        # Calculate rolling mean and std
        df['rolling_mean'] = df['price'].rolling(window=lookback_period).mean()
        df['rolling_std'] = df['price'].rolling(window=lookback_period).std()
        
        # Calculate z-score
        df['z_score'] = (df['price'] - df['rolling_mean']) / df['rolling_std']
        
        # Generate signals
        df['signal'] = 0
        df.loc[df['z_score'] < -z_threshold, 'signal'] = 1  # Buy when oversold
        df.loc[df['z_score'] > z_threshold, 'signal'] = -1  # Sell when overbought
        df.loc[abs(df['z_score']) < 0.5, 'signal'] = 0  # Close position when near mean
        
        # Similar backtesting logic as simple MA
        capital = initial_capital
        position = 0
        trades = []
        equity_curve = []
        
        for i, row in df.iterrows():
            if row['signal'] == 1 and position <= 0:  # Buy signal
                if position < 0:  # Close short position
                    capital += position * (row['price'] - df.loc[df.index < i, 'price'].iloc[-1])
                position = capital / row['price']
                capital = 0
                trades.append({
                    'timestamp': i,
                    'action': 'buy',
                    'price': row['price'],
                    'quantity': position
                })
            elif row['signal'] == -1 and position >= 0:  # Sell signal
                if position > 0:  # Close long position
                    capital = position * row['price']
                    position = 0
                trades.append({
                    'timestamp': i,
                    'action': 'sell',
                    'price': row['price'],
                    'quantity': abs(position)
                })
            
            current_equity = capital + (position * row['price'])
            equity_curve.append({
                'timestamp': i,
                'equity': current_equity
            })
        
        final_equity = capital + (position * df['price'].iloc[-1])
        total_return = (final_equity - initial_capital) / initial_capital * 100
        
        # Calculate metrics (similar to simple MA)
        returns = pd.Series([eq['equity'] for eq in equity_curve]).pct_change().dropna()
        sharpe_ratio = returns.mean() / returns.std() * np.sqrt(252) if returns.std() > 0 else 0
        
        equity_series = pd.Series([eq['equity'] for eq in equity_curve])
        rolling_max = equity_series.expanding().max()
        drawdown = (equity_series - rolling_max) / rolling_max
        max_drawdown = drawdown.min() * 100
        
        winning_trades = [t for t in trades if t.get('pnl', 0) > 0]
        win_rate = len(winning_trades) / len(trades) if trades else 0
        
        return {
            "initial_capital": initial_capital,
            "final_capital": final_equity,
            "total_return": total_return,
            "sharpe_ratio": sharpe_ratio,
            "max_drawdown": max_drawdown,
            "win_rate": win_rate,
            "total_trades": len(trades),
            "trades": trades[-10:],
            "equity_curve": equity_curve[-100:]
        }

    def calculate_portfolio_metrics(self, trades: List[Dict]) -> Dict[str, float]:
        """Calculate portfolio performance metrics"""
        if not trades:
            return {}
        
        # Convert trades to returns
        returns = []
        for trade in trades:
            if 'pnl' in trade:
                returns.append(trade['pnl'])
        
        if not returns:
            return {}
        
        returns = np.array(returns)
        
        # Calculate metrics
        total_return = np.sum(returns)
        avg_return = np.mean(returns)
        volatility = np.std(returns)
        sharpe_ratio = avg_return / volatility if volatility > 0 else 0
        
        # Win rate
        winning_trades = len([r for r in returns if r > 0])
        win_rate = winning_trades / len(returns)
        
        # Max drawdown (simplified)
        cumulative_returns = np.cumsum(returns)
        running_max = np.maximum.accumulate(cumulative_returns)
        drawdown = cumulative_returns - running_max
        max_drawdown = np.min(drawdown)
        
        return {
            "total_return": total_return,
            "average_return": avg_return,
            "volatility": volatility,
            "sharpe_ratio": sharpe_ratio,
            "win_rate": win_rate,
            "max_drawdown": max_drawdown
        }

# Global instance
strategy_service = StrategyService()