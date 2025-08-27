#!/usr/bin/env python3
"""
Training script for LSTM price prediction model
"""

import os
import sys
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import requests
import mlflow
import mlflow.pytorch

# Add the parent directory to the path to import our modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from training.lstm_model import CryptoPricePredictor

def fetch_binance_data(symbol="BTCUSDT", interval="1h", limit=1000):
    """Fetch historical data from Binance API"""
    url = "https://api.binance.com/api/v3/klines"
    params = {
        "symbol": symbol,
        "interval": interval,
        "limit": limit
    }
    
    response = requests.get(url, params=params)
    data = response.json()
    
    df = pd.DataFrame(data, columns=[
        'timestamp', 'open', 'high', 'low', 'close', 'volume',
        'close_time', 'quote_asset_volume', 'number_of_trades',
        'taker_buy_base_asset_volume', 'taker_buy_quote_asset_volume', 'ignore'
    ])
    
    # Convert to proper data types
    df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
    for col in ['open', 'high', 'low', 'close', 'volume']:
        df[col] = df[col].astype(float)
    
    return df[['timestamp', 'open', 'high', 'low', 'close', 'volume']]

def main():
    """Main training function"""
    print("Starting LSTM model training...")
    
    # Set MLflow tracking URI
    mlflow_uri = os.getenv('MLFLOW_TRACKING_URI', 'http://localhost:5000')
    mlflow.set_tracking_uri(mlflow_uri)
    mlflow.set_experiment("crypto_price_prediction")
    
    # Fetch training data
    symbols = ['BTCUSDT', 'ETHUSDT', 'ADAUSDT']
    
    for symbol in symbols:
        print(f"Training model for {symbol}...")
        
        try:
            # Fetch data
            df = fetch_binance_data(symbol, interval="1h", limit=2000)
            print(f"Fetched {len(df)} data points for {symbol}")
            
            # Initialize predictor
            predictor = CryptoPricePredictor(sequence_length=60)
            
            # Train model
            with mlflow.start_run(run_name=f"lstm_{symbol}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"):
                mlflow.log_param("symbol", symbol)
                mlflow.log_param("sequence_length", 60)
                mlflow.log_param("data_points", len(df))
                
                model = predictor.train(df, epochs=100, batch_size=32)
                
                # Save model locally
                model_dir = f"../models/{symbol.lower()}"
                os.makedirs(model_dir, exist_ok=True)
                
                # Make a test prediction
                test_prediction = predictor.predict(df.tail(100))
                mlflow.log_metric("test_prediction", test_prediction)
                
                print(f"Model trained for {symbol}. Test prediction: ${test_prediction:.2f}")
                
        except Exception as e:
            print(f"Error training model for {symbol}: {str(e)}")
            continue
    
    print("Training completed!")

if __name__ == "__main__":
    main()