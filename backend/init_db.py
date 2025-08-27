#!/usr/bin/env python3
"""
Database initialization script for DeFiQuantAI
"""

import asyncio
import sys
import os
from datetime import datetime

# Add the app directory to the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.models import create_tables, User, Portfolio, Position, Strategy, Trade, Backtest
from app.models.database import SessionLocal
from app.core.config import settings
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def create_sample_data():
    """Create sample data for development"""
    db = SessionLocal()
    
    try:
        # Create sample user
        hashed_password = pwd_context.hash("demo123")
        demo_user = User(
            username="demo",
            email="demo@defiquantai.com",
            hashed_password=hashed_password
        )
        db.add(demo_user)
        db.commit()
        db.refresh(demo_user)
        
        # Create sample portfolio
        portfolio = Portfolio(
            user_id=demo_user.id,
            name="Main Portfolio",
            total_value=125000.0,
            cash_balance=5000.0
        )
        db.add(portfolio)
        db.commit()
        db.refresh(portfolio)
        
        # Create sample positions
        positions = [
            Position(
                portfolio_id=portfolio.id,
                symbol="BTCUSDT",
                quantity=2.5,
                avg_price=41200.0,
                current_price=43500.0
            ),
            Position(
                portfolio_id=portfolio.id,
                symbol="ETHUSDT",
                quantity=15.0,
                avg_price=2650.0,
                current_price=2780.0
            ),
            Position(
                portfolio_id=portfolio.id,
                symbol="SOLUSDT",
                quantity=150.0,
                avg_price=95.0,
                current_price=102.0
            )
        ]
        
        for position in positions:
            db.add(position)
        
        # Create sample strategies
        strategies = [
            Strategy(
                name="LSTM Price Prediction",
                description="AI-powered price prediction using LSTM neural networks",
                user_id=demo_user.id,
                strategy_type="lstm",
                parameters={"sequence_length": 60, "hidden_size": 50},
                total_return=18.5,
                sharpe_ratio=1.42,
                max_drawdown=-8.3,
                win_rate=0.73
            ),
            Strategy(
                name="Simple Moving Average",
                description="Classic moving average crossover strategy",
                user_id=demo_user.id,
                strategy_type="simple_ma",
                parameters={"short_window": 10, "long_window": 30},
                total_return=12.8,
                sharpe_ratio=1.18,
                max_drawdown=-5.2,
                win_rate=0.68
            ),
            Strategy(
                name="Mean Reversion",
                description="Statistical arbitrage strategy based on mean reversion",
                user_id=demo_user.id,
                strategy_type="mean_reversion",
                parameters={"lookback_period": 20, "z_threshold": 2.0},
                total_return=15.3,
                sharpe_ratio=1.25,
                max_drawdown=-6.8,
                win_rate=0.71
            )
        ]
        
        for strategy in strategies:
            db.add(strategy)
        
        db.commit()
        
        # Create sample trades
        sample_trades = [
            Trade(
                strategy_id=1,
                symbol="BTCUSDT",
                side="buy",
                quantity=0.1,
                price=42500.0,
                pnl=850.0
            ),
            Trade(
                strategy_id=1,
                symbol="BTCUSDT",
                side="sell",
                quantity=0.1,
                price=43350.0,
                pnl=85.0
            ),
            Trade(
                strategy_id=2,
                symbol="ETHUSDT",
                side="buy",
                quantity=2.0,
                price=2650.0,
                pnl=260.0
            )
        ]
        
        for trade in sample_trades:
            db.add(trade)
        
        db.commit()
        
        print("✅ Sample data created successfully!")
        print(f"Demo user created: username='demo', password='demo123'")
        print(f"Portfolio created with {len(positions)} positions")
        print(f"Created {len(strategies)} sample strategies")
        print(f"Created {len(sample_trades)} sample trades")
        
    except Exception as e:
        print(f"❌ Error creating sample data: {e}")
        db.rollback()
    finally:
        db.close()

def main():
    """Main initialization function"""
    print("🚀 Initializing DeFiQuantAI database...")
    print(f"Database URL: {settings.database_url}")
    
    try:
        # Create all tables
        print("📊 Creating database tables...")
        create_tables()
        print("✅ Database tables created successfully!")
        
        # Create sample data
        print("📝 Creating sample data...")
        create_sample_data()
        
        print("\n🎉 Database initialization completed!")
        print("\nNext steps:")
        print("1. Start the backend server: uvicorn app.main:app --reload")
        print("2. Start the frontend: cd frontend && npm run dev")
        print("3. Access the application at http://localhost:3000")
        print("4. Login with username: 'demo', password: 'demo123'")
        
    except Exception as e:
        print(f"❌ Database initialization failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()